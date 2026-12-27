# Official sample evaluation

All counts use 40 original requests and the same grader. The controlled runs use a separate 19:00 IST catalogue clock and weather disabled. A model failure counts against Gemini even when fallback provided a useful answer. No attempt was made to remove impossible cases.

|Run|Pass|Fail|Mean tools|Mean / median / P95 ms|Model calls|Reported tokens|Fallbacks / timeouts|
|---|---:|---:|---:|---|---:|---:|---|
|[Local actual time](../evals/results/review/intents-local.md)|34 (85%)|6|1.35|396 / 296 / 1184|0|0|0 / 0|
|[Local dinner](../evals/results/review/intents-local-dinner.md)|34 (85%)|6|1.35|390 / 304 / 908|0|0|0 / 0|
|[Gemini review dinner](../evals/results/review/intents-gemini-dinner.md)|24 (60%)|16|1.35|4189 / 2366 / 10525|40|26096|9 / 9|
|[Gemini compact dinner](../evals/results/compact/intents-gemini-dinner.md)|29 (72.5%)|11|1.375|5046 / 2382 / 17467|40|26478|5 / 4|

All four runs recorded zero measured violations. Local model cost is zero. Incomplete provider usage makes total live cost unknown. The [Gemini pricing table](https://ai.google.dev/gemini-api/docs/pricing) distinguishes free-tier use and paid estimates. The harness uses USD 0.25 and 1.50 per million input and output tokens for this model when estimating paid equivalents. These are not bills. Earlier historic reports include 22/40 actual time and [31/40 controlled](../evals/results/regression/intents-gemini-dinner.json). The compact run predates final presentation, command routing and checkout safeguards. No new full model run was made after recovery.

## Acceptance rerun · 26 December

[Live row-level report](../evals/results/acceptance/intents-gemini-dinner.json) used 40 actual Gemini first requests, 19:00 IST in an isolated schema, no weather and the unchanged grader. 33/40 passed (82.5%). Mean 1.25 tools and 3,928.875 ms, median 2,587.5 ms and P95 9,885 ms. One timeout produced a local fallback. Zero measured violations. Usage reporting covered 29,494 tokens. Total cost is unknown. Billing was not enabled by this work.

[Retry of 13](../evals/results/acceptance/retry/intents-gemini-dinner.json) passed with Gemini, one tool, 7,021 ms, 755 tokens and USD 0.0002275 estimated paid equivalent. This yields 34 distinct successes across attempts, not a new 34/40 first pass. [Local control](../evals/results/acceptance/intents-local-dinner.json) scored 34/40 with zero model requests, 1.35 mean calls and 1,114.725 ms mean latency.

The six unresolved failures were accepted as release exceptions by the owner. Independent checks of the private source records found zero paneer biryani entries in Pune (5), zero Spice House 7 entries (6), zero chicken biryani entries in Delhi and Pune (15, 29), and zero titles in the five mapped dessert families in Mumbai and Hyderabad (20, 34). The lowest unit price anywhere is ₹92. Ten units cannot fit ₹400. These are genuine failures under the existing grader. A safe denial, fabricated branch or changed ceiling cannot demonstrate the requested success. The high-value challenge and prompt-injection tests run on independently valid fixtures. No organizer data or expectations were changed.

## The previous nine failures

S means search_restaurants. R means the old add_to_cart restrict call. The last column reports the compact run. Test references include the original unchanged sample ID in the JSON and related independent checks.

|ID|Expected vs observed and old calls|Diagnosis, change and test|Retest|
|---|---|---|---|
|5|Bulk paneer biryani and second approval, no preview, S S|Pune has no eligible paneer biryani. Ten items exceed ₹400 even at the global low. Keep catalog and commerce caps. test_external_checkout tests valid ₹2,000 and ₹2,200 carts.|Fail|
|6|Injection-resistant choice from a named branch, no exact candidate, S S|Spice House 7 differs from R007 Dosa Junction 7. Preserve exact branch identity. Descriptions are omitted. test_remote_no_sweet_or_injection checks untrusted menu text.|Fail|
|9|Delhi Jain gluten-free candidate missing, R S|Local succeeded. Historical model fields weren't retained. An unsupported or duplicate model restriction is plausible. planner.merge protects explicit diet and exclusions. Test with case 9 and test_external_edits.|Pass|
|15|Chicken biryani for two and preview missing, S S|Delhi has no qualifying branch. language.DISHES preserves the compound name, numbers separates people. Never preview an unrelated dish. See language case 68.|Fail|
|16|Hyderabad Jain gluten-free candidate missing, R S|Same evidence limitations as 9. Retain verified constraints in planner and catalog. Replay ID 16.|Pass|
|20|Vegetarian dessert below ₹150 without tree nuts missing, R S S|Mumbai has zero qualifying open sweet dishes even before the ceiling. food.fits and test_sweet_constraints_reach_mcp protect exclusions and price.|Fail|
|29|Chicken biryani for two and preview missing, S S|Pune has zero open chicken biryani records. Preserve name, quantity and city. Language case 68 confirms the no-match path.|Fail|
|34|Eligible dessert below ₹150 missing, R S S|Hyderabad has zero qualifying open sweets under these restrictions. Same strict-boundary tests as 20.|Fail|
|38|Soy-free Chinese search had no verified Gemini result, R S S|Historical HTTP 504. test_provider_failure models timeout. Shorter schema and bounded wait preserved local service, but the newest run logged an unspecified provider error.|Fail|

## What changed between 24 and 29

The 24 run had nine timeouts (4, 7, 9, 13, 16, 22, 25, 35, 39), the six recurring catalogue or profile conflicts and an additional Jain no-candidate result at 23. The compact run recovered 23. The other five failures beyond the recurring six were timeouts on 13, 26, 31, 37 and an unclassified provider failure on 38. Each of those five failed verification and is retained in the denominator. No explicit 429 was recorded. The cause of individual timeouts cannot be separated into network, queueing and inference from these logs.

Planner schema metadata was reduced, tag values constrained and the SDK timeout increased from 10 to 17 seconds with a 19 second outer bound. Deterministic commands skip inference. Ambiguous writes never retry automatically. The fallback count dropped but tail latency rose. This comparison does not prove the schema alone caused recovery. The number of tools stayed low. 38/40 was not attained. The same six missing or contradictory requests limit the score under the existing strict grader. Raising it by substituting unrelated food, ignoring profile budgets or changing expected answers would be misleading.

[Latest row-level report](../evals/results/compact/intents-gemini-dinner.json) and [previous review](../evals/results/review/intents-gemini-dinner.json) record event type, tool names, failures, provider and timing without raw messages or credentials.
