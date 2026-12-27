import { test, expect } from "@playwright/test";
import { randomUUID } from "node:crypto";

test("private chat history survives navigation, reload and login without replaying approval", async ({
  page,
}) => {
  const email = randomUUID() + "@example.com",
    password = randomUUID();
  await page.goto("/signup");
  for (const [name, value] of Object.entries({
    Name: "Asha",
    Email: email,
    Password: password,
    "Delivery address": "Simulation",
  }))
    await page.getByLabel(name, { exact: true }).fill(value);
  await page.getByLabel("City").selectOption("Mumbai");
  const button = (name: string) =>
    page.getByRole("button", { name, exact: true });
  const field = page.getByLabel("Message Genie");
  await button("Create account").click();
  await field.waitFor();
  async function send(message: string) {
    await field.fill(message);
    await button("Send").click();
    await expect(page.locator(".bubble").last()).toHaveText(message);
    await expect(button("Send")).toBeVisible();
  }
  await send("show my cart");
  await page.reload();
  await expect(page.getByText("show my cart", { exact: true })).toBeVisible();
  await button("New chat").click();
  await expect(page.locator(".intro")).toBeVisible();
  await send("cart");
  await page.getByRole("link", { name: "Orders", exact: true }).click();
  await page.getByRole("link", { name: "Ask Genie", exact: true }).click();
  await expect(page.locator(".bubble")).toHaveText("cart");
  await button("Sign out").click();
  await page.getByLabel("Email").fill(email);
  await page.getByLabel("Password").fill(password);
  await button("Sign in").click();
  await field.waitFor();
  await page.setViewportSize({ width: 320, height: 720 });
  await button("Chat history").click();
  const dialog = page.getByRole("dialog", { name: "Chat history" });
  await expect(dialog.locator(".historyRow")).toHaveCount(2);
  expect(
    await dialog.evaluate((n) => n.scrollWidth <= n.clientWidth),
  ).toBeTruthy();
  if (process.env.TWIGGY_CAPTURE)
    await page.screenshot({ path: "../docs/history-320.png" });
  await page.getByLabel("Search chat titles").fill("show");
  await expect(dialog.locator(".historyRow")).toHaveCount(1);
  await dialog.getByRole("button", { name: /^show my cart/i }).click();
  await expect(page.locator(".bubble")).toHaveText("show my cart");
  await send("cart");
  await page.reload();
  await expect(page.locator(".bubble")).toHaveCount(2);
  await page.setViewportSize({ width: 1366, height: 900 });
  await button("Chat history").click();
  await expect(dialog.locator(".historyRow")).toHaveCount(2);
  if (process.env.TWIGGY_CAPTURE)
    await page.screenshot({ path: "../docs/history-1366.png" });
  await button("Delete show my cart").click();
  await button("Keep chat").click();
  await button("Delete show my cart").click();
  await button("Delete chat").click();
  await expect(dialog.locator(".historyRow")).toHaveCount(1);
  await button("Close history").click();
  await expect(page.locator(".intro")).toBeVisible();
  await page.reload();
  await expect(page.locator(".intro")).toBeVisible();
});
