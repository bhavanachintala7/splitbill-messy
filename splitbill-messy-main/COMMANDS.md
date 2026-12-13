# Session commands

The blocks below are the commands you type. Install steps are in [STARTER.md](STARTER.md).

On Windows, use Git Bash. Run commands from the `splitbill-messy` folder unless a step says otherwise. If `python` is not found, use `python3` to create the virtual environment; after activating it, use `python` and `pytest`.

The first block starts wherever you want the project folder created. For every later block, first make sure your terminal is in the project folder and the virtual environment is active.

## 1. Your copy

```bash
gh repo fork akhilmadhumenon/splitbill-messy --clone
cd splitbill-messy
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

This worked when the prompt starts with `(.venv)` and installation finishes without an error.

Your fork address is `https://github.com/` plus your username plus `/splitbill-messy`. Save it; you will need it when submitting.

## 2. The dinner

```bash
source .venv/bin/activate
python -m app.demo
pytest
```

This worked when the demo prints a settlement and pytest ends with `2 passed`. Before the repair, the demo should **not** show Dev paying ₹34.00 and Rhea paying ₹33.00; that incorrect result is the bug. After the repair, it should show those exact amounts.

## 3. A new terminal

Each new Terminal or Git Bash window starts with the virtual environment inactive. If the terminal opens outside the project folder, change into it first. Then activate the environment:

```bash
cd splitbill-messy
source .venv/bin/activate
```

## 4. Map the code

Paste this into the agent chat after reading [SPEC.md](SPEC.md).

In VS Code, start the line with `#codebase`. In Cursor and Claude Code, paste it as written.

```text
Read the spec and the source folder. List the modules, what each one does, and which parts of the code disagree with the spec. Do not change anything yet.
```

This worked when the answer describes the modules and does not edit files. If it misses a file, attach that file and ask again.

## 5. Refactor

Paste this into the same chat.

```text
Read the spec. Make the behavior match it. Fix the logic, the storage, and the error handling if they disagree. Only change the source folder. Do not change URLs, public names, or existing tests. Then run the tests and show me the diff.
```

This worked when you can inspect the diff. Reject changes outside `app/`, changes to API URLs or public function names, and any edits or deletions to existing tests.

## 6. Let it run the check

Paste this when you want the agent to run the commands.

```text
Run the tests and the demo. If anything disagrees with the spec, fix it, run again, and stop when both match. Show me the diff.
```

Approve only the test and demo commands. Refuse unrelated commands.

## 7. The rules file

Open the file for the editor you are using. Create it if it is not there yet.

- VS Code: `.github/copilot-instructions.md`
- Cursor: `.cursorrules`, or the first file in `.cursor/rules/`, or `.cursor/rules/workshop.mdc`
- Claude Code: `CLAUDE.md` (`/init` drafts one; then edit the draft)

Write one line for each rule in the spec that has a number, a unit, or a status code. Then start a new chat and paste:

```text
What rules must every change in this repo follow?
```

This worked when the new chat repeats the rules. If it cannot, check that the instructions file is in the correct location and start a new chat.

## 8. Claude Code

Skip this module if you are in VS Code or Cursor.

From `splitbill-messy`:

```bash
claude
```

Inside that session:

```text
/permissions
/clear
/compact
```

To see what changed:

```bash
git diff
```

## 9. Submit

The fork has to be public. The checker scores the default branch. Before staging, review your changes:

```bash
git status --short
git diff --check
git diff
```

If the changes are expected, stage, commit, and push:

```bash
git add -A
git commit -m "Repair the settlement"
git push
```

This worked when the push finishes without an error.

Open https://baseline-production-3bfd36c9.up.railway.app and paste your fork link and the city `blr`. A new check replaces your previous score.

If that page is down, open an issue on `akhilmadhumenon/splitbill-messy` and choose **Score my fork**. Paste the same link and city.

## 10. Pull

Run this only when the screen says pull.

```bash
git fetch upstream
git merge upstream/main
```

This worked when the new change is present and your own edits are still there. If Git reports a conflict, stop and resolve it before continuing.
