import { useState, type FormEvent } from "react";
import { Link, useNavigate } from "react-router-dom";
import {
  ArrowRight,
  ArrowUpRight,
  Sparkles,
  Leaf,
  Clock3,
  ShieldCheck,
  MapPin,
} from "lucide-react";
import { Brand, Photo } from "./common";
import { api, cities, diets, client, notify, act } from "./api";
export function Welcome() {
  return (
    <div className="welcome">
      <header>
        <Brand />
        <div className="row">
          <Link to="/login">Sign in</Link>
          <Link to="/signup" className="primary">
            Get started <ArrowUpRight size={17} />
          </Link>
        </div>
      </header>
      <main className="hero">
        <section>
          <div className="eyebrow">
            <Sparkles size={16} /> Your personal food concierge
          </div>
          <h1>
            What are you
            <br /> <em>craving?</em>
          </h1>
          <p>
            Ask in English, Hindi or Hinglish. Genie finds dishes near you that
            fit your cravings, budget and diet.
          </p>
          <Link to="/signup" className="primary">
            Meet Genie <ArrowRight size={20} />
          </Link>
          <div className="row subtle">
            <MapPin size={16} /> Six Indian cities · Simulated delivery
          </div>
        </section>
        <section className="collage">
          <div className="plate">
            <Photo i="/dishes/veg-thali.webp" />
          </div>
          <div className="float prompt">
            <span>
              <Sparkles size={20} />
            </span>
            Kuch teekha under ₹300
          </div>
          <div className="float reply">
            <Photo i="/dishes/masala-dosa.webp" />
            <div>
              <b>Make it vegetarian</b>
              <p className="row">
                <Leaf size={15} /> No peanuts, please
              </p>
            </div>
          </div>
          <i>✦</i>
        </section>
      </main>
      <div className="benefits">
        {[
          [Leaf, "Your preferences", "Diet and allergen filters"],
          [Clock3, "Your schedule", "Delivery estimates in minutes"],
          [ShieldCheck, "Your decision", "Review before every order"],
        ].map(([Icon, t, p]: any) => (
          <div className="row" key={t}>
            <Icon />
            <div>
              <b>{t}</b>
              <p>{p}</p>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
export function Account({ mode, user }: { mode: string; user?: any }) {
  const p = user?.profile || {};
  const [busy, set] = useState(false),
    [error, fail] = useState(""),
    [token, show] = useState("");
  const nav = useNavigate();
  const profile = mode === "profile",
    login = mode === "login";
  async function submit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    set(true);
    fail("");
    const v = Object.fromEntries(new FormData(e.currentTarget)) as Record<
      string,
      string
    >;
    const preferences = {
      city: v.city,
      diet: v.diet,
      address: v.address,
      allergens: v.allergens
        ?.split(",")
        .map((x) => x.trim())
        .filter(Boolean),
      budget: v.budget ? Number(v.budget) : null,
      spice: v.spice ? Number(v.spice) : null,
      lat: v.lat ? Number(v.lat) : null,
      lng: v.lng ? Number(v.lng) : null,
    };
    try {
      const data = await api(
        "/" + mode,
        profile
          ? preferences
          : {
              name: v.name,
              email: v.email,
              password: v.password,
              profile: login ? undefined : preferences,
            },
        profile ? "PUT" : "POST",
      );
      if (profile)
        notify(
          data.issues?.length
            ? "Preferences saved. Review conflicts in your cart."
            : "Preferences saved",
        );
      client.clear();
      nav(sessionStorage.getItem("invite") ? "/groups" : "/chat");
    } catch (e) {
      fail((e as Error).message);
    } finally {
      set(false);
    }
  }
  return (
    <div className={profile ? "" : "auth"}>
      {!profile && <Brand />}
      <form className="form" onSubmit={submit}>
        <h2>
          {profile
            ? "Delivery & preferences"
            : login
              ? "Welcome back"
              : "Tell us about yourself"}
        </h2>
        {!profile && (
          <>
            {!login && (
              <label>
                Name
                <input name="name" required maxLength={50} />
              </label>
            )}
            <label>
              Email
              <input
                type="email"
                name="email"
                autoComplete="username"
                required
              />
            </label>
            <label>
              Password
              <input
                type="password"
                required
                name="password"
                autoComplete={login ? "current-password" : "new-password"}
                minLength={10}
                maxLength={128}
                placeholder="At least 10 characters"
              />
            </label>
          </>
        )}
        {!login && (
          <>
            <div className="pair">
              <label>
                City
                <select name="city" defaultValue={p.city}>
                  {cities.map((x) => (
                    <option key={x}>{x}</option>
                  ))}
                </select>
              </label>
              <label>
                Diet
                <select name="diet" defaultValue={p.diet}>
                  {diets.map((x) => (
                    <option key={x}>{x}</option>
                  ))}
                </select>
              </label>
            </div>
            <label>
              Delivery address
              <input
                name="address"
                defaultValue={p.address}
                required
                placeholder="Use a simulated address"
              />
            </label>
            <label>
              Allergens
              <input
                name="allergens"
                placeholder="Peanuts, dairy, gluten…"
                defaultValue={p.allergens?.join(", ")}
              />
            </label>
            <div className="pair">
              <label>
                Budget in ₹
                <input
                  type="number"
                  min="0"
                  max="1000000"
                  name="budget"
                  placeholder="Optional"
                  defaultValue={p.budget}
                />
              </label>
              <label>
                Spice preference
                <select name="spice" defaultValue={p.spice ?? ""}>
                  <option value="">Any</option>
                  {[0, 1, 2, 3, 4, 5].map((x) => (
                    <option key={x}>{x}</option>
                  ))}
                </select>
              </label>
            </div>
            <details>
              <summary>Optional location for ETA</summary>
              <div className="pair">
                {["lat", "lng"].map((x, i) => (
                  <label key={x}>
                    {i ? "Longitude" : "Latitude"}
                    <input
                      name={x}
                      type="number"
                      step="any"
                      min={i ? -180 : -90}
                      max={i ? 180 : 90}
                      defaultValue={p[x]}
                    />
                  </label>
                ))}
              </div>
            </details>
          </>
        )}
        {error && <p role="alert">{error}</p>}
        <button className="primary" disabled={busy}>
          {profile ? "Save preferences" : login ? "Sign in" : "Create account"}
        </button>
        {!profile && (
          <Link to={login ? "/signup" : "/login"}>
            {login ? "Create an account" : "Already registered? Sign in"}
          </Link>
        )}
      </form>
      {profile && (
        <section className="form">
          <h3>Connect another assistant</h3>
          <p>
            Use Streamable HTTP at{" "}
            <code>
              {import.meta.env.VITE_API_BASE_URL ||
                (location.port === "5173"
                  ? "http://127.0.0.1:8000"
                  : location.origin)}
              /mcp
            </code>{" "}
            with Bearer authentication. Private token · expires in one hour.
            Only share with a trusted client.
          </p>
          <button onClick={async () => show((await act("/token", {}))?.token)}>
            Create access token
          </button>
          {token && (
            <>
              <input
                readOnly
                autoComplete="off"
                type="password"
                value={token}
                aria-label="Bearer token"
              />
              <button
                onClick={() =>
                  !navigator.clipboard
                    ? notify("Clipboard unavailable")
                    : navigator.clipboard.writeText(token).then(
                        () => notify("Copied"),
                        () => notify("Clipboard unavailable"),
                      )
                }
              >
                Copy securely
              </button>
            </>
          )}
        </section>
      )}
    </div>
  );
}
