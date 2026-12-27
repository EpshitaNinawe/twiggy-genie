import {
  useRef,
  useState,
  useEffect,
  useLayoutEffect,
  type FormEvent,
} from "react";
import {
  ArrowUp,
  ArrowUpRight,
  Mic,
  Plus,
  SlidersHorizontal,
  Volume2,
  VolumeX,
  Square,
  Check,
  LoaderCircle,
  TriangleAlert,
} from "lucide-react";
import { Link } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import { api, base, refresh, human, notify, type Food } from "./api";
import { HistoryButton, archived, type Transcript } from "./History";
import { date } from "./api";
import { Mascot, Photo, Card, Summary } from "./common";
const starters = [
  ["Something spicy", "Spicy food under ₹300", "kadai-paneer"],
  ["Quick bites", "Snacks within 30 minutes", "pani-puri"],
  ["Sweet treats", "Find me a dessert", "gulab-jamun"],
] as const;
function Choices({ event: e, group }: { event: any; group: string }) {
  const data: Food[] = e.data;
  const cards = useRef<HTMLDivElement>(null);
  const [selected, select] = useState(0);
  const budget = e.criteria?.budget;
  const best = (get: (d: Food) => number, dish: Food) =>
    data.length > 1 && data.every((d) => d === dish || get(dish) < get(d));
  return (
    <>
      <p>
        <strong>
          {e.heading}
          {budget != null && " · ≤ ₹" + budget}
        </strong>{" "}
        {e.weather && " · " + e.weather + " · Open-Meteo"}
      </p>
      {data.length > 1 && (
        <div className="pickNav" aria-label="Recommendation pages">
          {data.map((d, i) => (
            <button
              key={d.dish_id}
              aria-pressed={selected === i}
              aria-label={"Show " + d.name}
              onClick={() => {
                const list = cards.current;
                if (list) list.scrollLeft = i * (list.clientWidth + 9);
              }}
            >
              {i + 1}
            </button>
          ))}
          <small>Swipe or choose a dish</small>
        </div>
      )}
      <div
        className="cards"
        ref={cards}
        onScroll={(e) => {
          const list = e.currentTarget;
          select(Math.round(list.scrollLeft / (list.clientWidth + 9)));
        }}
      >
        {data.map((d, i) => (
          <Card
            d={d}
            group={group}
            limits={e.limits}
            swap={e.replace_id}
            key={d.dish_id}
            criteria={e.criteria}
            badge={
              i === 0 &&
              (!e.criteria?.sort || e.criteria.sort === "best") &&
              best((x) => -(x.score ?? 0), d)
                ? "Top match"
                : best((x) => x.price, d)
                  ? "Lowest price"
                  : best((x) => x.eta, d)
                    ? "Fastest"
                    : best((x) => -x.restaurant_rating, d)
                      ? "Top rating"
                      : ""
            }
          />
        ))}
      </div>
    </>
  );
}
function Discover({ send }: { send: (m: string) => void }) {
  const q = useQuery({
    queryKey: ["discovery"],
    queryFn: () => api("/restaurants/search", { limit: 3, context: true }),
  });
  return (
    <>
      <div className="row flex-wrap mt-4">
        {[
          "Fast delivery",
          "Top rated",
          "Under ₹250",
          "Main and dessert",
          "Jain lunch",
          "Compare biryanis",
          "Dinner for two",
          "My usual meal",
        ].map((x) => (
          <button key={x} className="chip" onClick={() => send(x)}>
            {x}
          </button>
        ))}
      </div>
      <div className="nearby">
        <div className="row justify-between">
          <h3>Open near you</h3>
          <Link to="/browse">See all →</Link>
        </div>
        {q.isLoading ? (
          "Checking opening hours…"
        ) : q.error ? (
          <button onClick={() => q.refetch()}>Retry</button>
        ) : q.data?.restaurants.length ? (
          <div className="localList">
            {q.data.restaurants.map((r: any) => (
              <Link key={r.restaurant_id} to={"/menu/" + r.restaurant_id}>
                <span>{r.name}</span>
                <small>
                  ★ {r.rating} · {r.matches[0].eta} min
                </small>
              </Link>
            ))}
          </div>
        ) : (
          <p>No open matches right now.</p>
        )}
        <div className="row flex-wrap mt-4">
          <Link to="/favorites">My saved food</Link>
          <Link to="/orders">Recent orders</Link>
        </div>
      </div>
    </>
  );
}
export function Trace({ m }: { m: any }) {
  const meta = m.meta;
  const status =
    meta?.provider === "gemini"
      ? "Gemini · " +
        (meta.interpretation === "enriched"
          ? "added filters"
          : meta.interpretation === "action_matched"
            ? "intent checked"
            : meta.interpretation === "ambiguous_quantity"
              ? "quantity unclear"
              : "local rules applied")
      : meta?.provider === "interrupted"
        ? "Interrupted"
        : meta?.provider === "command"
          ? "Direct command"
          : meta?.provider === "local-fallback"
            ? "Local fallback · Gemini " + human(meta.provider_error)
            : meta
              ? "Local rules · Gemini " + human(meta.routing)
              : "Working…";
  return (
    <details className="routing">
      <summary>
        {status} · {m.tools.length} tool{" "}
        {m.tools.length === 1 ? "call" : "calls"}
      </summary>
      <p>Application safety checks apply to every order.</p>
      {meta?.comparison_fallback && (
        <p>Local comparison used after a streaming error.</p>
      )}
      {m.tools.map((t: any) => (
        <div className="trace" key={t.call_id}>
          {t.status === "running" ? (
            <LoaderCircle className="animate-spin" />
          ) : t.status === "done" ? (
            <Check />
          ) : (
            <TriangleAlert />
          )}
          <span>
            {human(t.name)} · {t.status}
          </span>
          <small>
            {t.operation} {t.ms != null ? t.ms + " ms" : ""} {human(t.code)}
          </small>
        </div>
      ))}
      {m.events
        .filter((e: any) => e.type === "intent")
        .map((e: any, i: number) => (
          <p key={i}>
            {e.action} · {e.language} {e.scope && "· " + e.scope + " budget"}
          </p>
        ))}
    </details>
  );
}
function Chips({ e, edit }: { e: any; edit: (msg: string) => void }) {
  const list = [
    ...(e.tags || []).filter(
      (t: string) => t !== "dessert" || !e.tags.includes("sweet"),
    ),
    e.dish_name,
    e.restaurant_name,
    e.diet,
    e.cuisine,
    ...(e.allergens || []).map((a: string) => "No " + a),
    ...(e.exclude || []).map((a: string) => "Exclude " + a),
    e.budget != null ? "≤ ₹" + e.budget : "",
    e.max_price != null ? "Each ≤ ₹" + e.max_price : "",
    e.min_price ? "From ₹" + e.min_price : "",
    e.target_price ? "Around ₹" + e.target_price : "",
    e.max_eta && "≤ " + e.max_eta + " min",
    e.min_spice && "Heat ≥ " + e.min_spice,
    e.max_spice != null ? "Heat ≤ " + e.max_spice : "",
    e.quantity && "× " + e.quantity,
  ].filter(Boolean);
  return list.length ? (
    <div className="picks">
      {list.map((x: string, i: number) => (
        <span key={i}>{human(x)}</span>
      ))}
      <button
        aria-label="Refine search"
        onClick={() => edit(e.dish_name || e.tags?.[0] || "")}
      >
        <SlidersHorizontal size={15} /> Refine
      </button>
    </div>
  ) : null;
}
export function Chat({
  user,
  cartVersion,
}: {
  user: any;
  cartVersion?: number;
}) {
  const [messages, update] = useState<any[]>([]),
    [text, write] = useState(""),
    [busy, wait] = useState(false),
    [talk, speak] = useState(false),
    [record, listen] = useState(false),
    [reply, prefer] = useState("auto"),
    [lang, setLang] = useState("en-IN");
  const [saved, setSaved] = useState<{
    id: string | null;
    version: number;
    before: number | null;
  }>({ id: null, version: 0, before: null });
  const [restoring, restore] = useState(!!user.profile);
  const [older, fetchOlder] = useState(false);
  const scrollPosition = useRef<number | null>(null);
  function load(chat: Transcript | null) {
    window.speechSynthesis?.cancel();
    setSaved({
      id: chat?.id ?? null,
      version: chat?.version ?? 0,
      before: chat?.before ?? null,
    });
    write("");
    update(chat ? archived(chat) : []);
  }
  useEffect(() => {
    if (!user.profile) return;
    let ignore = false;
    api("/chats/current")
      .then((chat) => {
        if (!ignore && chat) load(chat);
      })
      .catch(() => {
        if (!ignore)
          notify("Couldn’t restore this chat. Open History to retry.");
      })
      .finally(() => {
        if (!ignore) restore(false);
      });
    return () => {
      ignore = true;
    };
  }, []);
  async function earlier() {
    if (!saved.id || !saved.before || older) return;
    fetchOlder(true);
    try {
      const page: Transcript = await api(
        "/chats/" + saved.id + "?before=" + saved.before,
      );
      const thread = end.current?.parentElement;
      if (thread)
        scrollPosition.current = thread.scrollHeight - thread.scrollTop;
      setSaved({ ...saved, before: page.before });
      update((prev) => [...archived(page), ...prev]);
    } catch {
      notify("Couldn’t load earlier messages. Try again.");
    } finally {
      fetchOlder(false);
    }
  }
  const active = messages.at(-1)?.events?.find((e: any) => e.preview_ref);
  const receipt = messages
    .flatMap((m) => m.events || [])
    .reverse()
    .find((e: any) => e.type === "preview")?.data;
  const [expired, setExpired] = useState(false);
  useEffect(() => {
    setExpired(false);
    if (!active || !receipt?.expires) return;
    const timer = setTimeout(
      () => setExpired(true),
      Math.max(0, receipt.expires * 1000 - Date.now()),
    );
    return () => clearTimeout(timer);
  }, [active, receipt]);
  const outdated =
    expired ||
    (cartVersion != null &&
      receipt?.version != null &&
      receipt.version !== cartVersion);
  const field = useRef<HTMLTextAreaElement>(null),
    audioEnabled = useRef(false);
  const mic = useRef<any>(null),
    controller = useRef<AbortController | null>(null),
    end = useRef<HTMLDivElement>(null);
  useLayoutEffect(() => {
    const el = field.current;
    if (!el) return;
    function fit() {
      if (!el) return;
      el.style.height = "auto";
      el.style.height = el.scrollHeight + "px";
    }
    fit();
    window.addEventListener("resize", fit);
    return () => window.removeEventListener("resize", fit);
  }, [text]);
  useEffect(() => {
    const thread = end.current?.parentElement;
    if (!thread || !messages.length) return;
    if (scrollPosition.current !== null) {
      thread.scrollTop = thread.scrollHeight - scrollPosition.current;
      scrollPosition.current = null;
      return;
    }

    if (messages.at(-1)?.events?.some((e: any) => e.type === "choices")) {
      const last = Array.from(
        thread.querySelectorAll<HTMLElement>(".bubble"),
      ).at(-1);
      if (last) thread.scrollTop = last.offsetTop - 8;
    } else end.current?.scrollIntoView?.({ block: "nearest" });
  }, [messages]);
  useEffect(
    () => () => {
      controller.current?.abort();
      mic.current?.stop();
      window.speechSynthesis?.cancel();
    },
    [],
  );
  function voice() {
    if (record) {
      mic.current?.stop();
      return;
    }
    const w = window as any,
      Speech = w.SpeechRecognition || w.webkitSpeechRecognition;
    if (!Speech)
      return notify(
        "Voice input is unavailable in this browser. Type your request instead.",
      );
    const rec = (mic.current = new Speech());
    rec.lang = lang;
    rec.onresult = (e: any) => {
      write((old) =>
        [old.trimEnd(), e.results[0][0].transcript]
          .filter(Boolean)
          .join(" ")
          .slice(0, 300),
      );
      field.current?.focus();
    };
    rec.onerror = () => {
      listen(false);
      notify("Microphone unavailable. Check permissions or type your message.");
    };
    rec.onend = () => listen(false);
    try {
      rec.start();
      listen(true);
    } catch {
      notify("Could not start microphone");
    }
  }
  async function send(message: string, reset = false) {
    if (busy || record || restoring || older || !message.trim()) return;
    wait(true);
    write("");
    const answer: any = { text: "", events: [], tools: [] };
    const history = reset ? [] : [...messages, { user: message }];
    update([...history, answer]);
    controller.current = new AbortController();
    const timer = setTimeout(() => controller.current?.abort(), 45000);
    try {
      const response = await fetch(base + "/chat", {
        credentials: "include",
        method: "POST",
        headers: { "Content-Type": "application/json", "X-Twiggy": "1" },
        body: JSON.stringify({
          message,
          reset,
          language: reply,
          chat_id: saved.id,
          chat_version: saved.version,
          preview_ref: outdated ? undefined : active?.preview_ref,
        }),
        signal: controller.current.signal,
      });
      if (!response.ok || !response.body) throw Error();
      const reader = response.body
        .pipeThrough(new TextDecoderStream())
        .getReader();
      let buffer = "";
      while (true) {
        const { done, value } = await reader.read();
        if (done) break;
        buffer += value;
        const lines = buffer.split("\n");
        buffer = lines.pop() || "";
        for (const line of lines) {
          if (!line) continue;
          const e = JSON.parse(line);
          if (e.type === "text") answer.text += e.text;
          else if (e.type === "tool") {
            if (e.status === "running") answer.tools.push(e);
            else
              answer.tools = answer.tools.map((t: any) =>
                t.call_id === e.call_id ? e : t,
              );
          } else if (e.type === "end") answer.meta = e;
          else answer.events.push(e);
          update([...history, { ...answer }]);
        }
      }
      if (!answer.meta) throw Error("incomplete");
      if (answer.meta.success && reset) load(null);
      else if (answer.meta.chat_id)
        setSaved({
          ...saved,
          id: answer.meta.chat_id,
          version: answer.meta.chat_version,
        });
      if (audioEnabled.current && answer.text && window.speechSynthesis) {
        const a = new SpeechSynthesisUtterance(answer.text);
        a.lang = answer.meta?.language === "hi" ? "hi-IN" : "en-IN";
        window.speechSynthesis.speak(a);
      }
    } catch {
      if (
        answer.events.some((e: any) =>
          ["CHAT_CHANGED", "CHAT_NOT_FOUND"].includes(e.code),
        )
      ) {
        notify(
          "Chat changed in another tab. Reopen it from History or start a new chat.",
        );
        update(messages);
        write(message);
        return;
      }
      answer.tools = answer.tools.map((t: any) =>
        t.status === "running" ? { ...t, status: "interrupted" } : t,
      );
      answer.meta = { provider: "interrupted" };
      answer.text =
        "Chat interrupted. Check your cart and orders before trying again.";
      update([...history, { ...answer }]);
    } finally {
      clearTimeout(timer);
      wait(false);
      refresh();
    }
  }
  if (restoring) return <p role="status">Opening Genie…</p>;
  return (
    <div className="chat">
      <div className="row justify-between">
        <h2 className="row">
          <Mascot busy={busy} />
          Genie
        </h2>
        <div className="row chatActions">
          <HistoryButton
            current={saved.id}
            disabled={busy || record || older}
            load={load}
          />
          <button
            disabled={busy || record || older}
            onClick={() => send("new chat", true)}
          >
            <Plus size={16} />
            New chat
          </button>
        </div>
      </div>
      <div className="thread" aria-live="polite">
        {saved.before && (
          <button className="chip" disabled={older || busy} onClick={earlier}>
            {older ? "Loading…" : "Earlier messages"}
          </button>
        )}
        {!messages.length ? (
          <div className="intro">
            <span className="eyebrow">Hello, {user.name.split(" ")[0]}!</span>
            <h1>
              What are you <em>craving?</em>
            </h1>
            <p>
              Ask in English, हिंदी or Hinglish. I’ll check what’s open in{" "}
              {user.profile?.city}.
            </p>
            <div className="cards suggestions">
              {starters.map(([title, q, i]) => (
                <button key={title} onClick={() => send(q)}>
                  <Photo i={"/dishes/" + i + ".webp"} />
                  <b>
                    {title} <ArrowUpRight size={17} />
                  </b>
                  <small>{q}</small>
                </button>
              ))}
            </div>
            {user.profile && <Discover send={(x) => send(x)} />}
          </div>
        ) : (
          messages.map((m, i) =>
            m.user ? (
              <div key={i} className="bubble" dir="auto">
                {m.user}
              </div>
            ) : (
              <div className="answer" key={i}>
                {m.archived && (
                  <div className="savedReply">
                    <small>Saved · {date(m.created)}</small>
                    {m.notes.map((note: string, k: number) => (
                      <div key={k}>{note}</div>
                    ))}
                  </div>
                )}
                {m.tools.some((t: any) => t.status === "running") && (
                  <small className="row">
                    <LoaderCircle className="animate-spin" size={14} />
                    {human(m.tools.at(-1).name)}…
                  </small>
                )}
                {m.events.map((e: any, j: number) => (
                  <div key={j}>
                    {e.type === "intent" ? (
                      <Chips
                        e={e}
                        edit={(x) => {
                          write(x + " ");
                          field.current?.focus();
                        }}
                      />
                    ) : e.type === "choices" ? (
                      <Choices event={e} group="" />
                    ) : e.type === "comparison" ? (
                      <div className="comparison">
                        {e.data.map((d: Food, i: number) => (
                          <section key={d.dish_id}>
                            <b>
                              {i + 1}. {d.name}
                            </b>
                            <p>
                              ₹{d.price} · ★ {d.restaurant_rating} · {d.eta} min
                            </p>
                            <small>
                              {d.veg_type} · Heat {d.spice_level}/5 · Allergens{" "}
                              {d.allergens?.join(", ") ||
                                (d.allergens ? "none listed" : "unknown")}
                            </small>
                          </section>
                        ))}
                      </div>
                    ) : e.type === "error" ? (
                      <p role="alert">{human(e.code)}</p>
                    ) : e.type === "warning" ? (
                      <p className="warn">Second confirmation for ₹{e.total}</p>
                    ) : e.type === "meals" ? (
                      e.data.map((meal: any, k: number) => (
                        <div key={k}>
                          <h3>
                            {meal.quantity} of each · ₹{meal.total}
                          </h3>
                          <div className="cards">
                            {meal.dishes.map((d: Food) => (
                              <Card
                                d={d}
                                key={d.dish_id}
                                limits={{
                                  ...e.limits,
                                  quantity: meal.quantity,
                                }}
                              />
                            ))}
                          </div>
                        </div>
                      ))
                    ) : e.data?.items ? (
                      <Summary
                        data={e.data}
                        historical={i !== messages.length - 1 || outdated}
                      />
                    ) : null}
                  </div>
                ))}
                <p>
                  {m.text ||
                    (busy &&
                      i === messages.length - 1 &&
                      "Reading your request…")}
                </p>
                {i === messages.length - 1 &&
                  !busy &&
                  m.events.some((e: any) =>
                    ["preview", "warning"].includes(e.type),
                  ) &&
                  (outdated ? (
                    <p className="warn">
                      Preview expired or cart changed. Request a new preview.
                    </p>
                  ) : (
                    <div className="row flex-wrap">
                      <button
                        className="primary"
                        onClick={() => send("confirm")}
                      >
                        {active?.type === "warning"
                          ? "Confirm again"
                          : "Confirm order"}
                      </button>
                      <button onClick={() => send("reject")}>Reject</button>
                    </div>
                  ))}
                {(m.meta || m.tools.length > 0) && <Trace m={m} />}
                {m.events.some(
                  (e: any) => e.type === "choices" && e.data.length > 1,
                ) &&
                  i === messages.length - 1 &&
                  !busy && (
                    <button
                      className="chip"
                      onClick={() => send("Compare these")}
                    >
                      Compare options
                    </button>
                  )}
              </div>
            ),
          )
        )}
        <div ref={end} />
      </div>
      <form
        className="composer"
        onSubmit={(e: FormEvent) => {
          e.preventDefault();
          send(text);
        }}
      >
        <textarea
          ref={field}
          rows={1}
          aria-label="Message Genie"
          maxLength={300}
          placeholder={record ? "Listening…" : "Ask Genie for a dish or meal…"}
          value={text}
          onChange={(e) => write(e.target.value)}
          onKeyDown={(e) => {
            if (
              e.key === "Enter" &&
              !e.shiftKey &&
              !e.nativeEvent.isComposing &&
              !matchMedia("(pointer: coarse)").matches
            ) {
              e.preventDefault();
              if (!busy && !record) send(text);
            }
          }}
        />
        <div className="composerTools">
          <button
            type="button"
            aria-label="Voice input"
            aria-pressed={record}
            title={record ? "Stop listening" : "Dictate a message"}
            disabled={busy}
            onClick={voice}
          >
            {record ? <Square fill="currentColor" /> : <Mic />}
          </button>
          <select
            aria-label="Voice language"
            title="Voice language"
            value={lang}
            disabled={record}
            onChange={(e) => setLang(e.target.value)}
          >
            <option value="en-IN">EN</option>
            <option lang="hi" value="hi-IN">
              हिंदी
            </option>
          </select>
          <select
            aria-label="Response language"
            title="Response language"
            value={reply}
            onChange={(e) => prefer(e.target.value)}
          >
            <option value="auto">Auto reply</option>
            <option value="en">English</option>
            <option lang="hi" value="hi">
              हिंदी
            </option>
            <option value="hinglish">Hinglish</option>
          </select>
          <button
            type="button"
            aria-label="Speak responses"
            title="Read replies aloud"
            aria-pressed={talk}
            onClick={() => {
              if (!window.speechSynthesis) return notify("Speech unavailable");
              window.speechSynthesis.cancel();
              audioEnabled.current = !talk;
              speak(!talk);
            }}
          >
            {talk ? <Volume2 /> : <VolumeX />}
          </button>
          <button
            className="dispatch"
            type={busy ? "button" : "submit"}
            aria-label={busy ? "Stop" : "Send"}
            disabled={!busy && (!text.trim() || record || older)}
            onClick={busy ? () => controller.current?.abort() : undefined}
          >
            {busy ? <Square fill="currentColor" /> : <ArrowUp />}
          </button>
        </div>
      </form>
      <footer>
        {user.profile?.diet} ·{" "}
        {user.profile?.allergens?.length
          ? "Excluding " + user.profile.allergens.join(", ") + " · "
          : ""}
        Review every order before confirming
      </footer>
    </div>
  );
}
