import { Link } from "react-router-dom";
import {
  Repeat2,
  Heart,
  Plus,
  Clock,
  Star,
  ArrowRight,
  Minus,
  Trash2,
} from "lucide-react";
import { useState, type ReactNode } from "react";
import manifest from "./illustrations.json";
import {
  type Line,
  date,
  type Food,
  type Cart,
  act,
  useData,
  human,
  notify,
} from "./api";
export function Brand() {
  return (
    <Link className="brand" to="/">
      <Mascot />
      twiggy <em>genie</em>
    </Link>
  );
}
export function Mascot({ busy = false }: { busy?: boolean }) {
  return (
    <img
      className={"mascot" + (busy ? " thinking" : "")}
      width="44"
      height="44"
      src="/genie.svg"
      alt=""
    />
  );
}
export function Photo({ i, alt = "" }: { i: string; alt?: string }) {
  return (
    <img
      className="photo"
      loading="lazy"
      decoding="async"
      width={304}
      height={304}
      alt={alt}
      src={i}
      onError={(e) => {
        if (e.currentTarget.getAttribute("src") === manifest.fallback) {
          e.currentTarget.hidden = true;
          return;
        }
        e.currentTarget.src = manifest.fallback;
        e.currentTarget.alt = "Illustration unavailable";
      }}
    />
  );
}
export function image(d: Food) {
  const key = d.name.toLowerCase().trim() as string;
  const entry =
    manifest.dishes[key.split(" (")[0] as keyof typeof manifest.dishes];
  return entry?.diet === d.veg_type &&
    entry.originals.some((n) => n.toLowerCase() === key)
    ? entry.asset
    : manifest.fallback;
}
export function Load({ query, children }: { query: any; children: ReactNode }) {
  if (query.isLoading)
    return (
      <div className="loading animate-pulse" role="status">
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
function allergens(d: Food) {
  return d.allergens == null
    ? "Unknown"
    : d.allergens.map(human).join(", ") || "None listed";
}
function why(d: Food, filters: any) {
  const match = filters.tags?.find((tag: string) => d.tags?.includes(tag));
  const facts = [
    match ? human(match) : filters.dish_name || d.cuisine,
    filters.max_eta && d.eta <= filters.max_eta
      ? "within " + filters.max_eta + " min"
      : "",
    filters.budget != null &&
    d.price * (filters.quantity || 1) <= filters.budget
      ? "fits ₹" + filters.budget
      : "",
    filters.min_spice ? "heat " + d.spice_level + "/5" : "",
    filters.allergens?.length && d.eligible ? "passes allergy filters" : "",
  ];
  return facts.filter(Boolean).join(" · ");
}
export function Card({
  d,
  group = "",
  limits = {},
  badge,
  criteria,
  swap,
}: {
  d: Food;
  group?: string;
  limits?: object;
  badge?: string;
  criteria?: any;
  swap?: string;
}) {
  const [busy, set] = useState(false);
  async function add() {
    set(true);
    if (
      await act("/cart" + group, {
        dish_id: swap || d.dish_id,
        ...(swap ? { operation: "replace", replace_id: d.dish_id } : {}),
        ...limits,
      })
    )
      notify(swap ? "Dish replaced" : "Added to cart");
    set(false);
  }
  return (
    <article className="card">
      <div className="foodtop">
        <Photo
          i={image(d)}
          alt={
            image(d) == manifest.fallback
              ? "Illustration unavailable"
              : d.name + " illustration"
          }
        />
        <Save id={d.dish_id} />
        {badge && <span className="badge">{badge}</span>}
      </div>
      <div className="p-3">
        <Diet d={d} />
        <h3>{d.name}</h3>
        <Link to={"/menu/" + d.restaurant_id}>{d.restaurant}</Link>
        <div className="facts">
          <span>
            <Star size={14} fill="#f6c453" color="#92620a" />
            {d.restaurant_rating.toFixed(1)}
          </span>
          <span>
            <Clock size={14} />
            {d.eta} min
          </span>
          <span>
            {
              ["No heat", "Mild", "Mild", "Medium", "Spicy", "Fiery"][
                d.spice_level
              ]
            }{" "}
            · {d.spice_level}/5
          </span>
        </div>
        <small>Listed allergens · {allergens(d)}</small>
        {criteria && <p className="why">Matches · {why(d, criteria)}</p>}
        <details>
          <summary>Dish details</summary>
          {d.cuisine} · Dish rating {d.rating}/5 · {d.prep_minutes} min prep.
          Image illustrative.
        </details>
        <div className="row priceRow">
          <strong>₹{d.price}</strong>
          <button className="add" disabled={!d.eligible || busy} onClick={add}>
            {d.eligible ? (
              <>
                <Plus size={15} />
                {swap ? "Swap" : "Add"}
                {(limits as any).quantity > 1
                  ? " × " + (limits as any).quantity
                  : ""}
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
export function Summary({
  data,
  historical,
}: {
  data: any;
  historical?: boolean;
}) {
  return (
    <section className="summary">
      {data.expires && (
        <>
          <small>
            ORDER PREVIEW ·{" "}
            {historical
              ? "Previous preview"
              : data.challenge
                ? "Second approval pending"
                : "Awaiting confirmation"}
          </small>
          <h3>{data.items[0]?.restaurant}</h3>
        </>
      )}
      {data.items?.map((i: any, k: number) => (
        <div key={k} className="receiptLine">
          <span>
            {i.quantity} × {i.name}
          </span>
          <b>₹{i.amount}</b>
          <small>
            {i.veg_type}
            {i.jain_friendly && " · Jain friendly"} · ₹{i.price} each · Listed
            allergens · {allergens(i)}
          </small>
        </div>
      ))}
      <h3>
        ₹{data.total} total{" "}
        {data.items?.length > 0 && " · " + data.eta + " min"}
      </h3>
      {data.diet && (
        <p>
          ✓ {data.diet} ·{" "}
          {data.shared
            ? "Group restrictions checked"
            : data.allergens?.length
              ? "Excluding " + data.allergens.join(", ")
              : "No allergy filters"}
        </p>
      )}
      {data.expires && !historical && (
        <>
          <p>
            Estimated arrival · {date(Date.now() / 1000 + data.eta * 60)} if
            placed now
          </p>
          <p>Expires {date(data.expires)}</p>
        </>
      )}
      {data.address && <p>To {data.address}</p>}
      {data.total > 2000 && !data.order_id && (
        <p className="warn">Above ₹2,000 · second approval required</p>
      )}
    </section>
  );
}
function Swap({
  item,
  cart,
  group,
}: {
  item: Line;
  cart: Cart;
  group: string;
}) {
  const [open, toggle] = useState(false);
  const { data } = useData(
    "/restaurants/" + item.restaurant_id + "/menu",
    open,
  );
  const [busy, set] = useState(false);
  return (
    <div className="swap">
      <button
        disabled={busy}
        aria-expanded={open}
        onClick={() => toggle(!open)}
      >
        <Repeat2 />
        Swap
      </button>
      {open && (
        <select
          aria-label="Replacement"
          disabled={busy}
          value=""
          onChange={async (e) => {
            set(true);
            if (
              await act("/cart" + group, {
                operation: "replace",
                dish_id: item.dish_id,
                replace_id: e.target.value,
                quantity: item.quantity,
                version: cart.version,
              })
            )
              notify("Dish replaced");
            set(false);
          }}
        >
          <option disabled value="">
            Select a dish
          </option>
          {data?.dishes
            .filter((x: Food) => x.eligible && x.dish_id !== item.dish_id)
            .map((x: Food) => (
              <option key={x.dish_id} value={x.dish_id}>
                {x.name} · ₹{x.price}
              </option>
            ))}
        </select>
      )}
    </div>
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
    if (
      await act("/cart" + group, { dish_id, operation, version: cart.version })
    )
      notify(operation === "remove" ? "Dish removed" : "Cart updated");
    set(false);
  }
  const count = cart.items.reduce((v, i) => v + i.quantity, 0);
  return (
    <div className="basket">
      <div className="row justify-between">
        <h2>{group ? "Shared cart" : "Your cart"}</h2>
        <span className="pill">{count} items</span>
      </div>
      {!cart.items.length ? (
        <div className="empty">
          <Mascot />
          <h3>Your cart is empty</h3>
          <p>Pick a dish or ask Genie for ideas.</p>
          <Link to="/browse">Browse restaurants →</Link>
        </div>
      ) : (
        <>
          <div className="cartItems">
            <h3>{cart.items[0].restaurant}</h3>
            {cart.items.map((i) => (
              <div className="line" key={i.owner + i.dish_id}>
                <Photo i={image(i)} />
                <div className="grow min-w-0">
                  <Diet d={i} />
                  <b>{i.name}</b>
                  {i.mine && !cart.locked ? (
                    <>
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
                      <Swap item={i} cart={cart} group={group} />
                    </>
                  ) : (
                    <small>
                      {cart.participants.find((x) => x.id === i.owner)?.name}
                    </small>
                  )}
                </div>
                <strong>₹{i.amount}</strong>
              </div>
            ))}
          </div>
          {cart.issues.map((s) => (
            <p className="warn" key={s}>
              {human(s)}
            </p>
          ))}
          <div className="bill">
            <p className="row justify-between">
              <span>Estimated delivery</span>
              <b>{cart.eta} min</b>
            </p>
            {cart.budget != null && (
              <>
                <progress
                  aria-label="Budget used"
                  max={cart.budget || 1}
                  value={cart.total}
                />
                <p>
                  ₹{Math.abs(cart.budget - cart.total)}{" "}
                  {cart.total > cart.budget ? "over" : "left of"} ₹{cart.budget}
                </p>
              </>
            )}
            <small>Delivery ₹0</small>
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
                <button
                  disabled={busy || cart.locked}
                  onClick={() => edit("", "clear")}
                >
                  Clear cart
                </button>
              </>
            )}
          </div>
        </>
      )}
      <footer>Simulated checkout · No real payments</footer>
    </div>
  );
}
