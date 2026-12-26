import { test, expect, type Page } from "@playwright/test";
import { randomUUID } from "node:crypto";

async function register(page: Page, name: string) {
  await page.goto("/signup");
  await page.getByLabel("Name", { exact: true }).fill(name);
  await page.getByLabel("Email").fill(randomUUID() + "@example.com");
  await page.getByLabel("Password").fill(randomUUID());
  await page.getByLabel("City").selectOption("Mumbai");
  await page.getByLabel("Delivery address").fill("Example address");
  await page.getByRole("button", { name: "Create account" }).click();
  await expect(page.getByLabel("Message Genie")).toBeVisible();
}

test("two isolated browsers share a bill, only host checks out", async ({
  browser,
  page,
  baseURL,
}) => {
  const guest = await browser.newPage({ baseURL });
  try {
    await register(page, "Host");
    await register(guest, "Guest");
    await page.getByRole("link", { name: "Group order" }).click();
    await page
      .getByRole("button", { name: "Create or renew invitation" })
      .click();
    const invite = await page.getByLabel(/Private invitation/).inputValue();
    await guest.goto(invite);
    await guest.getByRole("button", { name: "Join group" }).click();
    await guest.getByRole("link", { name: "Add food to the group" }).click();
    await guest
      .getByRole("button", { name: "Add", exact: true })
      .first()
      .click();
    await expect(guest.locator("aside")).toContainText("1 items");
    await expect(guest.locator("aside")).not.toContainText("Review order");
    await expect(page.locator("aside")).toContainText("1 items", {
      timeout: 10000,
    });
    await page.getByRole("button", { name: "Review order" }).click();
    await expect(page.getByRole("dialog")).toBeVisible();
    await page.getByRole("button", { name: "Reject" }).click();
    await expect(page.getByRole("dialog")).toBeHidden();
    await page.getByRole("button", { name: "Revoke invitation" }).click();
    await guest.getByRole("link", { name: "Ask Genie" }).click();
    await expect(guest.getByText("Your cart is empty")).toBeVisible();
  } finally {
    await guest.close();
  }
});

test("preferences, favourite and scheduled preview", async ({ page }) => {
  await register(page, "Test");
  await page.getByRole("link", { name: "Preferences" }).click();
  await page.getByLabel("Budget in").fill("800");
  await page.getByText("Save preferences").click();
  await expect(page.getByLabel("Message Genie")).toBeVisible();
  await page.getByRole("link", { name: "Explore" }).click();
  await page.getByLabel("Save favourite").first().click();
  await expect(page.getByLabel("Remove favourite").first()).toBeVisible();
  await page.getByRole("link", { name: "Favourites" }).click();
  await page.getByRole("button", { name: "Add", exact: true }).click();
  await expect(page.locator("aside")).toContainText("1 items");
  await page.getByRole("link", { name: "Schedule" }).click();
  const time = await page.evaluate(() => {
    const t = new Date(Date.now() + 600000);
    return new Date(t.getTime() - t.getTimezoneOffset() * 60000)
      .toISOString()
      .slice(0, 16);
  });
  await page.getByLabel("Preview time").fill(time);
  await page.getByRole("button", { name: "Schedule preview" }).click();
  await expect(
    page.getByText("Preview scheduled", { exact: true }),
  ).toBeVisible();
});
