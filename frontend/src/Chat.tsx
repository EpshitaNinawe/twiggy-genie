import { useRef, useState, useEffect, type FormEvent } from "react";
import {
  ArrowUp,
  ArrowUpRight,
  Mic,
  Plus,
  Sparkles,
  Volume2,
  VolumeX,
  Square,
  Check,
  LoaderCircle,
  TriangleAlert,
} from "lucide-react";
import { base, refresh, human, notify, type Food } from "./api";
import { Photo, Card, Summary } from "./common";
const starters = [
  ["Something spicy", "Spicy food under ₹300", 2],
  ["Quick bites", "Snacks within 30 minutes", 3],
  ["Sweet treats", "Find me a dessert", 5],
] as const;
function Choices({ event: e, group }: { event: any; group: string }) {
  const data: Food[] = e.data;
  return (
    <>
      <p>
        {e.meal} picks {e.weather && " · " + e.weather + " · Open-Meteo"}
      </p>
      <div className="cards">
        {data.map((d, i) => (
          <Card
            d={d}
            group={group}
            limits={e.limits}
            key={d.dish_id}
            badge={
              i === 0
                ? "Top match"
                : d.price === Math.min(...data.map((x) => x.price))
                  ? "Lowest price"
                  : d.eta === Math.min(...data.map((x) => x.eta))
                    ? "Fastest"
                    : d.restaurant_rating ===
                        Math.max(...data.map((x) => x.restaurant_rating))
                      ? "Top rating"
                      : ""
            }
          />
        ))}
      </div>
    </>
  );
}
export function Chat({ user }: { user: any }) {
  const [messages, update] = useState<any[]>([]),
    [text, write] = useState(""),
    [busy, wait] = useState(false),
    [talk, speak] = useState(false),
    [record, listen] = useState(false),
    [lang, setLang] = useState("en-IN");
  const mic = useRef<any>(null),
    controller = useRef<AbortController | null>(null),
    end = useRef<HTMLDivElement>(null);
  useEffect(() => {
    if (messages.length) end.current?.scrollIntoView?.({ block: "nearest" });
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
    rec.onresult = (e: any) => write(e.results[0][0].transcript);
    rec.onerror = () =>
      notify("Microphone unavailable. Check permissions or type your message.");
    rec.onend = () => listen(false);
    try {
      rec.start();
      listen(true);
    } catch {
      notify("Could not start microphone");
    }
  }
  async function send(message: string, reset = false) {
    if (busy || !message.trim()) return;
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
        body: JSON.stringify({ message, reset }),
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
            else answer.tools[answer.tools.length - 1] = e;
          } else if (e.type === "end") answer.provider = e.provider;
          else answer.events.push(e);
          update([...history, { ...answer }]);
        }
      }
      if (talk && answer.text && window.speechSynthesis) {
        const a = new SpeechSynthesisUtterance(answer.text);
        a.lang = lang;
        window.speechSynthesis.speak(a);
      }
      if (reset) update([]);
    } catch {
      answer.text =
        "Chat interrupted. Check your cart and orders before trying again.";
      update([...history, { ...answer }]);
    } finally {
      clearTimeout(timer);
      wait(false);
      refresh();
    }
  }
  return (
    <div className="chat">
      <div className="row justify-between">
        <h2 className="row">
          <span className="genie">
            <Sparkles size={19} />
          </span>
          Genie
        </h2>
        <button disabled={busy} onClick={() => send("new chat", true)}>
          <Plus size={16} />
          New chat
        </button>
      </div>
      <div className="thread" aria-live="polite">
        {!messages.length ? (
          <div className="intro">
            <span className="eyebrow">Hello, {user.name.split(" ")[0]}!</span>
            <h1>
              What are you <em>craving?</em>
            </h1>
            <p>Give me a dish, a budget or just a mood.</p>
            <div className="cards suggestions">
              {starters.map(([title, q, i]) => (
                <button key={title} onClick={() => send(q)}>
                  <Photo i={i} />
                  <b>
                    {title} <ArrowUpRight size={17} />
                  </b>
                  <small>{q}</small>
                </button>
              ))}
            </div>
            <div className="row flex-wrap mt-4">
              {[
                "My usual meal",
                "Jain lunch",
                "Compare biryanis",
                "Quick dinner for two",
              ].map((x) => (
                <button className="chip" key={x} onClick={() => send(x)}>
                  {x}
                </button>
              ))}
            </div>
          </div>
        ) : (
          messages.map((m, i) =>
            m.user ? (
              <div key={i} className="bubble">
                {m.user}
              </div>
            ) : (
              <div className="answer" key={i}>
                {m.tools.map((t: any, j: number) => (
                  <small className="row trace" key={j}>
                    {t.status === "running" ? (
                      <LoaderCircle className="animate-spin" />
                    ) : t.status === "done" ? (
                      <Check />
                    ) : (
                      <TriangleAlert />
                    )}
                    {human(t.name)} · {t.status}
                  </small>
                ))}
                {m.events.map((e: any, j: number) => (
                  <div key={j}>
                    {e.type === "choices" ? (
                      <Choices event={e} group="" />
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
                      <Summary data={e.data} />
                    ) : null}
                  </div>
                ))}
                <p>{m.text || (busy && "Checking…")}</p>
                {i === messages.length - 1 &&
                  !busy &&
                  m.events.some((e: any) =>
                    ["preview", "warning"].includes(e.type),
                  ) && (
                    <div className="row">
                      <button
                        className="primary"
                        onClick={() => send("confirm")}
                      >
                        Confirm order
                      </button>
                      <button onClick={() => send("reject")}>Reject</button>
                    </div>
                  )}
                {m.provider && (
                  <small>
                    {m.provider === "gemini"
                      ? "Gemini · verified tool data"
                      : m.provider === "command"
                        ? "Direct command"
                        : "Local rules · Gemini inactive"}
                  </small>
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
        <input
          aria-label="Message Genie"
          maxLength={300}
          placeholder={
            record ? "Listening…" : "Ask Genie for anything delicious…"
          }
          value={text}
          onChange={(e) => write(e.target.value)}
        />
        <div className="row justify-between">
          <div className="row">
            <button
              type="button"
              aria-label="Voice input"
              onClick={voice}
              className={record ? "warn animate-pulse" : ""}
            >
              <Mic size={19} />
            </button>
            <select
              aria-label="Voice language"
              value={lang}
              onChange={(e) => setLang(e.target.value)}
            >
              <option value="en-IN">EN</option>
              <option value="hi-IN">हिंदी</option>
            </select>
            <button
              type="button"
              aria-label="Speak responses"
              aria-pressed={talk}
              onClick={() => {
                if (!window.speechSynthesis)
                  return notify("Speech unavailable");
                window.speechSynthesis.cancel();
                speak(!talk);
              }}
            >
              {talk ? <Volume2 size={19} /> : <VolumeX size={19} />}
            </button>
          </div>
          {busy ? (
            <button
              type="button"
              aria-label="Stop"
              onClick={() => controller.current?.abort()}
            >
              <Square size={20} />
            </button>
          ) : (
            <button
              aria-label="Send"
              className="primary"
              disabled={!text.trim()}
            >
              <ArrowUp />
            </button>
          )}
        </div>
      </form>
      <footer>
        Genie uses your preferences · Review every order before confirming
      </footer>
    </div>
  );
}
