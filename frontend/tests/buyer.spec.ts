import { test, expect } from "@playwright/test";
import { randomUUID } from "node:crypto";
test("welcome, signup, real search, checkout, tracking and logout", async ({
  page,
}) => {
  const email = "test-" + randomUUID() + "@example.com";
  const password = randomUUID();
  await page.goto("/");
  await expect(page.getByText("craving?", { exact: true })).toBeVisible();
  await page.screenshot({ path: "../.local/welcome.png" });
  await page.getByText("Meet Genie").click();
  await page.getByLabel("Name", { exact: true }).fill("Demo");
  await page.getByLabel("Email").fill(email);
  await page.getByLabel("Password").fill(password);
  await page.getByLabel("City").selectOption("Mumbai");
  await page.getByLabel("Delivery address").fill("Simulation only");
  await page.getByText("Create account", { exact: true }).click();
  await expect(page.getByLabel("Message Genie")).toBeVisible();
  await page.screenshot({ path: "../.local/chat.png" });
  await page.getByLabel("Message Genie").fill("show my cart");
  await page.getByLabel("Send", { exact: true }).click();
  await page.locator(".routing summary").click();
  await expect(page.getByText(/view cart · done/)).toBeVisible({
    timeout: 30000,
  });
  await page.getByText("Explore", { exact: true }).click();
  await page.getByRole("button", { name: "Add", exact: true }).first().click();
  await expect(page.getByText("Review order")).toBeVisible();
  await page.getByLabel("Increase quantity").click();
  await expect(page.getByText("2 items")).toBeVisible();
  await page.getByText("Review order").click();
  await page.getByRole("dialog").getByText("Reject").click();
  await expect(page.getByRole("dialog")).toBeHidden();
  await page.getByText("Review order").click();
  await page.getByText("Confirm order", { exact: true }).click();
  await expect(page.getByText("Cancel order")).toBeVisible();
  await page.getByText("Cancel order").click();
  await expect(page.locator(".workspace .status").first()).toContainText(
    "cancelled",
  );
  await page.getByText("Sign out").click();
  await page.getByLabel("Email").fill(email);
  await page.getByLabel("Password").fill(password);
  await page.getByRole("button", { name: "Sign in" }).click();
  await expect(page.getByLabel("Message Genie")).toBeVisible();
  await page.setViewportSize({ width: 375, height: 800 });
  await page.getByLabel("Open cart").click();
  await expect(page.getByText("Your cart is empty")).toBeVisible();
  await page.getByLabel("Close cart").click();
  expect(
    await page.evaluate(() => document.documentElement.scrollWidth),
  ).toBeLessThanOrEqual(375);
});
