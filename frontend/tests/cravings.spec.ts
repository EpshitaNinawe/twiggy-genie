import { test, expect, type Page } from "@playwright/test";
import { randomUUID } from "node:crypto";
async function signup(page: Page, city: string) {
  await page.goto("/signup");
  for (const [label, value] of Object.entries({
    Name: "Asha",
    Email: randomUUID() + "@example.com",
    Password: randomUUID(),
    "Delivery address": "Demo address",
  }))
    await page.getByLabel(label, { exact: true }).fill(value);
  await page.getByLabel("City").selectOption(city);
  await page.getByRole("button", { name: "Create account" }).click();
  await page.getByLabel("Message Genie").waitFor();
}
async function turn(page: Page, text: string) {
  await page.getByLabel("Message Genie").fill(text);
  const response = page.waitForResponse(
    (r) => r.url().endsWith("/api/chat") && r.request().method() === "POST",
  );
  await page.getByLabel("Send", { exact: true }).click();
  const events = (await (await response).text())
    .trim()
    .split("\n")
    .map((s) => JSON.parse(s));
  expect(events.at(-1).success).toBe(true);
  await expect(page.getByLabel("Send", { exact: true })).toBeVisible();
  return events;
}
test("live search preserves cart, renders sweet dishes and readable metadata at nine widths", async ({
  page,
}) => {
  test.setTimeout(150000);
  await signup(page, process.env.GITHUB_ACTIONS ? "Mumbai" : "Pune");
  const cart = async () => await (await page.request.get("/api/cart")).json();
  const before = await cart();
  for (const [i, text] of [
    "kuch meeta and budget 500 rupee",
    "kuch meeta aur budget 500 rupee",
    "मुझे पाँच सौ रुपये के अंदर कुछ मीठा चाहिए",
    "kuch meetha under 500",
  ].entries()) {
    const events = await turn(page, text);
    expect(
      events
        .filter((e) => e.type === "tool" && e.status === "running")
        .map((e) => e.name),
    ).toEqual(["search_restaurants"]);
    expect(events.find((e) => e.type === "intent").budget).toBe(
      i === 3 ? 499 : 500,
    );
    const cards = events.find((e) => e.type === "choices")?.data;
    expect(cards?.length).toBeGreaterThan(0);
    console.log(
      i,
      events.at(-1).provider,
      events.at(-1).provider_error || "",
      cards.map((x: any) => [x.name, x.price]),
    );
    const answer = page.locator(".answer").last();
    await expect(answer).toContainText(i === 2 ? "मीठे विकल्प" : "Kuch meetha");
    for (const [j, d] of cards.entries()) {
      expect(d.name).toMatch(
        /Rasmalai|Fruit Custard|Peanut Chikki|Gulab Jamun/,
      );
      expect(d.price).toBeLessThanOrEqual(i === 3 ? 499 : 500);
      expect(
        d.eligible && d.available && d.tags.includes("dessert"),
      ).toBeTruthy();
      const card = answer.locator(".card").nth(j);
      await expect(card.locator("h3")).toHaveText(d.name);
      await expect(card.locator(".facts span")).toHaveCount(3);
      await expect(
        card.getByRole("button", { name: "Add", exact: true }),
      ).toBeEnabled();
    }
    await answer.locator("summary").last().click();
    await expect(answer.locator(".trace")).toContainText(
      "search restaurants · done",
    );
    expect(await cart()).toEqual(before);
    if (i === 0)
      for (const width of [320, 375, 390, 430, 768, 1024, 1366, 1440, 1920]) {
        await page.setViewportSize({ width, height: width < 760 ? 844 : 970 });
        await page.evaluate(() => document.fonts.ready);
        await page.locator(".thread").evaluate((n) => (n.scrollTop = 0));
        const overflow = await page.evaluate(() =>
          [
            document.documentElement,
            ...document.querySelectorAll(
              ".workspace,.composer,.thread,header,.card,.facts",
            ),
          ]
            .filter((n) => n.scrollWidth > n.clientWidth + 2)
            .map((n) => n.className),
        );
        expect(overflow, String(width)).toEqual([]);
        await expect(page.getByLabel("Send", { exact: true })).toBeInViewport();
        if (process.env.TWIGGY_CAPTURE && [390, 1440].includes(width))
          await page.screenshot({ path: "../docs/sweet-" + width + ".png" });
      }
  }
  await page.setViewportSize({ width: 390, height: 844 });
  await turn(page, "add first");
  await turn(page, "preview");
  await expect(page.getByText("Confirm order")).toBeVisible();
  await page.reload();
  await turn(page, "confirm");
  expect(await (await page.request.get("/api/orders")).json()).toEqual([]);
});
test("replacement and both approvals over the boundary", async ({ page }) => {
  await signup(page, "Mumbai");
  await page.getByRole("link", { name: "Explore", exact: true }).click();
  await page.getByRole("button", { name: "Add", exact: true }).first().click();
  await page.getByRole("button", { name: "Swap" }).click();
  const select = page.getByLabel("Replacement");
  await expect.poll(() => select.locator("option").count()).toBeGreaterThan(1);
  await select.selectOption({ index: 1 });
  await expect(page.getByText("Dish replaced")).toBeVisible();
  const cart = await (await page.request.get("/api/cart")).json();
  const item = cart.items[0];
  await page.getByLabel("Increase quantity").click();
  await expect(page.locator("aside")).toContainText("2 items");
  const qty = Math.floor(2000 / item.price) + 1;
  expect(qty).toBeLessThanOrEqual(20);
  for (let i = 2; i < qty; i++) {
    await page.getByLabel("Increase quantity").click();
    await expect(page.locator(".pill")).toHaveText(i + 1 + " items");
  }
  await page.getByRole("button", { name: "Review order" }).click();
  await expect(page.getByRole("dialog")).toContainText("second approval");
  await page.getByText("Confirm order", { exact: true }).click();
  await expect(page.getByText("Confirm again")).toBeVisible();
  expect(await (await page.request.get("/api/orders")).json()).toEqual([]);
  await page.getByRole("button", { name: /Approve ₹/ }).click();
  await expect(page.getByText("Cancel order")).toBeVisible();
  await page.getByText("Cancel order").click();
});
test("profile budget rejects increases and unknown exclusions block checkout", async ({
  page,
}) => {
  await signup(page, "Mumbai");
  await page.getByRole("link", { name: "Explore", exact: true }).click();
  await page.getByRole("button", { name: "Add", exact: true }).first().click();
  await expect(page.locator("aside")).toContainText("1 items");
  const price = (await (await page.request.get("/api/cart")).json()).total;
  await page.getByRole("link", { name: "Preferences" }).click();
  await page.getByLabel("Budget in").fill(String(price));
  await page.getByText("Save preferences").click();
  await page.getByLabel("Message Genie").waitFor();
  await page.getByLabel("Increase quantity").click();
  await expect(page.locator(".toast")).toContainText("budget exceeded");
  await page.getByRole("link", { name: "Preferences" }).click();
  await expect(page.locator("code")).toHaveText(
    (process.env.TEST_SITE || "http://127.0.0.1:8000") + "/mcp",
  );
  await page.getByLabel("Allergens").fill("sesame");
  await page.getByText("Save preferences").click();
  await expect(page.locator("aside")).toContainText("allergen unknown");
  await expect(
    page.getByRole("button", { name: "Review order" }),
  ).toBeDisabled();
});
