# Zero-Friction Developer Starter Kit

Install the tools before the session. At the session you scan a code, open the project it shows, and follow that project's README.

A **terminal** is a window where you type a line and the laptop answers underneath. Each line you type is a **command**. Type the line, then press Enter. Paste with Ctrl+V. On a Mac, paste with Command+V.

## Step 1) Install Git, then open a terminal

**Git** is the tool that moves a project between GitHub and your laptop. Install it from [git-scm.com/downloads](https://git-scm.com/downloads). Accept the installer's defaults.

The commands on this page are the same on every laptop. The window you type them into has two names:

- On macOS, press Command+Space, type `Terminal`, and press Enter.
- On Windows, open the Start menu, type `Git Bash`, and press Enter. Git Bash is installed with Git.

This worked when a window is waiting with a blinking cursor. Type:

```bash
git --version
```

This worked when the answer includes a version number.

## Step 2) Install Python

Python is the language the session uses. You need version 3.11 or newer.

Type:

```bash
python --version
```

If the terminal says it cannot find `python`, type:

```bash
python3 --version
```

This worked when the answer is 3.11 or higher. 3.12 and 3.13 are fine. Remember which name worked, `python` or `python3`. That is your Python command.

If neither command is found, or the number is lower than 3.11, install Python from [python.org/downloads](https://www.python.org/downloads/). 
On the Windows installer, turn on **Add python.exe to PATH**, then continue. Close the terminal, open Terminal or Git Bash again, and run the version command again.

## Step 3) Make a GitHub account

**GitHub** is the website that holds the project. Your copy will live there too.

Open [github.com/signup](https://github.com/signup). Use an email you can open during the session. Finish the email check. Remember the username and password.

This worked when you can open [github.com](https://github.com) and see your username.

## Step 4) Sign in from the terminal

The **GitHub CLI** is a small program called `gh`. It lets the terminal talk to your GitHub account.

Install it from [cli.github.com](https://cli.github.com/). Close the terminal, open a new one, and type:

```bash
gh --version
```

This worked when the answer includes a version number. Then sign in:

```bash
gh auth login
```

Answer the questions this way:

1. GitHub.com
2. HTTPS
3. Yes, authenticate Git with your GitHub credentials
4. Login with a web browser

The terminal shows a one-time code. Press Enter, paste the code in the browser, and approve the access. Then type:

```bash
gh auth status
```

This worked when the answer says you are logged in.

## Get your own copy

The project is not named in this guide. At the session, scan the code. That opens the project. Follow the README there to copy it onto this laptop and start the work.

You are ready to scan when:

- `git --version` includes a version number.
- `python --version` or `python3 --version` is 3.11 or newer.
- `gh auth status` says you are logged in.
- The laptop you used is the one you are bringing.
