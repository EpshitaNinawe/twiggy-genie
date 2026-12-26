// @vitest-environment jsdom
import { test, expect, afterEach, vi } from "vitest";
import { cleanup, render, screen, fireEvent } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { Basket, Summary } from "./common";
import { Account } from "./Welcome";
import { Chat } from "./Chat";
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
