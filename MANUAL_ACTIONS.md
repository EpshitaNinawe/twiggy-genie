# Manual actions for the free deployment

Keep credentials in the ignored local files described below. Never send a password, connection URL, token, invitation, API key or screenshot of a secret in chat. The original public repository, local Gemini setup and local MCP Inspector discovery and search are already complete. The six documented grading exceptions were approved on 26 December. No other gate was waived.

## Release status

The owner completed setup and pushed the application through [6a3a745](https://github.com/EpshitaNinawe/twiggy-genie/actions/runs/52059042506). The free service is [live](https://twiggy-genie-czdp.onrender.com). No additional service or database is needed. After final verification revoke the temporary Render management key in Account Settings and remove its entry from the ignored file. Keep the runtime credentials active. Automatic deploys are off.

## Initial hosting setup for reference

1. Create one empty [Neon](https://console.neon.tech/) project. Sign in, choose **New project**, name it **twiggy-genie**, select **Free**, Postgres 17 if offered, and choose a region near the web server such as Singapore if available. Keep the default database and click **Create project**. Use a dedicated empty project because this is where migrations and the private seed will run. The [free plan](https://neon.com/pricing) requires no card, has 100 CU-hours monthly, 1 GB storage per project and 5 GB outgoing traffic. [Compute sleeps after five idle minutes](https://neon.com/docs/introduction/scale-to-zero).
2. In the project dashboard choose **Connect**, select the project’s primary branch, database and owner role. Turn **Connection pooling** off. Choose the connection string format and copy the whole direct PostgreSQL URL with its TLS parameters. See [connection instructions](https://neon.com/docs/connect/connect-from-any-app). Keep it private.
3. In VS Code open the local twiggy-genie folder. At the top level next to .env choose **New File** and name it `.env.deploy`. Paste the direct URL after `NEON_DATABASE_URL=` on its own line. Leave .env unchanged. Do not edit these files on GitHub.
4. Sign in to [Render](https://dashboard.render.com/) and create or select a **Hobby** workspace for this project only. Verify it has no payment method. Do not create a paid database, disk or web service. The [Free web service](https://render.com/docs/free) has 750 workspace hours per month, sleeps after 15 idle minutes, takes around one minute to wake and has build and transfer quotas. It can be suspended. Card verification may vary by account. If asked for a payment method or an upgrade, stop and report the screen without private information.
5. For automated service setup, use your [Render account settings](https://render.com/docs/api), choose **Create API key**, name it **twiggy-deploy**, select the shortest useful expiry if available and copy the key. It can manage your Render resources. Use a dedicated account or workspace. In the same local .env.deploy add a second line `RENDER_API_KEY=` followed immediately by that value. Save. If multiple workspaces exist, tell me the intended workspace name. No extra key for Gemini is needed. Confirm the existing Gemini project is on the free tier in [AI Studio](https://aistudio.google.com/usage). Decline billing. Do not add a card.
6. Check with `git check-ignore .env.deploy .env` in PowerShell. Both filenames should appear. Only reply **Hosting files ready, Gemini free** if those checks passed. Leave the keys out of the message. After verification revoke the temporary Render key in Account Settings and remove that line. Keep your database password in a password manager.

## Check physical microphone and speech

Optional for typed ordering. A physical check is required to claim voice support on your device. [Web Speech API](https://developer.mozilla.org/en-US/docs/Web/API/Web_Speech_API) depends on the browser and OS. No app subscription or payment method is required. Vendor processing may use the internet. Use a fictitious phrase only. In Edge open the chat, select हिंदी or EN, click the microphone and choose Allow if comfortable. Speak, stop, review the text and send it. Enable the speaker, then disable it. Report recognition, playback and browser language. If permission is unavailable, type the same phrase instead.

## Local Docker verification deferred

The owner reports Docker Desktop is installed, but PowerShell cannot find the Docker command. No local image or Compose test is claimed. The existing Docker configuration remains intact. GitHub Actions builds the production image and checks Compose. Render runs its own Docker build. No Windows installation step is needed for this release.

## Final documentation push

The application revision is already deployed. Only publish the release documents after reviewing them. The owner handles Git. Use the existing PowerShell window at the project root. Public GitHub standard runners need no card or paid upgrade. See [Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions). These commands disable the pager. If an earlier viewer shows (END), press q to exit it.

```powershell
git status --short
git check-ignore .env .env.deploy data/raw/intents.json learning-notes/22-RELEASE-REVIEW.md
.\.venv\Scripts\python scripts/scan_history.py
git add -- ARCHITECTURE.md DEVELOPMENT_PROGRESS.md LOCAL_ACCEPTANCE_CHECKLIST.md LOCAL_REPORT.md MANUAL_ACTIONS.md README.md SUBMISSION_CHECKLIST.md docs/AI_USAGE_LOG.md docs/DEMO_SCRIPT.md docs/DEPLOYMENT.md docs/DEPLOYMENT_CHECKLIST.md docs/FEATURE_STATUS.md docs/GITHUB_SETUP.md docs/MCP.md docs/PROJECT_AUDIT.md docs/TESTING.md docs/WALKTHROUGH.md docs/RELEASE.md docs/FRONTEND_AUDIT.md docs/DESIGN_SYSTEM.md
git --no-pager diff --cached --stat
git --no-pager diff --cached
```

Stop for unexpected files, private notes, raw data or secrets. After review run each line.

```powershell
git commit -m "Document public deployment, verification and release exceptions"
git push
git rev-parse --short HEAD
```

Open [Actions](https://github.com/EpshitaNinawe/twiggy-genie/actions), choose **Verify** on the new revision and check its result. The release documents alone require no Render redeploy. Tell the assistant the short commit ID for verification.

## Close out temporary access

After verification, sign in to [Render](https://dashboard.render.com/), open your avatar and **Account Settings**, find **API Keys**, locate the temporary deployment key and choose its revoke or delete option. Confirm that the key disappears. Remove only its RENDER_API_KEY line from the local ignored .env.deploy. Leave Neon, the app’s environment and Gemini in place. Revocation removes the management access used to set up the service. It is free and requires no new payment details. See [Render API access](https://render.com/docs/api). Verify [health](https://twiggy-genie-czdp.onrender.com/health) and [readiness](https://twiggy-genie-czdp.onrender.com/ready) after the service wakes. Only report success or a redacted error.
