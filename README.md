# Second Reading

An early prototype. It gives scientists who write code with AI one page that separates three things: problems demonstrated by a check that ran, decisions the AI may have made without asking, and what was not checked.

A problem is listed as demonstrated only if its check **fails on a copy of the original code and passes on a second copy with a minimal fix**. That step is an ordinary program, `second_reading.py`, not an AI opinion. The expected result must also come from outside the code: what the scientist asked for, a result they already know, or a published rule. The verifier judges that source, so a person can still disagree with it. Problems that do not change today's result are listed apart. A claim whose check passes on the original code is dismissed and only counted. Any other claim is listed as not demonstrated.

## Use
Copy `skills/second-reading` and `second_reading.py` into your project or agent skills folder, then ask your coding agent for a second reading. To run the gate alone:

    python3 second_reading.py CODE_DIR review.json --out report --docker python:3.12-slim

Tests: `python3 -m unittest discover -s tests`

## Limits
- A demonstrated problem depends on the expected value being right. Read the line "Why we expect it".
- Without `--docker`, checks run on your machine with your permissions. Only a copy of the code is changed.
- Your code is sent to the AI provider your agent uses.
- The gate can run any language you have installed. It has only been tried with Python.
- A page with no problems does not mean the code is correct.

See `TRIAL.md` for the first small trial. Code: MIT. Text: CC BY 4.0.
