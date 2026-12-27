# Submission gate

Use [local evidence](LOCAL_REPORT.md) for rehearsal. A local pass does not establish hosted readiness.

|Requirement|Status|
|---|---|
|Public GitHub repository|[Public main](https://github.com/EpshitaNinawe/twiggy-genie) verified|
|Repository creation requirement|Owner reports created|
|Genuine development history|Owner pushed c47e8d6, 0950cb7 and 6a3a745|
|No exposed credentials|Heuristic scan and exact configured credential scans passed through 6a3a745|
|Public frontend|[Public app](https://twiggy-genie-czdp.onrender.com)|
|Public backend|[Backend readiness](https://twiggy-genie-czdp.onrender.com/ready)|
|Public MCP endpoint|`https://twiggy-genie-czdp.onrender.com/mcp` verified via SDK and Inspector|
|Evaluation token endpoint|Public POST and bearer authentication verified|
|Official dataset|Private verified imports locally and in Neon, 120 restaurants and 3,000 dishes|
|Eight mandatory tools|SDK verified locally and on Render|
|Authentication|Public sign-in, session and cross-account isolation passed|
|Commerce API|Simulated public workflow passed|
|Order lifecycle|Simulated publicly with SSE transitions and cancellation|
|Confirmation|Public rejection, stale, foreign proof and replay tests passed|
|Guardrails|Covered by synthetic and SDK tests|
|Multilingual conversation|Covered by 80 cases, limited vocabulary|
|Food recommendation relevance|172 checked cards|
|Image accuracy|DEFERRED — Separate future image improvement task.|
|Evaluation metrics|40 official cases retained per run|
|Streaming|NDJSON and SSE verified locally and remotely|
|Tool traces|Actual tool events verified|
|Live cart|Two-browser group flow verified|
|Preference memory|Tested with synthetic history|
|Voice|Physical device pending|
|Hinglish|35 encoded cases plus live prompts|
|Group ordering|Two browsers plus API lock tests|
|Time and weather recommendations|Time verified, weather optional and dependent on service|
|Additional features|See PROJECT_AUDIT for individual scope|
|Responsive UI|Edge widths verified, physical devices pending|
|README.md|Updated|
|ARCHITECTURE.md|Updated|
|.env.example|Safe template only|
|Test login instructions|Use new synthetic account|
|AI usage log|AI_USAGE_LOG updated|
|Docker verification|CI build and Compose validation passed, local Docker testing deferred by the owner|
|GitHub Actions verification|[Passed 6a3a745](https://github.com/EpshitaNinawe/twiggy-genie/actions/runs/52059042506)|
|Deployment verification|[Render Free and Neon Free](docs/DEPLOYMENT.md)|
|Incognito testing|10/10 isolated public Edge journeys on 6a3a745. All 13 font faces loaded.|
|Walkthrough preparation|Demo script and private practice notes prepared|

The owner approved six documented grading exceptions and authorized a conditional free deployment. The deployed app passed the release checks. Publish the [remaining documentation](MANUAL_ACTIONS.md), check organizer rules and submit the links personally. Revoke temporary management access after verification. The physical voice and screen-reader checks remain unverified.
