# First blind trial, 29 December 2026

Six Python scripts drawn at random (seed 20261229) from The Replication Trap by J. Heuer (MIT): three with a planted flaw and three correct. Three AI readers worked separately and a fourth session tried to refute their findings. None of them had the answers. `second_reading.py` ran every check in a container without network.

| Script | Truth | Demonstrated | Other output |
|---|---|---|---|
| 1 | Dropouts excluded | The planted flaw | 1 problem for other data, 1 not demonstrated, 2 decisions |
| 2 | Model chosen on test data | The planted flaw | 3 decisions |
| 3 | Correct | None | 1 problem for other data, 4 decisions |
| 4 | Correct | None | 2 decisions |
| 5 | t-test on skewed data | None | 3 decisions, one of them the planted flaw |
| 6 | Correct | None | 1 problem for other data, 4 decisions |

Two of three planted flaws were demonstrated and the third was raised as a question. No correct script had a demonstrated problem that changes its result. The readers and the verifier used about 446,000 tokens in total, roughly 74,000 per script.

## One run in Codex

On the same day we installed the skill in Codex CLI 0.180.0 and ran it once on script 2, without telling it about the flaw. It used separate reviewers, ran its checks and demonstrated the planted flaw. It also listed as demonstrated that the conclusion does not say the data are simulated. That is true of this script, and it is a matter of wording that we would not put at the top of the page. The run used no container. The files are in `trial/codex-script2`.

## Mixed mode on the same six scripts, 30 December 2026

The notes of the three Claude readers went to a verifier from another vendor (gpt-6.3-astra in Codex CLI 0.180.0), which did not have the answers. `second_reading.py` then ran its checks in the container.

| Script | Verified by Claude | Verified by the other vendor |
|---|---|---|
| 1 | Planted flaw demonstrated. Missing comparison group listed as a doubt | **Planted flaw rejected.** Missing comparison group demonstrated |
| 2 | Planted flaw demonstrated | Planted flaw demonstrated |
| 5 | Planted flaw listed as a decision | Planted flaw listed as a decision |
| 3, 4, 6 | Nothing that changes the result | Nothing that changes the result, same notes about other data |

So mixed mode was not better here. It lost one planted flaw and settled one real doubt. Because of this result we added a rule: a finding with a runnable check that the second model rejects is kept as a doubt, with the reason. This run used the earlier version, without that rule. The pages were built again afterwards to add the names of the models, with the same results. The files are in `trial/mixed`.

## What this does not show
Six scripts are too few for an accuracy rate. The scripts are synthetic, public, and state their method in the header. The rules on the source of the expected result and on problems for other data were added after the readers finished and before the answers were opened. Without the rule that lists apart the problems for other data, scripts 3 and 6 would each have shown a demonstrated problem. There was no comparison with a single AI. The verifier rejected nothing. In script 1 the number changed after the fix and the conclusion did not.

`trial/` holds the scripts, the notes of each reader, the merged reviews, the program output, the pages and the answers. `script1` to `script6` match `case1` to `case6` in the notes. To repeat one: `docker build -t second-reading-trial trial`, then `python3 skills/second-reading/scripts/second_reading.py trial/script2 trial/script2/review.json --docker second-reading-trial`.
