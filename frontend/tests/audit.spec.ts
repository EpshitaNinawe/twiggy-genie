import { test, expect, type Page } from "@playwright/test";
import { randomUUID } from "node:crypto";

const widths = [320, 375, 390, 430, 768, 1024, 1366, 1440, 1920];
async function signup(page: Page) {
  await page.goto("/signup");
  for (const [name, value] of Object.entries({
    Name: "Asha",
    Email: randomUUID() + "@example.com",
    Password: randomUUID(),
    "Delivery address": "Demo apartment, Mumbai",
  }))
    await page.getByLabel(name, { exact: true }).fill(value);
  await page.getByLabel("City").selectOption("Mumbai");
  await page.getByRole("button", { name: "Create account" }).click();
  await page.getByLabel("Message Genie").waitFor();
}
async function capture(page: Page, name: string) {
  if (process.env.TWIGGY_CAPTURE)
    await page.screenshot({
      path: "../.local/audit/" + name + ".png",
      animations: "disabled",
    });
}
async function size(
  page: Page,
  width: number,
  height = width < 700 ? 844 : 930,
) {
  await page.setViewportSize({ width, height });
  await page.evaluate(async () => {
    await document.fonts.ready;
    await new Promise(requestAnimationFrame);
  });
}
async function fits(page: Page, tag: string) {
  const broken = await page.evaluate(() =>
    [
      document.documentElement,
      ...document.querySelectorAll(
        "header,nav,.workspace,.thread,.composer,form,.card,.line,aside,.basket,dialog,.summary,button,.composerTools,select,.journey,.form,.picks",
      ),
    ]
      .filter((e) => e.clientWidth && e.scrollWidth > e.clientWidth + 2)
      .map((e) => [e.tagName, e.className, e.clientWidth, e.scrollWidth]),
  );
  expect.soft(broken, tag).toEqual([]);
}
test("composer focus, keyboard, Hindi, resize, speech events, abort and recovery", async ({
  page,
}) => {
  const errors: string[] = [];
  page.on("pageerror", (e) => errors.push(e.name));
  page.on("console", (m) => {
    if (
      ["error", "warning"].includes(m.type()) &&
      !m.text().includes("401") &&
      !m.text().includes("ERR_FAILED")
    )
      errors.push(m.text().slice(0, 80));
  });
  await page.addInitScript(() => {
    const w = window as any;
    w.SpeechRecognition = class {
      start() {
        w.mockMic = this;
      }
      stop() {
        (this as any).onend();
      }
    };
    Object.defineProperty(window, "speechSynthesis", {
      value: {
        cancel() {},
        speak(u: any) {
          w.spoken = u.lang;
        },
      },
    });
  });
  await signup(page);
  await size(page, 390);
  const field = page.getByLabel("Message Genie"),
    send = page.getByLabel("Send", { exact: true });
  await expect(send).toBeDisabled();
  await field.focus();
  await page.keyboard.press("Tab");
  await expect(page.getByLabel("Voice input")).toBeFocused();
  expect(
    await page.evaluate(
      () => getComputedStyle(document.activeElement!).outlineStyle,
    ),
  ).toBe("solid");
  await page.keyboard.press("Tab");
  await expect(page.getByLabel("Voice language")).toBeFocused();
  for (const [label, value] of [
    ["Voice language", "hi-IN"],
    ["Response language", "hi"],
  ]) {
    const picker = page.getByLabel(label);
    await picker.click();
    await capture(page, label.split(" ")[0]);
    await page.keyboard.press("Escape");
    await picker.selectOption(value);
  }
  await page.getByLabel("Voice input").click();
  await expect(page.getByLabel("Voice input")).toHaveAttribute(
    "aria-pressed",
    "true",
  );
  await capture(page, "listening");
  expect(await page.evaluate(() => (window as any).mockMic.lang)).toBe("hi-IN");
  await page.evaluate(() => {
    const mic = (window as any).mockMic;
    mic.onresult({ results: [[{ transcript: "मुझे कुछ मीठा चाहिए" }]] });
    mic.stop();
  });
  await expect(field).toHaveValue("मुझे कुछ मीठा चाहिए");
  await field.press("Shift+Enter");
  await page.keyboard.insertText("₹500 तक");
  await expect(field).toHaveValue(/\n/);
  await expect(send).toBeEnabled();
  for (const width of widths) {
    await size(page, width);
    await fits(page, "composer " + width);
    const boxes = await page
      .locator(".composerTools > *")
      .evaluateAll((els) =>
        els.map((el) => el.getBoundingClientRect().toJSON()),
      );
    expect(new Set(boxes.map((b) => b.height)).size).toBe(1);
    for (let i = 1; i < boxes.length; i++)
      expect(boxes[i].left).toBeGreaterThan(boxes[i - 1].right);
    expect(boxes[0].top).toBeGreaterThan(
      await field.evaluate((el) => el.getBoundingClientRect().bottom),
    );
    if ([320, 390, 1440].includes(width))
      await capture(page, "compose-" + width);
  }
  await size(page, 375, 380);
  await field.fill("बजट में खाना चाहिए ".repeat(14));
  await expect(send).toBeInViewport({ ratio: 1 });
  await field.fill("show my cart");
  await page.getByLabel("Speak responses").click();
  await send.click();
  await expect
    .poll(() => page.evaluate(() => (window as any).spoken))
    .toBe("hi-IN");
  await page.getByLabel("Speak responses").click();
  await expect(page.getByLabel("Speak responses")).toHaveAttribute(
    "aria-pressed",
    "false",
  );
  await size(page, 390);
  await field.fill("show my cart");
  const before = await send.boundingBox();
  // Hold a single reply after the first streamed text until the browser aborts.
  await page.evaluate(() => {
    const original = window.fetch;
    window.fetch = async (url, init) => {
      if (!String(url).endsWith("/api/chat")) return original(url, init);
      window.fetch = original;
      return new Response(
        new ReadableStream({
          start(controller) {
            controller.enqueue(
              new TextEncoder().encode(
                JSON.stringify({ type: "text", text: "Streaming reply" }) +
                  "\n",
              ),
            );
            init!.signal!.addEventListener(
              "abort",
              () => controller.error(new DOMException("Stopped", "AbortError")),
              { once: true },
            );
          },
        }),
      );
    };
  });
  await send.click();
  const stop = page.getByLabel("Stop", { exact: true });
  await expect(stop).toBeEnabled();
  expect(await stop.boundingBox()).toEqual(before);
  await expect(page.getByText("Streaming reply")).toBeVisible();
  await capture(page, "stop");
  await stop.click();
  await expect(page.getByText(/Chat interrupted/)).toBeVisible();

  await field.fill("show my cart");
  await field.press("Enter");
  await expect(page.locator(".answer").last()).toContainText("₹0");
  expect(errors).toEqual([]);
});
test("responsive public, profile, browse, menu, cart, receipt and order pages", async ({
  page,
}) => {
  test.setTimeout(150000);
  const errors: string[] = [];
  page.on("pageerror", (e) => errors.push(e.message.slice(0, 60)));
  page.on("response", (r) => {
    if (
      r.status() >= 400 &&
      !(r.url().endsWith("/api/me") && r.status() === 401)
    )
      errors.push(String(r.status()) + " " + new URL(r.url()).pathname);
  });
  async function review(tag: string, list = widths) {
    for (const width of list) {
      await size(page, width);
      await fits(page, tag + " " + width);
      if (width === 320 || width === 1366)
        await capture(page, tag + "-" + width);
    }
  }
  for (const path of ["/", "/login", "/signup"]) {
    await page.goto(path);
    await page.locator(".brand").waitFor();
    await review(path.slice(1) || "landing");
  }
  await signup(page);
  await review("chat");
  await size(page, 390);
  await page.getByLabel("Navigation", { exact: true }).click();
  await page.getByLabel("Close menu").waitFor();
  await capture(page, "menu-drawer");
  await page.keyboard.press("Escape");
  for (const path of [
    "profile",
    "favorites",
    "groups",
    "schedule",
    "orders",
    "browse",
  ]) {
    await page.goto("/" + path);
    await page.locator(".workspace h2,.workspace h3").first().waitFor();
    if (path === "profile") await page.locator("code").waitFor();
    if (path === "browse") await page.locator(".card").first().waitFor();
    await review(path);
  }
  await page.getByLabel("Sort by").selectOption("eta");
  await page.getByLabel("Diet", { exact: true }).selectOption("veg");
  await page.getByLabel("Minimum rating").selectOption("");
  await page.getByRole("button", { name: "Search", exact: true }).click();
  await page.locator(".card a").first().click();
  await page.locator(".card").first().waitFor();
  await page.locator(".card summary").first().click();
  await review("dishes");
  await page.getByRole("button", { name: "Add", exact: true }).first().click();
  await expect(page.locator("aside .line")).toHaveCount(1);
  await page.getByRole("button", { name: "Add", exact: true }).nth(1).click();
  await expect(page.locator("aside .line")).toHaveCount(2);
  await size(page, 320);
  await page.getByLabel("Open cart").click();
  await page.getByRole("button", { name: "Swap" }).first().click();
  await review("drawer", widths.slice(0, 6));
  await page.getByLabel("Remove dish").last().click();
  await expect(page.locator("aside .line")).toHaveCount(1);
  await page.getByRole("button", { name: "Review order" }).click();
  await expect(page.getByRole("dialog")).toContainText("Listed allergens");
  await review("checkout");
  await size(page, 320, 560);
  await page.getByRole("button", { name: "Confirm order" }).click();
  await expect(page.locator(".journey li")).toHaveCount(5);
  await review("tracking");
  await page.getByText("Cancel order").click();
  await expect(page.locator(".journey [aria-current]")).toHaveText(/cancelled/);
  await page.getByText("Repeat meal").click();
  await expect(page.locator("aside .line")).toHaveCount(1);
  expect(errors).toEqual([]);
});
test("error recovery and operator layout with controlled responses", async ({
  page,
}) => {
  await signup(page);
  const profile = await (await page.request.get("/api/me")).json();
  // Presentation fixture only. Backend access control is covered independently in pytest.
  await page.route("**/api/dashboard", (route) =>
    route.fulfill({
      json: {
        requests: 4,
        successful: 3,
        failed: 1,
        calls: 5,
        average_calls: 1.25,
        latency: 1800,
        tokens: 900,
        cost: null,
        errors: { BUDGET_EXCEEDED: 1 },
        recent: ["BUDGET_EXCEEDED"],
        evaluations: [
          {
            mode: "local",
            clock: "fixture",
            cases: 4,
            passed: 3,
            unsafe_cases: 0,
            mean_ms: 1400,
            fallbacks: 0,
          },
        ],
      },
    }),
  );
  await page.route("**/api/me", (route) =>
    route.fulfill({ json: { ...profile, role: "admin" } }),
  );
  await page.goto("/dashboard");
  await expect(page.getByText(/3\/4 passed/)).toBeVisible();
  await size(page, 320);
  await fits(page, "operator mobile");
  await size(page, 1366);
  await fits(page, "operator desktop");
  await page.route(
    "**/api/restaurants/search",
    (route) =>
      route.fulfill({ status: 503, json: { code: "SERVICE_UNAVAILABLE" } }),
    { times: 1 },
  );
  await page.goto("/browse");
  await expect(page.getByRole("alert")).toContainText("service unavailable");
  await page.getByRole("button", { name: "Retry" }).click();
  await page.locator(".card").first().waitFor();
  await size(page, 320);
  await page
    .locator(".card h3,.card a")
    .first()
    .evaluate((n) => (n.textContent = "LongName".repeat(14)));
  await page
    .locator(".card a")
    .first()
    .evaluate((n) => (n.textContent = "Restaurant ".repeat(12)));
  await fits(page, "long names");
});
