# Submission gate

Use [local evidence](LOCAL_REPORT.md) for rehearsal. A local pass does not establish hosted readiness.

|Requirement|Status|
|---|---|
|Public GitHub repository|Owner reports existing repository|
|Repository creation requirement|Owner reports created|
|Genuine development history|Personal commits and review pending|
|No exposed credentials|No heuristic matches. Review staged diff before push|
|Public frontend|Blocked on free host access and personal push|
|Public backend|Blocked on free host access and personal push|
|Public MCP endpoint|Blocked on free host access and personal push|
|Evaluation token endpoint|Verified locally|
|Official dataset|Imported privately in local PostgreSQL|
|Eight mandatory tools|SDK verified locally|
|Authentication|Verified locally|
|Commerce API|Verified locally|
|Order lifecycle|Simulated locally|
|Confirmation|Verified locally|
|Guardrails|Covered by synthetic and SDK tests|
|Multilingual conversation|Covered by 80 cases, limited vocabulary|
|Food recommendation relevance|172 checked cards|
|Image accuracy|DEFERRED — Separate future image improvement task.|
|Evaluation metrics|40 official cases retained per run|
|Streaming|NDJSON and SSE verified locally|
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
|Docker verification|Blocked here, no Docker CLI|
|GitHub Actions verification|Awaiting actual run after owner's push|
|Deployment verification|Pending hosting access and personal push|
|Incognito testing|Hosted browser verification pending|
|Walkthrough preparation|Demo script and private practice notes prepared|

The owner approved six documented grading exceptions and authorized a conditional free deployment. A personal push, container and hosted checks, final review and submission remain outstanding. No public URL has been verified.
