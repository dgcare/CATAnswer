# YUEQK

OCR pipeline for scanned school papers. Published as CATAnswer.

## How to run

```
python3 -m venv .venv && pip install -r requirements.txt. Textbook PDFs stay on this Mac.
```

## Run on another computer

This was written on a Mac. Copying the folder to Windows does not make it run.

1. Clone this repository. Do not copy `venv`, `.venv`, or `node_modules` from the Mac. Those are Mac programs.
2. Create the environment on the new machine.
   - Python: `python3 -m venv .venv`, then activate it (`.venv/bin/activate`, or `.venv\Scripts\activate` on Windows), then `pip install -r requirements.txt` when that file exists.
   - Node: `npm install` in the folder that has `package.json`.
3. Paths. Do not write `/Users/six` or a drive letter in code. Read the data folder from an environment variable and join paths with `pathlib` (Python) or `path.join` (Node).

Files over 50 MB, virtual environments, API keys, and personal records were left in the Mac folder. They were not deleted. The next agent should read `AGENTS.md` before changing this project.

