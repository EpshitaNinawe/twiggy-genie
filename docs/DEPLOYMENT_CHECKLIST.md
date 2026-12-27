# Release gate · public verification

- [x] Local Postgres, migrations, isolated fresh seeds, web production build, FastAPI production-mode startup, routes and SDK verified.
- [x] Read-only secret scan and local YAML parsing. Restricted data excluded from Git and container context.
- [x] Conditional free deployment authorized. Six documented catalogue failures accepted as exceptions.
- [x] Secure access to a dedicated empty Neon project and free Render workspace. See [setup](../MANUAL_ACTIONS.md).
- [x] [GitHub Actions](https://github.com/EpshitaNinawe/twiggy-genie/actions/runs/52056746315) verified Docker and Compose on the owner’s push. Local Docker testing deferred by the owner.
- [x] Render Free, owner-confirmed Neon Free and Gemini Free, single HTTPS origin and private environment settings. No billing enabled by the assistant.
- [ ] Owner to review organizer data usage terms and provider privacy terms before submitting.
- [x] Migrated Neon with verified TLS and confirmed counts after two imports and Render startup.
- [x] Verified session and chat persistence across the Render revision change, logout, login and restore.
- [x] Streamed NDJSON, SSE, authentication, cross-account isolation, all eight tools, confirmation boundaries, group access and scheduled preview checks passed.
- [x] Rechecked the public service after roughly five hours without testing. Three initial readiness probes returned 502. The next readiness request took 43.56 seconds and passed. Fresh MCP authentication and discovery also passed.
- [ ] Verify delayed reminder catch-up across a full suspension. Local catch-up tests passed.
- [ ] Physical check with the development laptop offline remains optional. Private browser verification used the public URL. Check logging, quotas, deletion policy, operational recovery and backups before submission.
