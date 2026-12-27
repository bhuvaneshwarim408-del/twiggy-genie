import { useEffect, useState } from "react";
import { createRoot } from "react-dom/client";
import { Bell, ChevronDown, CircleHelp, Clock, CloudSun, Heart, Home as HomeIcon, Lock, MapPin, Mic, Search, Send, Settings, ShoppingBag,
  ShoppingCart, Sparkles, Star, Truck, User, Users, Utensils, Volume2, VolumeX, Check, ArrowRight } from "lucide-react";
import "./style.css";

const CITIES = ["Bengaluru", "Mumbai", "Delhi", "Chennai", "Hyderabad", "Pune"];
const DIETS = [["veg", "Veg"], ["nonveg", "Veg + Non-veg"], ["eggetarian", "Eggetarian"], ["jain", "Jain"]];
const ALLERGENS = ["peanut", "tree_nut", "dairy", "gluten", "egg", "soy", "shellfish"];
const art = (n) => `/art/${n}.jpg`;
const PHOTOS = [["paneer", "paneer"], ["pizza", "pizza"], ["dosa", "dosa"], ["biryani", "biryani"]];
const EMOJI = [["burger", "🍔"], ["noodle", "🍜"], ["pasta", "🍝"], ["idli", "⚪"], ["rice", "🍚"], ["chicken", "🍗"], ["roll", "🌯"], ["soup", "🍲"], ["samosa", "🥟"], ["ice cream", "🍨"]];
function Pic({ name, cls }) {
  const n = name.toLowerCase(), photo = PHOTOS.find(([w]) => n.includes(w));
  return photo ? <img className={cls} src={art(photo[1])} alt={name} />
    : <div className={cls + " emoji"}>{EMOJI.find(([w]) => n.includes(w))?.[1] || "🍽️"}</div>;
}
const COVER = { "North Indian": "paneer", Italian: "pizza", "South Indian": "dosa", Biryani: "biryani" };
let token = localStorage.getItem("token") || "";

async function api(path, body, method) {
  const r = await fetch(path, { method: method || (body ? "POST" : "GET"),
    headers: { "Content-Type": "application/json", Authorization: "Bearer " + token }, body: body && JSON.stringify(body) });
  const d = await r.json().catch(() => ({}));
  if (r.status === 401 && token) { localStorage.removeItem("token"); location.reload(); }
  if (!r.ok) throw new Error(typeof d.detail === "string" ? d.detail : "Please check the details you entered.");
  return d;
}
const keep = (t) => { token = t; localStorage.setItem("token", t); };

function Auth({ done, run }) {
  const [step, setStep] = useState("signup");
  const [f, set] = useState({ name: "", email: "", password: "", diet: "veg", city: "Bengaluru", allergens: [] });
  const input = (k, type, ph) => <input type={type} placeholder={ph} value={f[k]} onChange={(e) => set({ ...f, [k]: e.target.value })} />;
  const next = () => run(async () => {
    if (!f.name.trim() || !/.+@.+\..+/.test(f.email)) throw new Error("Enter your name and a valid email");
    if (f.password.length < 8 || ![/[A-Z]/, /[a-z]/, /\d/, /[^A-Za-z0-9]/].every((r) => r.test(f.password)))
      throw new Error("Password: 8+ characters with capital, small, number and symbol");
    setStep("prefs");
  });
  const login = () => run(async () => { keep((await api("/api/login", { email: f.email, password: f.password })).token); done(); });
  const create = () => run(async () => { keep((await api("/api/signup", { ...f, budget: 2000 })).token); done(); });
  return <div className="auth"><img src={art("banner")} alt="Twiggy Genie" /><form onSubmit={(e) => { e.preventDefault(); ({ signup: next, login, prefs: create })[step](); }}>
    {step === "prefs" ? <><h2>Your food preferences</h2>
      <p>{DIETS.map(([v, l]) => <button type="button" key={v} className={f.diet === v ? "chip on" : "chip"} onClick={() => set({ ...f, diet: v })}>{l}</button>)}</p>
      <b>Any food allergy?</b>
      <p>{ALLERGENS.map((a) => <button type="button" key={a} className={f.allergens.includes(a) ? "chip on" : "chip"}
        onClick={() => set({ ...f, allergens: f.allergens.includes(a) ? f.allergens.filter((x) => x !== a) : [...f.allergens, a] })}>{a.replace("_", " ")}</button>)}</p>
      <select value={f.city} onChange={(e) => set({ ...f, city: e.target.value })}>{CITIES.map((c) => <option key={c}>{c}</option>)}</select>
      <button className="primary">Open my Twiggy Genie</button><a onClick={() => setStep("signup")}>Back</a></>
      : <><h2>{step === "login" ? "Log in" : "Sign up"}</h2>
        {step === "signup" && input("name", "text", "Name")}{input("email", "email", "Email ID")}{input("password", "password", "Password")}
        <button className="primary">{step === "login" ? "Log in" : "Sign up"}</button>
        <a onClick={() => setStep(step === "login" ? "signup" : "login")}>{step === "login" ? "New user? Sign up" : "Already have an account? Log in"}</a></>}
  </form></div>;
}

function Main({ run, toast, logout }) {
  const [me, setMe] = useState(null), [name, setName] = useState("");
  const [page, setPage] = useState("home"), [menuOpen, setMenu] = useState(false);
  const [places, setPlaces] = useState(null), [dishes, setDishes] = useState(null), [all, setAll] = useState(false);
  const [q, setQ] = useState(""), [cart, setCart] = useState({ items: [], total: 0, warnings: [] });
  const [orders, setOrders] = useState([]), [favs, setFavs] = useState([]), [tip, setTip] = useState(null);
  const [chat, setChat] = useState([]), [msg, setMsg] = useState(""), [busy, setBusy] = useState(false);
  const [sound, setSound] = useState(true), [lang, setLang] = useState("en-IN"), [preview, setPreview] = useState(null), [link, setLink] = useState("");

  const loadCart = () => run(async () => setCart(await api("/api/cart")));
  const loadOrders = () => run(async () => setOrders(await api("/api/orders")));
  const browse = (extra = {}) => run(async () => {
    setPlaces(null);
    try { setPlaces(await api("/api/restaurants?" + new URLSearchParams(extra))); } catch (e) { setPlaces([]); throw e; }
  });
  const start = () => run(async () => {
    setMe(await api("/api/me")); setName((await api("/api/name")).name); setFavs(await api("/api/favorites"));
    browse(); loadCart(); loadOrders(); setTip(await api("/api/suggestions"));
  });
  useEffect(() => { start(); const t = setInterval(loadOrders, 10000); return () => clearInterval(t); }, []);

  const go = (p) => { setPage(p); setDishes(null); setAll(p === "restaurants"); setMenu(false); if (p === "home") browse(); scrollTo(0, 0); };
  const search = () => run(async () => {
    setPage("results"); setDishes(await api("/api/food/search?" + new URLSearchParams({ q }))); browse({ query: q });
  });
  const openMenu = (r) => run(async () => { setDishes(await api(`/api/restaurants/${r.id}/menu`)); setPage("menu"); scrollTo(0, 0); });
  const qty = (dish_id, quantity) => run(async () => setCart(await api("/api/cart/items", { dish_id, quantity })));
  const add = (d) => { qty(d.id, (cart.items.find((i) => i.dish_id === d.id)?.quantity || 0) + 1); toast(d.name + " added"); };
  const fav = (kind, item_id) => run(async () => setFavs(await api("/api/favorites", { kind, item_id })));
  const liked = (id) => favs.some((x) => x.item_id === id);
  const checkout = () => run(async () => setPreview(await api("/api/orders/preview", {})));
  const place = () => run(async () => {
    if (preview.total > 2000 && !preview.again) return setPreview({ ...preview, again: true });
    setPreview(null);
    await api("/api/orders/place", { confirmation_id: preview.confirmation_id, accept_warnings: true });
    toast("Order placed 🎉"); loadCart(); loadOrders();
  });
  const say = (text) => { speechSynthesis.cancel(); const u = new SpeechSynthesisUtterance(text.replace("[Demo mode]", "")); u.lang = lang; speechSynthesis.speak(u); };
  const send = async (text = msg) => {
    if (!text.trim() || busy) return;
    setMsg(""); setBusy(true); setChat((c) => [...c, { me: true, text }]);
    try {
      const d = await api("/api/chat", { message: text });
      setChat((c) => [...c, { text: d.reply }]); if (sound) say(d.reply); loadCart(); if (d.order_id) loadOrders();
    } catch (e) { setChat((c) => [...c, { text: e.message }]); }
    setBusy(false);
  };
  const voice = () => {
    const S = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!S) return toast("Voice needs Google Chrome");
    const r = new S(); r.lang = lang; r.onresult = (e) => send(e.results[0][0].transcript);
    r.onerror = () => toast("Please allow the microphone"); r.start(); go("home"); toast("Listening…");
  };
  const group = () => run(async () => {
    if (!cart.items.length) throw new Error("Add one dish first, then start a group order");
    setLink(location.origin + "/?group=" + (await api("/api/group", {})).code); setPage("group");
  });
  const save = (changes) => run(async () => { setMe(await api("/api/me", { ...me, ...changes }, "PUT")); toast("Saved"); browse(); setTip(await api("/api/suggestions")); });

  const active = orders.find((o) => o.status !== "CANCELLED");
  const stage = !active ? -1 : { PLACED: 0, ACCEPTED: 0, PREPARING: 1, OUT_FOR_DELIVERY: 2, DELIVERED: 3 }[active.status];
  const Nav = ({ p, icon: I, label, onClick }) => <button className={page === p ? "on" : ""} onClick={onClick || (() => go(p))}><I size={20} />{label}{p === "group" && <i>New</i>}</button>;
  const dishGrid = (list) => <div className="cards">{list.map((d) => <article key={d.id}><Pic name={d.name} cls="cover" />
    <span className={d.veg_type === "veg" ? "tag" : "tag red"}>{d.veg_type === "veg" ? "Veg" : "Non-Veg"}</span>
    <button className="heart" onClick={() => fav("dish", d.id)}><Heart fill={liked(d.id) ? "#fff" : "none"} /></button>
    <h4>{d.name}</h4><p><Star size={13} fill="#ffc400" color="#ffc400" /> {d.rating} · ₹{d.price}</p>{d.restaurant && <p>{d.restaurant}</p>}
    <button className="outline" onClick={() => add(d)}>Add to Cart</button></article>)}</div>;
  const placeGrid = (list) => !list ? <p>Loading food…</p> : !list.length
    ? <p>No open restaurants found. Restaurants take orders only during opening hours. Try another city or search.</p>
    : <div className="cards">{list.map((r) => <article key={r.id}><Pic name={/biryani|pizza|dosa/i.test(r.name) ? r.name : COVER[r.cuisine] || r.cuisine} cls="cover" />
      <button className="heart" onClick={() => fav("restaurant", r.id)}><Heart fill={liked(r.id) ? "#fff" : "none"} /></button>
      <h4>{r.name}</h4><p><Star size={13} fill="#ffc400" color="#ffc400" /> <b>{r.rating}</b></p><p>{r.cuisine} · {"₹".repeat(r.price_band)}</p>
      <p><Clock size={13} /> {r.eta_minutes} mins</p><button className="outline" onClick={() => openMenu(r)}>View Menu</button></article>)}</div>;

  if (!me) return <p className="loading">Loading Twiggy Genie…</p>;
  return <div className="shell">
    <aside className="side"><img className="logo" src={art("logo")} alt="Twiggy Genie" />
      <Nav p="home" icon={HomeIcon} label="Home" /><Nav p="restaurants" icon={Utensils} label="Restaurants" />
      <Nav p="orders" icon={ShoppingBag} label="My Orders" /><Nav p="group" icon={Users} label="Group Order" onClick={group} />
      <Nav p="profile" icon={User} label="Profile" /><Nav p="settings" icon={Settings} label="Settings" /><Nav p="help" icon={CircleHelp} label="Help" />
      <div className="voice"><img src={art("mic")} alt="" /><b>Talk to Genie!</b><small>Speak your food requirements</small><button onClick={voice}><Mic size={15} />Start Voice</button></div>
    </aside>
    <div className="page">
      <header><label className="loc"><MapPin size={20} /><select value={me.city} onChange={(e) => save({ city: e.target.value })}>{CITIES.map((c) => <option key={c}>{c}</option>)}</select></label>
        <form onSubmit={(e) => { e.preventDefault(); search(); }}><Search size={19} /><input value={q} onChange={(e) => setQ(e.target.value)} placeholder="Search for restaurants or dishes..." /></form>
        <div className="weather"><CloudSun color="#f5a800" size={32} /><span><b>{tip?.temp != null ? tip.temp + "°C" : "--"}</b><small>{me.city}</small></span></div>
        <button className="icon" onClick={() => go("orders")}><Bell />{active && stage < 3 && <i>1</i>}</button>
        <button className="icon" onClick={() => setMenu(!menuOpen)}><span className="avatar">{(name || "U")[0].toUpperCase()}</span><ChevronDown size={16} /></button>
        {menuOpen && <div className="drop"><b>{name}</b><button onClick={() => go("profile")}>Profile</button><button onClick={logout}>Log out</button></div>}
      </header>
      {page === "home" && <div className="hero"><img src={art("banner")} alt="Twiggy Genie. Your food. Your preferences. Your AI." />
        <button aria-label="Start Ordering" onClick={() => document.getElementById("reco").scrollIntoView({ behavior: "smooth" })} /></div>}
      <div className="cols"><main>
        {page === "home" && <section className="box"><div className="head"><img src={art("robot")} alt="" /><b>AI Food Assistant</b><span className="online">● Online</span>
            <button className="icon push" onClick={() => { setSound(!sound); speechSynthesis.cancel(); }}>{sound ? <Volume2 /> : <VolumeX />}</button>
            <select value={lang} onChange={(e) => setLang(e.target.value)}><option value="en-IN">English</option><option value="hi-IN">Hinglish</option></select></div>
          <div className="chat"><div>Hi {name || "there"}! 👋<br />What would you like to eat today?</div>
            {chat.map((m, i) => <div key={i} className={m.me ? "me" : ""}>{m.text}</div>)}{busy && <div>Thinking…</div>}</div>
          <p>{["Spicy food 🌶️", "Under ₹300", "Veg only 🌿", "Quick delivery ⚡"].map((t) => <button key={t} className="chip" onClick={() => send(t)}>✨ {t}</button>)}</p>
          <form className="ask" onSubmit={(e) => { e.preventDefault(); send(); }}><div><Sparkles size={18} color="#1553e8" /><input value={msg} onChange={(e) => setMsg(e.target.value)} placeholder="Tell me what you're craving..." /></div>
            <button aria-label="Send"><Send /></button></form></section>}
        {(page === "home" || page === "restaurants") && <section id="reco"><div className="title"><h3><Utensils size={20} />{all ? "All Restaurants" : "Recommended Restaurants"}</h3>
          <a onClick={() => setAll(!all)}>{all ? "Show less" : "See All"} <ArrowRight size={15} /></a></div>{placeGrid(all ? places : places?.slice(0, 4))}</section>}
        {page === "results" && <><h3>Dishes</h3>{dishes?.length ? dishGrid(dishes) : <p>No matching dishes found in your selected city.</p>}<h3>Restaurants</h3>{placeGrid(places)}</>}
        {page === "menu" && <><a onClick={() => go("home")}>← Back</a><h3>Menu</h3>{dishGrid(dishes || [])}</>}
        {page === "orders" && <section className="box"><h3>My Orders</h3>{!orders.length && <p>No orders yet.</p>}{orders.map((o) => <div className="row" key={o.order_id}>
          <span><b>{o.status.replaceAll("_", " ")}</b><br />{o.items.join(", ")}</span><b>₹{o.total}</b>
          {["PLACED", "ACCEPTED"].includes(o.status) && <button className="chip" onClick={() => run(async () => { await api(`/api/orders/${o.order_id}/cancel`, {}); loadOrders(); })}>Cancel</button>}</div>)}</section>}
        {page === "group" && <section className="box"><h3>Group Order</h3><p>Share this link. Friends add dishes, you press Refresh and check out.</p><input readOnly value={link} /><button className="chip" onClick={loadCart}>Refresh cart</button></section>}
        {page === "profile" && <section className="box"><h3>Profile</h3><p><b>{name}</b></p>
          <p>{DIETS.map(([v, l]) => <button key={v} className={me.diet === v ? "chip on" : "chip"} onClick={() => save({ diet: v })}>{l}</button>)}</p><b>Allergies</b>
          <p>{ALLERGENS.map((a) => <button key={a} className={me.allergens.includes(a) ? "chip on" : "chip"} onClick={() => save({ allergens: me.allergens.includes(a) ? me.allergens.filter((x) => x !== a) : [...me.allergens, a] })}>{a.replace("_", " ")}</button>)}</p>
          <h3>Favourites</h3>{!favs.length && <p>None yet.</p>}{favs.map((x) => <div className="row" key={x.item_id}>{x.name}
            <button className="chip" onClick={() => x.kind === "dish" ? add({ id: x.item_id, name: x.name }) : openMenu({ id: x.item_id })}>{x.kind === "dish" ? "Add" : "Menu"}</button>
            <button className="chip" onClick={() => fav(x.kind, x.item_id)}>Remove</button></div>)}</section>}
        {page === "settings" && <section className="box"><h3>Settings</h3><p>Budget ₹ <input type="number" defaultValue={me.budget} onBlur={(e) => +e.target.value > 0 && save({ budget: +e.target.value })} /></p>
          <button className="chip" onClick={() => document.body.classList.toggle("dark")}>Light / Dark mode</button>
          <button className="chip" onClick={() => run(async () => { await api("/api/memory", null, "DELETE"); setChat([]); toast("Chat memory cleared"); })}>Clear chat memory</button></section>}
        {page === "help" && <section className="box"><h3>Help</h3>{[["How do I order?", "Add dishes, press Proceed to Checkout and confirm."], ["Can I cancel?", "Yes, while the order is Placed or Accepted."],
          ["Why is food missing?", "It does not fit your diet or allergies, or the restaurant is closed."], ["How does voice work?", "Use Chrome and allow the microphone."]].map(([a, b]) => <details key={a}><summary>{a}</summary><p>{b}</p></details>)}</section>}
      </main>
      <aside className="right"><section className="box"><div className="title"><h3><ShoppingCart size={20} />Your Cart</h3><a onClick={loadCart}>View Cart <ArrowRight size={14} /></a></div>
          {!cart.items.length && <p>Your cart is empty.</p>}{cart.items.map((i) => <div className="row" key={i.dish_id}><Pic name={i.name} cls="thumb" /><span>{i.name}<br /><b>₹{i.price}</b></span>
            <div className="qty"><button onClick={() => qty(i.dish_id, i.quantity - 1)}>−</button>{i.quantity}<button onClick={() => qty(i.dish_id, i.quantity + 1)}>+</button></div></div>)}
          <div className="title total"><b>Total</b><b>₹{cart.total}</b></div><button className="primary" disabled={!cart.items.length} onClick={checkout}><Lock size={15} />Proceed to Checkout</button></section>
        <section className="box track"><h3><Truck size={20} />Track Your Order</h3><img src={art("scooter")} alt="" />
          {["Order Placed", "Preparing", "Out for Delivery", "Delivered"].map((s, i) => <div key={s} className={i < stage || stage === 3 ? "step done" : i === stage ? "step now" : "step"}><i>{i <= stage && <Check size={13} />}</i>{s}</div>)}
          {!active && <small>Place an order to track it.</small>}</section>
        <section className="smart" onClick={() => { if (tip?.word) { setQ(tip.word); run(async () => { setDishes(await api("/api/food/search?q=" + tip.word)); setPage("results"); }); } }}>
          <b>Smart Recommendations ✨</b><span>{tip ? `${tip.reason}. Try ${tip.word || "our"} specials.` : "Loading…"}</span><img src={art("bowl")} alt="" /></section>
      </aside></div>
    </div>
    {preview && <div className="back"><section className="box"><h3>Confirm your order</h3>{preview.items.map((i) => <p key={i.dish_id}>{i.quantity} × {i.name}</p>)}
      <b>₹{preview.total} · about {preview.eta_minutes} min</b>{preview.warnings.map((w) => <p key={w}>⚠️ {w}</p>)}{preview.again && <p><b>Large order. Confirm once more.</b></p>}
      <button className="primary" onClick={place}>Yes, place order</button><button className="chip" onClick={() => setPreview(null)}>Not now</button></section></div>}
  </div>;
}

function Friend({ code, run, toast }) {
  const [f, set] = useState({ name: "", diet: "veg" }), [g, setG] = useState(null);
  const load = () => run(async () => setG(await api("/api/group/" + code)));
  useEffect(() => { load(); }, []);
  return <div className="auth"><form onSubmit={(e) => e.preventDefault()}><h2>Group order</h2><input placeholder="Your name" onChange={(e) => set({ ...f, name: e.target.value })} />
    <select onChange={(e) => set({ ...f, diet: e.target.value })}>{DIETS.map(([v, l]) => <option key={v} value={v}>{l}</option>)}</select>
    {g?.log.map((x, i) => <p key={i}>{x}</p>)}{g?.menu.map((d) => <button className="chip" key={d.id} onClick={() => run(async () => {
      setG(await api(`/api/group/${code}/items`, { ...f, dish_id: d.id })); toast("Added"); })}>{d.name} ₹{d.price} +</button>)}</form></div>;
}

function App() {
  const [signed, setSigned] = useState(!!token), [note, setNote] = useState("");
  const toast = (t) => { setNote(t); setTimeout(() => setNote(""), 3500); };
  const run = async (fn) => { try { await fn(); } catch (e) { toast(e.message); } };
  const code = new URLSearchParams(location.search).get("group");
  const logout = () => { localStorage.removeItem("token"); token = ""; setSigned(false); };
  return <>{code ? <Friend code={code} run={run} toast={toast} /> : signed ? <Main run={run} toast={toast} logout={logout} /> : <Auth run={run} done={() => setSigned(true)} />}
    {note && <div className="toast" role="status">{note}</div>}</>;
}
createRoot(document.getElementById("root")).render(<App />);
