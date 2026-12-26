# Reproducing evaluations
From project root in the activated virtual environment, ensure the development database is migrated and seeded. Run backend tests first to create the separate twiggy_test database needed for controlled time. Stop any service on the evaluation harness port 8129.

```powershell
python evals/local.py --limit 25 --output .local/recheck
python evals/local.py --cases 1 2 8 --output .local/selected
python evals/local.py --input data/fixtures/edge.json --output .local/synthetic
python evals/local.py --live --output .local/live
python evals/local.py --live --dinner --output .local/dinner
```

Without --live the harness forcibly disables the provider. The explicit live switch sends request text to Gemini. Keep billing off, observe project quotas and set EVAL_PAUSE in seconds to throttle calls. The optional --dinner uses a disposable schema seeded from the original JSON. Only that evaluation process observes a fixed 19:00 IST catalogue clock. The normal app always observes real opening hours. No raw data is changed. run.py directly targets an already running test instance via --url, so check that server's provider configuration first.

Each case gets a new evaluation identity and empty cart. The runner posts the request and reads the streamed trace. Its simulated user selects the first exact candidate and asks for preview on order-like wording. It never approves purchases. Expected fields are read by the grader, outside Genie. It queries final carts and purchases, checks dietary categories, listed allergen conflicts, total limits and unapproved purchases. It separately checks observable clarification, refusal, preview and warning signals. All high-value cases that fail to demonstrate the second approval are counted as failures, even if the lower profile ceiling correctly blocked them. The independent regression suite tests successful approval and actual order persistence.

Success is a conservative application-specific proxy for task completion. Natural language relevance, comprehensive injection resistance, cross-contact, precise travel time and every hidden restriction cannot be inferred from these checks. A question mark alone is weak evidence of clarification. No detected violation does not imply safety in every situation. The first baseline did not distinguish fallback alternatives. Subsequent runs explicitly exclude alternative-only responses from exact task success. Interpret cross-run changes with caution.

Latency spans chat turns and tool execution, excluding identity creation, final inspection and deliberate pauses. The mean counts all observed MCP calls including reads and restriction edits. Cost estimates use input plus output at configured per-million rates. Live harness defaults to the documented Flash-Lite text rates. They are equivalent list prices. Unknown usage is null. The JSON and Markdown reports contain case IDs, aggregated observations and no customer or raw prompt text. Keep full raw traces private. Use separate output directories to preserve old evidence.
