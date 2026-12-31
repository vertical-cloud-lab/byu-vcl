/* Clipped-text check, run by render.py (--check, and on every rendered clip).
 *
 * window.__clipCheck() looks at the frame as it is drawn right now and returns every visible
 * line of text whose glyph box is cut by an ancestor that clips its overflow (overflow other
 * than visible: a scrolling panel, a card, a video tile, an <svg>) or by the 1920 x 1080 frame.
 *
 * - Glyph box: the line's ink, measured for its own characters and font (canvas measureText's
 *   actual ascent and descent, placed on the line's box from Range.getClientRects()), so a box
 *   with too little line-height that shaves the descenders of g, y and p is caught, and a cut
 *   through the empty space above or below the glyphs is not.
 * - Only what can be seen counts: text that is visibility: hidden, fainter than 20 % opacity,
 *   entirely outside its clip box, or covered by something opaque (an end card, a dim layer, a
 *   tile) is skipped.
 * - A cut at the top or bottom edge of a panel whose own mask fades that edge to transparent over
 *   at least 90 % of the line's height is "faded", not cut: the line fades out and never shows a
 *   hard edge (engine.css .viewport.fadeedge). Not while the camera is parked, though
 *   (data-cam="rest" from E.camera): a half line held on screen counts as cut, faded or not.
 * - A line cut at a left or right edge is reported as truncated.
 */
(function () {
  const TOL = 1.0;     // px of overhang allowed for subpixel rounding
  const MIN_OP = 0.2;  // text fainter than this isn't counted
  const FADE_OK = 0.9; // a fade at least this many line heights long counts as fading, not cutting

  const desc = (el) => {
    if (!el) return "";
    if (el.id === "frame") return "the frame edge";
    const cls = (el.getAttribute("class") || "").trim().split(/\s+/).filter(Boolean).slice(0, 2).join(".");
    return el.tagName.toLowerCase() + (cls ? "." + cls : "");
  };

  // parse a computed linear-gradient mask into stops along its axis: [{pos(px), a}], or null
  const parseMask = (cs, w, h) => {
    const m = cs.maskImage && cs.maskImage !== "none" ? cs.maskImage : cs.webkitMaskImage;
    if (!m || m === "none" || !/^linear-gradient\(/.test(m)) return null;
    const inner = m.slice(m.indexOf("(") + 1, m.lastIndexOf(")"));
    const parts = []; let depth = 0, cur = "";
    for (const ch of inner) {
      if (ch === "(") depth++;
      if (ch === ")") depth--;
      if (ch === "," && depth === 0) { parts.push(cur.trim()); cur = ""; } else cur += ch;
    }
    parts.push(cur.trim());
    let dir = "bottom";
    if (/^to\s+/.test(parts[0])) { dir = parts.shift().replace(/^to\s+/, ""); }
    else if (/deg$/.test(parts[0])) { const d = parseFloat(parts.shift()); dir = { 0: "top", 90: "right", 180: "bottom", 270: "left" }[((d % 360) + 360) % 360]; }
    if (!["top", "bottom", "left", "right"].includes(dir)) return null;
    const len = dir === "top" || dir === "bottom" ? h : w;
    const stops = [];
    for (const p of parts) {
      const cm = p.match(/^(rgba?\([^)]*\)|transparent|#[0-9a-f]+|black|white)\s*(.*)$/i);
      if (!cm) return null;
      let a = 1;
      const c = cm[1].toLowerCase();
      if (c === "transparent") a = 0;
      else if (c.startsWith("rgba")) a = parseFloat(c.split(",")[3]);
      let pos = null;
      const ps = cm[2].trim();
      if (ps) {
        pos = 0;
        const body = ps.replace(/^calc\(/, "").replace(/\)$/, "");
        const re = /([+-])?\s*([\d.]+)(px|%)/g; let mm, any = false;
        while ((mm = re.exec(body))) { any = true; const v = parseFloat(mm[2]) * (mm[1] === "-" ? -1 : 1); pos += mm[3] === "%" ? (v / 100) * len : v; }
        if (!any) return null;
      }
      stops.push({ pos, a });
    }
    stops.forEach((s, i) => { if (s.pos == null) s.pos = i === 0 ? 0 : i === stops.length - 1 ? len : null; });
    for (let i = 0; i < stops.length; i++) if (stops[i].pos == null) { // spread unpositioned stops evenly
      let j = i; while (stops[j].pos == null) j++;
      const a0 = stops[i - 1].pos, a1 = stops[j].pos;
      for (let k = i; k < j; k++) stops[k].pos = a0 + ((a1 - a0) * (k - i + 1)) / (j - i + 1);
    }
    // alpha at distance d (px) from each edge of the box
    const at = (x) => {
      if (x <= stops[0].pos) return stops[0].a;
      for (let i = 1; i < stops.length; i++) if (x <= stops[i].pos) {
        const s0 = stops[i - 1], s1 = stops[i];
        return s1.pos === s0.pos ? s1.a : s0.a + ((s1.a - s0.a) * (x - s0.pos)) / (s1.pos - s0.pos);
      }
      return stops[stops.length - 1].a;
    };
    const flip = dir === "top" || dir === "left";
    const alongFrom = (edge) => { // alpha as a function of distance from `edge`
      const start = (edge === "top" || edge === "left") !== flip;
      return (d) => at(start ? d : len - d);
    };
    const axis = dir === "top" || dir === "bottom" ? "y" : "x";
    return { axis, alongFrom };
  };

  // how far in from `edge` the mask is still faint, and whether it starts transparent at the edge
  const fadeLength = (mask, edge) => {
    if (!mask) return 0;
    const vertical = edge === "top" || edge === "bottom";
    if ((mask.axis === "y") !== vertical) return 0;
    const f = mask.alongFrom(edge);
    if (f(0) > 0.1) return 0;
    let d = 0; while (d < 400 && f(d) < 0.95) d += 1;
    return d;
  };

  // where the glyphs of `text` sit inside its line's box, in `el`'s font: {top, bottom, h} in px
  // from the top of the content area (h is the content area's height, to scale a transformed box)
  const ctx = document.createElement("canvas").getContext("2d");
  const inkMemo = new Map();
  const ink = (el, text) => {
    const cs = getComputedStyle(el);
    const font = `${cs.fontStyle} ${cs.fontWeight} ${cs.fontSize} ${cs.fontFamily}`;
    const key = font + "\u0000" + text;
    if (inkMemo.has(key)) return inkMemo.get(key);
    ctx.font = font;
    const m = ctx.measureText(text);
    const fa = m.fontBoundingBoxAscent, fd = m.fontBoundingBoxDescent;
    const r = fa + fd > 0 ? { top: fa - m.actualBoundingBoxAscent, bottom: fa + m.actualBoundingBoxDescent, h: fa + fd } : null;
    inkMemo.set(key, r);
    return r;
  };
  const inkRect = (el, text, R) => {
    const k = ink(el, text);
    if (!k) return R;
    const sc = R.height / k.h;
    return { left: R.left, right: R.right, top: R.top + k.top * sc, bottom: R.top + k.bottom * sc, width: R.width, height: (k.bottom - k.top) * sc };
  };

  window.__clipCheck = () => {
    const frame = document.getElementById("frame");
    const style = document.createElement("style");
    style.textContent = "#frame, #frame * { pointer-events: auto !important; }";
    document.head.appendChild(style);
    const info = new Map();
    const get = (el) => {
      if (info.has(el)) return info.get(el);
      const cs = getComputedStyle(el);
      const parent = el === frame || !el.parentElement ? null : get(el.parentElement);
      const op = (parent ? parent.op : 1) * Number(cs.opacity || 1);
      const clips = parent ? parent.clips.slice() : [];
      const masks = parent ? parent.masks.slice() : [];
      const r0 = el.getBoundingClientRect();
      const ow = el.offsetWidth || r0.width || 1, oh = el.offsetHeight || r0.height || 1;
      const mask = parseMask(cs, ow, oh);
      if (mask) masks.push({ el, mask, rect: r0 });
      const ox = cs.overflowX !== "visible", oy = cs.overflowY !== "visible";
      const isSvgInner = el instanceof SVGElement && el.tagName.toLowerCase() !== "svg";
      if ((ox || oy) && !isSvgInner && cs.display !== "inline") {
        const sx = r0.width / ow, sy = r0.height / oh;
        const rect = {
          left: r0.left + parseFloat(cs.borderLeftWidth || 0) * sx, right: r0.right - parseFloat(cs.borderRightWidth || 0) * sx,
          top: r0.top + parseFloat(cs.borderTopWidth || 0) * sy, bottom: r0.bottom - parseFloat(cs.borderBottomWidth || 0) * sy,
        };
        clips.push({ el, rect, ox, oy, mask });
      }
      // clip-path: inset(...) (E.agent's growing reply cards) clips like overflow on all four sides
      const ci = cs.clipPath && cs.clipPath.match(/^inset\(([^)]*?)(?:\s+round[^)]*)?\)$/);
      if (ci) {
        const v = ci[1].trim().split(/\s+/).map((x) => parseFloat(x) || 0);
        const [it, ir, ib, il] = [v[0], v[1] ?? v[0], v[2] ?? v[0], v[3] ?? v[1] ?? v[0]];
        const sx = r0.width / ow, sy = r0.height / oh;
        clips.push({ el, rect: { left: r0.left + il * sx, right: r0.right - ir * sx, top: r0.top + it * sy, bottom: r0.bottom - ib * sy }, ox: true, oy: true, mask: null });
      }
      const r = { op, vis: cs.visibility !== "hidden" && cs.display !== "none", clips, masks, cs };
      info.set(el, r);
      return r;
    };
    const alphaOf = (el) => { // how much `el` hides what is under it
      const i = get(el);
      if (!i.vis) return 0;
      const tag = el.tagName.toLowerCase();
      if (tag === "img" || tag === "video" || tag === "canvas" || tag === "image") return i.op;
      const bg = i.cs.backgroundColor.match(/rgba?\(([^)]*)\)/);
      let a = 0;
      if (bg) { const p = bg[1].split(",").map(Number); a = p.length > 3 ? p[3] : 1; }
      if (i.cs.backgroundImage && i.cs.backgroundImage !== "none" && /url\(/.test(i.cs.backgroundImage)) a = Math.max(a, 1);
      return a * i.op;
    };
    const covered = (x, y, owner) => {
      let T = 1;
      for (const el of document.elementsFromPoint(x, y)) {
        if (el === owner || el.contains(owner)) break;
        if (!frame.contains(el) || owner.contains(el)) continue;
        T *= 1 - alphaOf(el);
        if (T < 0.25) return true;
      }
      return false;
    };
    const lineText = (node, R) => {
      const s = node.textContent; let out = "";
      const rg = document.createRange();
      for (let i = 0; i < s.length && i < 4000; i++) {
        rg.setStart(node, i); rg.setEnd(node, i + 1);
        const r = rg.getBoundingClientRect();
        if (!r.height) continue;
        const cy = (r.top + r.bottom) / 2, cx = (r.left + r.right) / 2;
        if (cy >= R.top && cy <= R.bottom && cx >= R.left - 1 && cx <= R.right + 1) out += s[i];
      }
      return out.replace(/\s+/g, " ").trim();
    };

    const raw = [];
    const check = (owner, R, textOf, box) => {
      const oi = get(owner);
      if (!oi.vis || oi.op < MIN_OP) return;
      const cuts = [];
      for (const c of oi.clips) {
        const C = c.rect;
        const ix0 = Math.max(R.left, C.left), ix1 = Math.min(R.right, C.right);
        const iy0 = Math.max(R.top, C.top), iy1 = Math.min(R.bottom, C.bottom);
        if (ix1 - ix0 < 1 || iy1 - iy0 < 1) return; // entirely clipped away: not visible
        const over = {
          top: c.oy ? C.top - R.top : 0, bottom: c.oy ? R.bottom - C.bottom : 0,
          left: c.ox ? C.left - R.left : 0, right: c.ox ? R.right - C.right : 0,
        };
        for (const [edge, v] of Object.entries(over)) if (v > TOL) cuts.push({ c, edge, v });
      }
      // what is left of the line after every clip, and how faint ancestor masks make it
      let vis = { left: R.left, right: R.right, top: R.top, bottom: R.bottom };
      for (const c of oi.clips) vis = { left: Math.max(vis.left, c.rect.left), right: Math.min(vis.right, c.rect.right), top: Math.max(vis.top, c.rect.top), bottom: Math.min(vis.bottom, c.rect.bottom) };
      for (const m of oi.masks) {
        const mr = m.rect, f = m.mask.alongFrom(m.mask.axis === "y" ? "top" : "left");
        const k = m.mask.axis === "y" ? mr.height / (m.el.offsetHeight || mr.height || 1) : mr.width / (m.el.offsetWidth || mr.width || 1);
        const a0 = m.mask.axis === "y" ? (vis.top - mr.top) / k : (vis.left - mr.left) / k;
        const a1 = m.mask.axis === "y" ? (vis.bottom - mr.top) / k : (vis.right - mr.left) / k;
        let mx = 0; for (let d = a0; d <= a1; d += 2) mx = Math.max(mx, f(d));
        if (mx < MIN_OP) return; // faded out entirely
      }
      if (!cuts.length) return;
      const real = cuts.filter(({ c, edge }) => {
        if (edge === "left" || edge === "right") return true;
        if (c.el.dataset && c.el.dataset.cam === "rest") return true; // parked: a half line shows, faded or not
        const k = R.height;
        return fadeLength(c.mask, edge) < FADE_OK * k;
      });
      if (!real.length) return;
      const cx = (vis.left + vis.right) / 2, cy = (vis.top + vis.bottom) / 2;
      if (cx < 0 || cy < 0 || cx > 1920 || cy > 1080) return;
      if (covered(cx, cy, owner)) return;
      const worst = real.reduce((a, b) => (b.v > a.v ? b : a));
      raw.push({ R, B: box || R, textOf, worst });
    };

    const walker = document.createTreeWalker(frame, NodeFilter.SHOW_TEXT);
    const rg = document.createRange();
    let node;
    const svgDone = new Set();
    while ((node = walker.nextNode())) {
      if (!node.textContent.trim()) continue;
      const owner = node.parentElement;
      if (!owner) continue;
      if (owner instanceof SVGElement) {
        const te = owner.closest("text");
        if (!te || svgDone.has(te)) continue;
        svgDone.add(te);
        const B = te.getBoundingClientRect();
        if (B.width < 0.5 || B.height < 0.5) continue;
        const R = inkRect(te, te.textContent.trim(), B);
        check(te, R, () => te.textContent.replace(/\s+/g, " ").trim(), B);
        continue;
      }
      const tn = node, txt = tn.textContent.trim();
      rg.selectNodeContents(tn);
      for (const B of rg.getClientRects()) {
        if (B.width < 0.5 || B.height < 0.5) continue;
        check(owner, inkRect(owner, txt, B), () => lineText(tn, B), B);
      }
    }
    style.remove();
    // one hit per cut line: words streamed in as separate spans are joined back into their line
    const groups = new Map();
    for (const h of raw) {
      const key = desc(h.worst.c.el) + "|" + h.worst.edge + "|" + Math.round((h.B.top + h.B.bottom) / 12);
      if (!groups.has(key)) groups.set(key, []);
      groups.get(key).push(h);
    }
    const hits = [];
    for (const g of groups.values()) {
      g.sort((a, b) => a.R.left - b.R.left);
      const w = g.reduce((a, b) => (b.worst.v > a.worst.v ? b : a)).worst;
      hits.push({
        text: g.map((h) => h.textOf()).join(" ").replace(/\s+/g, " ").trim().slice(0, 100),
        edge: w.edge,
        px: Math.round(w.v * 10) / 10,
        lineHeight: Math.round(Math.max(...g.map((h) => h.R.height))),
        by: desc(w.c.el),
        kind: w.c.el === frame ? "frame" : w.edge === "left" || w.edge === "right" ? "truncated" : "cut",
        y: Math.round(Math.min(...g.map((h) => h.R.top))),
      });
    }
    return hits;
  };
})();
