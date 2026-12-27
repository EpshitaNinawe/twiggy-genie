# Release gate · awaiting external access

- [x] Local Postgres, migrations, isolated fresh seeds, web production build, FastAPI production-mode startup, routes and SDK verified.
- [x] Read-only secret scan and local YAML parsing. Restricted data excluded from Git and container context.
- [x] Conditional free deployment authorized. Six documented catalogue failures accepted as exceptions.
- [ ] Secure access to a dedicated empty Neon project and free Render workspace. See [setup](../MANUAL_ACTIONS.md).
- [ ] Verify Docker locally and GitHub Actions on the student's actual push.
- [ ] Confirm right to serve the dataset and model privacy terms. Confirm free resources, no billing, HTTPS origin and private environment settings.
- [ ] Migrate the hosted database using direct TLS. Seed privately from a trusted machine. Verify counts and repeated import. Test persistence after service restart.
- [ ] Test cold starts, streaming through the proxy, authentication, evaluator isolation, all eight tools, ordering boundaries, group access, reminders and simulator catch-up.
- [ ] Test with a private browser and laptop offline. Record only verified public URLs. Check logging, quotas, deletion policy, operational recovery and backups before submission.
