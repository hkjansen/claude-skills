/* Whiteboard helpers. Every scene builds one paused GSAP timeline through WB.build().
   All motion is plain tweens placed at fixed times (seek-safe, no callbacks, no randomness).
   The marker hand is scheduled last from the list of drawing actions. */
(function () {
  const NS = "http://www.w3.org/2000/svg";
  const CW = window.WB_W || 1920, CH = window.WB_H || 1080;
  const HAND_W = CW < CH ? 380 : 440;
  const TIP = { x: (135 / 900) * HAND_W, y: (127 / 900) * HAND_W }; // marker tip inside hand-marker.png
  const PARK = { x: CW + 160, y: CH + 140 }; // tip position with the hand fully off-frame (bottom right)

  // Scenes that are not on screen yet have no layout, so text is measured in a visible off-frame span.
  function measure(str, size, extra) {
    const m = document.createElement("span");
    m.className = "wb-t";
    m.style.cssText = `position:absolute;left:-9999px;top:0;visibility:hidden;font-size:${size}px;${extra || ""}`;
    m.textContent = str;
    document.body.appendChild(m);
    const r = { w: m.offsetWidth, h: m.offsetHeight };
    m.remove();
    return r;
  }

  function Scene(id) {
    this.id = id;
    // the assembler moves the authored root id into data-hf-authored-id
    this.root =
      document.getElementById(id + "-root") ||
      document.querySelector(`[data-hf-authored-id="${id}-root"]`) ||
      document.querySelector(`[data-composition-id="${id}"]`);
    this.actions = [];
    this.cues = (window.WB_CUES && window.WB_CUES[id]) || [0]; // design cues the scene code is written against
    this.designDur = (window.WB_DUR && window.WB_DUR[id]) || 10;
    // Real timing (recorded voice-over): design time is warped piecewise-linearly so each design cue
    // lands on the moment that line is actually spoken. Without WB_REAL the warp is the identity.
    const real = window.WB_REAL && window.WB_REAL[id];
    this.dur = real ? real.dur : this.designDur;
    const xs = [0], ys = [0];
    if (real) {
      this.cues.forEach((c, i) => {
        if (c > xs[xs.length - 1] && real.anchors[i] > ys[ys.length - 1]) { xs.push(c); ys.push(real.anchors[i]); }
        else if (c === 0) { ys[0] = real.anchors[i]; }
      });
    }
    xs.push(this.designDur); ys.push(this.dur);
    this.warp = (t) => {
      if (t <= 0) return ys[0] + t;
      for (let i = 1; i < xs.length; i++) if (t <= xs[i]) return ys[i - 1] + ((t - xs[i - 1]) * (ys[i] - ys[i - 1])) / (xs[i] - xs[i - 1]);
      return ys[ys.length - 1] + (t - xs[xs.length - 1]);
    };
    this.real = gsap.timeline({ paused: true });
    // all scene code schedules through this proxy in design time
    const R = this.real, W = this.warp, span = (p, d) => Math.max(0.03, W(p + d) - W(p));
    this.tl = {
      to: (tg, v, p) => R.to(tg, { ...v, duration: span(p, v.duration == null ? 0.5 : v.duration) }, W(p)),
      fromTo: (tg, f, v, p) => R.fromTo(tg, f, { ...v, duration: span(p, v.duration == null ? 0.5 : v.duration) }, W(p)),
      set: (tg, v, p) => R.set(tg, v, W(p || 0)),
    };
    this.wrap = document.createElement("div");
    this.wrap.className = "wb-wrap";
    this.root.appendChild(this.wrap);
    this.svg = document.createElementNS(NS, "svg");
    this.svg.setAttribute("class", "wb-svg");
    this.svg.setAttribute("viewBox", `0 0 ${CW} ${CH}`);
    this.svg.style.width = CW + "px";
    this.svg.style.height = CH + "px";
    this.wrap.appendChild(this.svg);
    this.hand = document.createElement("img");
    this.hand.className = "wb-hand";
    this.hand.src = "assets/img/hand-marker.png";
    this.hand.alt = "";
    this.hand.setAttribute("data-layout-allow-overflow", "");
    this.hand.style.width = this.hand.style.height = HAND_W + "px";
    this.root.appendChild(this.hand);
  }

  const P = Scene.prototype;

  /* ---------- element factories ---------- */
  P.el = function (tag, attrs, cls) {
    const e = document.createElementNS(NS, tag);
    for (const k in attrs) e.setAttribute(k, attrs[k]);
    if (cls) e.setAttribute("class", cls);
    this.svg.appendChild(e);
    return e;
  };
  P.path = function (d, cls) { return this.el("path", { d }, cls); };
  P.line = function (x1, y1, x2, y2, cls) { return this.path(`M${x1} ${y1} L${x2} ${y2}`, cls); };
  P.circle = function (cx, cy, r, cls) {
    // drawn as a path that starts at the top and overshoots a little, like a hand-drawn loop
    const a0 = -Math.PI / 2, pts = [];
    for (let i = 0; i <= 40; i++) {
      const a = a0 + (i / 40) * Math.PI * 2.12;
      const rr = r * (1 + 0.04 * Math.sin(i * 0.7));
      pts.push(`${(cx + rr * Math.cos(a)).toFixed(1)} ${(cy + rr * Math.sin(a)).toFixed(1)}`);
    }
    return this.path("M" + pts.join(" L"), cls);
  };
  P.ellipse = function (cx, cy, rx, ry, cls) {
    const a0 = -Math.PI * 0.6, pts = [];
    for (let i = 0; i <= 44; i++) {
      const a = a0 + (i / 44) * Math.PI * 2.1;
      pts.push(`${(cx + rx * Math.cos(a)).toFixed(1)} ${(cy + ry * Math.sin(a)).toFixed(1)}`);
    }
    return this.path("M" + pts.join(" L"), cls);
  };
  P.rect = function (x, y, w, h, r, cls) {
    r = r || 16;
    return this.path(`M${x + r} ${y} H${x + w - r} Q${x + w} ${y} ${x + w} ${y + r} V${y + h - r} Q${x + w} ${y + h} ${x + w - r} ${y + h} H${x + r} Q${x} ${y + h} ${x} ${y + h - r} V${y + r} Q${x} ${y} ${x + r} ${y}`, cls);
  };
  /* arrow = shaft (optionally curved through a control point) + head; returns [shaft, head] */
  P.arrow = function (x1, y1, x2, y2, cls, bend) {
    let d, ang;
    if (bend) {
      const mx = (x1 + x2) / 2, my = (y1 + y2) / 2;
      const nx = -(y2 - y1), ny = x2 - x1, nl = Math.hypot(nx, ny) || 1;
      const cx = mx + (nx / nl) * bend, cy = my + (ny / nl) * bend;
      d = `M${x1} ${y1} Q${cx} ${cy} ${x2} ${y2}`;
      ang = Math.atan2(y2 - cy, x2 - cx);
    } else {
      d = `M${x1} ${y1} L${x2} ${y2}`;
      ang = Math.atan2(y2 - y1, x2 - x1);
    }
    const h = 26, s = 0.5;
    const ax = x2 - h * Math.cos(ang - s), ay = y2 - h * Math.sin(ang - s);
    const bx = x2 - h * Math.cos(ang + s), by = y2 - h * Math.sin(ang + s);
    return [this.path(d, cls), this.path(`M${ax.toFixed(1)} ${ay.toFixed(1)} L${x2} ${y2} L${bx.toFixed(1)} ${by.toFixed(1)}`, cls)];
  };
  P.check = function (x, y, s, cls) { return this.path(`M${x - s * 0.5} ${y} L${x - s * 0.1} ${y + s * 0.42} L${x + s * 0.6} ${y - s * 0.5}`, cls); };
  P.cross = function (x, y, s, cls) {
    return [this.path(`M${x - s / 2} ${y - s / 2} L${x + s / 2} ${y + s / 2}`, cls), this.path(`M${x + s / 2} ${y - s / 2} L${x - s / 2} ${y + s / 2}`, cls)];
  };
  P.underline = function (x1, x2, y, cls) {
    const mid = (x1 + x2) / 2;
    return this.path(`M${x1} ${y + 4} Q${mid} ${y - 6} ${x2} ${y + 2}`, cls);
  };

  /* text: o = {x, y, size, cls, align: left|center|right, rot} ; y is the top of the line box */
  P.text = function (str, o) {
    const d = document.createElement("div");
    d.className = "wb-t" + (o.cls ? " " + o.cls : "");
    d.style.fontSize = (o.size || 48) + "px";
    const s = document.createElement("span");
    s.textContent = str;
    d.appendChild(s);
    this.wrap.appendChild(d);
    const { w, h } = measure(str, o.size || 48);
    let x = o.x;
    if (o.align === "center") x = o.x - w / 2;
    else if (o.align === "right") x = o.x - w;
    d.style.left = x + "px";
    d.style.top = o.y + "px";
    d.style.width = w + "px";
    d.style.height = h + "px";
    if (o.rot) d.style.rotate = o.rot + "deg";
    d._box = { x, y: o.y, w, h };
    return d;
  };
  P.img = function (src, x, y, w, h) {
    const d = document.createElement("div");
    d.className = "wb-img";
    Object.assign(d.style, { left: x + "px", top: y + "px", width: w + "px", height: h + "px" });
    const i = document.createElement("img");
    i.src = src;
    i.alt = "";
    d.appendChild(i);
    this.wrap.appendChild(d);
    d._box = { x, y, w, h };
    return d;
  };
  P.stamp = function (str, x, y, size, rot) {
    const d = document.createElement("div");
    d.className = "wb-stamp";
    d.style.fontSize = size + "px";
    d.textContent = str;
    this.wrap.appendChild(d);
    const m = measure(str, size), w = m.w + 2 * 26 + 2 * 7, h = m.h + 2 * 6 + 2 * 7;
    Object.assign(d.style, { boxSizing: "border-box", left: x - w / 2 + "px", top: y - h / 2 + "px", width: w + "px", height: h + "px" });
    if (rot) d.style.rotate = rot + "deg";
    d._box = { x: x - w / 2, y: y - h / 2, w, h };
    return d;
  };

  /* ---------- animation verbs (t in scene seconds) ---------- */
  P.draw = function (els, t, dur, opt) {
    els = [].concat(els).flat();
    opt = opt || {};
    const lens = els.map((e) => e.getTotalLength());
    const total = lens.reduce((a, b) => a + b, 0) || 1;
    dur = dur || Math.max(0.3, Math.min(2.2, total / 950));
    let cur = t;
    els.forEach((e, i) => {
      const L = lens[i], d = (dur * L) / total;
      e.style.strokeDasharray = L + 1 + " " + (L + 1);
      // hidden until its stroke starts (a round cap would otherwise leave a dot)
      this.tl.fromTo(e, { opacity: 0 }, { opacity: 1, duration: 0.01, ease: "none" }, cur);
      this.tl.fromTo(e, { strokeDashoffset: L + 1 }, { strokeDashoffset: 0, duration: d, ease: "none" }, cur);
      if (opt.hand !== false) {
        const n = Math.max(2, Math.min(48, Math.ceil(L / 30)));
        const pts = [];
        for (let k = 0; k <= n; k++) {
          const p = e.getPointAtLength((k / n) * L);
          pts.push({ x: p.x, y: p.y });
        }
        this.actions.push({ t0: cur, t1: cur + d, pts });
      }
      cur += d;
    });
    return cur;
  };

  function wipe(S, el, t, dur, zig) {
    S.tl.fromTo(el, { clipPath: "inset(-30px 100% -30px -30px)" }, { clipPath: "inset(-30px -30px -30px -30px)", duration: dur, ease: "none" }, t);
    const b = el._box;
    const pts = [];
    if (zig) {
      const n = Math.max(4, Math.ceil(b.w / 70));
      for (let k = 0; k <= n; k++) pts.push({ x: b.x + (b.w * k) / n, y: b.y + (k % 2 ? b.h * 0.85 : b.h * 0.15) });
    } else {
      const n = Math.max(3, Math.ceil(b.w / 40));
      for (let k = 0; k <= n; k++) pts.push({ x: b.x + (b.w * k) / n, y: b.y + b.h * (k % 2 ? 0.55 : 0.8) });
    }
    S.actions.push({ t0: t, t1: t + dur, pts });
    return t + dur;
  }
  P.write = function (el, t, dur) {
    dur = dur || Math.max(0.45, Math.min(2.6, el.textContent.length * 0.085));
    return wipe(this, el, t, dur, false);
  };
  P.reveal = function (el, t, dur) { return wipe(this, el, t, dur || 1.2, true); };
  P.pop = function (el, t, dur, from) {
    this.tl.fromTo(el, { scale: from == null ? 0.2 : from, opacity: 0 }, { scale: 1, opacity: 1, duration: dur || 0.45, ease: "back.out(2)" }, t);
    return t + (dur || 0.45);
  };
  P.slam = function (el, t) {
    this.tl.fromTo(el, { scale: 2.4, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.28, ease: "power3.in" }, t);
    this.tl.fromTo(el, { x: 0 }, { x: 6, duration: 0.05, repeat: 3, yoyo: true, ease: "none" }, t + 0.28);
    return t + 0.5;
  };
  P.fadeIn = function (els, t, dur) {
    this.tl.fromTo([].concat(els).flat(), { opacity: 0 }, { opacity: 1, duration: dur || 0.4, ease: "power1.out" }, t);
    return t + (dur || 0.4);
  };
  P.fadeOut = function (els, t, dur) {
    this.tl.to([].concat(els).flat(), { opacity: 0, duration: dur || 0.35, ease: "power1.in" }, t);
    return t + (dur || 0.35);
  };
  P.hide = function (els) { this.tl.set([].concat(els).flat(), { opacity: 0 }, 0); };

  /* ---------- hand scheduling + registration ---------- */
  P.finish = function () {
    const tl = this.real, hand = this.hand, W = this.warp;
    const to = (p, t, d, ease) => tl.to(hand, { x: p.x - TIP.x, y: p.y - TIP.y, duration: Math.max(0.04, d), ease: ease || "power1.inOut" }, t);
    tl.set(hand, { x: PARK.x - TIP.x, y: PARK.y - TIP.y }, 0);
    const acts = this.actions.map((a) => ({ t0: W(a.t0), t1: W(a.t1), pts: a.pts })).sort((a, b) => a.t0 - b.t0);
    let prevT = 0, prevP = PARK, parked = true;
    for (const a of acts) {
      const start = Math.max(a.t0, prevT + 0.02);
      const gap = start - prevT;
      if (!parked && gap > 1.8) {
        to(PARK, prevT + 0.1, 0.45, "power2.in");
        parked = true;
        prevT += 0.55;
      }
      const lead = parked ? Math.min(0.45, Math.max(0.12, start - prevT)) : Math.max(0.04, start - prevT);
      to(a.pts[0], start - lead, lead, parked ? "power2.out" : "power1.inOut");
      const span = Math.max(0.05, a.t1 - start), n = a.pts.length - 1;
      for (let k = 1; k <= n; k++) to(a.pts[k], start + (span * (k - 1)) / n, span / n, "none");
      prevT = start + span;
      prevP = a.pts[n];
      parked = false;
    }
    if (!parked) to(PARK, prevT + 0.15, 0.45, "power2.in");
    // scene exit: quick board wipe
    tl.to(this.wrap, { opacity: 0, duration: 0.35, ease: "power1.in" }, this.dur - 0.4);
    window.__timelines[this.id] = this.real;
    if (window.__hfForceTimelineRebind) window.__hfForceTimelineRebind();
  };

  window.WB = {
    build(id, fn) {
      const go = () => {
        const S = new Scene(id);
        fn(S, S.cues, S.dur);
        S.finish();
      };
      if (document.fonts && document.fonts.load) document.fonts.load('48px "WB Hand"').then(go, go);
      else go();
    },
  };
})();
