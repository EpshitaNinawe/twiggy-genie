// @vitest-environment jsdom
import { test, expect, afterEach, vi } from "vitest";
import { cleanup, render, screen, fireEvent } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { Basket, Summary, image, Photo } from "./common";
import { Account } from "./Welcome";
import { Chat, Trace } from "./Chat";
afterEach(cleanup);
test("signup captures all diets and address", () => {
  render(
    <MemoryRouter>
      <Account mode="signup" />
    </MemoryRouter>,
  );
  expect(
    screen.getByLabelText("Delivery address").hasAttribute("required"),
  ).toBe(true);
  for (const diet of ["veg", "nonveg", "eggetarian", "jain"])
    expect(screen.getByText(diet)).toBeTruthy();
});
test("cart empty state", () => {
  render(
    <MemoryRouter>
      <Basket cart={{ items: [] } as any} checkout={() => {}} group="" />
    </MemoryRouter>,
  );
  expect(screen.getByText("Your cart is empty")).toBeTruthy();
});
test("extra approval visible", () => {
  render(<Summary data={{ total: 2001, eta: 10, items: [] }} />);
  expect(screen.getByText(/second approval/)).toBeTruthy();
});
test("microphone fallback and input", () => {
  const notice = vi.fn();
  window.addEventListener("notice", notice);
  render(<Chat user={{ name: "Tester" }} />);
  fireEvent.click(screen.getByLabelText("Voice input"));
  expect(notice).toHaveBeenCalled();
  fireEvent.change(screen.getByLabelText("Message Genie"), {
    target: { value: "Make it two" },
  });
  expect(screen.getByDisplayValue("Make it two")).toBeTruthy();
});
test("verified image family and fallback for unknown dish, mismatched diet or missing file", () => {
  for (const [name, file] of [
    ["Gulab Jamun (Large)", "gulab-jamun"],
    ["Jeera Rice", "jeera-rice"],
    ["Chole Bhature (Special)", "chole-bhature"],
    ["Pani Puri", "pani-puri"],
    ["Veg Thali (Coastal) (Large)", "veg-thali"],
  ])
    expect(image({ name, veg_type: "veg" } as any)).toBe(
      "/dishes/" + file + ".webp",
    );
  for (const name of ["Unknown", "Fish Fry", "Gulab Jamun (New dish)"])
    expect(image({ name, veg_type: "veg" } as any)).toBe("/genie.svg");
  render(<Photo i="/missing" alt="menu" />);
  const img = screen.getByAltText("menu");
  fireEvent.error(img);
  expect(img.getAttribute("src")).toBe("/genie.svg");
});
test("tool results have separate rows, honest fallback and no invented completion", () => {
  render(
    <Trace
      m={{
        events: [],
        meta: { provider: "local-fallback", provider_error: "timeout" },
        tools: [
          { call_id: 1, name: "view_cart", status: "done" },
          { call_id: 2, name: "search_restaurants", status: "blocked" },
        ],
      }}
    />,
  );
  expect(screen.getByText(/Gemini timeout/)).toBeTruthy();
  expect(screen.getByText("view cart · done").closest(".trace")).not.toBe(
    screen.getByText("search restaurants · blocked").closest(".trace"),
  );
});
test("Hindi editable text and manual reply language", () => {
  render(<Chat user={{ name: "a" }} />);
  fireEvent.change(screen.getByLabelText("Message Genie"), {
    target: { value: "मीठा चाहिए" },
  });
  fireEvent.change(screen.getByLabelText("Response language"), {
    target: { value: "hi" },
  });
  expect(screen.getByDisplayValue("मीठा चाहिए")).toBeTruthy();
});
test("multiline composer preserves Devanagari and disabled state", () => {
  render(<Chat user={{ name: "Asha" }} />);
  const box = screen.getByLabelText("Message Genie") as HTMLTextAreaElement;
  const send = screen.getByLabelText("Send") as HTMLButtonElement;
  expect(box.tagName).toBe("TEXTAREA");
  expect(send.disabled).toBe(true);
  fireEvent.change(box, { target: { value: "चावल\n₹250 तक" } });
  expect(box.value).toContain("\n");
  expect(send.disabled).toBe(false);
  fireEvent.change(box, { target: { value: "   " } });
  expect(send.disabled).toBe(true);
});
test("receipt exposes listed allergens, quantities and previous status", () => {
  render(
    <Summary
      historical
      data={{
        items: [
          {
            name: "Dessert",
            quantity: 2,
            price: 100,
            amount: 200,
            allergens: ["tree_nut"],
            veg_type: "veg",
          },
        ],
        total: 200,
        eta: 20,
        expires: 2000000000,
      }}
    />,
  );
  expect(screen.getByText(/Previous preview/)).toBeTruthy();
  expect(screen.getByText(/2 × Dessert/)).toBeTruthy();
  expect(screen.getByText(/tree nut/)).toBeTruthy();
  expect(screen.queryByText(/Awaiting confirmation/)).toBeNull();
});
