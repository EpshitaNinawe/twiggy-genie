import { lazy, Suspense, useEffect, useState, useRef } from "react";
import { createRoot } from "react-dom/client";
import {
  BrowserRouter,
  Routes,
  Route,
  Link,
  NavLink,
  Navigate,
  useLocation,
  useNavigate,
} from "react-router-dom";
import { QueryClientProvider } from "@tanstack/react-query";
import {
  Sparkles,
  Compass,
  Heart,
  UsersRound,
  ReceiptText,
  Settings2,
  LogOut,
  MapPin,
  ChevronDown,
  ShoppingBag,
  Menu as MenuIcon,
  X,
  CalendarClock,
  ChartColumn,
} from "lucide-react";
import {
  base,
  api,
  client,
  notify,
  refresh,
  useData,
  human,
  date,
} from "./api";
import { Brand, Basket, Summary, Load } from "./common";
import { Welcome, Account } from "./Welcome";
import { Chat } from "./Chat";
import { Browse, Orders, Menu, Saved, Groups, Schedule } from "./Pages";
import "@fontsource-variable/plus-jakarta-sans";
import "./style.css";
const Dashboard = lazy(() => import("./Dashboard"));
const links = [
  ["/chat", "Ask Genie", Sparkles],
  ["/browse", "Explore", Compass],
  ["/orders", "Orders", ReceiptText],
  ["/favorites", "Favourites", Heart],
  ["/groups", "Group order", UsersRound],
  ["/schedule", "Schedule", CalendarClock],
  ["/profile", "Preferences", Settings2],
];
function Toast() {
  const [text, set] = useState("");
  useEffect(() => {
    let id: number;
    function notice(e: any) {
      set(e.detail);
      clearTimeout(id);
      id = window.setTimeout(() => set(""), 4500);
    }
    window.addEventListener("notice", notice);
    return () => window.removeEventListener("notice", notice);
  }, []);
  return text ? (
    <div role="status" className="toast" onClick={() => set("")}>
      {text}
    </div>
  ) : null;
}
function Shell({ user }: { user: any }) {
  const nav = useNavigate(),
    { pathname } = useLocation();
  const [drawer, open] = useState(""),
    [selected, choose] = useState(""),
    [preview, review] = useState<any>(null),
    [busy, wait] = useState(false);
  const dialog = useRef<HTMLDialogElement>(null);
  const group =
    ["/groups", "/browse", "/cart"].includes(pathname) ||
    pathname.startsWith("/menu/")
      ? selected
      : "";
  const suffix = group ? "?group=" + group : "";
  const cart = useData("/cart" + suffix),
    orders = useData("/orders"),
    jobs = useData("/schedules");
  const latest = orders.data?.[0];
  const ready = jobs.data?.find(
    (j: any) =>
      j.result?.expires * 1000 > Date.now() && j.version === cart.data?.version,
  );
  useEffect(() => {
    const source = new EventSource(base + "/events" + suffix, {
      withCredentials: true,
    });
    source.onmessage = () => {
      refresh();
    };
    source.onerror = () => {
      client.invalidateQueries({ queryKey: ["/me"] });
    };
    return () => source.close();
  }, [suffix]);
  useEffect(() => {
    open("");
  }, [pathname]);
  useEffect(() => {
    if (preview) dialog.current?.showModal();
    else dialog.current?.close();
  }, [preview]);
  async function checkout() {
    if (busy) return;
    wait(true);
    try {
      review(await api("/orders/preview" + suffix, {}));
    } catch (e) {
      notify((e as Error).message);
    } finally {
      wait(false);
    }
  }
  async function decide(yes: boolean) {
    wait(true);
    try {
      const out = await api("/orders" + (yes ? "" : "/reject"), {
        confirmation_id: preview.confirmation_id,
        challenge: preview.challenge,
      });
      if (out.challenge) {
        review({ ...preview, challenge: out.challenge });
        return;
      }
      if (!out.ok) throw Error(human(out.code));
      review(null);
      if (yes) {
        nav("/orders");
        notify("Order placed");
      }
      refresh();
    } catch (e) {
      review(null);
      notify((e as Error).message);
      refresh();
    } finally {
      wait(false);
    }
  }
  const basket = (
    <Load query={cart}>
      {cart.data && (
        <Basket cart={cart.data} group={suffix} checkout={checkout} />
      )}
    </Load>
  );
  return (
    <>
      <header>
        <div className="row">
          <button
            className="mobile"
            aria-label="Navigation"
            onClick={() => open("nav")}
          >
            <MenuIcon />
          </button>
          <Brand />
        </div>
        <Link className="row location" to="/profile">
          <MapPin size={18} />
          {user.profile.city}
          <ChevronDown size={16} />
        </Link>
        <div className="row">
          <button
            className="mobile"
            aria-label="Open cart"
            onClick={() => open("cart")}
          >
            <ShoppingBag size={21} />
            {cart.data?.items.length}
          </button>
          <Link className="avatar" to="/profile">
            {user.name.slice(0, 1).toUpperCase()}
          </Link>
        </div>
      </header>
      <div className="layout">
        {drawer && (
          <button
            className="backdrop"
            aria-label="Close panel"
            onClick={() => open("")}
          />
        )}
        <nav className={drawer === "nav" ? "visible" : ""}>
          <small>MENU</small>
          {[
            ...links,
            ...(user.role === "admin"
              ? [["/dashboard", "Dashboard", ChartColumn]]
              : []),
          ].map(([path, title, Icon]: any) => (
            <NavLink key={path} to={path} onClick={() => open("")}>
              <Icon size={19} />
              {title}
            </NavLink>
          ))}
          <div className="mt-auto">
            <p>
              {user.profile.diet} ·{" "}
              {user.profile.budget != null
                ? "₹" + user.profile.budget
                : "No cap"}
            </p>
            <button
              onClick={async () => {
                try {
                  await api("/logout", {});
                  client.clear();
                  nav("/login");
                } catch {
                  notify("Sign out failed");
                }
              }}
            >
              <LogOut size={17} />
              Sign out
            </button>
          </div>
        </nav>
        <main className="workspace">
          {group && (
            <Link className="status" to="/groups">
              Shopping for your group · manage
            </Link>
          )}
          {latest && (
            <Link to="/orders" className="status">
              {latest.items[0].restaurant} · {human(latest.status)}
            </Link>
          )}
          {ready && (
            <button className="status" onClick={() => review(ready.result)}>
              Your scheduled preview is ready
            </button>
          )}
          <Routes>
            <Route path="/chat" element={<Chat user={user} />} />
            <Route path="/browse" element={<Browse group={suffix} />} />
            <Route path="/menu/:rid" element={<Menu group={suffix} />} />
            <Route path="/orders" element={<Orders />} />
            <Route path="/cart" element={basket} />
            <Route
              path="/profile"
              element={<Account mode="profile" user={user} />}
            />
            <Route path="/favorites" element={<Saved />} />
            <Route
              path="/groups"
              element={
                <Groups group={selected} choose={choose} cart={cart.data} />
              }
            />
            <Route path="/schedule" element={<Schedule review={review} />} />
            <Route
              path="/dashboard"
              element={
                <Suspense fallback="Loading…">
                  <Dashboard />
                </Suspense>
              }
            />
            <Route
              path="*"
              element={
                <>
                  <h2>Page not found</h2>
                  <Link to="/chat">Back to Genie</Link>
                </>
              }
            />
          </Routes>
        </main>
        <aside className={drawer === "cart" ? "visible" : ""}>
          <button
            aria-label="Close cart"
            className="mobile"
            onClick={() => open("")}
          >
            <X />
          </button>
          {pathname != "/cart" && basket}
        </aside>
      </div>
      <dialog
        ref={dialog}
        onCancel={(e) => {
          e.preventDefault();
          if (!busy) decide(false);
        }}
      >
        {preview && (
          <>
            <h2>{preview.challenge ? "Confirm again" : "Review order"}</h2>
            <Summary data={preview} />
            <p>Expires {date(preview.expires)}</p>
            <div className="row">
              <button disabled={busy} onClick={() => decide(false)}>
                Reject
              </button>
              <button
                disabled={busy}
                className="primary"
                onClick={() => decide(true)}
              >
                {preview.challenge
                  ? "Approve ₹" + preview.total
                  : "Confirm order"}
              </button>
            </div>
          </>
        )}
      </dialog>
    </>
  );
}
function App() {
  const { pathname } = useLocation();
  const me = useData("/me");
  if (me.isLoading)
    return <div className="p-8 animate-pulse">Opening Twiggy…</div>;
  if (me.data)
    return ["/login", "/signup", "/"].includes(pathname) ? (
      <Navigate replace to="/chat" />
    ) : (
      <Shell user={me.data} />
    );
  if (me.error && me.error.message !== "invalid token")
    return (
      <div className="form">
        Can't reach Twiggy. <button onClick={() => me.refetch()}>Retry</button>
      </div>
    );
  return (
    <Routes>
      <Route path="/" element={<Welcome />} />
      <Route path="/login" element={<Account mode="login" />} />
      <Route path="/signup" element={<Account mode="signup" />} />
      <Route path="*" element={<Navigate to="/login" replace />} />
    </Routes>
  );
}
if (location.hash.startsWith("#invite=")) {
  sessionStorage.setItem("invite", location.hash.slice(8));
  history.replaceState(null, "", location.pathname);
}
createRoot(document.getElementById("root")!).render(
  <QueryClientProvider client={client}>
    <BrowserRouter>
      <App />
      <Toast />
    </BrowserRouter>
  </QueryClientProvider>,
);
