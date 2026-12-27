# Dish classification

The 3,000 organizer rows contain 230 titles and 46 normalized base dishes. All 3,000 map to reviewed dish families in backend/app/food.py. Zero unmapped rows and no ambiguous base-name collisions were observed. Parenthesized variants, including nested suffixes on Veg Thali (Coastal), share broad descriptors. Variant-specific portions and ingredients are unknown.

|Primary course|Rows|
|---|---:|
|Main|1,859|
|Starter|816|
|Dessert|325|

Overlapping tags include savoury 2,675, sweet 325, Indian sweets 199, chocolate 63, typically cold sweets 131, typically hot sweets 71, snack 374, breakfast 325, rice 586, biryani 350, curry 486, bread 92, Chinese 375, South Indian 450, street food 375, crunchy 474, crispy 414, light 297 and seafood 284. The five dessert families are Rasmalai, Gulab Jamun, Fruit Custard, Chocolate Brownie and Peanut Chikki. Bakery describes the brownie. No ice cream, beverage, pizza, burger or sandwich families were identified.

The search joins the database menu to restaurants and resolves tags on each dish title. Neither spice zero nor restaurant cuisine implies dessert. Course and texture are editorial approximations. Temperature describes typical serving style only. Salty and cheesy lack reliable coverage. Ingredient exclusions on titles cannot detect hidden ingredients. Diet, Jain eligibility, allergens, spice level, price and prep time come from official fields. Unknown allergens block restricted requests. No nutrition or medical guarantee is possible. Raw files remain untouched.
