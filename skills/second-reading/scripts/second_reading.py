#!/usr/bin/env python3
"""Decide which review findings are demonstrated, and write a one-page report.

Usage: python3 second_reading.py CODE_DIR REVIEW.json [--out DIR] [--docker IMAGE] [--python CMD]

A finding is "demonstrated" only if its check fails on a copy of the original code
and passes on a second copy with the reviewer's minimal fix, and if the expected
result has a declared source outside the code. No AI model runs this step.
A finding on which two models disagree ("disputed") is always listed as a doubt.
"""
import argparse
import html
import json
import os
import shlex
import shutil
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

MAX_DOUBTS = 3
BASIS_TYPES = {"intent", "known_result", "rule"}
TIMEOUT = 60


def inside(root: Path, relative: str) -> Path:
    path = (root / relative).resolve()
    if not path.is_relative_to(root.resolve()):
        raise ValueError(f"path leaves the working copy: {relative}")
    return path


def run_check(code: Path, finding: dict, fixed: bool, opts) -> dict:
    """Run one check in a throwaway copy. Return its verdict, or the reason there is none."""
    with tempfile.TemporaryDirectory(prefix="second-reading-") as tmp:
        work = Path(tmp).resolve() / "code"
        shutil.copytree(code, work, ignore=shutil.ignore_patterns(".git", ".env*", "__pycache__"))
        if fixed:
            for change in finding["fix"]:
                target = inside(work, change["file"])
                text = target.read_text()
                if text.count(change["old"]) != 1:
                    return {"error": "the fix does not match the code exactly once"}
                target.write_text(text.replace(change["old"], change["new"]))
        name = "second_reading_check" + finding.get("check_suffix", ".py")
        (work / name).write_text(finding["check"])
        command = [part.replace("{check}", name) for part in finding.get("command") or [*shlex.split(opts.python), "{check}"]]
        if opts.docker:
            command = ["docker", "run", "--rm", "--network", "none", "--memory", "2g", "--pids-limit", "256",
                       "-v", f"{work}:/work", "-w", "/work", opts.docker, *command]
        env = {k: os.environ[k] for k in ("PATH", "HOME", "LANG", "TMPDIR") if k in os.environ}
        try:
            done = subprocess.run(command, cwd=work, env=env, capture_output=True, text=True, timeout=TIMEOUT)
        except subprocess.TimeoutExpired:
            return {"error": f"the check took longer than {TIMEOUT} seconds"}
        except OSError as problem:
            return {"error": f"the check could not start: {problem}"}
        lines = done.stdout.strip().splitlines()
        try:
            verdict = json.loads(lines[-1])
            if done.returncode != 0 or not isinstance(verdict["ok"], bool):
                raise ValueError
            return {"ok": verdict["ok"], "expected": str(verdict["expected"]), "observed": str(verdict["observed"])}
        except (IndexError, KeyError, TypeError, ValueError):
            tail = (done.stderr.strip().splitlines() or ["no result line"])[-1]
            return {"error": f"the check gave no valid result: {tail[:200]}"}


def judge(code: Path, finding: dict, opts) -> dict:
    if finding.get("disputed"):
        return {**finding, "status": "doubt", "reason": f"two AI models disagree: {finding['disputed']}"}
    if not finding.get("check") or not finding.get("fix"):
        return {**finding, "status": "doubt", "reason": "no runnable check was supplied"}
    if finding.get("basis_type") not in BASIS_TYPES:
        return {**finding, "status": "doubt", "reason": "the expected result has no source outside the code"}
    try:
        before = run_check(code, finding, False, opts)
        after = run_check(code, finding, True, opts) if before.get("ok") is False else {}
    except (ValueError, OSError, KeyError) as problem:
        return {**finding, "status": "doubt", "reason": str(problem)}
    if before.get("ok") is True:
        return {**finding, "status": "dismissed", "reason": "the check passes on the original code", "before": before}
    if "error" in before:
        return {**finding, "status": "doubt", "reason": before["error"]}
    if after.get("ok") is not True:
        reason = after.get("error", "the check still fails after the fix")
        return {**finding, "status": "doubt", "reason": reason, "before": before}
    status = "demonstrated" if finding.get("affects_current_result") is True else "latent"
    return {**finding, "status": status, "before": before, "after": after}


def page(review: dict, results: list) -> str:
    e = lambda value: html.escape(str(value))
    shown = [r for r in results if r["status"] == "demonstrated"]
    latent = [r for r in results if r["status"] == "latent"]
    doubts = sorted((r for r in results if r["status"] == "doubt"), key=lambda r: not r.get("disputed"))
    dismissed = sum(r["status"] == "dismissed" for r in results)
    out = ["<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content='width=device-width'>",
           "<title>Second Reading</title><style>body{font:17px/1.55 Georgia,serif;max-width:44rem;margin:3rem auto;"
           "padding:0 1rem;color:#1c1c1c;background:#fff}h1{font-size:1.7rem}h2{font-size:1.2rem;margin-top:2.2rem;"
           "border-top:1px solid #bbb;padding-top:1rem}h3{font-size:1.05rem;margin-bottom:.2rem}td{padding:.15rem 1.2rem .15rem 0;"
           "vertical-align:top}code{font-size:.85em;overflow-wrap:anywhere}.m{color:#555}</style>",
           f"<h1>Second Reading</h1><p><b>You wanted to:</b> {e(review['intent'])}</p>",
           f"<p>{len(shown)} demonstrated, {len(latent)} that could appear with other data, {len(review.get('decisions', []))} decisions to confirm, {len(doubts)} not demonstrated.</p>",
           "<h2>Demonstrated problems</h2>"]
    out += ["<p>None. This does not prove that the code is correct.</p>"] if not shown else []
    for r in shown + latent:
        if latent and r is latent[0]:
            out.append("<h2>Would go wrong with other data</h2><p class=m>Demonstrated by a check, but the reviewers say today's result does not change.</p>")
        out.append(f"<h3>{e(r['title'])}</h3><p>{e(r['plain'])}</p><table><tr><td>Expected<td>{e(r['before']['expected'])}"
                   f"<tr><td>Your code gave<td>{e(r['before']['observed'])}<tr><td>Why we expect it<td>{e(r['basis'])}"
                   f"<tr><td>Where<td><code>{e(r['where'])}</code></table>")
    out.append("<h2>Decisions the AI may have made for you</h2>")
    out += ["<p>None found.</p>"] if not review.get("decisions") else []
    for d in review.get("decisions", []):
        out.append(f"<h3>{e(d['decision'])}</h3><p>{e(d['effect'])}</p><p><b>{e(d['question'])}</b> <code>{e(d['where'])}</code></p>")
    out.append("<h2>Not demonstrated</h2><p class=m>These may be wrong. No check settled them.</p>")
    out += [f"<p><b>{e(r['title'])}.</b> {e(r['plain'])} <span class=m>({e(r['reason'])})</span></p>" for r in doubts[:MAX_DOUBTS]]
    if len(doubts) > MAX_DOUBTS:
        out.append(f"<p>{len(doubts) - MAX_DOUBTS} more are in result.json.</p>")
    out.append("<h2>What was not checked</h2><ul>" + "".join(f"<li>{e(x)}" for x in review.get("not_checked", [])) + "</ul>")
    if review.get("models"):
        out.append(f"<p class=m>AI models used: {e(', '.join(review['models']))}.</p>")
    out.append(f"<p class=m>{dismissed} other claims were dismissed because their own check passed on your code.</p></html>")
    return "\n".join(out)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("code", type=Path)
    parser.add_argument("review", type=Path)
    parser.add_argument("--out", type=Path, default=Path("second-reading-report"))
    parser.add_argument("--docker", help="run checks in this local image, without network")
    parser.add_argument("--python", default="python3", help="command that runs Python checks")
    opts = parser.parse_args()
    review = json.loads(opts.review.read_text())
    with ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(lambda f: judge(opts.code, f, opts), review.get("findings", [])))
    opts.out.mkdir(parents=True, exist_ok=True)
    (opts.out / "result.json").write_text(json.dumps({**review, "findings": results}, indent=2, ensure_ascii=False))
    (opts.out / "page.html").write_text(page(review, results))
    print(json.dumps({s: sum(r["status"] == s for r in results) for s in ("demonstrated", "latent", "doubt", "dismissed")}))


if __name__ == "__main__":
    main()
