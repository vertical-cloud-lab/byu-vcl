/* Agentic-session animation engine.
 *
 * A scene file calls E.stage({...}) once, adds components, and every component
 * registers an updater fn(t). S.render(t) runs them all, so each frame is a
 * pure function of t and the renderer (render.py) can step frames exactly.
 * Layout never changes over time: anything that will appear later already
 * holds its box (visibility: hidden), so scroll targets are stable.
 */
(function () {
  const E = (window.E = {});

  // ---------- math ----------
  E.clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
  E.lerp = (a, b, u) => a + (b - a) * u;
  E.ease = (x) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);
  E.easeOut = (x) => 1 - Math.pow(1 - x, 3);
  E.p = (t, t0, d, f = E.ease) => f(E.clamp((t - t0) / Math.max(d, 1e-6)));
  E.rng = (seed) => () => {
    seed |= 0; seed = (seed + 0x6d2b79f5) | 0;
    let r = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    r = (r + Math.imul(r ^ (r >>> 7), 61 | r)) ^ r;
    return ((r ^ (r >>> 14)) >>> 0) / 4294967296;
  };
  E.h = (tag, cls, html, parent) => {
    const e = document.createElement(tag);
    if (cls) e.className = cls;
    if (html != null) e.innerHTML = html;
    if (parent) parent.appendChild(e);
    return e;
  };
  E.icon = {
    claude: '<svg viewBox="0 0 24 24" width="62%" height="62%"><g stroke="#fff" stroke-width="2.8" stroke-linecap="round"><line x1="12" y1="2.5" x2="12" y2="21.5"/><line x1="2.5" y1="12" x2="21.5" y2="12"/><line x1="5.3" y1="5.3" x2="18.7" y2="18.7"/><line x1="18.7" y1="5.3" x2="5.3" y2="18.7"/></g></svg>',
    copilot: '<svg viewBox="0 0 24 24" width="64%" height="64%"><rect x="3" y="6" width="18" height="13" rx="5" fill="none" stroke="#fff" stroke-width="2.4"/><circle cx="9" cy="12.5" r="1.9" fill="#fff"/><circle cx="15" cy="12.5" r="1.9" fill="#fff"/></svg>',
  };
  E.esc = (s) => s.replace(/[&<>]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;" }[c]));

  // Optional category chips (E.stage chips: [{type: "CHECK"}], E.endcard type). Rename or replace them with
  // your own; a category is always shown with its name, never by color alone.
  E.TYPES = {
    ASK: { color: "#2a78d6" }, RUN: { color: "#eb6834" }, BUILD: { color: "#1baf7a" },
    CHECK: { color: "#eda100" }, CONNECT: { color: "#e87ba4" }, INVESTIGATE: { color: "#6250d6" },
  };
  E.dot = (k, size = 16) => `<i class="tdot" style="width:${size}px;height:${size}px;background:${E.TYPES[k].color}"></i>`;

  // in/out envelope: fade+rise in at t0, fade out at t1 (optional)
  E.env = (t, t0, t1 = Infinity, din = 0.5, dout = 0.4) => {
    const a = E.p(t, t0, din, E.easeOut);
    const b = t1 === Infinity ? 1 : 1 - E.p(t, t1, dout);
    return Math.min(a, b);
  };
  const setStyle = (el, k, v) => { if (el.__s?.[k] !== v) { (el.__s ||= {})[k] = v; el.style[k] = v; } };
  E.setStyle = setStyle;

  // ---------- word streaming ----------
  // Wrap every word (and img / pre line) under root in a unit; returns a
  // reveal(t) function for a stream starting at t0 at `wps` words per second.
  E.streamer = (root, t0, wps = 12, opts = {}) => {
    const units = [], gates = [];
    let count = 0;
    const walk = (node) => {
      for (const ch of [...node.childNodes]) {
        if (ch.nodeType === 3) {
          const parts = ch.textContent.split(/(\s+)/);
          const frag = document.createDocumentFragment();
          for (const p of parts) {
            if (!p) continue;
            if (/^\s+$/.test(p)) frag.appendChild(document.createTextNode(p));
            else { const s = E.h("span", "u", null); s.textContent = p; frag.appendChild(s); units.push({ el: s, w: 1 }); count++; }
          }
          ch.replaceWith(frag);
        } else if (ch.nodeType === 1) {
          gates.push({ el: ch, start: count });
          ch.style.visibility = "hidden";
          if (ch.tagName === "IMG" || ch.classList.contains("unit")) {
            units.push({ el: ch, w: Number(ch.dataset.w || 8), fade: 0.5, gateOnly: true }); count++;
          } else if (ch.tagName === "PRE") {
            const lines = ch.textContent.split("\n");
            ch.textContent = "";
            lines.forEach((ln, i) => {
              const s = E.h("span", "u", null, ch); s.textContent = ln || " ";
              units.push({ el: s, w: Number(ch.dataset.w || 2.5) }); count++;
              if (i < lines.length - 1) ch.appendChild(document.createTextNode("\n"));
            });
          } else walk(ch);
        }
      }
    };
    walk(root);
    let acc = 0;
    for (const u of units) { u.t = t0 + acc / wps; acc += u.w; }
    const end = t0 + acc / wps;
    const fade = opts.fade ?? 0.12;
    const reveal = (t) => {
      let n = 0;
      for (const u of units) {
        const on = t >= u.t;
        if (on) n++;
        if (u.gateOnly) { setStyle(u.el, "opacity", String(E.clamp((t - u.t) / (u.fade || fade)))); continue; }
        setStyle(u.el, "visibility", on ? "visible" : "hidden");
        setStyle(u.el, "opacity", on ? String(E.clamp((t - u.t) / fade)) : "0");
      }
      for (const g of gates) setStyle(g.el, "visibility", n > g.start ? "visible" : "hidden");
    };
    return { reveal, end, units };
  };

  // ---------- typing ----------
  // Human-paced typing with jitter and pauses after punctuation. Supports
  // **bold** and @mentions in the visible text.
  // opt.pauses = {"text": seconds}: hold after that text is typed (a beat for the audience).
  // opt.marks = [{text, t0, dur}]: highlight sweeps on typed text, drawn even while typing.
  E.typer = (targets, text, t0, cps = 22, seed = 7, opt = {}) => {
    const r = E.rng(seed);
    const times = [];
    const pauseAt = {};
    for (const [k, v] of Object.entries(opt.pauses || {})) { const i = text.indexOf(k); if (i >= 0) pauseAt[i + k.length - 1] = v; }
    let tt = t0;
    for (let i = 0; i < text.length; i++) {
      const c = text[i], prev = text[i - 1];
      let dt = (1 / cps) * (0.55 + 0.9 * r());
      if (prev && ".?!".includes(prev)) dt += 7 / cps;
      else if (prev === ",") dt += 3 / cps;
      if (pauseAt[i - 1]) dt += pauseAt[i - 1];
      times.push((tt += dt));
    }
    const marks = opt.marks || [];
    let curT = 0;
    const end = tt;
    const fmt = (s, typing) => {
      let h = E.esc(s);
      h = h.replace(/\*\*([^*]*)(\*\*|$)/g, (m, a) => `<b>${a}</b>`);
      h = h.replace(/(^|\s)(@[A-Za-z0-9_+:.-]+)(?=\s|$)/g, (m, sp, at) => `${sp}<span class="mention">${at}</span>`);
      h = h.replace(/…/g, '<span class="cut">…</span>');
      h = h.replace(/\n/g, "<br>");
      for (const mk of marks) {
        const e = E.esc(mk.text), u = E.p(curT, mk.t0, mk.dur || 0.8);
        if (u > 0 && h.includes(e)) h = h.replace(e, `<span style="background:linear-gradient(transparent 52%, rgba(255,226,122,.95) 52%) no-repeat;background-size:${(u * 100).toFixed(1)}% 100%">${e}</span>`);
      }
      return h;
    };
    let last = -2;
    const update = (t, caretOn = true) => {
      let n = 0;
      while (n < times.length && times[n] <= t) n++;
      const blink = caretOn && (t < end + 0.05 || Math.floor(t * 2.2) % 2 === 0);
      curT = t;
      const mk = marks.map((m) => Math.round(E.p(t, m.t0, m.dur || 0.8) * 30)).join(",");
      const key = n * 2 + (blink ? 1 : 0) + "|" + mk;
      if (key === last) return n;
      last = key;
      const s = text.slice(0, n);
      const html = (n === 0 && t < t0 ? "" : fmt(s, true)) + (blink ? '<span class="caret"></span>' : "");
      for (const el of targets) el.innerHTML = html || "&#8203;";
      return n;
    };
    const timeOf = (sub) => { const i = text.indexOf(sub); return i < 0 ? null : times[i + sub.length - 1]; };
    return { update, end, fmt, times, timeOf };
  };

  // ---------- time formatting ----------
  E.fmtClock = (ms, tz = "UTC") => {
    const d = new Date(ms);
    const day = new Intl.DateTimeFormat("en-US", { timeZone: tz, weekday: "short", month: "short", day: "numeric" }).format(d);
    const tm = new Intl.DateTimeFormat("en-US", { timeZone: tz, hour: "numeric", minute: "2-digit", second: "2-digit", timeZoneName: "short" }).format(d);
    return `${day} · ${tm}`;
  };
  E.fmtDur = (s) => {
    s = Math.max(0, Math.round(s));
    const d = Math.floor(s / 86400), h = Math.floor((s % 86400) / 3600), m = Math.floor((s % 3600) / 60), x = s % 60;
    if (d) return `${d}d ${h}h`;
    if (h) return `${h}h ${String(m).padStart(2, "0")}m`;
    if (m) return `${m}m ${String(x).padStart(2, "0")}s`;
    return `${x}s`;
  };

  // ---------- stage ----------
  E.stage = (cfg) => {
    const frame = document.getElementById("frame");
    const S = { cfg, frame, fns: [], duration: cfg.duration, lazy: [], waits: [] };
    S.on = (fn) => (S.fns.push(fn), fn);
    // S.late: updaters that place something from where other elements are drawn at t (the hero composer flying to
    // its card while the camera moves), so they run after every S.on updater, never off last frame's layout.
    S.late = [];
    S.onLate = (fn) => (S.late.push(fn), fn);
    // A frame can push promises (e.g. img.decode()) onto S.waits; render then
    // returns a promise the renderer awaits before taking the screenshot.
    S.render = (t) => {
      if (S.lazy.length) { S.lazy.forEach((f) => f()); S.lazy = []; }
      for (const f of S.fns) f(t);
      for (const f of S.late) f(t);
      if (S.waits.length) { const w = S.waits; S.waits = []; return Promise.all(w); }
    };

    // top bar. A stage with no `title` key (or compact: true) is "compact": one context line (repo ·
    // thread · date) and the type badge, no claim headline (the speaker says the point), and no side
    // panel: beats keep their narration cue but draw nothing, and a scene puts its evidence and task
    // labels inside the main picture (E.task, E.callout with x/y). A scene that passes a title, even
    // an empty one it fills itself, draws as before.
    S.compact = cfg.compact ?? !("title" in cfg);
    const top = E.h("div", "topbar" + (S.compact ? " compact" : ""), null, frame);
    const row1 = E.h("div", "row1", null, top);
    E.h("div", "where", cfg.where || "", row1);
    const chips = E.h("div", "chips", null, row1);
    if (!S.compact) E.h("div", "title", cfg.title || "", top);
    for (const c of cfg.chips || []) {
      if (c.type) { const el = E.h("span", "chip tchip", `${E.dot(c.type, 26)}${c.type}`, chips); el.style.borderColor = E.TYPES[c.type].color; continue; }
      const el = E.h("span", "chip" + (c.solid ? " solid" : ""), c.text, chips);
      el.style.color = c.color; if (c.solid) el.style.background = c.color;
    }
    if (cfg.status) E.h("span", "tag-status " + (cfg.status === "SIMULATED" ? "sim" : cfg.status === "DESIGN" ? "design" : ""), cfg.status, chips);

    // thread viewport
    S.viewport = E.h("div", "viewport fadeedge" + (S.compact ? " compact" : ""), null, frame);
    S.thread = E.h("div", "thread", null, S.viewport);
    S.side = E.h("div", "side", null, frame);
    if (S.compact) S.side.style.display = "none";
    // compact: center the thread column unless the scene places it (cfg.threadX)
    if (S.compact) S.viewport.style.left = (cfg.threadX ?? 395) + "px";
    return S;
  };

  // ---------- thread items ----------
  const header = (card, o) => {
    const hd = E.h("div", "hd", null, card);
    const av = E.h("div", "avatar " + (o.agent ? o.agent : ""), o.avatar || "", hd);
    if (o.color) av.style.background = o.color;
    E.h("span", "who", o.who, hd);
    if (o.role && o.role.toLowerCase() !== String(o.who).toLowerCase()) E.h("span", "role", o.role, hd);
    E.h("span", "verb", o.verb || "", hd);
    E.h("span", "when", o.when || "", hd);
    return hd;
  };

  // A person's comment, typed live. Options: who, role, avatar, color, when,
  // text, t0 (typing starts), cps, hero {s, until, dur}, react ("👀 1", if the record has it), btn, seed.
  E.human = (S, o) => {
    const item = E.h("div", "item", null, S.thread);
    const card = E.h("div", "card composer", null, item);
    const hd = header(card, o);
    const bd = E.h("div", "bd", null, card);
    const txt = E.h("div", "", null, bd);
    const btnrow = E.h("div", "btnrow", null, card);
    E.h("span", "btn", o.btn || "Comment", btnrow);   // o.btn: e.g. "Submit new issue"
    const reacts = E.h("div", "reactions", null, item);
    // o.react: a reaction pill shown after posting (e.g. "👀 1"), only if the record has one
    const rx = E.h("span", "reaction", o.react || "", reacts);
    if (!o.react) reacts.style.display = "none";

    const targets = [txt];
    let hero = null, dimSlot = -1;
    if (o.hero) {
      hero = E.h("div", "item", null, S.frame);
      hero.style.cssText = "position:absolute;left:0;top:0;width:1110px;z-index:15;transform-origin:0 0;";
      const hc = card.cloneNode(true);
      hero.appendChild(hc);
      targets.push(hc.querySelector(".bd > div"));
      hero.__hd = hc.querySelector(".hd"); hero.__btn = hc.querySelector(".btnrow");
      S.__dim ||= (() => { const d = E.h("div", "abs", null, S.frame); d.style.cssText = "inset:0;background:var(--bg);z-index:14;opacity:0;"; return d; })();
      // one dim layer serves every hero: each keeps its own level and the layer shows the highest
      dimSlot = (S.__dimv ||= []).push(0) - 1;
    }
    const ty = E.typer(targets, o.text, o.t0, o.cps || 22, o.seed || 7, { pauses: o.pauses, marks: o.marks });
    const submit = o.submit ?? ty.end + 0.6;
    item.__submit = submit; item.__typedEnd = ty.end; item.__ty = ty;
    // The box holds the finished text's height from the start, as a comment box does, so the composer (and the hero
    // centered on it, and everything under it in the thread) never moves while the text is typed. Measured on the
    // first frame, after the fonts have loaded (S.lazy runs then).
    S.lazy.push(() => {
      for (const el of targets) {
        el.innerHTML = ty.fmt(o.text) + '<span class="caret"></span>';
        el.style.minHeight = el.offsetHeight + "px";
        el.innerHTML = "";
      }
    });

    S.on((t) => {
      ty.update(t, t < submit);
      const posted = E.p(t, submit, 0.35);
      for (const h of [hd, hero?.__hd].filter(Boolean)) setStyle(h, "opacity", String(0.35 + 0.65 * posted));
      for (const b of [btnrow, hero?.__btn].filter(Boolean)) setStyle(b, "opacity", String(1 - posted));
      setStyle(rx, "opacity", String(E.p(t, submit + (o.reactDelay ?? 1.0), 0.3)));
      setStyle(rx, "transform", `scale(${0.6 + 0.4 * E.p(t, submit + (o.reactDelay ?? 1.0), 0.3, E.easeOut)})`);
      setStyle(item, "opacity", String(E.p(t, o.appear ?? o.t0 - 0.6, 0.4)));
    });

    if (hero) {
      // Hero: the composer sits enlarged at frame center while typing, then
      // flies into its real place in the thread.
      const hs = o.hero.s || 1.35, until = o.hero.until ?? submit + 0.4, dur = o.hero.dur || 0.9;
      S.onLate((t) => {
        const r0 = card.getBoundingClientRect(), fr = S.frame.getBoundingClientRect();
        const sc = fr.width / 1920;
        const tx = (r0.left - fr.left) / sc, ty0 = (r0.top - fr.top) / sc;
        const w = 1110 * hs, hgt = (r0.height / sc) * hs;
        const hx = (1920 - w) / 2, hy = Math.max(150, (1080 - hgt) / 2 - 40);
        const u = E.p(t, until, dur);
        const x = E.lerp(hx, tx, u), y = E.lerp(hy, ty0, u), s = E.lerp(hs, 1, u);
        const vis = t >= (o.appear ?? o.t0 - 0.6) && u < 1;
        setStyle(hero, "transform", `translate(${x}px,${y}px) scale(${s})`);
        setStyle(hero, "opacity", vis ? String(E.p(t, o.appear ?? o.t0 - 0.6, 0.4)) : "0");
        setStyle(card, "visibility", vis ? "hidden" : "visible");
        S.__dimv[dimSlot] = vis ? 0.82 * (1 - u) * E.p(t, o.appear ?? o.t0 - 0.6, 0.4) : 0;
        setStyle(S.__dim, "opacity", String(Math.max(...S.__dimv)));
      });
    }
    item.__end = submit; item.__hero = hero;
    return item;
  };

  // A comment that is already written (no typing); fades in at t0.
  E.posted = (S, o) => {
    const item = E.h("div", "item", null, S.thread);
    const card = E.h("div", "card", null, item);
    header(card, o);
    const bd = E.h("div", "bd answer", o.html, card);
    let st = null;
    if (o.stream) st = E.streamer(bd, o.stream.t0, o.stream.wps || 12);
    S.on((t) => {
      setStyle(item, "opacity", String(E.p(t, o.t0, 0.5)));
      setStyle(item, "transform", `translateY(${(1 - E.p(t, o.t0, 0.5, E.easeOut)) * 24}px)`);
      if (st) st.reveal(t);
    });
    item.__body = bd; item.__stream = st;
    return item;
  };

  // A divider such as "11 days later".
  E.divider = (S, text, t0) => {
    const d = E.h("div", "item", `<div style="display:flex;align-items:center;gap:22px;color:var(--muted);font-size:48px;font-weight:600"><span style="flex:1;height:3px;background:var(--line)"></span>${text}<span style="flex:1;height:3px;background:var(--line)"></span></div>`, S.thread);
    S.on((t) => setStyle(d, "opacity", String(E.p(t, t0, 0.5))));
    return d;
  };

  // The agent's tracking comment: working spinner + live checklist, then the
  // "finished" line and the answer streaming in.
  // o: { kind: 'claude'|'copilot' or any name, who, avatar (text or svg), color, working, when, t0, doneAt,
  //      finished, steps:[{text,a,c}], answer (html), streamAt, wps, foot }
  E.agent = (S, o) => {
    const item = E.h("div", "item", null, S.thread);
    const card = E.h("div", "card", null, item);
    const kind = o.kind || "claude";
    const who = o.who || (kind === "claude" ? "claude" : kind === "copilot" ? "Copilot" : kind);
    header(card, { who, role: "agent", agent: E.icon[kind] ? kind : "agent", color: o.color,
      avatar: o.avatar ?? E.icon[kind] ?? who.slice(0, 1).toUpperCase(), when: o.when });
    const bd = E.h("div", "bd", null, card);
    const status = E.h("div", "status", null, bd);
    const spin = E.h("span", "spin", null, status);
    const stTxt = E.h("span", "", "", status);
    const working = o.working || `${who === "claude" ? "Claude" : who} is working…`;
    const rule = E.h("div", "rule", null, bd);
    if (!(o.steps || []).length) rule.style.display = "none";
    const ul = E.h("ul", "check", null, bd);
    // a step {cut: true, a} is a "…" row marking checklist lines the scene leaves out; it never ticks
    const rows = (o.steps || []).map((s) => {
      if (s.cut) return { ...s, li: E.h("li", "cutrow", "…", ul) };
      const li = E.h("li", "", null, ul);
      const box = E.h("span", "box", null, li);
      const tick = E.h("span", "tick", "✓", box);
      E.h("span", "txt", s.text, li);
      return { ...s, li, box, tick };
    });
    const steps = rows.filter((s) => !s.cut), cuts = rows.filter((s) => s.cut);
    const ans = E.h("div", "answer", o.answer || "", bd);
    const st = E.streamer(ans, o.streamAt ?? o.doneAt + 0.4, o.wps || 14);
    let foot = null;
    if (o.foot) foot = E.h("div", "foot", o.foot, card);
    // Compact stages: the card is drawn only down to the last word that has streamed in (plus a
    // rounded bottom edge), so the reply's reserved space never shows as an empty white box.
    // Layout is unchanged, so camera targets don't move. o.grow = false turns it off.
    const grow = S.compact && o.grow !== false;
    let edge = null;
    if (grow) {
      edge = E.h("div", "", null, item);
      edge.style.cssText = "position:absolute;left:0;right:0;top:0;height:26px;border:3px solid var(--line);border-top:0;border-radius:0 0 22px 22px;pointer-events:none";
    }

    S.on((t) => {
      setStyle(item, "opacity", String(E.p(t, o.t0, 0.5)));
      setStyle(item, "transform", `translateY(${(1 - E.p(t, o.t0, 0.5, E.easeOut)) * 24}px)`);
      const done = t >= o.doneAt;
      setStyle(spin, "display", done ? "none" : "block");
      setStyle(spin, "transform", `rotate(${(t * 400) % 360}deg)`);
      const html = done ? `<span class="done">✓</span> ${o.finished}` : working;
      if (stTxt.__h !== html) { stTxt.__h = html; stTxt.innerHTML = html; }
      for (const s of steps) {
        setStyle(s.li, "opacity", String(E.p(t, s.a, 0.35)));
        const on = E.p(t, s.c, 0.25, E.easeOut);
        setStyle(s.box, "background", on > 0 ? `rgba(47,125,79,${on})` : "#fff");
        setStyle(s.box, "borderColor", on > 0.5 ? "var(--ok)" : "#B9B7AE");
        setStyle(s.tick, "transform", `scale(${on})`);
        // the step in progress is drawn heavier: from a until it ticks (s.busy = [t0, t1] overrides), never after the
        // agent has finished. A stroke, not font-weight, so the line never re-wraps and the layout stays fixed.
        const [b0, b1] = s.busy || [s.a, Math.min(s.c ?? Infinity, o.doneAt)];
        setStyle(s.li, "webkitTextStroke", t >= b0 && t < b1 ? "1.1px currentColor" : "0px currentColor");
      }
      for (const s of cuts) setStyle(s.li, "opacity", String(E.p(t, s.a, 0.35)));
      st.reveal(t);
      if (foot) setStyle(foot, "opacity", String(E.p(t, st.end, 0.5)));
      if (grow) {
        const sc = S.frame.getBoundingClientRect().width / 1920 || 1, top = card.getBoundingClientRect().top;
        const H = card.offsetHeight;
        let last = null;
        for (const u of st.units) { if (t >= u.t) last = u; else break; }
        const below = (el, pad) => (el.getBoundingClientRect().bottom - top) / sc + pad;
        const done = t >= st.end + (foot ? 0.2 : 0);
        let shown = null;   // before the reply streams: down to the last checklist step that has appeared
        for (const st0 of rows) if (t >= st0.a) shown = st0.li;
        const b = done ? H : last ? below(last.el, 26) : below(shown || status, 26);
        const cut = Math.max(0, H - Math.min(H, b));
        setStyle(card, "clipPath", cut > 1 ? `inset(0 0 ${cut.toFixed(1)}px 0 round 0 0 22px 22px)` : "none");
        setStyle(edge, "display", cut > 1 ? "block" : "none");
        setStyle(edge, "top", `${(H - cut - 26).toFixed(1)}px`);
      }
    });
    item.__answer = ans; item.__stream = st; item.__steps = steps;
    return item;
  };

  // ---------- emphasis ----------
  E.hl = (S, el, t0, dur = 0.7) => {
    el.classList.add("hl");
    S.on((t) => setStyle(el, "backgroundSize", `${E.p(t, t0, dur) * 100}% 100%`));
  };

  // ---------- glyph ink ----------
  // Where the glyphs of `text` sit in their line's box, in el's font: {top, bottom, h}, px from the top
  // of the content area (h: the content area's height, to scale a transformed box). From canvas
  // measureText's actual ascent and descent, so g, y and p descenders count and empty leading doesn't.
  const inkCtx = document.createElement("canvas").getContext("2d");
  const inkMemo = new Map();
  E.ink = (el, text) => {
    const cs = getComputedStyle(el);
    const font = `${cs.fontStyle} ${cs.fontWeight} ${cs.fontSize} ${cs.fontFamily}`;
    const key = font + "\u0000" + text;
    if (inkMemo.has(key)) return inkMemo.get(key);
    inkCtx.font = font;
    const m = inkCtx.measureText(text);
    const fa = m.fontBoundingBoxAscent, fd = m.fontBoundingBoxDescent;
    const r = fa + fd > 0 ? { top: fa - m.actualBoundingBoxAscent, bottom: fa + m.actualBoundingBoxDescent, h: fa + fd } : null;
    inkMemo.set(key, r);
    return r;
  };
  // Every line of text under root, as glyph-ink intervals [{top, bottom, soft}] in root's own (untransformed)
  // coordinates. Text that is laid out but not shown yet (streamed words, later checklist items) counts,
  // since it will appear in place; text inside something still at opacity 0 (a comment not posted yet) is
  // soft; subtrees marked data-cam-skip (alternatives never shown together) don't count.
  E.inkLines = (root) => {
    // measure the settled layout: lift the entrance offsets (translateY while a card fades in) for a moment
    const moved = [...root.querySelectorAll("*")].filter((e) => e.style && e.style.transform);
    const saved = moved.map((e) => e.style.transform);
    moved.forEach((e) => (e.style.transform = "none"));
    const out = [], rr = root.getBoundingClientRect(), k = rr.height / (root.offsetHeight || rr.height || 1);
    const w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT), rg = document.createRange();
    const zero = new Map();
    const unseen = (el) => { // opacity 0 on el or an ancestor below root
      if (!el || el === root) return false;
      if (!zero.has(el)) zero.set(el, Number(getComputedStyle(el).opacity) === 0 || unseen(el.parentElement));
      return zero.get(el);
    };
    for (let n = w.nextNode(); n; n = w.nextNode()) {
      const txt = n.textContent.trim();
      if (!txt) continue;
      const el = n.parentElement;
      if (!el || el.closest("[data-cam-skip]")) continue;
      const ik = E.ink(el, txt), soft = unseen(el);
      rg.selectNodeContents(n);
      for (const R of rg.getClientRects()) {
        if (R.height < 1 || R.width < 1) continue;
        const sc = ik ? R.height / ik.h : 1;
        out.push({ top: (R.top + (ik ? ik.top * sc : 0) - rr.top) / k, bottom: (R.top + (ik ? ik.bottom * sc : R.height) - rr.top) / k, soft });
      }
    }
    moved.forEach((e, i) => (e.style.transform = saved[i]));
    return out;
  };

  // Vertical camera on the thread: keyframes [{t, dur, el, at:'top'|'center'|'bottom', dy}]
  // No line is ever shown sliced at the panel's edges:
  // - each resting position is snapped (by up to E.SNAP px, 128) so both edges fall between lines of text,
  //   keeping the key's element in view (snap: false on a key turns this off);
  // - while the camera moves, both edges fade over E.FADE px (more than a line's glyphs), so a line
  //   sliding out fades instead of being cut; the fades shrink to zero as it comes to rest.
  //   A resting position that can't be snapped keeps the fade on the edge that would cut a line,
  //   and render.py's check reports it (a parked camera may not show half a line, faded or not).
  E.FADE = 72; E.SNAP = 128;
  E.camera = (S, keys) => {
    let vh = S.viewport.clientHeight || 726;
    const GAP = 3; // clearance between an edge and the nearest glyph at rest
    // A key with live: true is measured every frame (for an element that is still
    // growing, such as a comment being typed); other keys are measured once.
    const yOf = (k) => {
      if (k.y != null) return { y: k.y };
      let top = 0;
      for (let n = k.el; n && n !== S.thread; n = n.offsetParent) top += n.offsetTop;
      const h = k.el.offsetHeight;
      const y = k.at === "center" ? top + h / 2 - vh / 2 : k.at === "bottom" ? top + h - vh + 30 : top - 24;
      return { y: Math.max(0, y + (k.dy || 0)), top, bottom: top + h };
    };
    const cut = (lines, e) => lines.some((l) => e > l.top - GAP && e < l.bottom + GAP);
    const snap = (k, m) => {
      const all = E.inkLines(S.thread), shown = all.filter((l) => !l.soft);
      const y = m.y;
      let lo = Math.max(0, y - E.SNAP), hi = y + E.SNAP;
      // keep the key's element as much in view as the scene placed it
      if (k.el && k.at === "bottom") lo = Math.max(lo, Math.min(y, m.bottom + 4 - vh));
      else if (k.el && k.at !== "center") hi = Math.min(hi, Math.max(y, m.top - 4));
      // clear every line if possible, else only the ones on screen (not comments that haven't appeared)
      let best = null, pass = 0;
      for (const lines of [all, shown]) {
        pass++;
        const ok = (yy) => yy >= lo - 0.01 && yy <= hi + 0.01 && !cut(lines, yy) && !cut(lines, yy + vh);
        best = ok(y) ? y : null;
        if (best === null && k.snap !== false) {
          // a free stretch for both edges ends at a line's edge (top or bottom of the panel) or at lo/hi
          const cands = [lo, hi];
          for (const l of lines) for (const e of [l.top - GAP, l.bottom + GAP]) cands.push(e, e - vh);
          for (const c of cands) if (ok(c) && (best === null || Math.abs(c - y) < Math.abs(best - y))) best = c;
        }
        if (best !== null) break;
      }
      const yy = best ?? y;
      (S.__snaps ||= []).push({ key: keys.indexOf(k), raw: Math.round(y), y: Math.round(yy), snapped: best !== null, pass }); // for debugging
      return { y: yy, fadeTop: cut(shown, yy) ? E.FADE : 0, fadeBottom: cut(shown, yy + vh) ? E.FADE : 0 };
    };
    // Keys are measured when first reached, after any typing above them has finished.
    const ms = keys.map(() => null);
    let rest0 = null;
    const val = (i) => (keys[i].live ? { ...yOf(keys[i]), fadeTop: E.FADE, fadeBottom: E.FADE } : (ms[i] ??= snap(keys[i], yOf(keys[i]))));
    // Before the first key the thread rests at its top; if a line (one still streaming in, say) would sit
    // on the bottom edge there, the thread starts up to E.SNAP / 2 px lower instead.
    const first = () => {
      vh = S.viewport.clientHeight || vh;
      const all = E.inkLines(S.thread), shown = all.filter((x) => !x.soft);
      let y0 = 0;
      for (const lines of [all, shown]) {
        if (!cut(lines, vh)) { y0 = 0; break; }
        let best = null;
        for (const l of lines) { const c = l.top - GAP - vh; if (c <= 0 && c >= -E.SNAP / 2 && !cut(lines, c + vh) && (best === null || c > best)) best = c; }
        if (best !== null) { y0 = best; break; }
      }
      (S.__snaps ||= []).push({ key: -1, raw: 0, y: Math.round(y0), snapped: !cut(shown, y0 + vh) });
      return { y: y0, fadeTop: 0, fadeBottom: cut(shown, y0 + vh) ? E.FADE : 0 };
    };
    const at = (t) => {
      let cur = (rest0 ??= first()), y = cur.y;
      keys.forEach((k, i) => {
        if (t >= k.t) { const from = i ? val(i - 1).y : rest0.y; cur = val(i); y = E.lerp(from, cur.y, E.p(t, k.t, k.dur ?? 1.0)); }
      });
      return { y, cur };
    };
    const vp = S.viewport.style;
    let lastF = "", lastM = "";
    S.on((t) => {
      const { y, cur } = at(t);
      // fade in over the first 0.12 s of each move and out over its last 0.12 s (the camera has barely
      // left, or has all but reached, a snapped position then); a live key keeps it on until the next key
      let w = 0;
      keys.forEach((k, i) => {
        if (t < k.t) return;
        const next = keys[i + 1] ? keys[i + 1].t : Infinity;
        const end = k.live ? next : k.t + (k.dur ?? 1.0);
        if (t > end) return;
        if (!k.live && Math.abs(val(i).y - (i ? val(i - 1).y : rest0.y)) < 2) return; // a key that doesn't move
        w = Math.max(w, Math.min(E.clamp((t - k.t) / 0.12), k.live ? 1 : E.clamp((end - t) / 0.12)));
      });
      const m = E.FADE * w;
      const ft = Math.max(m, cur.fadeTop), fb = Math.max(m, cur.fadeBottom);
      setStyle(S.thread, "transform", `translateY(${-y}px)`);
      const f = ft.toFixed(1) + "|" + fb.toFixed(1);
      if (f !== lastF) { lastF = f; vp.setProperty("--fade-top", ft.toFixed(1) + "px"); vp.setProperty("--fade-bottom", fb.toFixed(1) + "px"); }
      // parked or moving, for render.py's clipped-text check: a line cut while parked is a cut even if faded
      const mv = w > 0 ? "moving" : "rest";
      if (mv !== lastM) { lastM = mv; S.viewport.dataset.cam = mv; }
    });
  };

  // ---------- evidence: a photo, plot or screenshot ----------
  // o: {src, x, y, w, h, t0, t1, fit: 'contain' (default) | 'cover', crop: [x, y, w, h] in source pixels (show only
  // that region, e.g. the plot inside a screenshot), zoom: {to: [x, y, w, h], t0, dur} (move from crop to `to`: a
  // slow push-in on the detail that matters), caption (drawn under the picture), z}. With 'contain' the picture
  // takes the region's shape, centered in the x/y/w/h area. Keep src local (download it first).
  E.image = (S, o) => {
    const el = E.h("div", "abs evidence", null, S.frame);
    el.style.cssText += `left:${o.x}px;top:${o.y}px;width:${o.w}px;height:${o.h}px;z-index:${o.z ?? 6}`;
    const box = E.h("div", "ev-box", null, el);
    const img = E.h("img", "", null, box);
    img.src = o.src;
    const cap = o.caption ? E.h("div", "ev-cap", o.caption, el) : null;
    S.on((t) => {
      setStyle(el, "opacity", String(E.env(t, o.t0, o.t1 ?? Infinity, 0.5, 0.4)));
      const iw = img.naturalWidth, ih = img.naturalHeight;
      if (!iw) return;
      let r = o.crop || [0, 0, iw, ih];
      if (o.zoom) { const u = E.p(t, o.zoom.t0, o.zoom.dur ?? 1.5); r = r.map((v, i) => E.lerp(v, o.zoom.to[i], u)); }
      const cover = o.fit === "cover", k = (cover ? Math.max : Math.min)(o.w / r[2], o.h / r[3]);
      const bw = cover ? o.w : r[2] * k, bh = cover ? o.h : r[3] * k, bx = (o.w - bw) / 2, by = (o.h - bh) / 2;
      setStyle(box, "left", `${bx.toFixed(1)}px`); setStyle(box, "top", `${by.toFixed(1)}px`);
      setStyle(box, "width", `${bw.toFixed(1)}px`); setStyle(box, "height", `${bh.toFixed(1)}px`);
      setStyle(img, "width", `${(iw * k).toFixed(1)}px`); setStyle(img, "height", `${(ih * k).toFixed(1)}px`);
      setStyle(img, "transform", `translate(${((bw - r[2] * k) / 2 - r[0] * k).toFixed(1)}px,${((bh - r[3] * k) / 2 - r[1] * k).toFixed(1)}px)`);
      if (cap) { setStyle(cap, "left", `${bx.toFixed(1)}px`); setStyle(cap, "top", `${(by + bh + 14).toFixed(1)}px`); }
    });
    return el;
  };

  // A video tile played from a folder of JPEG frames, so every rendered frame is exact:
  // frame k = floor((t - t0) * fps) + 1, held on the last one. Make the frames with ffmpeg, e.g.
  //   ffmpeg -ss 12.0 -t 6 -i run.mp4 -vf "fps=30,scale=960:-2" -q:v 3 frames/run/%04d.jpg
  // and pass dir: "../frames/run" (relative to engine/stage.html), n: the number of files.
  // o: {x, y, w, h, dir, n, t0, t1, fps}
  // o.t0/o.t1: on screen; o.play: when frame 1 starts playing (default t0), holding frame 1
  // before and the last frame after. o.dim grays the tile while it isn't playing.
  // o.audio = {src, srcAt, from, to}: the source file's audio from..to (seconds in src), where
  // srcAt is the source time of frame 1 (the -ss the frames were cut at). It is
  // recorded as a cue for narration/mix.py, placed so the sound stays in sync with the frames.
  E.videoTile = (S, o) => {
    const el = E.h("div", "abs", null, S.frame);
    el.style.cssText += `left:${o.x}px;top:${o.y}px;width:${o.w}px;height:${o.h}px;border-radius:18px;overflow:hidden;background:#1C1D21;box-shadow:0 10px 34px rgba(0,0,0,.2);z-index:${o.z || 5}`;
    const img = E.h("img", "", null, el);
    img.style.cssText = "width:100%;height:100%;object-fit:cover;display:block";
    const play = o.play ?? o.t0, fps = o.fps || 30, stop = play + o.n / fps;
    if (o.audio) (S.cues ||= []).push({ kind: "audio", t0: play + (o.audio.from - o.audio.srcAt), t1: play + (o.audio.to - o.audio.srcAt), src: o.audio.src, from: o.audio.from, to: o.audio.to, gain: o.audio.gain ?? 0 });
    let cur = "";
    S.on((t) => {
      E.setStyle(el, "opacity", String(E.env(t, o.t0 - 0.3, o.t1, 0.4, 0.4)));
      if (o.dim) { const on = E.env(t, play - 0.2, stop + 0.4, 0.3, 0.5); E.setStyle(img, "filter", `grayscale(${0.7 * (1 - on)}) brightness(${1 - 0.3 * (1 - on)})`); }
      if (t < o.t0 - 0.6 || t > o.t1 + 0.5) return;
      const k = E.clamp(Math.floor((t - play) * fps) + 1, 1, o.n);
      const src = `${o.dir}/${String(k).padStart(4, "0")}.jpg`;
      if (cur !== src) { cur = src; img.src = src; S.waits.push(img.decode().catch(() => 0)); }
    });
    return el;
  };

  // ---------- side panel ----------
  E.beat = (S, o) => {
    (S.cues ||= []).push({ kind: "beat", n: o.n, t0: o.t0, t1: o.t1 ?? null, text: o.verb });
    if (S.compact) return null;   // compact stage: the cue stays for the narration, nothing is drawn
    const b = E.h("div", "beat", `<div class="n">${o.n}</div><div><div class="v">${o.verb}</div>${o.sub ? `<div class="s">${o.sub}</div>` : ""}</div>`, S.side);
    S.on((t) => {
      const a = E.env(t, o.t0, o.t1 ?? Infinity);
      setStyle(b, "opacity", String(a));
      setStyle(b, "transform", `translateY(${(1 - E.p(t, o.t0, 0.5, E.easeOut)) * 20}px)`);
    });
    return b;
  };
  E.callout = (S, o) => {
    // o.x / o.y / o.w place it inside the main picture (frame coordinates) instead of the side panel
    const inPic = o.x != null;
    const c = E.h("div", "callout", o.html, inPic ? S.frame : S.side);
    c.style.top = (inPic ? o.y ?? 120 : o.top ?? 170) + "px";
    if (inPic) { c.style.left = o.x + "px"; c.style.zIndex = String(o.z ?? 7); }
    if (o.w) c.style.width = o.w + "px";
    S.on((t) => {
      const a = E.env(t, o.t0, o.t1 ?? Infinity, 0.6, 0.4);
      setStyle(c, "opacity", String(a));
      setStyle(c, "transform", `translateY(${(1 - E.p(t, o.t0, 0.6, E.easeOut)) * 30}px) scale(${0.96 + 0.04 * E.p(t, o.t0, 0.6, E.easeOut)})`);
    });
    if (o.count) {
      // animated number: o.count = {sel, from, to, t0, dur, fmt}
      const el = c.querySelector(o.count.sel);
      S.on((t) => { const v = E.lerp(o.count.from, o.count.to, E.p(t, o.count.t0, o.count.dur || 1.2, E.easeOut)); const s = o.count.fmt ? o.count.fmt(v) : String(Math.round(v)); if (el.__v !== s) { el.__v = s; el.textContent = s; } });
    }
    return c;
  };

  // A terminal-style log tail: lines arrive at `lps` lines/s from t0, the box
  // keeps the last `rows`, and text matching `hl` is marked.
  E.logtail = (S, o) => {
    const inPic = o.x != null;
    const box = E.h("div", "callout logtail", null, inPic ? S.frame : S.side);
    box.style.top = (inPic ? o.y ?? 120 : o.top ?? 170) + "px";
    if (inPic) { box.style.left = o.x + "px"; box.style.zIndex = String(o.z ?? 7); }
    if (o.w) box.style.width = o.w + "px";
    if (o.title) E.h("div", "lt-title", o.title, box);
    const pre = E.h("pre", "", "", box);
    const rows = o.rows || 12;
    pre.style.height = rows * 1.5 + "em";
    const fmt = (ln) => { let h = E.esc(ln); if (o.hl) h = h.replace(o.hl, (m) => `<span class="lt-hl">${m}</span>`); return h; };
    let lastN = -1;
    S.on((t) => {
      setStyle(box, "opacity", String(E.env(t, o.t0 - 0.3, o.t1 ?? Infinity, 0.5, 0.4)));
      const n = E.clamp(Math.floor((t - o.t0) * o.lps) + 1, 0, o.lines.length);
      if (n === lastN) return; lastN = n;
      const vis = o.lines.slice(Math.max(0, n - rows), n);
      pre.innerHTML = vis.map(fmt).join(String.fromCharCode(10));
    });
    return box;
  };

  // ---------- task labels (compact stages) ----------
  // A task from the prompt, drawn on or right under the evidence it refers to; its box ticks at tc.
  // o: {x, y, w, label, icon, t0, t1, tc, parent (an element to attach to; x/y are then inside it), z, on}
  // o.on = [a, c]: the label turns the agent color while the agent works on it (a <= t < c).
  E.task = (S, o) => {
    const el = E.h("div", "task", `<span class="box"><span class="tick">✓</span></span>${o.icon ? `<span class="ic">${o.icon}</span>` : ""}<span class="tx">${o.label}</span>`, o.parent || S.frame);
    el.style.cssText += `left:${o.x ?? 0}px;top:${o.y ?? 0}px;${o.w ? `width:${o.w}px;` : ""}z-index:${o.z ?? 8}`;
    const box = el.querySelector(".box"), tick = el.querySelector(".tick");
    S.on((t) => {
      setStyle(el, "opacity", String(E.env(t, o.t0, o.t1 ?? Infinity, 0.4, 0.4)));
      const on = o.tc == null ? 0 : E.p(t, o.tc, 0.3, E.easeOut);
      setStyle(box, "background", on > 0 ? `rgba(47,125,79,${on})` : "#fff");
      setStyle(box, "borderColor", on > 0.5 ? "var(--ok)" : "#B9B7AE");
      setStyle(tick, "transform", `scale(${on})`);
      if (o.on) setStyle(el, "color", t >= o.on[0] && t < o.on[1] ? "var(--agent)" : "var(--ink)");
    });
    return el;
  };

  // ---------- timeline ----------
  // map: [[sceneT, realISO], ...] piecewise linear; marks: [{t, label}]. A third element names the stretch that
  // ends there ([9.3, "2026-03-04T12:31:00Z", "2 hours later"]); otherwise the label is the speed, or, for a
  // jump too fast to read as a speed, "skipping" and the real time skipped.
  E.timeline = (S, o) => {
    const tl = E.h("div", "tl", null, S.frame);
    const clock = E.h("div", "clock", "", tl);
    const speed = E.h("div", "speed", "", tl);
    E.h("div", "track", null, tl);
    const fill = E.h("div", "fill", null, tl);
    const D = S.duration, W = 1792;
    const map = o.map.map(([s, iso]) => [s, Date.parse(iso)]);
    const real = (t) => {
      if (t <= map[0][0]) return map[0][1];
      for (let i = 1; i < map.length; i++) if (t <= map[i][0]) return E.lerp(map[i - 1][1], map[i][1], (t - map[i - 1][0]) / (map[i][0] - map[i - 1][0]));
      return map[map.length - 1][1];
    };
    const seg = (t) => { for (let i = 1; i < map.length; i++) if (t < map[i][0]) return i; return 0; };
    const rate = (t) => { const i = seg(t); return i ? (map[i][1] - map[i - 1][1]) / 1000 / (map[i][0] - map[i - 1][0]) : 0; };
    const named = o.map.map((m) => m[2]);
    (o.marks || []).forEach((m) => (S.cues ||= []).push({ kind: "mark", t0: m.t, text: m.label }));
    const marks = (o.marks || []).map((m) => {
      const mk = E.h("div", "mk", null, tl), ml = E.h("div", "ml", m.label, tl);
      const x = (m.t / D) * W;
      mk.style.left = x + "px";
      return { ...m, mk, ml, x };
    });
    // place labels centered on their marks, nudging right to avoid overlaps
    S.lazy.push(() => {
      let prevRight = -Infinity;
      for (const m of [...marks].sort((a, b) => a.x - b.x)) {
        const w = m.ml.offsetWidth;
        let left = E.clamp(m.x - w / 2, 0, W - w);
        if (left < prevRight + 18) left = prevRight + 18;
        m.ml.style.left = left + "px"; prevRight = left + w;
      }
    });
    const r0 = map[0][1];
    S.on((t) => {
      setStyle(fill, "width", `${E.clamp(t / D) * W}px`);
      for (const m of marks) { m.mk.classList.toggle("on", t >= m.t); setStyle(m.ml, "color", t >= m.t ? "var(--ink)" : "var(--muted)"); }
      const r = real(t);
      const html = `<b>${E.fmtClock(r, o.tz)}</b>&nbsp;&nbsp;<span style="color:var(--muted)">elapsed ${E.fmtDur((r - r0) / 1000)}</span>`;
      if (clock.__h !== html) { clock.__h = html; clock.innerHTML = html; }
      let i = seg(t), k = rate(t);
      // a jump is over in a few frames, so its label stays up for 0.8 s into the next stretch
      if (i > 1 && !named[i] && k <= 5400 && t - map[i - 1][0] < 0.8 && rate(map[i - 1][0] - 1e-6) > 5400) { i -= 1; k = rate(map[i][0] - 1e-6); }
      let txt, bg, fg;
      if (i && named[i]) { txt = `⏭ ${named[i]}`; bg = "#EADFF5"; fg = "#5B3A8A"; }
      else if (k > 5400) { txt = `⏭ skipping ${E.fmtDur((map[i][1] - map[i - 1][1]) / 1000)}`; bg = "#EADFF5"; fg = "#5B3A8A"; }
      else if (k > 1.6) {
        // label steps no more than ~1.5x apart, so a scene can run a stretch at exactly the speed it shows
        const nice = [2, 3, 5, 10, 15, 20, 30, 40, 60, 90, 120, 180, 240, 300, 400, 500, 600, 900, 1200, 1800, 2400, 3600];
        const kk = nice.reduce((a, b) => (Math.abs(b - k) < Math.abs(a - k) ? b : a));
        txt = `⏩ ${kk}× speed`; bg = "#F7E2D8"; fg = "var(--agent)";
      } else if (k > 0.05) { txt = "▶ real time"; bg = "#E7E6E0"; fg = "var(--muted)"; }
      else { txt = ""; bg = "transparent"; fg = "var(--muted)"; }
      const key = txt + bg;
      if (speed.__k !== key) { speed.__k = key; speed.textContent = txt; speed.style.background = bg; speed.style.color = fg; }
    });
    S.realAt = real;
    return tl;
  };

  // ---------- end card ----------
  E.endcard = (S, o) => {
    (S.cues ||= []).push({ kind: "end", t0: o.t0, text: o.claim });
    const ec = E.h("div", "endcard", null, S.frame);
    const dim = E.h("div", "bgdim", null, ec);
    const k = o.type ? E.h("div", "kicker", `${E.dot(o.type, 34)}${o.type}`, ec) : o.kicker ? E.h("div", "kicker", o.kicker, ec) : null;
    if (k && o.kickerColor) k.style.color = o.kickerColor;
    const claim = E.h("div", "claim", o.claim, ec);
    const src = E.h("div", "src", o.src || "", ec);
    S.on((t) => {
      setStyle(ec, "visibility", t >= o.t0 ? "visible" : "hidden");
      setStyle(dim, "opacity", String(E.p(t, o.t0, 0.7)));
      [k, claim, src].filter(Boolean).forEach((el, i) => {
        const u = E.p(t, o.t0 + 0.35 + i * 0.25, 0.6, E.easeOut);
        setStyle(el, "opacity", String(u));
        setStyle(el, "transform", `translateY(${(1 - u) * 26}px)`);
      });
    });
  };

  // ---------- bootstrap ----------
  // stage.html?scene=NAME[&t=SEC][&play=1]
  // People appear by role unless ?names=handles.
  E.names = new URLSearchParams(location.search).get("names") || "roles";
  E.person = (handle, role) => (E.names === "handles" ? handle : role);
  E.sub = (name, role) => (E.names === "handles" ? name : `[${role}]`);
  E.at = (handle, role) => (E.names === "handles" ? `@${handle}` : `@[${role}]`);

  E.boot = async () => {
    const q = new URLSearchParams(location.search);
    const name = q.get("scene");
    await new Promise((res, rej) => { const s = document.createElement("script"); s.src = `../scenes/${name}.js`; s.onload = res; s.onerror = rej; document.head.appendChild(s); });
    const S = window.SCENE;
    await document.fonts.ready;
    await Promise.all([...document.images].map((im) => (im.complete ? 0 : new Promise((r) => (im.onload = im.onerror = r)))));
    window.__duration = S.duration;
    window.__fps = S.cfg.fps || 30;
    window.__render = (t) => S.render(t);
    S.render(0);
    if (q.get("t")) S.render(Number(q.get("t")));
    if (q.get("play")) E.player(S, q.get("loop") !== "0");
    window.__ready = true;
  };

  // Real-time playback with a scrubber, for previews (not used for rendering).
  E.player = (S, loop) => {
    document.body.style.cssText = "margin:0;background:#111;overflow:hidden";
    const frame = S.frame;
    const fit = () => { const k = Math.min(innerWidth / 1920, (innerHeight - 44) / 1080); frame.style.transformOrigin = "0 0"; frame.style.transform = `scale(${k})`; frame.style.marginLeft = `${(innerWidth - 1920 * k) / 2}px`; };
    fit(); addEventListener("resize", fit);
    const bar = E.h("div", "", null, document.body);
    bar.style.cssText = "position:fixed;left:0;right:0;bottom:0;height:44px;display:flex;gap:12px;align-items:center;padding:0 14px;background:#1b1b1b;color:#ddd;font:14px system-ui";
    const btn = E.h("button", "", "❚❚", bar); btn.style.cssText = "width:40px;height:30px;border:0;border-radius:6px;background:#333;color:#fff;cursor:pointer";
    const rng = E.h("input", "", null, bar); rng.type = "range"; rng.min = 0; rng.max = S.duration; rng.step = 0.01; rng.style.flex = "1";
    const lab = E.h("span", "", "", bar); lab.style.cssText = "font-variant-numeric:tabular-nums;width:110px;text-align:right";
    let playing = true, t = 0, last = performance.now();
    btn.onclick = () => { playing = !playing; btn.textContent = playing ? "❚❚" : "▶"; last = performance.now(); };
    rng.oninput = () => { t = Number(rng.value); S.render(t); };
    const step = (now) => {
      if (playing) { t += (now - last) / 1000; if (t > S.duration) t = loop ? 0 : S.duration; S.render(t); rng.value = t; }
      last = now; lab.textContent = `${t.toFixed(1)} / ${S.duration.toFixed(0)} s`;
      requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
  };
})();
