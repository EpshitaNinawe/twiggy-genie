import { useQuery, QueryClient } from "@tanstack/react-query";
export const base = (import.meta.env.VITE_API_BASE_URL || "") + "/api";
export const client = new QueryClient({
  defaultOptions: { queries: { retry: false, staleTime: 10000 } },
});
export const human = (s: string) => s?.replaceAll("_", " ").toLowerCase();
export function notify(message: string) {
  window.dispatchEvent(new CustomEvent("notice", { detail: message }));
}
export async function api(
  path: string,
  body?: unknown,
  method = body === undefined ? "GET" : "POST",
) {
  const res = await fetch(base + path, {
    method,
    credentials: "include",
    headers: { "Content-Type": "application/json", "X-Twiggy": "1" },
    body: JSON.stringify(body),
  });
  if (!res.headers.get("content-type")?.includes("json"))
    throw Error("Service unavailable. Please try again.");
  const data = await res.json();
  if (!res.ok) throw Error(human(data.code || "Something went wrong"));
  return data;
}
export function useData(path: string, enabled = true) {
  return useQuery({ queryKey: [path], queryFn: () => api(path), enabled });
}
export const refresh = () => client.invalidateQueries();
export async function act(path: string, body?: unknown, method?: string) {
  try {
    const res = await api(path, body, method);
    if (path.startsWith("/favorites/"))
      await client.invalidateQueries({ queryKey: ["/favorites"] });
    else if (path.startsWith("/cart") && res.items)
      client.setQueryData([path], res);
    else if (path !== "/token") await refresh();
    return res;
  } catch (e) {
    notify((e as Error).message);
  }
}
export const date = (s: number) =>
  new Date(s * 1000).toLocaleString("en-IN", {
    dateStyle: "medium",
    timeStyle: "short",
  });
export type Food = {
  dish_id: string;
  name: string;
  price: number;
  restaurant: string;
  restaurant_id: string;
  restaurant_rating: number;
  cuisine: string;
  veg_type: string;
  jain_friendly: boolean;
  allergens: string[];
  spice_level: number;
  eta: number;
  eligible: boolean;
  reason?: string;
  rating: number;
  prep_minutes: number;
  tags?: string[];
  score?: number;
};
export type Line = Food & {
  quantity: number;
  amount: number;
  owner: string;
  mine: boolean;
};
export type Cart = {
  locked: boolean;
  items: Line[];
  budget: number;
  total: number;
  version: number;
  eta: number;
  host: boolean;
  issues: string[];
  participants: { name: string; amount: number; id: string }[];
};
export const cities = [
  "Bengaluru",
  "Mumbai",
  "Pune",
  "Hyderabad",
  "Delhi",
  "Chennai",
];
export const diets = ["veg", "jain", "eggetarian", "nonveg"];
