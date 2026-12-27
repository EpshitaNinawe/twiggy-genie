# Existing repository

The owner has already published [Twiggy Genie](https://github.com/EpshitaNinawe/twiggy-genie). Use the [personal Git instructions](../MANUAL_ACTIONS.md) for the next push. Do not initialize the repository again. Review the diff, ignored paths and staged filenames. Never add the organizer data, personal notes, credentials or local database. The [release report](RELEASE.md) records the hosted workflow runs.

## First publication reference for a separate new repository

1. Sign in at [GitHub](https://github.com/new). Choose your account and twiggy-genie. Choose public only after checking the competition's redistribution rules. Leave automatic README, license and ignore initialization off. Create the empty repository.
2. In PowerShell open the project root. Initialize directly on main and inspect safeguards before staging.
```powershell
git init -b main
git status --ignored --short
git check-ignore -v .env .local/cluster data/raw/intents.json learning-notes/01-PROJECT-INTRODUCTION.md
python scripts/scan.py
```
3. Stage a reviewed set. Prefer a small working slice per commit. Never force-add ignored material.
```powershell
git add .gitignore .dockerignore .env.example AGENTS.md docs data/README.md data/fixtures
git diff --cached --stat
git diff --cached
git diff --cached --check
git ls-files
gitleaks git --staged --redact
```
Install [Gitleaks](https://github.com/gitleaks/gitleaks) if needed. Check `gitleaks git --help` for installed flags. For versions with the protect interface use `gitleaks protect --staged --redact`. A local regex scan cannot replace review. If any sensitive file appears, unstage it before committing and revise ignore rules.
4. Commit only the changes you actually inspected. Repeat staging and checking for backend, frontend, scripts, evals, architecture, progress, README, Docker Compose, Render and .github/workflows. Verify lockfiles and migrations are present.
```powershell
git commit -m "chore: document constraints and protect private inputs"
git remote add origin https://github.com/YOUR_ACCOUNT/twiggy-genie.git
git remote -v
git log --oneline
git status --short
git push -u origin main
```
Use browser sign-in through a credential manager. Never put a token into a URL. Inspect the public file tree and CI output after pushing. Record only actual commit dates. No competition deadline was provided, so a multi-day history cannot be guaranteed.
