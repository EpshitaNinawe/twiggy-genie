import { useState } from "react";
import { Link, useParams } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import {
  Search,
  ArrowRight,
  Clock,
  ChevronRight,
  Check,
  ChefHat,
  Bike,
  PackageCheck,
  CircleX,
} from "lucide-react";
import {
  act,
  api,
  notify,
  date,
  useData,
  human,
  type Food,
  type Cart,
} from "./api";
import { Mascot, Load, Card, Summary, Save } from "./common";

export function Browse({ group }: { group: string }) {
  const [filters, set] = useState<any>({ context: true, limit: 20 });
  const q = useQuery({
    queryKey: ["browse", filters],
    queryFn: () => api("/restaurants/search", filters),
  });
  const data = q.data;
  return (
    <>
      <h2>Explore restaurants</h2>
      <form
        className="form"
        onSubmit={(e) => {
          e.preventDefault();
          const a: any = { context: true, limit: 20, tags: filters.tags || [] };
          new FormData(e.currentTarget).forEach((v, k) => {
            if (v) a[k] = ["query", "sort", "diet"].includes(k) ? v : Number(v);
          });
          if (
            /^(sweet|desserts?|meetha|meeta|मीठा|मिठाई)$/i.test(a.query?.trim())
          ) {
            a.tags = ["sweet"];
            delete a.query;
          }
          set(a);
        }}
      >
        <div className="row">
          <input
            name="query"
            placeholder="Dish, cuisine or restaurant"
            aria-label="Search restaurants"
          />
          <button className="primary">
            <Search size={19} />
            Search
          </button>
        </div>
        <div className="filters">
          <select name="sort" aria-label="Sort by">
            <option value="best">Best match</option>
            <option value="price">Price</option>
            <option value="rating">Top rated</option>
            <option value="eta">Fastest</option>
          </select>
          <input
            aria-label="Budget"
            name="budget"
            type="number"
            min="0"
            placeholder="Max ₹"
          />
          <input
            aria-label="ETA"
            name="max_eta"
            type="number"
            min="1"
            placeholder="Max min"
          />
          <select name="min_rating" aria-label="Minimum rating">
            <option value="">Any rating</option>
            <option value="4">4+ stars</option>
            <option value="4.5">4.5+ stars</option>
          </select>
          <select name="diet" aria-label="Diet">
            <option value="">My diet</option>
            <option>jain</option>
            <option>veg</option>
            <option>eggetarian</option>
            <option>nonveg</option>
          </select>
        </div>
      </form>
      <div className="picks">
        {["sweet", "snack", "breakfast", "biryani", "rice", "crispy"].map(
          (tag) => (
            <button
              className="chip"
              key={tag}
              aria-pressed={filters.tags?.includes(tag) || false}
              onClick={() =>
                set({
                  ...filters,
                  tags: filters.tags?.includes(tag) ? [] : [tag],
                })
              }
            >
              {tag}
            </button>
          ),
        )}
      </div>
      <Load query={q}>
        {data && (
          <>
            <p>
              {data.count} open matches
              {!filters.tags?.length &&
                !filters.query &&
                data.meal &&
                " · " + data.meal + " suggestions"}{" "}
              {data.weather && " · " + data.weather + " via Open-Meteo"}
            </p>
            {!data.count && (
              <p className="empty">
                {data.next_open
                  ? "All kitchens are closed. Next scheduled opening at " +
                    data.next_open +
                    " IST."
                  : "No open matches. Try another dish or check again later."}
              </p>
            )}
            <div className="cards">
              {data.restaurants.map((r: any) => (
                <Card
                  key={r.restaurant_id}
                  d={r.matches[0]}
                  group={group}
                  limits={{
                    budget: filters.budget,
                    max_eta: filters.max_eta,
                    diet: filters.diet,
                  }}
                />
              ))}
            </div>
          </>
        )}
      </Load>
    </>
  );
}
export function Menu({ group }: { group: string }) {
  const { rid } = useParams();
  const q = useData("/restaurants/" + rid + "/menu"),
    r = q.data?.restaurant;
  return (
    <Load query={q}>
      {r && (
        <>
          <h2 className="row">
            {r.name}
            <Save id={rid!} />
          </h2>
          <p>
            {r.cuisine} · {r.rating} stars · {r.open_hours} IST ·{" "}
            {r.available ? "Open" : "Closed"}
          </p>
          <div className="cards">
            {q.data.dishes.map((d: Food) => (
              <Card key={d.dish_id} d={d} group={group} />
            ))}
          </div>
        </>
      )}
    </Load>
  );
}
const stages = [
  ["PLACED", Clock],
  ["ACCEPTED", Check],
  ["PREPARING", ChefHat],
  ["OUT_FOR_DELIVERY", Bike],
  ["DELIVERED", PackageCheck],
] as const;
export function Orders() {
  const q = useData("/orders"),
    activity = useData("/activity");
  return (
    <>
      <h2>Your orders</h2>
      <Load query={q}>
        {!q.data?.length && (
          <div className="empty">
            <Mascot />
            <p>No orders yet. Try asking Genie for a meal.</p>
          </div>
        )}
        {q.data?.map((o: any) => (
          <article className="form tracking" key={o.order_id}>
            <h3>{o.items[0].restaurant}</h3>
            <b className="status">{human(o.status)}</b>
            <Summary data={o} />
            <h3>Simulated delivery</h3>
            {!["CANCELLED", "DELIVERED"].includes(o.status) && (
              <p>Estimated arrival · {date(o.created + o.eta * 60)}</p>
            )}
            <ol className="journey" aria-label="Delivery progress">
              {(o.status === "CANCELLED"
                ? [
                    ...stages.filter(([key]) =>
                      o.history.some((step: any) => step.status === key),
                    ),
                    ["CANCELLED", CircleX] as const,
                  ]
                : stages
              ).map(([key, Icon]) => {
                const step = o.history.find((s: any) => s.status === key);
                return (
                  <li
                    key={key}
                    className={step ? "reached" : ""}
                    aria-current={key === o.status ? "step" : undefined}
                  >
                    <Icon size={18} />
                    <span>{human(key)}</span>
                    {step && (
                      <time
                        dateTime={new Date(step.created * 1000).toISOString()}
                      >
                        {date(step.created)}
                      </time>
                    )}
                  </li>
                );
              })}
            </ol>
            <div className="row">
              <button
                onClick={() =>
                  act("/cart", { operation: "repeat", order_id: o.order_id })
                }
              >
                Repeat meal
              </button>
              {["PLACED", "ACCEPTED"].includes(o.status) && (
                <button
                  onClick={() => act("/orders/" + o.order_id + "/cancel", {})}
                >
                  Cancel order
                </button>
              )}
            </div>
          </article>
        ))}
      </Load>
      <details className="form">
        <summary>Recent account activity</summary>
        {activity.data?.map((x: any, i: number) => (
          <p key={i}>
            {date(x.created)} · {human(x.action)} · {x.source} {human(x.code)}
          </p>
        ))}
      </details>
    </>
  );
}
export function Saved() {
  const q = useData("/favorites"),
    memory = useData("/memory");
  return (
    <>
      <h2>Favourites</h2>
      <Load query={q}>
        {!q.data?.length && (
          <div className="empty">
            <Mascot />
            <h3>Save your favourites</h3>
            <p>Tap a heart to save a dish or restaurant.</p>
            <Link to="/browse">Explore restaurants →</Link>
          </div>
        )}
        {q.data?.map((x: any) => (
          <div key={x.id} className="row form">
            <Save id={x.id} />
            <Link to={"/menu/" + x.restaurant_id}>{x.name}</Link>
            {x.id.startsWith("D") && (
              <button onClick={() => act("/cart", { dish_id: x.id })}>
                Add
              </button>
            )}
          </div>
        ))}
      </Load>
      <section className="form">
        <h3>From your past orders</h3>
        {Object.keys(memory.data?.name || {}).length === 0 ? (
          <p>
            Complete a meal to see your usual dishes, cuisines and spend here.
          </p>
        ) : (
          <>
            {Object.entries(memory.data || {}).map(([k, v]: any) => (
              <p key={k}>
                {human(k)} · {Object.keys(v).join(", ") || "No history yet"}
              </p>
            ))}
            <button onClick={() => act("/memory", undefined, "DELETE")}>
              Clear preference history
            </button>
          </>
        )}
      </section>
    </>
  );
}
export function Groups({
  group,
  choose,
  cart,
}: {
  group: string;
  choose: (x: string) => void;
  cart: Cart;
}) {
  const q = useData("/groups");
  const [link, set] = useState(""),
    [invite, write] = useState(sessionStorage.getItem("invite") || "");
  return (
    <>
      <h2>Group order</h2>
      <p>
        All shared dishes must suit everyone. The host reviews the bill and
        places the order.
      </p>
      <form
        className="form"
        onSubmit={async (e) => {
          e.preventDefault();
          const g = await act("/groups", {
            budget: Number(new FormData(e.currentTarget).get("budget")),
          });
          if (g) {
            choose(g.group);
            set(location.origin + "/groups#invite=" + g.invite);
          }
        }}
      >
        <label>
          Group budget (₹)
          <input
            type="number"
            name="budget"
            required
            min="1"
            defaultValue="1000"
          />
        </label>
        <button className="primary">Create or renew invitation</button>
        {link && (
          <label>
            Private invitation · valid 30 min
            <input value={link} readOnly onFocus={(e) => e.target.select()} />
          </label>
        )}
        {link && (
          <button
            type="button"
            onClick={async () => {
              try {
                await navigator.clipboard.writeText(link);
                notify("Invitation copied");
              } catch {
                notify("Select the link to copy it manually");
              }
            }}
          >
            Copy invitation
          </button>
        )}
      </form>
      <form
        className="form"
        onSubmit={async (e) => {
          e.preventDefault();
          const g = await act("/groups/join", {
            invite: invite.split("#invite=").pop(),
          });
          if (g) {
            choose(g.group);
            sessionStorage.removeItem("invite");
            write("");
          }
        }}
      >
        <input
          aria-label="Invitation"
          placeholder="Paste invite link"
          value={invite}
          onChange={(e) => write(e.target.value)}
          required
        />
        <button className="primary">Join group</button>
      </form>
      {q.data?.map((x: any) => (
        <button key={x.id} onClick={() => choose(x.id)}>
          {x.host}’s group <ChevronRight size={16} />
        </button>
      ))}
      {group && cart && (
        <section className="form">
          <h3>Shared bill · {cart.locked ? "Locked" : "Open"}</h3>
          {cart.host && (
            <button
              onClick={() =>
                act(
                  "/groups/" + group + "/lock?locked=" + !cart.locked,
                  {},
                  "PUT",
                )
              }
            >
              {cart.locked ? "Unlock cart" : "Lock cart"}
            </button>
          )}
          {cart.participants.map((p, i) => (
            <div className="row" key={p.id}>
              {p.name} · ₹{p.amount}
              {i > 0 && cart.host && !cart.locked && (
                <button
                  onClick={() =>
                    act(
                      "/groups/" + group + "?member=" + p.id,
                      undefined,
                      "DELETE",
                    )
                  }
                >
                  Remove
                </button>
              )}
            </div>
          ))}
          {cart.host && (
            <button
              onClick={() => {
                act("/groups/" + group, undefined, "DELETE");
                set("");
              }}
            >
              Revoke invitation
            </button>
          )}
          <Link to="/browse">
            Add food to the group <ArrowRight size={16} />
          </Link>
          <button onClick={() => choose("")}>Switch to personal cart</button>
        </section>
      )}
    </>
  );
}
export function Schedule({ review }: { review: (x: any) => void }) {
  const q = useData("/schedules");
  return (
    <>
      <form
        className="form"
        onSubmit={async (e) => {
          e.preventDefault();
          const due = String(new FormData(e.currentTarget).get("time"));
          if (
            await act("/schedules", { due: Math.floor(Date.parse(due) / 1000) })
          )
            notify("Preview scheduled");
        }}
      >
        <h2>Schedule a preview</h2>
        <p>Keep your personal cart unchanged. You’ll still need to confirm.</p>
        <label>
          Local date and time
          <input
            aria-label="Preview time"
            name="time"
            type="datetime-local"
            required
          />
        </label>
        <button className="primary">Schedule preview</button>
      </form>
      {q.data?.map((x: any) => (
        <p key={x.id}>
          {date(x.due)} ·{" "}
          {!x.result ? (
            "Scheduled"
          ) : x.result.code ? (
            human(x.result.code)
          ) : x.result.expires * 1000 < Date.now() ? (
            "Expired"
          ) : (
            <button onClick={() => review(x.result)}>Review now</button>
          )}
        </p>
      ))}
    </>
  );
}
