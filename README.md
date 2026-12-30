# Second Reading

An early prototype. It gives scientists who write code with AI one page that separates three things: problems demonstrated by a check that ran, decisions the AI may have made without asking, and what was not checked.

A problem is listed as demonstrated only if its check **fails on a copy of the original code and passes on a second copy with a minimal fix**. That step is an ordinary program, `scripts/second_reading.py`, not an AI opinion. The expected result must also come from outside the code: what the scientist asked for, a result they already know, or a published rule. The verifier judges that source, so a person can still disagree with it. Problems that do not change today's result are listed apart. A claim whose check passes on the original code is dismissed and only counted. Any other claim is listed as not demonstrated.

## Use
`skills/second-reading` is a complete skill in the open [Agent Skills](https://agentskills.io) format, so one folder serves several products:

- **ChatGPT** Business, Enterprise, Healthcare and Edu: zip the folder and upload it under Skills, if your workspace allows uploads.
- **Codex and Claude Code:** copy the folder into your skills folder.

Then ask for a second reading of your code. The first trial used Claude Code. The skill has also run from start to finish in Codex on one script. We have not tested it in ChatGPT yet. To run the gate alone:

    python3 skills/second-reading/scripts/second_reading.py CODE_DIR review.json --out report --docker python:3.12-slim

Tests: `python3 -m unittest discover -s tests`

## Limits
- In the optional mixed mode your code goes to two AI providers. In our first try it was not better than one vendor. See `TRIAL.md`.
- A demonstrated problem depends on the expected value being right. Read the line "Why we expect it".
- Without `--docker`, checks run with your permissions, on your machine or in the environment of the product you use. Only a copy of the code is changed.
- Your code is sent to the AI provider your agent uses.
- The gate can run any language you have installed. It has only been tried with Python.
- A page with no problems does not mean the code is correct.

See `TRIAL.md` for the first small trial. Code: MIT. Text: CC BY 4.0.
