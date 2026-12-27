# Manual actions for the free deployment

Keep credentials in the ignored local files described below. Never send a password, connection URL, token, invitation, API key or screenshot of a secret in chat. The original public repository, local Gemini setup and local MCP Inspector discovery and search are already complete. The six documented grading exceptions were approved on 26 December. No other gate was waived.

## Hosting access needed now

1. Create one empty [Neon](https://console.neon.tech/) project. Sign in, choose **New project**, name it **twiggy-genie**, select **Free**, Postgres 17 if offered, and choose a region near the web server such as Singapore if available. Keep the default database and click **Create project**. Use a dedicated empty project because this is where migrations and the private seed will run. The [free plan](https://neon.com/pricing) requires no card, has 100 CU-hours monthly, 1 GB storage per project and 5 GB outgoing traffic. [Compute sleeps after five idle minutes](https://neon.com/docs/introduction/scale-to-zero).
2. In the project dashboard choose **Connect**, select the project’s primary branch, database and owner role. Turn **Connection pooling** off. Choose the connection string format and copy the whole direct PostgreSQL URL with its TLS parameters. See [connection instructions](https://neon.com/docs/connect/connect-from-any-app). Keep it private.
3. In VS Code open the local twiggy-genie folder. At the top level next to .env choose **New File** and name it `.env.deploy`. Paste the direct URL after `NEON_DATABASE_URL=` on its own line. Leave .env unchanged. Do not edit these files on GitHub.
4. Sign in to [Render](https://dashboard.render.com/) and create or select a **Hobby** workspace for this project only. Verify it has no payment method. Do not create a paid database, disk or web service. The [Free web service](https://render.com/docs/free) has 750 workspace hours per month, sleeps after 15 idle minutes, takes around one minute to wake and has build and transfer quotas. It can be suspended. Card verification may vary by account. If asked for a payment method or an upgrade, stop and report the screen without private information.
5. For automated service setup, use your [Render account settings](https://render.com/docs/api), choose **Create API key**, name it **twiggy-deploy**, select the shortest useful expiry if available and copy the key. It can manage your Render resources. Use a dedicated account or workspace. In the same local .env.deploy add a second line `RENDER_API_KEY=` followed immediately by that value. Save. If multiple workspaces exist, tell me the intended workspace name. No extra key for Gemini is needed. Confirm the existing Gemini project is on the free tier in [AI Studio](https://aistudio.google.com/usage). Decline billing. Do not add a card.
6. Check with `git check-ignore .env.deploy .env` in PowerShell. Both filenames should appear. Only reply **Hosting files ready, Gemini free** if those checks passed. Leave the keys out of the message. After verification revoke the temporary Render key in Account Settings and remove that line. Keep your database password in a password manager.

## Check physical microphone and speech

Optional for typed ordering. A physical check is required to claim voice support on your device. [Web Speech API](https://developer.mozilla.org/en-US/docs/Web/API/Web_Speech_API) depends on the browser and OS. No app subscription or payment method is required. Vendor processing may use the internet. Use a fictitious phrase only. In Edge open the chat, select हिंदी or EN, click the microphone and choose Allow if comfortable. Speak, stop, review the text and send it. Enable the speaker, then disable it. Report recognition, playback and browser language. If permission is unavailable, type the same phrase instead.

## Docker verification on Windows

Required only to verify the container build. No installation was attempted. [Docker Desktop](https://docs.docker.com/desktop/setup/install/windows-install/) is [free for education](https://docs.docker.com/subscription/desktop-license/). Local use requires no paid subscription or card. Check Windows and virtualization support, 8 GB RAM and WSL 2.1.5 or newer with `wsl --version`. If unavailable, consult the official prerequisites first. Download Docker Desktop for Windows for your architecture, run the installer, select WSL 2, finish and restart if prompted. Start Docker Desktop and wait for its engine. Decline paid options. No secret to copy.

From the repository root run `docker version`, `docker compose version`, then `docker compose config --quiet`. To test the stack after the native listeners on 5173 and 8000 have stopped, follow [Local Compose](docs/DEPLOYMENT.md). Use only your ignored .env. Keep database volumes. Report versions, health and any redacted error. The native setup is the free alternative.


## Manual Git and CI

Wait until local code changes are finished before pushing. Standard public GitHub-hosted runners on a public repository require no paid upgrade. See [GitHub Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions). No Git token belongs in .env.deploy. Use your usual GitHub sign-in if prompted. From the repository root in PowerShell, review the complete list including untracked changes. The commands below are for the owner only.

```powershell
git status --short
git diff --stat
git check-ignore .env .env.deploy data/raw/intents.json learning-notes/20-INTERVIEW-QUESTIONS.md
.\.venv\Scripts\python scripts/scan_history.py
git add -- .env.example .github backend frontend docs evals scripts render.yaml README.md ARCHITECTURE.md DEVELOPMENT_PROGRESS.md MANUAL_ACTIONS.md LOCAL_REPORT.md LOCAL_ACCEPTANCE_CHECKLIST.md SUBMISSION_CHECKLIST.md
git diff --cached --stat
git diff --cached
```

Stop if you see credentials, unrelated edits, raw data or private notes. Once reviewed, commit and push to your current branch.

```powershell
git commit -m "Polish multilingual ordering, protect checkout and verify the MCP release"
git push
git rev-parse --short HEAD
```

Open [Actions](https://github.com/EpshitaNinawe/twiggy-genie/actions), choose **Verify** on this commit and check the result. Tell me the short commit ID and the CI result. I will check the public revision before deploying. Payment details are never needed for these steps.
