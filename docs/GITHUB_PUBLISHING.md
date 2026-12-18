# Publish Genie to your GitHub repository

Target: **https://github.com/rajasekhar2790/Genie-AI.git**.

**Important:** This is a source-only ZIP. It intentionally does not contain a `.git` directory. It has not been compared with your remote repository during packaging. Do not overwrite other contributors' work or unknown branches.

## If your repository is empty

After unpacking the source-only Genie ZIP:

```bash
cd Genie-AI
git init -b main
git remote add origin https://github.com/rajasekhar2790/Genie-AI.git
git add -A
git diff --cached --stat
git commit -m "Add Genie unified assistant and curated capability registry"
git push -u origin main
```

GitHub will ask you to authenticate via your configured Git credential manager, SSH key, or GitHub CLI.

## If the repository already has commits

Avoid force pushes and do not attempt to push an unrelated root commit. Clone and review existing contents first:

```bash
git clone https://github.com/rajasekhar2790/Genie-AI.git Genie-AI
cd Genie-AI
git status && git log --oneline -5
```

Compare the downloaded Genie tree with the clone. Copy **source files only**, preserving `.git` from the GitHub clone (never copy Genie `.git` over it). Review deletions and secrets before running:

```bash
git add -A
git diff --cached --stat
git diff --cached
git commit -m "Rename assistant to Genie and document unified application"
git push origin HEAD
```

If you want to keep your current GitHub history, this path is preferable. If there is already code with the old application name, remove/rename it carefully after a diff review rather than leaving duplicate services.

## Repository security checklist

- Mark repository **Private** if it contains personal plans or sensitive architecture.
- Add `.env`, tokens, model caches and databases to `.gitignore`; verify `git status` before every push.
- In GitHub Actions, set minimal permissions and monitor upstream-review issues; Actions may need explicit permission to create issues.
- Turn on branch protection/review rules and secret scanning where available.
- Do not add credential files or reuse production secrets in CI.
