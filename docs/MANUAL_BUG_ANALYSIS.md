# Why a dessert search returned rice

The student reported Chole Bhature (Special), Jeera Rice and Pani Puri (Special) for “kuch meeta and budget 500 rupee” and “kuch meeta aur budget 500 rupee”. The original account and ranking inputs weren't available. The failure was reproducible with a fresh vegetarian Pune account, no exclusions and a ₹1,000 cap, although the exact savoury dishes differed.

## Before the fix

1. React sent the input verbatim to /api/chat. The backend opened an authenticated SDK session. A local probe captured only known test function arguments, tool names, relevant results and before/after basket facts.
2. Local parsing lowercased input without identifying the response language. Neither “meeta” nor “meetha” mapped to a dish. The price regex found 500. The Hindi number-word example fell through to clarification.
3. Both live calls returned action search, budget 500 and courses [dessert], 704 reported tokens apiece. The model recognized dessert in this reproduction. There is no saved native response for the student's original account.
4. The merge removed courses outside multi-course phrasing and also stripped generic dessert dish text. No taste constraint survived. Local rules independently lost it. Neither provider outage nor a stale result was necessary for the failure.
5. The agent called add_to_cart with operation restrict and budget 500. Version went from 0 to 1, total stayed ₹0 and no items were added. This was a real write. It could invalidate a pending receipt. The trace reflected a real tool, but omitted its operation.
6. Next came search_restaurants with ₹500, quantity 1, best sort and context enabled. The SQL join returned eligible menu rows at 19 restaurants. There was no separate get_menu call. Rating, ETA, preference and lunchtime scores operated on the wrong candidate set. The agent selected the first match per restaurant. Kadai Paneer (Special) ₹228 scored 9.745, Jeera Rice ₹341 scored 9.165 and Gulab Jamun (Regular) ₹151 scored 9.11.
7. React displayed those returned records. The meal heading reflected the clock. Compact inline metadata and adjacent trace elements lacked reliable visual separation. The label implied verification beyond what had happened. A new browser session reproduced it. The previous tests checked budget, diet and completion, with little evidence for semantic relevance or version preservation.

## After the fix

language.normalize maps spelling variants to sweet. planner.local sets required sweet and dessert tags. The bounded native proposal cannot erase them. agent.respond sends tags and the active ceiling through the real search tool. catalog.search intersects official safety data, open kitchens and food.fits before scoring. food.valid checks returned cards again. No generic fill-in search occurs. Specific refinements retain active ceilings. Search updates session context, leaving the cart untouched.

At dinner in Pune, Edge showed Gulab Jamun (Regular) ₹151, Rasmalai ₹151 and Fruit Custard ₹156 for both original requests. Each used Gemini plus one search. The exact Hindi prompt “मुझे पाँच सौ रुपये के अंदर कुछ मीठा चाहिए” used timeout fallback. “kuch meetha under 500” used Gemini and a ₹499 ceiling. Both returned the same three desserts. No basket change in any turn. Availability and ranking change with time, profile and weather. The original historical labels do not establish why a particular user's Gemini request was inactive.

See [desktop](sweet-1440.png), [mobile](sweet-390.png), backend/tests/test_cravings.py and frontend/tests/cravings.spec.ts. The isolated tests observe actual SDK arguments under disabled Gemini, simulated native proposals and forced timeouts. They also include unavailable, egg, peanut and boundary-price decoys.
