import React, { useState, useEffect, useRef } from "react";
import { createRoot } from "react-dom/client";
import {
  Layers,
  LayoutDashboard,
  Tickets,
  Inbox,
  BookOpen,
  Users,
  LogOut,
  Search,
  Plus,
  ChevronRight,
  ChevronLeft,
  ChevronDown,
  ArrowRight,
  ArrowUpRight,
  Clock3,
  CheckCircle2,
  CircleAlert,
  X,
  Send,
  Sparkles,
  Menu,
  Filter,
  RefreshCw,
  Check,
  ArrowDown,
  ArrowUp,
  Equal,
  ChevronsUp,
  Ticket,
} from "lucide-react";
import { api } from "./http";
import "./style.css";

const initials = (name) =>
  name
    .trim()
    .split(/\s+/)
    .slice(0, 2)
    .map((x) => x[0])
    .join("")
    .toUpperCase();
const active = (t) => !["Closed", "Resolved"].includes(t.status);
const late = (t) => active(t) && (t.late || (!t.first_reply && t.missed));
const fmt = (d) =>
  new Date(d).toLocaleString("en-IN", {
    day: "numeric",
    month: "short",
    hour: "2-digit",
    minute: "2-digit",
  });
function age(d) {
  let n = Math.max(0, Math.floor((Date.now() - Date.parse(d)) / 60000));
  return n < 1
    ? "Just now"
    : n < 60
      ? n + "m ago"
      : n < 1440
        ? Math.floor(n / 60) + "h ago"
        : Math.floor(n / 1440) + "d ago";
}
const colors = [
  "#0f9482",
  "#7782ed",
  "#ffb25e",
  "#68bced",
  "#ec8097",
  "#97a6b9",
];
function Logo() {
  return (
    <div className="logo">
      <span>
        <Layers size={26} strokeWidth={2.5} />
      </span>
      <b>AI-Powered IT Ticket Management System</b>
    </div>
  );
}
function Avatar({ user }) {
  return (
    <span className={"avatar a" + (user.id % 5)}>{initials(user.name)}</span>
  );
}
function Status({ s }) {
  return (
    <span className={"pill " + s.split(" ")[0]}>
      <i />
      {s}
    </span>
  );
}
function Priority({ p }) {
  const Icon = {
    Low: ArrowDown,
    Medium: Equal,
    High: ArrowUp,
    Critical: ChevronsUp,
  }[p];
  return (
    <span className="priority">
      <Icon className={p} size={16} strokeWidth={2.8} />
      {p}
    </span>
  );
}
function Login({ onLogin }) {
  const [signup, set] = useState(false),
    [busy, wait] = useState(false),
    [error, fail] = useState("");
  async function login(data, create = false) {
    wait(true);
    fail("");
    try {
      if (create) await api("register", data);
      const tokens = await api("login", {
        username: data.username,
        password: data.password,
      });
      sessionStorage.setItem("desk", JSON.stringify(tokens));
      await onLogin();
    } catch (e) {
      fail(e.message);
    } finally {
      wait(false);
    }
  }
  return (
    <main className="login">
      <aside>
        <Logo />
        <div>
          <div className="eyebrow">IT SUPPORT WORKSPACE</div>
          <h1>
            From first report
            <br />
            to <em>resolution.</em>
          </h1>
          <p>
            Route requests, track deadlines and keep every conversation in one
            place.
          </p>
          <div className="sample">
            <section className="row">
              <span className="sampleIcon">
                <Ticket />
              </span>
              <div>
                <small>IT-0057</small>
                <h3>VPN connection drops</h3>
              </div>
              <span className="grow" />
              <Status s="Open" />
            </section>
            <div className="classify">
              <Sparkles size={16} /> Network <span>·</span>
              <Priority p="High" />
              <span className="grow" />
              <span>Auto-classified</span>
            </div>
          </div>
        </div>
        <small>IT service desk</small>
      </aside>
      <div className="entry">
        <form
          onSubmit={(e) => {
            e.preventDefault();
            login(Object.fromEntries(new FormData(e.currentTarget)), signup);
          }}
        >
          <div className="mobileLogo">
            <Logo />
          </div>
          <h1>{signup ? "Create an account" : "Welcome back"}</h1>
          <p>
            {signup
              ? "Join the service desk as a customer."
              : "Sign in to your support workspace."}
          </p>
          {signup && (
            <label>
              Full name
              <input required name="name" minLength={2} maxLength={60} />
            </label>
          )}
          <label>
            Username
            <input
              required
              name="username"
              autoComplete="username"
              placeholder="Your username"
            />
          </label>
          <label>
            Password
            <input
              type="password"
              name="password"
              required
              autoComplete={signup ? "new-password" : "current-password"}
              minLength={signup ? 10 : 1}
              placeholder={
                signup ? "At least 10 characters" : "Enter your password"
              }
            />
          </label>
          {error && <div className="error">{error}</div>}
          <button disabled={busy} className="primary wide">
            {busy ? "Please wait…" : signup ? "Create account" : "Sign in"}{" "}
            <ArrowRight />
          </button>
          <button
            type="button"
            className="link wide"
            onClick={() => {
              fail("");
              set(!signup);
            }}
          >
            {signup ? "Back to sign in" : "New here? Create a customer account"}
          </button>
          <p style={{fontSize: "12px", marginTop: "24px", textAlign: "center"}}>
            Portfolio demo · Use fictional ticket details only.
          </p>
        </form>
      </div>
    </main>
  );
}
function Stats({ tickets, go }) {
  const metrics = [
    ["All tickets", tickets.length, Tickets, "#6356d9", "#f0edff", ""],
    [
      "Active",
      tickets.filter(active).length,
      Clock3,
      "#217ad6",
      "#eaf4ff",
      "Active",
    ],
    [
      "Resolved",
      tickets.filter((t) => !active(t)).length,
      CheckCircle2,
      "#098775",
      "#ddf7ef",
      "Resolved + closed",
    ],
    [
      "Overdue",
      tickets.filter(late).length,
      CircleAlert,
      "#da6540",
      "#fff0e8",
      "Overdue",
    ],
  ];
  return (
    <div className="metrics">
      {metrics.map(([title, n, I, c, b, f]) => (
        <button
          key={title}
          className="card metric"
          onClick={() => go("Tickets", f)}
        >
          <span style={{ background: b, color: c }}>
            <I size={22} />
          </span>
          <div>
            <small>{title}</small>
            <strong>{n}</strong>
          </div>
          <ArrowUpRight size={16} />
        </button>
      ))}
    </div>
  );
}
function Graphs({ tickets }) {
  const [range, change] = useState(7);
  const day = (d) => new Date(d).toDateString();
  const days = Array.from({ length: range }, (_, i) => {
    const d = new Date();
    d.setDate(d.getDate() + i + 1 - range);
    return d;
  });
  const series = ["created", "resolved"].map((key) =>
    days.map(
      (d) => tickets.filter((t) => t[key] && day(t[key]) === day(d)).length,
    ),
  );
  const unit = Math.max(1, Math.ceil(Math.max(...series.flat()) / 4));
  const cats = [...new Set(tickets.map((t) => t.category))]
    .map((c) => [c, tickets.filter((t) => t.category === c).length])
    .sort((a, b) => b[1] - a[1]);
  let total = 0;
  const gradient = cats
    .map(([, n], i) => {
      let start = total;
      total += (n / tickets.length) * 100;
      return colors[i] + " " + start + "% " + total + "%";
    })
    .join(",");
  return (
    <div className="graphs">
      <section className="card graph">
        <div className="row spread">
          <h3>Ticket activity</h3>
          <select
            aria-label="Activity period"
            value={range}
            onChange={(e) => change(+e.target.value)}
          >
            <option value="7">Last 7 days</option>
            <option value="14">Last 14 days</option>
          </select>
        </div>
        <div className="legend">
          <i />
          Created
          <i />
          Resolved
        </div>
        <div className="plot">
          {[4, 3, 2, 1, 0].map((n) => (
            <div
              key={n}
              className="gridline"
              style={{ top: (4 - n) * 25 + "%" }}
            >
              <small>{n * unit}</small>
            </div>
          ))}
          <div className="bars">
            {days.map((d, i) => (
              <div
                key={i}
                title={
                  day(d) +
                  " · " +
                  series[0][i] +
                  " created, " +
                  series[1][i] +
                  " resolved"
                }
              >
                {series.map((s, j) => (
                  <b key={j} style={{ height: (s[i] / unit) * 25 + "%" }} />
                ))}
                <small>
                  {range === 7
                    ? d.toLocaleDateString("en-US", { weekday: "short" })
                    : d.getDate()}
                </small>
              </div>
            ))}
          </div>
        </div>
      </section>
      <section className="card category">
        <h3>Tickets by category</h3>
        <div className="donutRow">
          <div
            className="donut"
            style={{
              background: tickets.length
                ? "conic-gradient(" + gradient + ")"
                : "#edf1f4",
            }}
          >
            <div>
              <strong>{tickets.length}</strong>
              <small>Tickets</small>
            </div>
          </div>
          <div className="key">
            {cats.map(([k, n], i) => (
              <div className="row" key={k}>
                <i style={{ background: colors[i] }} />
                {k}
                <b>{n}</b>
              </div>
            ))}
            {!cats.length && <small>No tickets yet</small>}
          </div>
        </div>
      </section>
    </div>
  );
}
function Table({ list, show, recent, go }) {
  const [page, turn] = useState(0),
    last = Math.max(0, Math.ceil(list.length / 9) - 1),
    p = Math.min(page, last);
  const rows = recent ? list.slice(0, 5) : list.slice(p * 9, p * 9 + 9);
  return (
    <div className="card table">
      {recent && (
        <div className="row spread tableTitle">
          <h3>Recent tickets</h3>
          <button className="link" onClick={() => go("Tickets")}>
            View all <ArrowRight size={15} />
          </button>
        </div>
      )}
      <div className="scroll">
        <table>
          <thead>
            <tr>
              {[
                "Ticket",
                "Subject",
                "Status",
                "Priority",
                "Assigned to",
                "Created",
              ].map((x) => (
                <th key={x}>{x}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {rows.map((t) => (
              <tr key={t.id} onClick={() => show(t)}>
                <td>
                  <button className="link">{t.number}</button>
                </td>
                <td>
                  <b>{t.title}</b>
                  <small>{t.category}</small>
                </td>
                <td>
                  <Status s={t.status} />
                </td>
                <td>
                  <Priority p={t.priority} />
                </td>
                <td>
                  {t.agent ? (
                    <div className="row">
                      <Avatar user={t.agent} />
                      {t.agent.name}
                    </div>
                  ) : (
                    "Unassigned"
                  )}
                </td>
                <td title={fmt(t.created)}>{age(t.created)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {!list.length && <div className="empty">No tickets to show</div>}
      {!recent && list.length > 0 && (
        <div className="pagination row">
          <small>
            {p * 9 + 1}–{p * 9 + rows.length} of {list.length}
          </small>
          <div className="grow" />
          <button
            disabled={!p}
            aria-label="Previous page"
            onClick={() => turn(p - 1)}
          >
            <ChevronLeft />
          </button>
          <button
            disabled={p === last}
            aria-label="Next page"
            onClick={() => turn(p + 1)}
          >
            <ChevronRight />
          </button>
        </div>
      )}
    </div>
  );
}
function Dialog({ title, close, children, side = false }) {
  const ref = useRef(null);
  useEffect(() => {
    const el = ref.current;
    el.showModal();
    return () => el.close();
  }, []);
  return (
    <dialog
      ref={ref}
      className={side ? "side" : ""}
      onCancel={(e) => {
        e.preventDefault();
        close();
      }}
      onClick={(e) => {
        if (e.target === ref.current) close();
      }}
    >
      <div className="modal">
        <div className="row spread modalhead">
          <h2>{title}</h2>
          <button className="icon" aria-label="Close" onClick={close}>
            <X />
          </button>
        </div>
        {children}
      </div>
    </dialog>
  );
}
function Create({ data, close, done }) {
  const [title, setTitle] = useState(""),
    [description, setDesc] = useState(""),
    [prediction, predict] = useState(null),
    [busy, set] = useState(false),
    [error, fail] = useState("");
  useEffect(() => {
    let valid = true;
    predict(null);
    const id = setTimeout(() => {
      if (title.trim().length >= 4 && description.trim().length >= 5)
        api("preview", { title, description })
          .then((x) => valid && predict(x))
          .catch(() => {});
    }, 370);
    return () => {
      clearTimeout(id);
      valid = false;
    };
  }, [title, description]);
  const customer = data.me.role === "Customer";
  async function submit(e) {
    e.preventDefault();
    set(true);
    try {
      const t = await api("tickets", { title, description });
      done(t);
    } catch (e) {
      fail(e.message);
      set(false);
    }
  }
  return (
    <Dialog
      title={customer ? "New request" : "New ticket"}
      close={() => !busy && close()}
    >
      <form onSubmit={submit}>
        <label>
          Subject
          <input
            autoFocus
            required
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            minLength={4}
            maxLength={120}
            placeholder="What do you need help with?"
          />
        </label>
        <label>
          Description
          <textarea
            rows={5}
            required
            minLength={5}
            maxLength={3000}
            value={description}
            onChange={(e) => setDesc(e.target.value)}
            placeholder="Include the error, impact and steps you’ve tried. Leave out passwords and codes."
          />
        </label>
        <div className="preview">
          <div className="row">
            <Sparkles />
            Local preview
          </div>
          {prediction ? (
            <div className="row">
              {prediction.category} · <Priority p={prediction.priority} />
            </div>
          ) : (
            <small>Enter a subject and description for a prediction.</small>
          )}
        </div>
        <p>
          {data.cloud
            ? "Gemini is enabled. The subject and description will be sent to Google on submission."
            : customer
              ? "Support will review your request before opening a ticket."
              : "The ticket will be assigned to you."}
        </p>
        {error && <div className="error">{error}</div>}
        <div className="row end">
          <button type="button" disabled={busy} onClick={close}>
            Cancel
          </button>
          <button className="primary" disabled={busy}>
            {busy ? "Saving…" : customer ? "Submit request" : "Create ticket"}
          </button>
        </div>
      </form>
    </Dialog>
  );
}
function Detail({ initial, data, close, refresh }) {
  const [t, put] = useState(initial),
    [changes, edit] = useState({}),
    [msg, write] = useState(""),
    [busy, set] = useState(false),
    [error, fail] = useState(""),
    [note, hint] = useState("");
  const staff = data.me.role !== "Customer",
    pending = t.status === "Pending",
    admin = data.me.role === "Admin",
    can = admin || (staff && (pending || t.agent?.id === data.me.id));
  const path = "tickets/" + t.id;
  async function load(keepEdits = false) {
    const x = await api(path);
    put(x);
    if (!keepEdits || x.version !== t.version) edit({});
  }
  useEffect(() => {
    load().catch((e) => fail(e.message));
  }, []);
  async function action(kind) {
    set(true);
    fail("");
    try {
      if (kind === "draft") {
        const d = await api(path + "/draft", {});
        write(d.reply);
        hint(d.source + " · Review before sending.");
        return;
      }
      if (kind === "send") {
        await api(path + "/messages", { text: msg });
        write("");
        hint("");
      } else
        await api(
          path,
          {
            version: t.version,
            ...changes,
            ...(pending ? { status: "Open" } : {}),
          },
          "PATCH",
        );
      await load(kind === "send");
      refresh();
    } catch (e) {
      fail(e.message);
    } finally {
      set(false);
    }
  }
  function select(k, label, options) {
    return (
      <label>
        {label}
        <select
          disabled={busy}
          value={changes[k] ?? t[k]}
          onChange={(e) => edit({ ...changes, [k]: e.target.value })}
        >
          {options.map((x) => (
            <option key={x}>{x}</option>
          ))}
        </select>
      </label>
    );
  }
  return (
    <Dialog side title={t.number} close={close}>
      <div className="detail">
        <div className="row">
          <Status s={t.status} />
          <Priority p={t.priority} />
          <span>{t.category}</span>
        </div>
        <h2>{t.title}</h2>
        <small>
          {t.owner.name} · {fmt(t.created)}
        </small>
        <p className="body">{t.description}</p>
        <div className="preview">
          <div className="row">
            <Sparkles />
            {t.source} · Initial assessment
          </div>
          {t.source === "Gemini" && <p>{t.summary}</p>}
          <small>Assigned to {t.agent?.name || "no one yet"}</small>
        </div>
        <div className="sla">
          <div>
            <small>First response {t.first_reply ? "sent" : "due"}</small>
            <b className={t.missed ? "red" : ""}>
              {fmt(t.first_reply || t.reply_by)}
            </b>
          </div>
          <div>
            <small>{t.resolved ? "Resolved" : "Resolution due"}</small>
            <b className={t.late ? "red" : ""}>{fmt(t.resolved || t.due)}</b>
          </div>
        </div>
        {can && t.events && (
          <section>
            <div className="fields">
              {!pending &&
                select("status", "Status", [t.status, ...t.next_states])}
              {select("priority", "Priority", data.priorities)}
              {select("category", "Category", data.categories)}
              {admin && (
                <label>
                  Assign to
                  <select
                    disabled={busy}
                    value={changes.agent ?? t.agent?.id ?? data.me.id}
                    onChange={(e) =>
                      edit({ ...changes, agent: +e.target.value })
                    }
                  >
                    {data.agents.map((a) => (
                      <option key={a.id} value={a.id}>
                        {a.name}
                      </option>
                    ))}
                  </select>
                </label>
              )}
            </div>
            <button
              className="primary wide"
              disabled={
                busy ||
                (!pending &&
                  !Object.keys(changes).some(
                    (k) => changes[k] !== (k === "agent" ? t.agent?.id : t[k]),
                  ))
              }
              onClick={() => action("save")}
            >
              {pending ? "Accept & open ticket" : "Save changes"}
            </button>
          </section>
        )}
        {pending && !staff && (
          <p>Waiting for a support agent to review your request.</p>
        )}
        <div className="row spread">
          <h3>Conversation & history</h3>
          <button
            className="icon"
            disabled={busy}
            title="Refresh conversation"
            onClick={() => load().catch((e) => fail(e.message))}
          >
            <RefreshCw />
          </button>
        </div>
        {t.events?.map((e, i) => (
          <div className={e.message ? "chat" : "event"} key={i}>
            <small>
              {e.actor.name} · {fmt(e.created)}
            </small>
            <div>{e.text}</div>
          </div>
        ))}
        {error && <div className="error">{error}</div>}
        {!pending && t.status !== "Closed" && (
          <div className="composer">
            <textarea
              disabled={busy}
              aria-label="Message"
              value={msg}
              onChange={(e) => {
                write(e.target.value);
                hint("");
              }}
              maxLength={2000}
              rows={3}
              placeholder="Write a reply…"
            />
            {note && <p>{note}</p>}
            <div className="row">
              {can && (
                <button
                  disabled={busy}
                  title={
                    data.cloud
                      ? "Send ticket details to Gemini"
                      : "Use a local template"
                  }
                  onClick={() => action("draft")}
                >
                  <Sparkles />
                  {data.cloud ? "Gemini draft" : "Suggest reply"}
                </button>
              )}
              <div className="grow" />
              <button
                className="primary"
                disabled={busy || !msg.trim()}
                onClick={() => action("send")}
              >
                <Send /> Send
              </button>
            </div>
          </div>
        )}
      </div>
    </Dialog>
  );
}
function App() {
  const [data, set] = useState(null),
    [loading, wait] = useState(!!sessionStorage.getItem("desk")),
    [page, view] = useState("Overview"),
    [modal, open] = useState(null),
    [menu, expand] = useState(false),
    [query, search] = useState(""),
    [status, filter] = useState(""),
    [priority, choose] = useState(""),
    [error, fail] = useState(""),
    [toast, tell] = useState("");
  const searchBox = useRef();
  async function refresh() {
    const before = JSON.parse(sessionStorage.getItem("desk") || "{}").refresh;
    const next = await api("workspace");
    if (
      before &&
      before === JSON.parse(sessionStorage.getItem("desk") || "{}").refresh
    ) {
      set(next);
      fail("");
    }
  }
  useEffect(() => {
    if (loading)
      refresh()
        .catch((e) => fail(e.message))
        .finally(() => wait(false));
    const key = (e) => {
      if (
        (e.ctrlKey || e.metaKey) &&
        e.key === "k" &&
        searchBox.current &&
        !document.querySelector("dialog")
      ) {
        e.preventDefault();
        searchBox.current.focus();
      }
      if (e.key === "Escape") expand(false);
    };
    window.addEventListener("keydown", key);
    return () => window.removeEventListener("keydown", key);
  }, []);
  useEffect(() => {
    if (data) {
      const i = setInterval(() => {
        if (!document.hidden) refresh().catch((e) => fail(e.message));
      }, 60000);
      return () => clearInterval(i);
    }
  }, [data?.me.id]);
  function go(p, f = "") {
    filter(f);
    choose("");
    search("");
    view(p);
    expand(false);
    window.scrollTo(0, 0);
  }
  function done(t) {
    open(null);
    refresh().catch((e) => fail(e.message));
    go(t.status === "Pending" ? "Requests" : "Tickets");
    tell(t.number + " created");
    setTimeout(() => tell(""), 3200);
  }
  function logout() {
    const { refresh } = JSON.parse(sessionStorage.getItem("desk") || "{}");
    sessionStorage.removeItem("desk");
    api("logout", { refresh }).catch(() => {});
    set(null);
    open(null);
    go("Overview");
  }
  if (loading) return <div className="empty">Opening AI-Powered IT Ticket Management System…</div>;
  if (!data) return <Login onLogin={refresh} />;
  const { me, tickets, articles, agents } = data;
  const pending = tickets.filter((t) => t.status === "Pending"),
    all = tickets.filter((t) => t.status !== "Pending");
  const match = (s) => s.toLowerCase().includes(query.toLowerCase().trim());
  const filtered = (page === "Requests" ? pending : all).filter(
    (t) =>
      match(
        [
          t.number,
          t.title,
          t.description,
          t.category,
          t.agent?.name,
          t.owner.name,
        ].join(" "),
      ) &&
      (!priority || t.priority === priority) &&
      (!status ||
        (status === "Active"
          ? active(t)
          : status === "Overdue"
            ? late(t)
            : status === "Resolved + closed"
              ? !active(t)
              : status === t.status)),
  );
  const nav = [
    ["Overview", LayoutDashboard],
    ["Tickets", Tickets],
    ["Requests", Inbox],
    ["Knowledge base", BookOpen],
    ...(me.role === "Admin" ? [["Team", Users]] : []),
  ];
  const overview = page === "Overview";
  return (
    <div className="shell">
      {menu && <div className="shade" onClick={() => expand(false)} />}
      <aside className={"sidebar " + (menu ? "shown" : "")}>
        <Logo />
        <div className="eyebrow">WORKSPACE</div>
        {nav.map(([n, I]) => (
          <button
            key={n}
            className={page === n ? "current" : ""}
            onClick={() => go(n)}
          >
            <I />
            {n}
            {n === "Requests" && pending.length > 0 && <b>{pending.length}</b>}
          </button>
        ))}
        <div className="grow" />
        <div className="engine">
          <Sparkles size={17} />
          {data.cloud ? "Gemini enabled" : "Local classifier"}
        </div>
        <div className="profile row">
          <Avatar user={me} />
          <div className="grow">
            <b>{me.name}</b>
            <small>{me.role}</small>
          </div>
          <button
            className="icon"
            aria-label="Sign out"
            title="Sign out"
            onClick={logout}
          >
            <LogOut />
          </button>
        </div>
      </aside>
      <div className="workspace">
        <header>
          <button
            className="icon mobile"
            aria-label="Open menu"
            onClick={() => expand(true)}
          >
            <Menu />
          </button>
          <div className="crumb">
            Workspace <ChevronRight size={15} /> <b>{page}</b>
          </div>
          <div className="grow" />
          <div className="search">
            <Search size={16} />
            <input
              ref={searchBox}
              value={query}
              onChange={(e) => {
                if (overview || page === "Team") view("Tickets");
                search(e.target.value);
              }}
              placeholder={
                page === "Knowledge base"
                  ? "Search articles…"
                  : page === "Requests"
                    ? "Search requests…"
                    : "Search tickets…"
              }
            />
            {query ? (
              <button
                aria-label="Clear search"
                className="icon"
                onClick={() => search("")}
              >
                <X />
              </button>
            ) : (
              <kbd>Ctrl K</kbd>
            )}
          </div>
          <button
            title="Refresh workspace"
            aria-label="Refresh"
            className="icon"
            onClick={() => refresh().catch((e) => fail(e.message))}
          >
            <RefreshCw />
          </button>
          <Avatar user={me} />
        </header>
        <main className="page">
          <div className="row spread heading">
            <div>
              <h1>{overview ? "Overview" : page}</h1>
              <p>
                {overview
                  ? "Welcome back, " +
                    me.name.split(" ")[0] +
                    ". Here’s your support summary."
                  : page === "Tickets"
                    ? "Track progress and open a ticket to see its history."
                    : page === "Requests"
                      ? "Requests waiting for support review."
                      : page === "Team"
                        ? "Current workload across the support team."
                        : "Find answers to common support questions."}
              </p>
            </div>
            <button className="primary" onClick={() => open("new")}>
              <Plus />
              {me.role === "Customer" ? "New request" : "New ticket"}
            </button>
          </div>
          {error && <div className="error">{error}</div>}
          {overview ? (
            <>
              <Stats tickets={all} go={go} />
              <Graphs tickets={all} />
              <Table recent list={all} show={open} go={go} />
            </>
          ) : page === "Knowledge base" ? (
            <div>
              {articles
                .filter((a) => match(a.title + a.body + a.category))
                .map((a) => (
                  <details key={a.id} className="card">
                    <summary>
                      {a.title}
                      <ChevronDown size={17} />
                    </summary>
                    <p>{a.body}</p>
                  </details>
                ))}
              {!articles.some((a) => match(a.title + a.body + a.category)) && (
                <div className="empty">No matching articles</div>
              )}
            </div>
          ) : page === "Team" ? (
            <div className="team">
              {agents.map((a) => {
                const group = all.filter((t) => t.agent?.id === a.id);
                return (
                  <div className="card" key={a.id}>
                    <div className="row">
                      <Avatar user={a} />
                      <b>{a.name}</b>
                    </div>
                    <p>{a.role}</p>
                    <b>
                      {group.filter(active).length} active ·{" "}
                      {group.filter(late).length} overdue
                    </b>
                    <p>
                      {group.filter((t) => !active(t)).length} resolved or
                      closed
                    </p>
                  </div>
                );
              })}
            </div>
          ) : (
            <>
              <div className="row filters">
                <Filter size={16} />
                {page === "Tickets" && (
                  <select
                    aria-label="Filter status"
                    value={status}
                    onChange={(e) => filter(e.target.value)}
                  >
                    <option value="">All statuses</option>
                    {[
                      "Active",
                      "Overdue",
                      "Open",
                      "In progress",
                      "Resolved",
                      "Closed",
                      "Resolved + closed",
                    ].map((x) => (
                      <option key={x}>{x}</option>
                    ))}
                  </select>
                )}
                <select
                  aria-label="Filter priority"
                  value={priority}
                  onChange={(e) => choose(e.target.value)}
                >
                  <option value="">All priorities</option>
                  {data.priorities.map((x) => (
                    <option key={x}>{x}</option>
                  ))}
                </select>
                {(query || status || priority) && (
                  <button className="link" onClick={() => go(page)}>
                    Clear
                  </button>
                )}
              </div>
              <Table
                key={query + priority + status + page}
                list={filtered}
                show={open}
              />
            </>
          )}
        </main>
      </div>
      {modal === "new" ? (
        <Create data={data} close={() => open(null)} done={done} />
      ) : (
        modal && (
          <Detail
            data={data}
            close={() => open(null)}
            initial={modal}
            refresh={() => refresh().catch((e) => fail(e.message))}
          />
        )
      )}
      {toast && (
        <div className="toast row">
          <Check />
          {toast}
        </div>
      )}
    </div>
  );
}
createRoot(document.getElementById("root")).render(<App />);
