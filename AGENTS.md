# Agent instructions

## Follow-up agent

### What this is
OCR pipeline for scanned school papers. Published as CATAnswer.

### How to run
python3 -m venv .venv && pip install -r requirements.txt. Textbook PDFs stay on this Mac.

### Who wrote most of it
YUEMEDI. Current branch `master`. The branch name is the agent label when it starts with claude-code, codex, mac-cursor, or mac-codex.

### Rules for the next agent
- Clone this repository on a new machine. Do not copy the Mac folder.
- Never commit `venv`, `.venv`, `node_modules`, `__pycache__`, or `.DS_Store`.
- Never commit `.env`, API keys, cookies, or secret files. They stay on the machine that uses them.
- Never commit a file larger than 50 MB. Leave it on disk. GitHub will reject the push.
- Never hardcode `/Users/six` or a Windows drive letter. Use an environment variable and `pathlib` or `path.join`.
- A Mac virtualenv does not run on Windows or Linux. Create a new one and reinstall.
- Do not delete large files that were left out of git. They exist only on the Mac until someone copies them on purpose.
