import { Link } from "react-router-dom";
import {
  Sparkles,
  Heart,
  Plus,
  Clock,
  Star,
  ShoppingBag,
  ArrowRight,
  Minus,
  Trash2,
} from "lucide-react";
import { useState, type ReactNode } from "react";
import { type Food, type Cart, act, useData, human, notify } from "./api";
export function Brand() {
  return (
    <Link className="brand" to="/">
      <span>
        <Sparkles size={23} fill="white" />
      </span>
      twiggy <em>genie</em>
    </Link>
  );
}
export function Photo({ i = 8 }: { i?: number }) {
  return (
    <div
      aria-hidden="true"
      className="photo"
      style={{
        backgroundPosition: (i % 3) * 50 + "% " + Math.floor(i / 3) * 50 + "%",
      }}
    />
  );
}
export function image(d: Food) {
  const name = d.name.toLowerCase();
  if (/biryani/.test(name) && d.veg_type === "nonveg") return 0;
  if (/paneer/.test(name)) return 2;
  return Math.max(
    0,
    [
      "Biryani",
      "South Indian",
      "North Indian",
      "Street Food",
      "Chinese",
      "Desserts",
      "Healthy",
      "Seafood",
      "Thali",
    ].indexOf(d.cuisine) == 0 && d.veg_type != "nonveg"
      ? 8
      : [
          "Biryani",
          "South Indian",
          "North Indian",
          "Street Food",
          "Chinese",
          "Desserts",
          "Healthy",
          "Seafood",
          "Thali",
        ].indexOf(d.cuisine),
  );
}
export function Load({ query, children }: { query: any; children: ReactNode }) {
  if (query.isLoading)
    return (
      <div
        className="animate-pulse h-36 rounded-2xl bg-orange-50"
        role="status"
      >
        Loading…
      </div>
    );
  if (query.error)
    return (
      <div role="alert">
        {query.error.message}{" "}
        <button onClick={() => query.refetch()}>Retry</button>
      </div>
    );
  return children;
}
export function Save({ id }: { id: string }) {
  const { data } = useData("/favorites");
  const saved = data?.some((x: any) => x.id === id);
  return (
    <button
      className="save"
      aria-label={saved ? "Remove favourite" : "Save favourite"}
      aria-pressed={!!saved}
      onClick={() => act("/favorites/" + id, {})}
    >
      <Heart fill={saved ? "currentColor" : "none"} size={18} />
    </button>
  );
}
export function Diet({ d }: { d: Food }) {
  return (
    <small className={"diet " + d.veg_type}>
      ◉ {d.jain_friendly ? "Jain · " : ""}
      {d.veg_type}
    </small>
  );
}
export function Card({
  d,
  group = "",
  limits = {},
  badge,
}: {
  d: Food;
  group?: string;
  limits?: object;
  badge?: string;
}) {
  const [busy, set] = useState(false);
  async function add() {
    set(true);
    if (await act("/cart" + group, { dish_id: d.dish_id, ...limits }))
      notify("Added to cart");
    set(false);
  }
  return (
    <article className="card">
      <div className="foodtop">
        <Photo i={image(d)} />
        <Save id={d.dish_id} />
        {badge && <span className="badge">{badge}</span>}
      </div>
      <div className="p-3">
        <Diet d={d} />
        <h3>{d.name}</h3>
        <Link to={"/menu/" + d.restaurant_id}>{d.restaurant}</Link>
        <p className="row tiny">
          <Star size={13} fill="#ffb021" color="#ffb021" />
          {d.restaurant_rating} <Clock size={13} />
          {d.eta} min · Heat {d.spice_level}/5
        </p>
        <details>
          <summary>Dish details</summary>Rated {d.rating} · Listed allergens:{" "}
          {d.allergens?.join(", ") || "None listed"}. Image illustrative.
        </details>
        <div className="row justify-between mt-3">
          <strong>₹{d.price}</strong>
          <button className="add" disabled={!d.eligible || busy} onClick={add}>
            {d.eligible ? (
              <>
                <Plus size={15} />
                Add
              </>
            ) : (
              human(d.reason || "Unavailable")
            )}
          </button>
        </div>
      </div>
    </article>
  );
}
export function Summary({ data }: { data: any }) {
  return (
    <section className="summary">
      {data.items?.map((i: any, k: number) => (
        <p key={k} className="row justify-between">
          <span>
            {i.quantity} × {i.name}
          </span>
          <b>₹{i.amount}</b>
        </p>
      ))}
      <h3>
        ₹{data.total} total · {data.eta} min
      </h3>
      {data.address && <p>To {data.address}</p>}
      {data.total > 2000 && (
        <p className="warn">Above ₹2,000 · second approval required</p>
      )}
    </section>
  );
}
export function Basket({
  cart,
  group,
  checkout,
}: {
  cart: Cart;
  group: string;
  checkout: () => void;
}) {
  const [busy, set] = useState(false);
  async function edit(dish_id: string, operation: string) {
    set(true);
    await act("/cart" + group, { dish_id, operation, version: cart.version });
    set(false);
  }
  return (
    <div className="basket">
      <div className="row justify-between">
        <h2>{group ? "Shared cart" : "Your cart"}</h2>
        <span className="pill">
          {cart.items.reduce((v, i) => v + i.quantity, 0)} items
        </span>
      </div>
      {!cart.items.length ? (
        <div className="empty">
          <span>
            <ShoppingBag size={34} />
          </span>
          <h3>Your cart is empty</h3>
          <p>Pick a dish or ask Genie for ideas.</p>
          <Link to="/browse">Browse restaurants →</Link>
        </div>
      ) : (
        <>
          <h3>{cart.items[0].restaurant}</h3>
          {cart.items.map((i) => (
            <div className="line" key={i.owner + i.dish_id}>
              <Photo i={image(i)} />
              <div className="grow">
                <Diet d={i} />
                <b>{i.name}</b>
                {i.mine ? (
                  <div className="row">
                    <button
                      disabled={busy || i.quantity === 1}
                      aria-label="Decrease quantity"
                      onClick={() => edit(i.dish_id, "decrease")}
                    >
                      <Minus />
                    </button>
                    {i.quantity}
                    <button
                      disabled={busy}
                      aria-label="Increase quantity"
                      onClick={() => edit(i.dish_id, "increase")}
                    >
                      <Plus />
                    </button>
                    <button
                      disabled={busy}
                      aria-label="Remove dish"
                      onClick={() => edit(i.dish_id, "remove")}
                    >
                      <Trash2 />
                    </button>
                  </div>
                ) : (
                  <small>
                    {cart.participants.find((x) => x.id === i.owner)?.name}
                  </small>
                )}
              </div>
              <strong>₹{i.amount}</strong>
            </div>
          ))}
          {cart.issues.map((s) => (
            <p className="warn" key={s}>
              {human(s)}
            </p>
          ))}
          <p className="row justify-between">
            <span>Estimated delivery</span>
            <b>{cart.eta} min</b>
          </p>
          {cart.budget != null && (
            <>
              <progress max={cart.budget || 1} value={cart.total} />
              <p>
                ₹{cart.total} of ₹{cart.budget} budget
              </p>
            </>
          )}
          <h3 className="row justify-between">
            Total <span>₹{cart.total}</span>
          </h3>
          {cart.host && (
            <>
              <button
                className="primary w-full"
                disabled={!!cart.issues.length || busy}
                onClick={checkout}
              >
                Review order <ArrowRight size={18} />
              </button>
              <button disabled={busy} onClick={() => edit("", "clear")}>
                Clear cart
              </button>
            </>
          )}
        </>
      )}
      <footer>Simulated checkout · No real payments</footer>
    </div>
  );
}
