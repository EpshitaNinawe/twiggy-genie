# Language regression

Run from backend with the project interpreter using `python ../evals/local.py --dinner --language`. The harness creates an isolated schema in twiggy_test, imports the official catalogue, fixes only the catalogue clock at 19:00 IST and disables Gemini. See [cases](../evals/language.py) and [results](../evals/results/review/language.json).

|Check|Observed|
|---|---|
|Expected action, language and supplied fields|80/80|
|Explicit total ceiling cases|24/24|
|Tagged category or exclusion cases|30/30|
|Hindi script|18/18|
|Hinglish including Romanized Hindi|35/35|
|English|27/27|
|Real HTTP chat searches through MCP|63/63 completed, 0 cart changes|
|Returned cards|172/172 passed the applicable assertions across 58 searches|
|Empty results|5/5 returned no-match text|

The remaining 17 inputs check extraction only. The five empty searches cover methi, a sweet snack intersection, ice cream, chicken biryani in Pune and a ₹0 ceiling. Relevance is measured against encoded conditions. Some checks use the same descriptor vocabulary as the service. Independent dessert name checks and fixture decoys reduce this bias. These figures do not estimate accuracy on unseen speech or arbitrary language.

[Targeted verification](MANUAL_BUG_ANALYSIS.md) used four real Edge requests. Three received Gemini results and one used local timeout fallback. Pytest separately checks the four inputs with a model stub, key disabled and a forced timeout. It verifies inclusive ₹500 versus strict ₹499, exclusions and tool arguments. Additional tests cover later edits, clarification, receipt invalidation and group concurrency. Unfamiliar ingredients, transliterations, compound negation and multiple simultaneous corrections can still need clarification.

## Acceptance rerun

[80/80 final cases](../evals/results/acceptance-final/language.json) include 63 searches, 172 checked cards and five no-match results. The [first attempt](../evals/results/acceptance/language.json) found a regression in 22 and 53. The agent now supplies sorted choices and asks for a missing comparison reference. With a prior selection or cart item it enforces the strict lower ceiling. All seven requested follow-ups were exercised by test_requested_followups and test_requested_searches. Unknown removals leave the cart intact.

The two original meeta spellings used Gemini in Edge. The Hindi and strict-under variants timed out and returned correct fallback sweets. In a separate 19:00 run the strict-under variant succeeded with Gemini. The Hindi variant timed out again. All four searches showed eligible Gulab Jamun, Rasmalai and Fruit Custard within budget and left the cart unchanged. No claim of live Hindi model success on that prompt.
