import { useEffect, useRef, useState } from "react";
import { History, MessageCircle, Search, Trash2, X } from "lucide-react";
import { api, date } from "./api";

type Entry = { id: string; title: string; updated: number; version: number };
export type Transcript = {
  id: string;
  version: number;
  before: number | null;
  turns: { message: string; reply: string; notes: string[]; created: number }[];
};

export function archived(chat: Transcript) {
  return chat.turns.flatMap((t) => [
    { user: t.message },
    {
      archived: true,
      text: t.reply,
      notes: t.notes,
      created: t.created,
      tools: [],
      events: [],
    },
  ]);
}

export function HistoryButton({
  current,
  disabled,
  load,
}: {
  current: string | null;
  disabled: boolean;
  load: (chat: Transcript | null) => void;
}) {
  const panel = useRef<HTMLDialogElement>(null);
  const [open, setOpen] = useState(false);
  const [entries, setEntries] = useState<Entry[]>([]);
  const [query, setQuery] = useState("");
  const [page, setPage] = useState(0);
  const [more, setMore] = useState(false);
  const [working, setWorking] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [deleting, confirm] = useState<Entry | null>(null);
  const [refresh, reload] = useState(0);
  useEffect(() => {
    if (!open) return;
    let stale = false;
    setError("");
    setLoading(true);
    const timer = window.setTimeout(
      async () => {
        try {
          const result = await api(
            "/chats?offset=" + page * 30 + "&q=" + encodeURIComponent(query),
          );
          if (!stale) {
            setEntries(result.chats);
            setMore(result.more);
          }
        } catch {
          if (!stale) setError("Couldn’t load saved chats.");
        } finally {
          if (!stale) setLoading(false);
        }
      },
      query ? 200 : 0,
    );
    return () => {
      stale = true;
      clearTimeout(timer);
    };
  }, [query, page, open, refresh]);
  async function choose(chat: Entry, remove = false) {
    setWorking(true);
    setError("");
    try {
      if (remove) {
        await api("/chats/" + chat.id, undefined, "DELETE");
        if (chat.id === current) load(null);
        confirm(null);
        if (entries.length === 1 && page) setPage(page - 1);
        reload((n) => n + 1);
      } else {
        load(await api("/chats/" + chat.id + "/open", {}));
        panel.current?.close();
      }
    } catch {
      setError("Couldn’t update this chat. Refresh the list and try again.");
    } finally {
      setWorking(false);
    }
  }
  return (
    <>
      <button
        type="button"
        className="showHistory"
        aria-haspopup="dialog"
        aria-label="Chat history"
        title="Chat history"
        disabled={disabled}
        onClick={() => {
          setPage(0);
          setQuery("");
          confirm(null);
          setOpen(true);
          panel.current?.showModal();
        }}
      >
        <History size={17} />
        <span>History</span>
      </button>
      <dialog
        className="chatHistory"
        aria-label="Chat history"
        ref={panel}
        onClose={() => setOpen(false)}
        onCancel={(e) => {
          if (working || deleting) {
            e.preventDefault();
            if (!working) confirm(null);
          }
        }}
      >
        <div className="row justify-between">
          <h2>{deleting ? "Delete chat?" : "Chat history"}</h2>
          <button
            disabled={working}
            aria-label="Close history"
            onClick={() => panel.current?.close()}
          >
            <X size={19} />
          </button>
        </div>
        {error && (
          <p role="alert">
            {error}{" "}
            <button
              onClick={() => {
                confirm(null);
                reload((n) => n + 1);
              }}
            >
              Retry
            </button>
          </p>
        )}
        {deleting ? (
          <>
            <p className="chatTitle">{deleting.title}</p>
            <p>
              This permanently deletes the conversation. Your cart and orders
              stay unchanged.
            </p>
            <div className="row justify-between">
              <button disabled={working} onClick={() => confirm(null)}>
                Keep chat
              </button>
              <button
                disabled={working}
                className="primary"
                onClick={() => choose(deleting, true)}
              >
                Delete chat
              </button>
            </div>
          </>
        ) : (
          <>
            <p>
              Reopen a conversation to continue. Saved prices and availability
              may have changed.
            </p>
            <label className="historySearch">
              <Search size={17} />
              <input
                type="search"
                aria-label="Search chat titles"
                placeholder="Search chat titles"
                maxLength={90}
                disabled={working}
                value={query}
                onChange={(e) => {
                  setPage(0);
                  setQuery(e.target.value);
                }}
              />
            </label>
            <div className="historyList" aria-live="polite">
              {loading ? (
                <p>Loading chats…</p>
              ) : (
                !error &&
                (entries.length === 0 ? (
                  <p>
                    {query
                      ? "No matching chats."
                      : "Your first completed chat will appear here."}
                  </p>
                ) : (
                  entries.map((chat) => (
                    <div className="historyRow" key={chat.id}>
                      <button
                        disabled={working}
                        aria-current={chat.id === current ? "true" : undefined}
                        onClick={() => choose(chat)}
                      >
                        <MessageCircle size={17} />
                        <span className="chatTitle">
                          {chat.title}
                          <small>
                            {chat.id === current ? "Current · " : ""}
                            {date(chat.updated)} · {chat.version}{" "}
                            {chat.version === 1 ? "reply" : "replies"}
                          </small>
                        </span>
                      </button>
                      <button
                        disabled={working}
                        aria-label={"Delete " + chat.title}
                        onClick={() => confirm(chat)}
                      >
                        <Trash2 size={16} />
                      </button>
                    </div>
                  ))
                ))
              )}
            </div>
            {!loading && (page > 0 || more) && (
              <div className="row justify-between">
                <button
                  disabled={working || page === 0}
                  onClick={() => setPage(page - 1)}
                >
                  Newer
                </button>
                <button
                  disabled={working || !more}
                  onClick={() => setPage(page + 1)}
                >
                  Older
                </button>
              </div>
            )}
          </>
        )}
      </dialog>
    </>
  );
}
