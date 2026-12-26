# Service setup
Keep secrets in the ignored root .env or host secret settings. Never use VITE_ for a secret. Configuration is read at process start.

### Gemini
1. Sign in with Google at [AI Studio](https://aistudio.google.com/apikey). Accept the service terms and use an eligible new or imported project. Choose Create API key and the project. Use a current authorization key. Restrict it to the intended API as supported by the console.
2. Copy into GEMINI_API_KEY. Set GEMINI_MODEL=gemini-3.1-flash-lite. Restart. From backend run `python check_gemini.py`. Look for provider gemini. It never prints the key. Quota errors, invalid keys and timeouts lead to labeled local rules. See [Google key management](https://ai.google.dev/gemini-api/docs/api-key) and [function calling](https://ai.google.dev/gemini-api/docs/function-calling).
3. Leave billing off. [Pricing](https://ai.google.dev/gemini-api/docs/pricing) lists limited free use and paid text rates of $0.25 input and $1.50 output per million for this model at verification. Free-tier content may be used for product improvement. Limits vary by project, model and region. Check availability and [retirement dates](https://ai.google.dev/gemini-api/docs/deprecations) before presenting. Estimated equivalent cost is not an invoice.
4. Replace by creating a new key, updating the secret, restarting, retesting, then revoking the old key. Never send a key in chat.

### Weather and voice
WEATHER_ENABLED=true permits a keyless Open-Meteo request for the catalogue city centroid. Cache 15 minutes. Failure leaves time suggestions. Credit [Open-Meteo](https://open-meteo.com/) when displaying weather. The [free evaluation plan](https://open-meteo.com/en/pricing) has call limits and commercial restrictions. Keep disabled unless eligible. No map service is needed. Browser SpeechRecognition and speechSynthesis require a compatible browser and permission for the microphone. Use HTTPS or localhost. Use typed input if unavailable. No voice API credential is needed.

### Database and hosting
Local PostgreSQL needs no provider. The development script generates POSTGRES_PASSWORD securely. For managed hosting create a [Neon](https://console.neon.tech/) free account, choose New Project, select a nearby region and PostgreSQL 17, select Connect, and privately copy a direct SSL connection string into DATABASE_URL with the postgresql+psycopg scheme. Verify migrations and /ready. Plan quotas include compute and storage. Read [Neon pricing](https://neon.com/pricing). Rotate passwords in role settings and redeploy.

For a public service sign in at [Render](https://dashboard.render.com/), connect the manually created GitHub repo, choose New Web Service and Docker, check the free plan, enter the environment in DEPLOYMENT.md and review visibility before publishing. Free service sleep and ephemeral storage affect background work. See [Render restrictions](https://render.com/docs/free). Decline payment prompts if a free option is unavailable. Use the local app until hosting is approved. No hosting credentials are needed for local use.
