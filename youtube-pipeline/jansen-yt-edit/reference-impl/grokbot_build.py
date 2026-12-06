# Full film build for 「GrokBot 剪片實測」 (EDIT_PROPOSAL_v2.md).
#   python3 tools/build.py      ->  index.html + compositions/*.html
#   then: uv run --with fonttools --with brotli python tools/build-fonts.py
# Everything is authored in RAW seconds (the original recording). Talk plays at 1.2x; inserts (intro, test clips,
# outro) pause the talk and play at 1.0x. O(raw) maps a raw time to the output timeline.
# Captions come from Jansen's confirmed `GrokBot Vid Editing - clean.srt` (read-only).
import json, re, subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRT = ROOT.parent / "GrokBot Vid Editing - clean.srt"
SPEED = 1.2
RAW_END = 1104.47


def probe(path):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(ROOT / path)]))


# ------------------------------------------------------------------ edit decision list
CLAUDE_RAW = 466.30                       # Claude clip starts after 「現在我給大家看看 Claude 的版本」
CLAUDE_LEN = probe("assets/clips/Test1-claude.mp4")
CLAUDE_TAIL_RAW = 509.37                  # 「好，做完 Test 1」 — his commentary over the clip ends here
CLAUDE_TAIL = round(CLAUDE_LEN - (CLAUDE_TAIL_RAW - CLAUDE_RAW) / SPEED, 2)   # clip keeps playing this long, talk paused
T2FC_LEN = 8.2                            # excerpt: title + 2 products, ends before 陳意齋 crossfades in at 8.25 s (Jansen, 2026-10-27)
T3_DADAO = 17.8                           # side-by-sides stop after the 大稻埕 part (his 「好鍾意」 ends 17.34 s; Jansen, 2026-10-27)
T3FC_LEN = round(min(T3_DADAO, probe("assets/clips/Test3-firstcut.mp4")), 2)
INSERTS = [  # (raw point, length, id)
    (175.12, 15.0, "intro"),              # after 「整個過程非常直接」 (Jansen, 2026-10-27); speech ends 174.94
    (332.97, 30.0, "show-t1"),
    (CLAUDE_TAIL_RAW, CLAUDE_TAIL, "claude-tail"),
    (522.28, 30.4, "show-t2"),
    (579.90, T2FC_LEN, "show-t2fc"),
    (685.41, 42.5, "show-t3"),            # 「先看看效果」 ends 685.35
    (689.50, T3_DADAO, "show-t3split"),       # 「我同時播給大家看」 ends 689.38
    (783.87, T3FC_LEN, "show-t3fc"),      # 「第一個版本是怎麼樣」 ends 783.77
    (RAW_END, 12.0, "outro"),
]


def O(raw):
    """Output time of a raw talk moment."""
    return raw / SPEED + sum(n for p, n, _ in INSERTS if p < raw - 1e-6)


def INS(iid):
    p, n, _ = next(x for x in INSERTS if x[2] == iid)
    return O(p), n


TOTAL = O(RAW_END) + 12.0
CO_RAW = 22.02                            # cold open covers raw 0–22.02 (own composition)
CO_LEN = round(CO_RAW / SPEED, 2)

# screen-share stretches in the recording (measured from luma, 2026-10-27)
SCREEN = [(356.4, 509.4), (523.0, 580.0), (731.0, 783.8)]
# talk spans between inserts
CUTS = [0.0] + [p for p, _, _ in INSERTS] + [RAW_END]
TALK = [(a, b) for a, b in zip(CUTS, CUTS[1:]) if b - a > 0.05]

# ------------------------------------------------------------------ captions
def load_srt():
    cues = []
    for blk in re.split(r"\n\s*\n", SRT.read_text(encoding="utf-8").strip()):
        lines = blk.split("\n")
        a, b = [sum(float(x) * m for x, m in zip(t.replace(",", ".").split(":"), (3600, 60, 1))) for t in lines[1].split(" --> ")]
        cues.append((a, b, " ".join(lines[2:])))
    return cues


CUES = load_srt()
CAP_RETIME = {"好，不要說那麼多了": (682.19, 683.9), "先看看效果": (683.9, 685.35), "左手邊是原片": (685.47, 686.69),
              "右手邊是 edit 了的片": (687.03, 688.25), "我同時播給大家看": (688.25, 689.38)}
CUES = [(*CAP_RETIME[t], t) if t in CAP_RETIME else (a, b, t) for a, b, t in CUES]


def svg(name, cls="ic"):
    s = (ROOT / "assets" / "img" / f"si-{name}.svg").read_text()
    s = re.sub(r"<title>.*?</title>", "", s)
    return s.replace("<svg ", f'<svg class="{cls}" fill="currentColor" ', 1)


HANDLES_INNER = (f'<span class="hgrp">{svg("facebook")}{svg("instagram")}{svg("threads")}<b>@janstechblog</b></span>'
                 f'<span class="hsep"></span><span class="hgrp">{svg("youtube")}<b>@JansenLu</b></span>')


def scene(sid, body, script, cls=""):
    return f"""<template>
  <style>
    #root {{ position: absolute; inset: 0; overflow: hidden; }}
  </style>
  <div id="root" data-composition-id="{sid}" data-width="1920" data-height="1080" class="{cls}">
    {body}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    {script}
    window.__timelines["{sid}"] = tl;
  </script>
</template>
"""


SCENES = []          # (sid, out_start, duration, html, z, kind)
PANELS = []          # raw ranges where the face window shifts left for a side panel
FULL = []            # out ranges covered by full-screen scenes on red (captions turn cream there)
FULL_CREAM = []      # full-screen scenes on cream (handles/chips hidden, captions stay ink)


def add(sid, start, dur, html, z=10):
    SCENES.append((sid, round(start, 3), round(dur, 3), html, z))


def fin(sel, t, d=0.3):
    return f'tl.to("{sel}", {{opacity: 0, duration: {d}, ease: "power2.in"}}, {max(0.0, t - d - 0.02):.2f});'


def pop(sel, t, kind="up", d=0.45):
    frm = {"up": "{y: 30, opacity: 0}", "right": "{x: 60, opacity: 0}", "scale": "{scale: 0.6, opacity: 0}",
           "stamp": "{scale: 1.9, opacity: 0, rotation: -14}"}[kind]
    to = {"up": "{y: 0, opacity: 1", "right": "{x: 0, opacity: 1", "scale": "{scale: 1, opacity: 1", "stamp": "{scale: 1, opacity: 1, rotation: -7"}[kind]
    ease = "power4.in" if kind == "stamp" else ("back.out(1.7)" if kind == "scale" else "power3.out")
    return f'tl.fromTo("{sel}", {frm}, {to}, duration: {0.22 if kind == "stamp" else d}, ease: "{ease}"}}, {t:.2f});'


# ------------------------------------------------------------------ side panel (layout L)
def panel(sid, a, b, kicker, title, items, extra_body="", extra_script="", cls=""):
    """Right-side card while the face window shifts left. items: [(raw_t, html, anim)]; raw times in RAW seconds."""
    PANELS.append((a, b))
    s0, dur = O(a), O(b) - O(a)
    rows, js = [], [pop(f"#{sid}-card", 0.35, "right", 0.55)]
    for n, (t, html, *anim) in enumerate(items):
        rows.append(f'<div class="pi" id="{sid}-i{n}">{html}</div>')
        js.append(pop(f"#{sid}-i{n}", max(0.5, O(t) - s0), anim[0] if anim else "up"))
    js.append(fin(f"#{sid}-card", dur))
    body = f"""<div class="pcard {cls}" id="{sid}-card">
      {f'<div class="pk">{kicker}</div>' if kicker else ''}{f'<div class="pt">{title}</div>' if title else ''}
      <div class="plist">{''.join(rows)}</div>{extra_body}
    </div>"""
    add(sid, s0, dur, scene(sid, body, "\n    ".join(js) + "\n    " + extra_script))


def chips_overlay(sid, a, b, items, where="low"):
    """Keyword chips over the framed face (layout A). items: [(raw_t, text)]."""
    s0, dur = O(a), O(b) - O(a)
    html = "".join(f'<span class="kchip" id="{sid}-c{n}">{t}</span>' for n, (_, t) in enumerate(items))
    js = [pop(f"#{sid}-c{n}", max(0.1, O(t) - s0), "scale") for n, (t, _) in enumerate(items)] + [fin(f"#{sid}-row", dur)]
    add(sid, s0, dur, scene(sid, f'<div class="krow {where}" id="{sid}-row">{html}</div>', "\n    ".join(js)))


def row(icon, text, sub="", cls=""):
    sub_html = f'<span class="ps">{sub}</span>' if sub else ""
    return f'<div class="prow {cls}"><span class="pic">{icon}</span><span class="ptx">{text}{sub_html}</span></div>'


def num(n):
    return f'<span class="pnum">{n}</span>'


def img(src, cls="pico"):
    return f'<img class="{cls}" src="assets/img/{src}" alt="">'


def tick():
    return '<span class="ptick">✓</span>'


# ------------------------------------------------------------------ scenes, in film order
REEL = "".join(f"<span>{n}</span>" for n in list(range(1, 11)) + ["?"])


def cold_open():
    hook_out = 8.9
    caps_hook = cap_divs("co-h", 0, 11.04, 0, hook_out + 0.3, dark=True)
    caps_ttl = cap_divs("co-t", 11.04, CO_RAW, 0, CO_LEN)
    body = f"""
    <div class="handles" id="co-handles">{HANDLES_INNER}</div>
    <div id="co-move" class="move" data-layout-allow-overflow>
      <div id="co-win" class="win" data-layout-allow-overflow>
        <video id="co-face" class="clip face" src="assets/footage/main.mp4" data-start="{hook_out - 0.3}" data-duration="{CO_LEN - hook_out + 0.3:.2f}"
          data-media-start="{hook_out - 0.3}" muted data-track-index="1" playsinline data-layout-allow-overflow></video>
        <div id="co-chip" class="chip-test"><b>GrokBot</b><span>剪片實測</span></div>
        <div id="co-name" class="nametab"><b>Jansen Lu</b><span>數碼行銷顧問</span></div>
      </div>
    </div>
    <div id="co-ttl" class="ttl">
      <img id="co-icon" src="assets/img/icon-grokbot.png" alt="">
      <div class="l1" id="co-l1">GrokBot 剪片</div>
      <div class="l2" id="co-l2">到底<span class="hl" id="co-hl">方不方便</span>？</div>
      <div class="vs" id="co-vs"><b>VS</b><span>其他 AI 剪片工具</span></div>
      <div class="ask" id="co-ask">好不好用？你給幾分？</div>
    </div>
    {caps_ttl}
    <div id="co-hook" class="hook red">
      <div class="hk-sv left" id="co-l"><div class="svtag">原片</div>
        <div class="vframe"><video id="co-raw" class="clip" src="assets/clips/Test3-raw.mp4" data-start="0" data-duration="{hook_out + 0.7}" muted playsinline data-track-index="2"></video></div></div>
      <div class="hk-sv right" id="co-r"><div class="svtag hot">GrokBot 成品</div>
        <div class="vframe"><video id="co-fin" class="clip" src="assets/clips/Test3-final.mp4" data-start="0" data-duration="{hook_out + 0.7}" muted playsinline data-track-index="3"></video></div></div>
      <div class="rate" id="co-rate"><div class="roll" data-layout-allow-overflow><div class="reel" id="co-reel">{REEL}</div></div><div class="of">/10</div></div>
      {caps_hook}
    </div>
    <audio id="co-pop" class="clip" src="assets/sfx/pop.mp3" data-start="5.85" data-duration="0.6" data-volume="0.45" data-track-index="7"></audio>
    <audio id="co-whoosh" class="clip" src="assets/sfx/whoosh-short.mp3" data-start="{hook_out - 0.05}" data-duration="0.57" data-volume="0.4" data-track-index="8"></audio>"""
    o = lambda r: f"{r / SPEED:.2f}"
    js = f"""
    tl.fromTo("#co-r", {{opacity: 0.32, scale: 0.95}}, {{opacity: 0.32, scale: 0.95, duration: 0.01}}, 0);
    tl.fromTo("#co-l", {{opacity: 1, scale: 1}}, {{opacity: 0.32, scale: 0.95, duration: 0.4, ease: "power2.inOut"}}, {o(3.05)});
    tl.to("#co-r", {{opacity: 1, scale: 1, duration: 0.4, ease: "power2.inOut"}}, {o(3.05)});
    tl.to("#co-l", {{opacity: 1, scale: 1, duration: 0.4, ease: "power2.inOut"}}, 5.6);
    tl.fromTo("#co-rate", {{scale: 0, rotation: -30}}, {{scale: 1, rotation: 0, duration: 0.45, ease: "back.out(2)"}}, 5.85);
    tl.fromTo("#co-reel", {{y: 0}}, {{y: -840, duration: 1.6, ease: "power3.inOut"}}, 6.0);
    tl.to("#co-rate", {{scale: 1.12, duration: 0.18, yoyo: true, repeat: 1, ease: "power2.out"}}, 7.55);
    tl.fromTo("#co-hook", {{y: 0}}, {{y: -1080, duration: 0.6, ease: "power3.inOut"}}, {hook_out});
    tl.fromTo("#co-handles", {{y: -30, opacity: 0}}, {{y: 0, opacity: 1, duration: 0.5, ease: "power3.out"}}, {hook_out + 0.4});
    tl.fromTo("#co-move", {{x: 0, scale: 1}}, {{x: -318, scale: 0.74, duration: 0.7, ease: "power3.inOut"}}, {o(12.6)});
    tl.fromTo("#co-icon", {{scale: 0, rotation: -20}}, {{scale: 1, rotation: 0, duration: 0.45, ease: "back.out(2)"}}, {o(12.95)});
    tl.fromTo("#co-l1", {{x: 60, opacity: 0}}, {{x: 0, opacity: 1, duration: 0.45, ease: "power3.out"}}, {o(13.1)});
    tl.fromTo("#co-l2", {{x: 60, opacity: 0}}, {{x: 0, opacity: 1, duration: 0.45, ease: "power3.out"}}, {o(14.2)});
    tl.fromTo("#co-hl", {{backgroundSize: "0% 38%"}}, {{backgroundSize: "100% 38%", duration: 0.45, ease: "power2.out"}}, {o(15.2)});
    tl.fromTo("#co-vs", {{y: 24, opacity: 0}}, {{y: 0, opacity: 1, duration: 0.45, ease: "power3.out"}}, {o(16.4)});
    tl.fromTo("#co-ask", {{y: 24, opacity: 0}}, {{y: 0, opacity: 1, duration: 0.45, ease: "power3.out"}}, {o(18.9)});
    tl.to("#co-ttl", {{opacity: 0, x: 40, duration: 0.35, ease: "power2.in"}}, {CO_LEN - 0.75:.2f});
    tl.to("#co-move", {{x: 0, scale: 1, duration: 0.6, ease: "power3.inOut"}}, {CO_LEN - 0.62:.2f});"""
    add("cold-open", 0, CO_LEN, scene("cold-open", body, js, "cream"), z=60)


def cap_divs(prefix, raw_a, raw_b, out0, length, dark=False):
    html = []
    for i, (a, b, text) in enumerate(c for c in CUES if c[1] > raw_a and c[0] < raw_b):
        s = max(0.0, a / SPEED - out0)
        e = min(length, b / SPEED - out0)
        if e - s >= 0.15:
            html.append(f'<div id="{prefix}{i}" class="clip cap{" dark" if dark else ""}" data-start="{s:.2f}" data-duration="{e - s:.2f}" data-track-index="9">{text}</div>')
    return "\n    ".join(html)


def hk_stamps():
    a, b = 26.64, 41.70
    PANELS.append((a, b))
    s0, dur = O(a), O(b) - O(a)
    t = lambda r: f"{O(r) - s0:.2f}"
    body = f"""<div id="hk-panel" class="panel">
      <div class="kicker">香港用戶用 AI 剪片</div>
      <div class="row" id="hk-row1">
        <div class="app" id="hk-codex"><img src="assets/img/icon-codex.png" alt=""><span>ChatGPT Codex</span></div>
        <div class="app" id="hk-cc"><img src="assets/img/icon-claudecode.png" alt=""><span>Claude Code</span></div>
        <div class="stamp warn" id="hk-warn" data-layout-allow-occlusion>⚠ 門檻高</div>
      </div>
      <div class="rule"></div>
      <div class="row" id="hk-row2">
        <div class="app big" id="hk-grok"><img src="assets/img/icon-grokbot.png" alt=""><span>Grok Bot</span></div>
        <div class="app elon" id="hk-elon"><img src="assets/img/elon.jpg" alt=""><span>Elon Musk</span><i class="credit" data-layout-ignore>Photo: Steve Jurvetson · CC BY 2.0</i></div>
        <div class="stamp ok" id="hk-ok" data-layout-allow-occlusion>✓ 直接開放</div>
      </div>
    </div>
    <audio id="hk-s1" class="clip" src="assets/sfx/whoosh-short.mp3" data-start="{t(27.6)}" data-duration="0.57" data-volume="0.35" data-track-index="7"></audio>
    <audio id="hk-s2" class="clip" src="assets/sfx/impact-bass-1.mp3" data-start="{t(30.0)}" data-duration="1.2" data-volume="0.5" data-track-index="7"></audio>
    <audio id="hk-s3" class="clip" src="assets/sfx/whoosh-short.mp3" data-start="{t(30.9)}" data-duration="0.57" data-volume="0.35" data-track-index="8"></audio>
    <audio id="hk-s4" class="clip" src="assets/sfx/impact-bass-1.mp3" data-start="{t(33.6)}" data-duration="1.2" data-volume="0.5" data-track-index="8"></audio>"""
    js = f"""
    tl.fromTo("#hk-panel", {{x: 80, opacity: 0}}, {{x: 0, opacity: 1, duration: 0.6, ease: "power3.out"}}, 0.35);
    tl.fromTo("#hk-codex", {{y: 40, opacity: 0}}, {{y: 0, opacity: 1, duration: 0.45, ease: "back.out(1.7)"}}, {t(27.6)});
    tl.fromTo("#hk-cc", {{y: 40, opacity: 0}}, {{y: 0, opacity: 1, duration: 0.45, ease: "back.out(1.7)"}}, {t(28.9)});
    tl.fromTo("#hk-warn", {{scale: 1.9, opacity: 0, rotation: -14}}, {{scale: 1, opacity: 1, rotation: -8, duration: 0.22, ease: "power4.in"}}, {t(30.0)});
    tl.fromTo("#hk-row1 .app", {{opacity: 1}}, {{opacity: 0.55, duration: 0.3}}, {t(30.2)});
    tl.fromTo("#hk-grok", {{y: 40, opacity: 0}}, {{y: 0, opacity: 1, duration: 0.5, ease: "back.out(1.7)"}}, {t(30.9)});
    tl.fromTo("#hk-elon", {{x: 60, opacity: 0, scale: 0.8}}, {{x: 0, opacity: 1, scale: 1, duration: 0.5, ease: "back.out(1.6)"}}, {O(33.45) - s0:.2f});
    tl.fromTo("#hk-ok", {{scale: 1.9, opacity: 0, rotation: 2}}, {{scale: 1, opacity: 1, rotation: -6, duration: 0.22, ease: "power4.in"}}, {t(33.6)});
    {fin('#hk-panel', dur)}"""
    add("hk", s0, dur, scene("hk", body, js))


def showcase(sid, clip, kicker, title, prompt, cta_label, audio=False, music=True, extra=""):
    s0, n = INS(sid)
    FULL.append((s0, s0 + n))
    vid = (f'<video id="{sid}-v" class="clip" src="assets/clips/{clip}.mp4" data-start="0" data-duration="{n}" '
           + ('data-has-audio="true" data-volume="1"' if audio else "muted") + ' playsinline data-track-index="1"></video>')
    dots = "".join(f'<span class="dot" id="{sid}-d{i}">{i}</span>' for i in range(1, 11))
    cta = (f'''<div class="cta" id="{sid}-cta"><div class="ctaq">你給幾分？</div><div class="dots">{dots}</div>
        <div class="ctanote"><span>10 = 最好</span><span>留言：{cta_label} ＿ 分</span></div></div>''' if cta_label else "")
    bed = (f'<audio id="{sid}-bed" class="clip" src="assets/audio/bed.mp3" data-start="0" data-duration="{n}" data-media-start="{BED_AT.get(sid, 0)}" '
           f'data-volume="0.26" data-fade-in="0.6" data-fade-out="1.0" data-track-index="7"></audio>' if music else "")
    body = f"""<div class="vframe" id="{sid}-vf">{vid}</div>
    <div class="col">
      <div class="kick" id="{sid}-k">{kicker}</div>
      <div class="title" id="{sid}-t">{title}</div>
      {f'<div class="prompt" id="{sid}-p"><div class="ptag">PROMPT</div><p>{prompt}</p></div>' if prompt else ''}
      {extra}
      {cta}
    </div>
    {bed}"""
    js = f"""
    tl.fromTo("#{sid}-vf", {{y: 60, opacity: 0}}, {{y: 0, opacity: 1, duration: 0.6, ease: "power3.out"}}, 0.05);
    tl.fromTo("#{sid}-k", {{x: 40, opacity: 0}}, {{x: 0, opacity: 1, duration: 0.4, ease: "power3.out"}}, 0.25);
    tl.fromTo("#{sid}-t", {{x: 40, opacity: 0}}, {{x: 0, opacity: 1, duration: 0.45, ease: "power3.out"}}, 0.4);"""
    if prompt:
        js += f"""
    tl.fromTo("#{sid}-p", {{y: 30, opacity: 0}}, {{y: 0, opacity: 1, duration: 0.5, ease: "power3.out"}}, 0.8);
    tl.fromTo("#{sid}-p mark", {{backgroundSize: "0% 100%"}}, {{backgroundSize: "100% 100%", duration: 0.35, stagger: 0.35, ease: "power2.out"}}, 1.6);"""
    if cta_label:
        c0 = min(6.0, n * 0.25)
        js += f"""
    tl.fromTo("#{sid}-cta", {{y: 30, opacity: 0}}, {{y: 0, opacity: 1, duration: 0.5, ease: "power3.out"}}, {c0:.2f});
    tl.fromTo("#{sid}-cta .dot", {{scale: 0.6, opacity: 0}}, {{scale: 1, opacity: 1, duration: 0.25, stagger: 0.08, ease: "back.out(2)"}}, {c0 + 0.3:.2f});
    tl.fromTo("#{sid}-cta .dot", {{backgroundColor: "rgba(247,235,195,0)", color: "#F7EBC3"}}, {{backgroundColor: "#F4B183", color: "#7A1E26", duration: 0.01, stagger: 0.25}}, {n - 6.5:.2f});
    tl.to("#{sid}-d10", {{scale: 1.25, duration: 0.25, yoyo: true, repeat: 1, ease: "power2.out"}}, {n - 3.9:.2f});"""
    add(sid, s0, n, scene(sid, body, js, "red"), z=20)


BED_AT = {"show-t1": 20.0, "show-t2": 52.0, "show-t2fc": 90.0, "outro": 120.0}

P1 = ("Please generate an upbeat <mark>9:16</mark> motion graphic video for me to publish on Instagram to cover the following news story, in "
      "<mark>Traditional Chinese (正體中文書面語)</mark>: <u>reuters.com/…/greece-passes-social-media-ban-children-under-15…</u> "
      "The style shall be clean and professional with <mark>black or dark red</mark> as the background; while <mark>orange, light grey and creamy "
      "yellow</mark> be the key colour of interface and text. Be sure to add related <mark>Greece elements like flag and maps</mark> throughout the video.")
P2 = ("please create a motion graphic instagram reels in Traditional Chinese for the souveniors i recommend to buy for overseas friends. they are: "
      "<mark>車厘哥夫曲奇、帝苑蝴蝶酥、陳意齋杏仁餅、曲奇四重奏蝴蝶酥 &amp; 余均益辣椒醬</mark> the design style shall be <mark>carefree travel feel</mark> "
      "with light and bright colour. <mark>light blue</mark> shall be the key one. <mark>no VO needed</mark>, so the video shall be self explanatory. "
      "i need to have <mark>real product shots</mark> of the mentioned products.")
P3 = ("Under my \"Documents/Grok/videos\", you can find a video file \"IMG_3296.MOV\", which was me introducing huge events in Taiwan. what i want you to do are: "
      "• <mark>bake subtitles</mark> to the video. please reference the attached <mark>safe zone png</mark> • <mark>add a photo of the events</mark> when I mention "
      "• <mark>add motion graphics</mark> to better illustrate the points i am delivering. It's a reels about travel, so it shall be carefree and relaxing. "
      "add some <mark>Taiwan elements</mark>. and also add <mark>light musics</mark>.")


def claude_vo():
    s0 = O(CLAUDE_RAW)
    n = CLAUDE_LEN
    FULL.append((s0, s0 + n))
    end_talk = O(CLAUDE_TAIL_RAW - 0.01) - s0
    t = lambda r: f"{O(r) - s0:.2f}"
    body = f"""<div class="vframe vo" id="cv-vf"><video id="cv-v" class="clip" src="assets/clips/Test1-claude.mp4" data-start="0" data-duration="{n:.2f}"
      data-has-audio="true" data-volume="1" playsinline data-track-index="1"
      data-automation='{json.dumps({"version": 1, "lanes": [{"target": "volume", "points": [{"t": 0, "v": 0.065}, {"t": round(end_talk, 2), "v": 0.065}, {"t": round(end_talk + 0.8, 2), "v": 0.8}]}]})}'></video></div>
    <div class="col vo">
      <div class="kick" id="cv-k">對照組 · Claude Opus 版本</div>
      <div class="title" id="cv-t">同一個 prompt，Claude 的做法</div>
      <div class="note" id="cv-n">Prompt 與 Test 1 相同 · 不設評分</div>
      <div class="popout" id="cv-pop"><img src="assets/img/claude-cta.jpg" alt=""><div class="poptag">Claude 版本的結尾 ↓</div></div>
      <div class="popq" id="cv-q">它最後多加了一個 Call to Action</div>
      <div class="popq q2" id="cv-q2">「未必是它比 GrokBot 厲害，<br>而是它跟了我很久」</div>
    </div>"""
    js = f"""
    tl.fromTo("#cv-vf", {{y: 60, opacity: 0}}, {{y: 0, opacity: 1, duration: 0.6, ease: "power3.out"}}, 0.05);
    tl.fromTo("#cv-k", {{x: 40, opacity: 0}}, {{x: 0, opacity: 1, duration: 0.4, ease: "power3.out"}}, 0.25);
    tl.fromTo("#cv-t", {{x: 40, opacity: 0}}, {{x: 0, opacity: 1, duration: 0.45, ease: "power3.out"}}, 0.4);
    tl.fromTo("#cv-n", {{opacity: 0}}, {{opacity: 1, duration: 0.4}}, 0.8);
    tl.fromTo("#cv-pop", {{x: -120, opacity: 0, rotation: -4}}, {{x: 0, opacity: 1, rotation: 2, duration: 0.55, ease: "back.out(1.5)"}}, {t(474.3)});
    tl.fromTo("#cv-q", {{y: 20, opacity: 0}}, {{y: 0, opacity: 1, duration: 0.4, ease: "power3.out"}}, {t(474.8)});
    tl.to("#cv-q", {{opacity: 0, duration: 0.3}}, {t(497.4)});
    tl.fromTo("#cv-q2", {{y: 20, opacity: 0}}, {{y: 0, opacity: 1, duration: 0.45, ease: "power3.out"}}, {t(497.8)});"""
    add("claude-vo", s0, n, scene("claude-vo", body, js, "red"), z=20)


def split(sid, left_clip, right_clip, ltag, rtag, kicker, strip, audio_side="right", lmedia=0.0, rmedia=0.0):
    s0, n = INS(sid)
    FULL.append((s0, s0 + n))
    def v(side, clip, ms):
        aud = 'data-has-audio="true" data-volume="1" data-fade-out="0.5"' if audio_side == side else "muted"
        return (f'<video id="{sid}-{side}v" class="clip" src="assets/clips/{clip}.mp4" data-start="0" data-duration="{n}" '
                f'data-media-start="{ms}" {aud} playsinline data-track-index="{1 if side == "left" else 2}"></video>')
    body = f"""<div class="kick center" id="{sid}-k">{kicker}</div>
    <div class="sv left" id="{sid}-l"><div class="svtag">{ltag}</div><div class="vframe sm">{v('left', left_clip, lmedia)}</div></div>
    <div class="vs" id="{sid}-vs">→</div>
    <div class="sv right" id="{sid}-r"><div class="svtag hot">{rtag}</div><div class="vframe sm">{v('right', right_clip, rmedia)}</div></div>
    {f'<div class="strip" id="{sid}-cta">{strip}</div>' if strip else ''}"""
    js = f"""
    tl.fromTo("#{sid}-k", {{y: -20, opacity: 0}}, {{y: 0, opacity: 1, duration: 0.4, ease: "power3.out"}}, 0.1);
    tl.fromTo("#{sid}-l", {{x: -80, opacity: 0}}, {{x: 0, opacity: 1, duration: 0.6, ease: "power3.out"}}, 0.15);
    tl.fromTo("#{sid}-r", {{x: 80, opacity: 0}}, {{x: 0, opacity: 1, duration: 0.6, ease: "power3.out"}}, 0.25);
    tl.fromTo("#{sid}-vs", {{scale: 0, opacity: 0}}, {{scale: 1, opacity: 1, duration: 0.4, ease: "back.out(2)"}}, 0.6);"""
    if strip:
        js += f'\n    tl.fromTo("#{sid}-cta", {{y: 40, opacity: 0}}, {{y: 0, opacity: 1, duration: 0.5, ease: "power3.out"}}, 1.2);'
    add(sid, s0, n, scene(sid, body, js, "red"), z=20)


def rating_reprise(sid, a, b, label, thumb):
    PANELS.append((a, b))
    s0, dur = O(a), O(b) - O(a)
    dots = "".join(f'<span class="dot sm" id="{sid}-d{i}">{i}</span>' for i in range(1, 11))
    body = f"""<div class="pcard rp" id="{sid}-card">
      <div class="pk">評分時間</div><div class="pt">{label}：你給幾分？</div>
      <div class="rpwrap"><img class="rpthumb" src="assets/img/{thumb}" alt="">
        <div class="rpright"><div class="dots wrap">{dots}</div><div class="rpnote">10 = 最好<br>留言：{label} ＿ 分</div></div></div>
    </div>"""
    js = "\n    ".join([pop(f"#{sid}-card", 0.3, "right", 0.55),
                       f'tl.fromTo("#{sid}-card .dot", {{scale: 0.6, opacity: 0}}, {{scale: 1, opacity: 1, duration: 0.22, stagger: 0.07, ease: "back.out(2)"}}, 0.9);',
                       fin(f"#{sid}-card", dur)])
    add(sid, s0, dur, scene(sid, body, js))


def ui_scene():
    """Big GrokBot UI while he explains 左手邊 / 右手邊 (raw 83.4–102.8)."""
    a, b = 83.4, 102.8
    s0, n = O(a), O(b) - O(a)
    FULL_CREAM.append((s0, s0 + n))
    t = lambda r: f"{O(r) - s0:.2f}"
    body = f"""<div class="handles" id="ui-handles">{HANDLES_INNER}</div>
    <div class="uibig" id="ui-wrap"><img src="assets/img/ui.jpg" alt="">
      <div class="uibox l" id="ui-l"><span>AI 同事：一個個 Bot</span></div>
      <div class="uibox r" id="ui-r"><span>跟它聊天的地方</span></div>
      <div class="uitags" id="ui-tags"><b id="ui-t1">下指令</b><b id="ui-t2">send file</b><b id="ui-t3">reference</b></div>
    </div>"""
    js = "\n    ".join([pop("#ui-wrap", 0.05, "scale", 0.5),
                       f'tl.fromTo("#ui-l", {{opacity: 0, scale: 1.04}}, {{opacity: 1, scale: 1, duration: 0.4, ease: "power3.out"}}, {t(83.6)});',
                       f'tl.to("#ui-l", {{opacity: 0.35, duration: 0.3}}, {t(90.0)});',
                       f'tl.fromTo("#ui-r", {{opacity: 0, scale: 1.04}}, {{opacity: 1, scale: 1, duration: 0.4, ease: "power3.out"}}, {t(90.1)});',
                       pop("#ui-t1", O(94.0) - s0, "scale"), pop("#ui-t2", O(95.9) - s0, "scale"), pop("#ui-t3", O(97.3) - s0, "scale")])
    add("ui", s0, n, scene("ui", body, js, "cream"), z=20)


def outro():
    s0, n = INS("outro")
    FULL.append((s0, s0 + n))
    body = f"""<div class="handles" id="ou-handles">{HANDLES_INNER}</div>
    <div class="outro">
      <div class="ok1" id="ou-1">三個 Test，你給幾分？</div>
      <div class="sheet" id="ou-sheet">
        <div class="srow"><b>Test 1</b><span>新聞 Reel</span><i>＿ / 10</i></div>
        <div class="srow"><b>Test 2</b><span>香港手信</span><i>＿ / 10</i></div>
        <div class="srow"><b>Test 3</b><span>剪我的片</span><i>＿ / 10</i></div>
      </div>
      <div class="ok2" id="ou-2">留言告訴我 · 我的分數是 8 · 7 · 6</div>
      <div class="subbig" id="ou-sub"><span class="subyt">{svg('youtube')}</span>訂閱 @JansenLu</div>
    </div>
    <audio id="ou-bed" class="clip" src="assets/audio/bed.mp3" data-start="0" data-duration="{n}" data-media-start="{BED_AT['outro']}" data-volume="0.28" data-fade-in="0.5" data-fade-out="1.5" data-track-index="7"></audio>"""
    js = "\n    ".join([pop("#ou-handles", 0.1), pop("#ou-1", 0.3), pop("#ou-sheet", 0.7),
                       'tl.fromTo("#ou-sheet .srow", {x: 40, opacity: 0}, {x: 0, opacity: 1, duration: 0.4, stagger: 0.2, ease: "power3.out"}, 0.9);',
                       pop("#ou-2", 2.0), pop("#ou-sub", 2.6, "scale"),
                       'tl.to("#ou-sub", {scale: 1.06, duration: 0.25, yoyo: true, repeat: 3, ease: "power2.inOut"}, 4.0);'])
    add("outro", s0, n, scene("outro", body, js, "cream"), z=20)


# ---------------------------------------------------------------- the film
cold_open()
hk_stamps()
chips_overlay("easy", 44.6, 48.6, [(45.95, "易用"), (47.2, "易上手")])
chips_overlay("chap", 48.6, 66.0, [(48.8, "還沒用過 GrokBot？先花幾分鐘了解"), (57.6, "已經熟手？用章節直接跳到 Test 1 →")], where="lowwide")

panel("im", 66.1, 83.3, "GrokBot 的介面", "就像一個 IM", [
    (69.0, f'<div class="logos">{svg("whatsapp", "lg")}<span>WhatsApp</span></div>', "scale"),
    (75.0, f'<div class="logos">{svg("line", "lg")}<span>LINE</span></div>', "scale"),
    (82.07, f'<div class="logos">{svg("slack", "lg")}<span>Slack</span></div>', "scale"),
], cls="im")

ui_scene()
panel("term", 102.9, 123.0, "比起 Claude Code 等工具", "不用開 terminal", [
    (110.6, '<div class="term"><div class="tbar"><i></i><i></i><i></i></div><code>$ npx create-video --render \\<br>&nbsp;&nbsp;--fps 30 --out ./final.mp4<br><span class="err">command not found?</span></code><span class="tx">✕</span></div>'),
    (119.6, '<div class="bubble">「幫我剪好這條片」<span class="ok">✓ 淺易 = 用 WhatsApp</span></div>'),
])

panel("onb", 123.1, 174.6, "上手步驟", "派你第一位 AI 同事", [
    (126.1, row(num(1), "安裝 GrokBot")),
    (127.9, row('<span class="ini a">A</span>', "第一位同事：Arlo", "主管 · Chief of Staff")),
    (131.7, row(num(2), "給他名字、頭像")),
    (136.7, row(num(3), "「你就是工頭、主管」")),
    (154.6, row(num(4), "「幫我 Hire 一個 Video Specialist」")),
    (157.3, row('<span class="ini c">C</span>', "Carol 上班", "Hire = Create 一個 Bot")),
    (167.97, row(num(5), "交代職責 → 開工 ✓")),
])

panel("map", 175.13, 227.3, "這次的挑戰", "兩類、三個 Test", [
    (179.1, '<div class="cols"><div class="colc" id="map-a"><b>A 類 · 無中生有</b><span id="map-t1">Test 1 · 新聞 Reel</span><span id="map-t2">Test 2 · 香港手信 Reel</span></div>'
            '<div class="colc" id="map-b"><b>B 類 · 剪我的片</b><span id="map-t3">Test 3 · 台灣年度盛事</span></div></div>'),
], extra_script="\n    ".join([pop("#map-b", O(185.2) - O(175.13)), pop("#map-t1", O(191.8) - O(175.13)),
                                pop("#map-t2", O(197.9) - O(175.13)), pop("#map-t3", O(208.4) - O(175.13))]), cls="stackcols")

panel("rules", 227.3, 254.1, "遊戲規則", "每看完一條，給個分數", [
    (231.0, '<div class="sheet sm"><div class="srow"><b>Test 1</b><i>＿ / 10</i></div><div class="srow"><b>Test 2</b><i>＿ / 10</i></div><div class="srow"><b>Test 3</b><i>＿ / 10</i></div></div>'),
    (232.2, '<div class="pnote">1–10 分 · 10 = 最好</div>'),
    (241.0, f'<div class="trio"><span>最後比較</span>{img("icon-grokbot.png", "tri")}{img("icon-codex.png", "tri")}{img("icon-claudecode.png", "tri")}</div>'),
])

panel("t1brief", 256.4, 281.8, "Test 1 · 新聞 Reel", "我給 GrokBot 的新聞", [
    (264.0, '<div class="news"><span class="src">Reuters · 2026-10-23</span><b>希臘通過禁令：<br>15 歲以下禁用社交媒體</b><span class="eff">2027 年 1 月 1 日生效</span></div>'),
    (272.8, '<div class="pnote">越來越多國家有類似禁令</div>'),
])
panel("t1req", 281.9, 332.9, "Test 1 · 我的要求", "Prompt 重點", [
    (285.8, row(tick(), "9:16 · Instagram Reels")),
    (288.6, row(tick(), "正體中文書面語")),
    (294.8, row(tick(), "clean and professional")),
    (296.4, row(tick(), "底色：黑色或深紅色")),
    (299.9, row(tick(), '<span class="swl"><span class="sw" style="background:#F4B183"></span><span class="sw" style="background:#D8D5D0"></span><span class="sw" style="background:#F7EBC3"></span> 橙、淺灰、奶黃</span>')),
    (308.5, row(tick(), "希臘元素：國旗、地圖")),
])
showcase("show-t1", "Test1-final", "Test 1/3 · GrokBot 成品", "新聞 Reel：希臘禁止 15 歲以下用社交媒體", P1, "Test 1")

panel("t1check", 397.4, 413.5, "Test 1 · 對照要求", "顏色、風格都做得到", [
    (400.3, row(tick(), "底色：黑色 / 深紅色")),
    (406.5, row(tick(), '<span class="swl"><span class="sw" style="background:#D8D5D0"></span><span class="sw" style="background:#F4B183"></span><span class="sw" style="background:#F7EBC3"></span> 淺灰、橙、黃</span>')),
    (413.2, row(tick(), "clean and professional")),
])
chips_overlay("oneone", 423.3, 446.0, [(424.0, "「1/1」不夠清楚"), (434.9, "→ 改成「1 Jan」"), (438.8, "✓ 希臘元素")], where="lowwide")
rating_reprise("rr1", 451.2, 463.6, "Test 1", "t1-thumb.jpg")
claude_vo()
showcase("show-t2", "Test2-final", "Test 2/3 · GrokBot 成品", "香港手信 Reel：送給海外朋友的 5 款手信", P2, "Test 2")
panel("t2style", 540.3, 558.4, "Test 2 · 風格", "carefree travel feel", [
    (546.9, row('<span class="sw big" style="background:#BFD9F2"></span>', "淺色、光亮的顏色")),
    (555.0, row('<span class="sw big" style="background:#8FB3D9"></span>', "淺藍色是 key")),
])
panel("t2prod", 558.5, 579.7, "Test 2 · 5 款手信", "產品要出現在影片裡", [
    (561.4, row(num(1), "車厘哥夫曲奇")),
    (563.9, row(num(2), "帝苑蝴蝶酥")),
    (565.0, row(num(3), "陳意齋杏仁餅")),
    (566.4, row(num(4), "曲奇四重奏蝴蝶酥")),
    (568.7, row(num(5), "余均益辣椒醬")),
])
showcase("show-t2fc", "Test2-firstcut", "Test 2 · GrokBot 第一版（節錄）", "來回修改之前的樣子", "", "", extra=(
    '<div class="fcnote" id="show-t2fc-n"><img src="assets/img/t2f-full.jpg" alt=""><span>最後版本 ↑<br>（剛才看過）</span></div>'))
panel("t2rev", 580.1, 626.3, "Test 2 · 第一版 → 最後版本", "改了很多細節", [
    (585.0, '<div class="duo"><figure><img src="assets/img/t2fc-small.jpg" alt=""><figcaption>第一版：照片很小</figcaption></figure>'
            '<figure><img src="assets/img/t2f-full.jpg" alt=""><figcaption>最後：全屏</figcaption></figure></div>'),
    (597.0, '<div class="pnote">＋ 香港海景 · Lead in</div>'),
])
panel("t2rev2", 626.4, 641.6, "Test 2 · 第一版", "像直立式 PowerPoint 😴", [
    (628.0, '<div class="pnote warn">本來只是正路地列出產品</div>'),
    (630.5, '<div class="pnote warn">很悶 · 完全不行</div>'),
    (636.3, '<div class="pnote">來來去去做了幾轉，才有最後版本</div>'),
])
rating_reprise("rr2", 641.7, 651.0, "Test 2", "t2-thumb.jpg")
panel("t3brief", 652.0, 684.1, "Test 3 · 剪我的片", "先要 transcribe 得到", [
    (657.2, row("🎬", "原片（廣東話）")),
    (665.2, row("📝", "轉錄 transcript", "時間要對得準")),
    (672.9, row("💬", "字幕")),
    (677.6, row("✨", "Motion Graphics")),
])
showcase("show-t3", "Test3-final", "Test 3/3 · GrokBot 成品", "剪我的片：台灣年度盛事 Reel", P3, "Test 3", audio=True, music=False)
split("show-t3split", "Test3-raw", "Test3-final", "原片", "GrokBot 成品", "Test 3/3 · 原片 vs 成品",
      "<b>Test 3 · 你給幾分？</b><span>1–10 · 10 = 最好 · 留言告訴我</span>")
panel("t3rev", 692.0, 712.8, "Test 3 · 過程", "改了很多次", [
    (695.3, '<div class="bignum">6–7<small>次</small></div>'),
    (702.5, '<div class="pnote warn">之前：一張一張，像 PowerPoint</div>'),
    (707.5, '<div class="pnote">最後才變成全屏圖片</div>'),
])
panel("t3rev2", 712.9, 731.0, "Test 3 · 第一頁", "只有一張煙花照片", [
    (713.0, '<div class="duo one"><figure><img src="assets/img/t3f-fireworks.jpg" alt=""><figcaption>一般般……</figcaption></figure></div>'),
    (726.5, '<div class="pnote">算了，收貨 ✓</div>'),
])
panel("t3req", 744.0, 783.8, "Test 3 · 我的要求", "都算做得齊", [
    (745.9, row(tick(), "safe zone 內放字")),
    (746.3, row(tick(), "字幕")),
    (762.5, row(tick(), "活動照片")),
    (765.8, row(tick(), "每個活動一句 caption")),
    (779.0, row(tick(), "台灣元素 · 輕音樂")),
])
split("show-t3fc", "Test3-firstcut", "Test3-final", "第一版", "最後版本", "Test 3 · 第一版 vs 最後版本", "", audio_side="left")
panel("lead", 795.0, 868.5, "剪片模型比較", "我自己的感覺", [
    (800.5, row(img("icon-claudecode.png"), "Claude Opus 5.5", "跟了我很久 · 更聰明 → 一定贏")),
    (821.5, row(img("icon-codex.png"), "Codex · 5.6 Sol High", "比 GrokBot 贏一點點（marginally）")),
    (839.2, row(img("icon-grokbot.png"), "GrokBot", "多練幾次，差距未必很遠")),
    (851.9, '<div class="pnote">近期 Codex 經常 reset、派 token…</div>'),
    (864.7, row(img("icon-codex.png"), "Codex · Extra High", "滿意很多 ✓")),
])
panel("infobox", 868.6, 885.9, "High vs Extra High", "例如 info box 指錯地方", [
    (873.0, '<div class="ibox"><div class="ib">info box</div><div class="ibt" id="ib-tgt">產品</div><svg class="arr bad" viewBox="0 0 200 60"><path d="M10 30 H170 M150 12 L172 30 L150 48" /></svg><span class="ibl bad">High：指錯 ✕</span></div>'),
    (881.5, '<div class="ibox"><div class="ib">info box</div><div class="ibt good">產品</div><svg class="arr good" viewBox="0 0 200 60"><path d="M10 30 H170 M150 12 L172 30 L150 48" /></svg><span class="ibl good">Extra High：合理很多 ✓</span></div>'),
])
panel("score", 886.0, 921.9, "我的分數", "看看和你的像不像", [
    (901.4, f'<div class="scorerow">{img("t1-thumb.jpg", "sth")}<span>Test 1 · 新聞</span><b>8</b></div>'),
    (917.3, f'<div class="scorerow">{img("t2-thumb.jpg", "sth")}<span>Test 2 · 手信</span><b>7</b></div>'),
])
panel("pain", 922.0, 965.5, "Test 3 · 剪我的片", "細節不夠好", [
    (928.3, row("✕", "無緣無故 crop 了畫面")),
    (931.7, row("✕", "遮住我的臉")),
    (941.0, row("～", "體驗一般般")),
    (948.2, row("✕", "字的 treatment 不夠好")),
    (955.6, row("✕", "字太細、fonts 不夠好")),
])
panel("score2", 965.6, 976.0, "我的分數", "8 · 7 · 6", [
    (965.8, f'<div class="scorerow">{img("t1-thumb.jpg", "sth")}<span>Test 1 · 新聞</span><b>8</b></div>'),
    (966.0, f'<div class="scorerow">{img("t2-thumb.jpg", "sth")}<span>Test 2 · 手信</span><b>7</b></div>'),
    (967.0, f'<div class="scorerow">{img("t3-thumb.jpg", "sth")}<span>Test 3 · 剪我的片</span><b>6</b></div>'),
])
panel("team", 976.1, 1049.0, "AI 同事團隊", "每個 Bot 專做一種工作", [
    (981.2, row('<span class="ini c">C</span>', "Video Specialist", "剪片、Motion Graphics")),
    (990.2, row("📧", "Email · 日程 Bot")),
    (994.1, row("🔎", "Research Bot")),
    (998.3, row("🎨", "Visual Bot", "跟 Video Specialist 合作")),
    (1007.5, '<div class="pnote">做很多次 → 它慢慢學到你的要求</div>'),
])
panel("token", 1049.1, 1065.4, "對香港用戶來說", "燒 token 有多快？", [
    (1052.0, '<div class="meter"><div class="mfill" id="token-fill"></div><span>🔥 GrokBot 燒 token 有點兇</span></div>'),
    (1052.75, '<div class="pnote">工作方法：可選 Remotion 或 HyperFrames</div>'),
    (1055.0, '<div class="wm"><span>Remotion</span><span>HyperFrames</span></div>'),
], extra_script=f'tl.fromTo("#token-fill", {{width: "8%"}}, {{width: "92%", duration: 3.2, ease: "power2.in"}}, {O(1065.0 - 12.0) - O(1049.1):.2f});')
outro()

# ---------------------------------------------------------------- root: footage window, chips, zooms, captions, audio
def in_screen(raw):
    return any(a <= raw < b for a, b in SCREEN)


videos, voices = [], []
for n, (a, b) in enumerate(TALK):
    if b <= CO_RAW:
        continue
    a = max(a, CO_RAW)
    videos.append(f'<video id="face{n}" class="clip fv" src="assets/footage/main.mp4" data-start="{O(a + 1e-4) - 0.0:.3f}" '
                  f'data-duration="{(b - a) / SPEED:.3f}" data-media-start="{a / SPEED:.3f}" muted playsinline data-track-index="1"></video>')
for n, (a, b) in enumerate(TALK):
    a2 = a
    voices.append(f'<audio id="voice{n}" class="clip" src="assets/audio/voice.m4a" data-start="{O(a2 + 1e-4):.3f}" '
                  f'data-duration="{(b - a2) / SPEED:.3f}" data-media-start="{a2 / SPEED:.3f}" data-volume="1" data-track-index="6"></audio>')

def visible(s0, s1):
    """Split an out-time range around full-screen scenes (cold open, showcases, Claude, outro)."""
    cover = sorted(FULL + FULL_CREAM + [(0.0, CO_LEN)])
    out_, cur = [], s0
    for fs, fe in cover:
        if fe <= cur or fs >= s1:
            continue
        if fs > cur:
            out_.append((cur, fs))
        cur = max(cur, fe)
    if cur < s1:
        out_.append((cur, s1))
    return [(x, y) for x, y in out_ if y - x > 0.05]


CHIPS = [(CO_RAW, 254.0, "GrokBot", "剪片實測", ""), (254.0, CLAUDE_TAIL_RAW, "Test 1/3", "新聞 Reel", ""),
         (CLAUDE_TAIL_RAW, 651.0, "Test 2/3", "香港手信", ""), (651.0, 731.0, "Test 3/3", "剪我的片", ""),
         (731.0, 783.87, "Test 3/3", "剪我的片", " left"), (783.87, 886.0, "Test 3/3", "剪我的片", ""), (886.0, RAW_END, "GrokBot", "剪片實測", "")]
chip_html = "".join(
    f'<div id="chip{n}_{k}" class="clip chip-test{pos}" data-start="{x:.3f}" data-duration="{y - x:.3f}" data-track-index="3"><b>{t}</b><span>{s_}</span></div>'
    for n, (a, b, t, s_, pos) in enumerate(CHIPS) for k, (x, y) in enumerate(visible(O(a + 1e-4), O(b))))
# name tab only over the talking head (screen share has its own PiP)
heads, cur = [], CO_RAW
for a, b in SCREEN + [(RAW_END, RAW_END)]:
    if a > cur:
        heads.append((cur, a))
    cur = b
name_html = "".join(f'<div id="name{n}_{k}" class="clip nametab" data-start="{x:.3f}" data-duration="{y - x:.3f}" data-track-index="4">'
                    f'<b>Jansen Lu</b><span>數碼行銷顧問</span></div>' for n, (a, b) in enumerate(heads) for k, (x, y) in enumerate(visible(O(a + 1e-4), O(b))))

# highlight boxes on the screen share (window px = source px x 1.05), at zoom 1
HBOX = [(359.8, 366.0, (724, 52, 536, 196), "Prompt"), (527.0, 531.2, (724, 58, 536, 196), "Prompt"),
        (731.9, 737.5, (1090, 40, 172, 196), "safe zone ↑"), (737.6, 744.0, (724, 248, 536, 246), "Prompt")]
hbox_html, hbox_js = "", []
for n, (a, b, (x, y, w, h), lab) in enumerate(HBOX):
    hbox_html += (f'<div id="hb{n}" class="clip hbox" data-start="{O(a):.3f}" data-duration="{O(b) - O(a):.3f}" data-track-index="5" '
                  f'style="left:{x}px;top:{y}px;width:{w}px;height:{h}px"><span class="{"below" if "↑" in lab else ""}">{lab}</span></div>')
# zoom keyframes on the screen share: (raw a, raw b, source cx, cy, zoom)
FREEZE = [(366.5, 378.0, "freeze-t1plan.jpg")]   # (raw a, raw b, still in the window) — Jansen: stop on the table
ZOOMS = [(366.5, 378.0, 600, 330, 1.3), (395.5, 419.0, 640, 330, 1.25), (429.8, 437.4, 640, 300, 2.4),
         (531.4, 556.5, 590, 470, 1.6), (558.6, 575.5, 560, 560, 2.0), (744.3, 771.0, 945, 355, 1.7)]


def zoom_xy(cx, cy, z):
    px, py = cx * 1.05, cy * 1.05
    x = min(0.0, max(1344 - 1344 * z, 672 - z * px))
    y = min(0.0, max(756 - 756 * z, 378 - z * py))
    return round(x, 1), round(y, 1)


HEAD_Z = 1.12
HX, HY = zoom_xy(640, 360, HEAD_Z)
js = [f'tl.set("#face-zoom", {{x: {HX}, y: {HY}, scale: {HEAD_Z}}}, 0);']
for a, b in SCREEN:
    js.append(f'tl.set("#face-zoom", {{x: 0, y: 0, scale: 1}}, {O(a + 1e-4):.3f});')
    js.append(f'tl.set("#face-zoom", {{x: {HX}, y: {HY}, scale: {HEAD_Z}}}, {O(b + 1e-4):.3f});')
for a, b, cx, cy, z in ZOOMS:
    x, y = zoom_xy(cx, cy, z)
    js.append(f'tl.to("#face-zoom", {{x: {x}, y: {y}, scale: {z}, duration: 0.7, ease: "power3.inOut"}}, {O(a):.3f});')
    js.append(f'tl.to("#face-zoom", {{x: 0, y: 0, scale: 1, duration: 0.6, ease: "power3.inOut"}}, {O(b) - 0.6:.3f});')
for n, (a, b, *_r) in enumerate(HBOX):
    js.append(f'tl.fromTo("#hb{n}", {{opacity: 0, scale: 1.08}}, {{opacity: 1, scale: 1, duration: 0.35, ease: "power3.out"}}, {O(a):.3f});')
FREEZE_HTML = "".join(f'<img id="frz{n}" class="clip fv" src="assets/img/{f}" alt="" data-start="{O(a):.3f}" data-duration="{O(b) - O(a):.3f}" data-track-index="2">'
                      for n, (a, b, f) in enumerate(FREEZE))
# layouts in OUT time: L = side panel (face window shifts left), F = screen share alone (full screen), else A
L_RANGES = []
for a, b in sorted(PANELS):
    if L_RANGES and O(a) - L_RANGES[-1][1] < 1.2:
        L_RANGES[-1] = (L_RANGES[-1][0], max(O(b), L_RANGES[-1][1]))
    else:
        L_RANGES.append((O(a), O(b)))
F_RANGES = []
for a, b in SCREEN:
    for x, y in visible(O(a + 1e-4), O(b)):
        cur = x
        for la, lb in L_RANGES:
            if lb <= cur or la >= y:
                continue
            if la - cur > 1.5:
                F_RANGES.append((cur, la))
            cur = max(cur, lb)
        if y - cur > 1.5:
            F_RANGES.append((cur, y))


def layout_at(t):
    if any(a <= t < b for a, b in L_RANGES):
        return "L"
    if any(a <= t < b for a, b in F_RANGES):
        return "F"
    return "A"


STATES = {"A": "x: 0, y: 0, scale: 1", "L": "x: -318, y: 0, scale: 0.74", "F": "x: 0, y: 30, scale: 1.42857"}
bounds = sorted({t for r in L_RANGES + F_RANGES for t in r})
prev = "A"
for t in bounds:
    st = layout_at(t + 0.01)
    if st == prev:
        continue
    at = t - 0.1 if st != "A" else t - 0.25
    js.append(f'tl.to("#face-move", {{{STATES[st]}, duration: 0.6, ease: "power3.inOut"}}, {at:.3f});')
    js.append(f'tl.to("#face-win", {{borderRadius: {0 if st == "F" else 22}, duration: 0.6, ease: "power3.inOut"}}, {at:.3f});')
    js.append(f'tl.to("#hdls", {{opacity: {0 if st == "F" else 1}, duration: 0.35}}, {at:.3f});')
    prev = st
HANDLES_HTML = "".join(f'<div id="hdl{k}" class="clip hwrap" data-start="{x:.3f}" data-duration="{y - x:.3f}" data-track-index="2"><div class="handles">{HANDLES_INNER}</div></div>'
                       for k, (x, y) in enumerate(visible(CO_LEN, TOTAL)))
root_script = "\n      ".join(js)

# captions: everything after the cold open; on red during the Claude segment
cap_html = []
for i, (a, b, text) in enumerate(CUES):
    if b <= CO_RAW:
        continue
    s, e = O(a + 1e-4), O(b)
    for p_, n_, _ in INSERTS:            # a cue straddling an insert keeps only its longer side
        if a < p_ < b:
            if p_ - a < b - p_:
                s = O(p_ + 1e-4)
            else:
                e = O(p_)
    if e - s < 0.15:
        continue
    dark = any(fs - 0.01 <= s < fe for fs, fe in FULL)
    demo = not dark and layout_at(s + 0.05) == "F"
    cap_html.append(f'<div id="cap{i}" class="clip cap{" dark" if dark else ""}{" demo" if demo else ""}" data-start="{s:.3f}" data-duration="{e - s:.3f}" data-track-index="1">{text}</div>')
add("captions", 0, TOTAL, scene("captions", "\n    ".join(cap_html), ""), z=50)

# subscribe pills ~ every 5 min, on a plain talking-head moment (no panel, no full screen)
busy = [(O(a) - 1, O(b) + 1) for a, b in PANELS] + [(s, s + d + 1) for sid, s, d, _, _ in SCENES if sid not in ("captions",)]
# screen share is layout A too, so pills may sit over it
def free(t, d=5.0):
    return all(t + d <= bs or t >= be for bs, be in busy)
SUBS = []
for target in (300, 600, 900):
    cands = [t / 2 for t in range(int(CO_LEN * 2), int((TOTAL - 20) * 2)) if free(t / 2)]
    SUBS.append(min(cands, key=lambda t: abs(t - target)))
sub_html, sub_js = "", []
for n, t in enumerate(SUBS):
    sub_html += f"""<div id="sub{n}" class="clip subwrap" data-start="{t:.2f}" data-duration="5" data-track-index="8"><div id="sub{n}in" class="subpill root">
        <span class="subyt">{svg('youtube')}</span>
        <span class="subtxt"><span id="sub{n}a">訂閱 @JansenLu</span><span id="sub{n}b">已訂閱 ✓</span></span>
        <svg id="sub{n}bell" class="bell" viewBox="0 0 24 24"><path fill="currentColor" d="M12 22a2.5 2.5 0 0 0 2.45-2h-4.9A2.5 2.5 0 0 0 12 22Zm7-6V11a7 7 0 0 0-5.5-6.84V3.5a1.5 1.5 0 0 0-3 0v.66A7 7 0 0 0 5 11v5l-2 2v1h18v-1Z"/></svg>
        <svg id="sub{n}cur" class="cursor" viewBox="0 0 24 24"><path fill="#fff" stroke="#2A2224" stroke-width="1.4" d="M4 2l15 11-6.5 1.2L16 21l-3 1.4-3.4-6.9L4 20z"/></svg>
      </div></div>
      <audio id="sub{n}clk" class="clip" src="assets/sfx/pop.mp3" data-start="{t + 1.15:.2f}" data-duration="0.5" data-volume="0.3" data-track-index="9"></audio>"""
    sub_js += [f'tl.fromTo("#sub{n}in", {{x: 60, opacity: 0}}, {{x: 0, opacity: 1, duration: 0.45, ease: "back.out(1.6)"}}, {t + 0.02:.2f});',
               f'tl.fromTo("#sub{n}cur", {{x: 70, y: 60, opacity: 0}}, {{x: 0, y: 0, opacity: 1, duration: 0.6, ease: "power2.out"}}, {t + 0.5:.2f});',
               f'tl.fromTo("#sub{n}a", {{opacity: 1}}, {{opacity: 0, duration: 0.15}}, {t + 1.2:.2f});',
               f'tl.fromTo("#sub{n}b", {{opacity: 0}}, {{opacity: 1, duration: 0.15}}, {t + 1.25:.2f});',
               f'tl.fromTo("#sub{n}bell", {{rotation: 0}}, {{keyframes: {{rotation: [0, 18, -16, 12, -8, 0]}}, duration: 0.7}}, {t + 1.4:.2f});',
               f'tl.to("#sub{n}cur", {{opacity: 0, duration: 0.3}}, {t + 2.0:.2f});',
               f'tl.to("#sub{n}in", {{x: 60, opacity: 0, duration: 0.35, ease: "power2.in"}}, {t + 4.55:.2f});']
root_script += "\n      " + "\n      ".join(sub_js)

# ---------------------------------------------------------------- write
(ROOT / "compositions").mkdir(exist_ok=True)
for old in (ROOT / "compositions").glob("*.html"):
    old.unlink()
hosts = []
for i, (sid, s, d, html, z) in enumerate(SCENES):
    (ROOT / "compositions" / f"{sid}.html").write_text(html, encoding="utf-8")
    kind = "captions" if sid == "captions" else "graphics"
    hosts.append(f'<div id="{sid}" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" data-start="{s:.3f}" '
                 f'data-duration="{d:.3f}" data-track-index="{10 + i}" data-track-kind="{kind}" data-width="1920" data-height="1080" style="z-index:{z}"></div>')
intro_s, _ = INS("intro")
hosts.append(f'<video id="intro" class="clip" src="assets/footage/intro.mp4" data-start="{intro_s:.3f}" data-duration="15" data-has-audio="true" '
             f'data-volume="0.8" data-track-index="2" playsinline style="position:absolute;left:0;top:0;width:1920px;height:1080px;z-index:70"></video>')

body = f"""<div id="paper" class="cream"></div>
      <div id="hdls">{HANDLES_HTML}</div>
      <div id="face-move" class="move" data-layout-allow-overflow>
        <div id="face-win" class="win" data-layout-allow-overflow>
          <div id="face-zoom" class="zoomer" data-layout-allow-overflow>
            {chr(10).join(videos)}
            {FREEZE_HTML}
          </div>
          {hbox_html}
          {chip_html}
          {name_html}
        </div>
      </div>
      {chr(10).join(voices)}
      <div id="subs">{sub_html}</div>
      {chr(10).join(hosts)}"""
tpl = (ROOT / "tools" / "film.template").read_text(encoding="utf-8")
(ROOT / "index.html").write_text(tpl.replace("%DURATION%", f"{TOTAL:.3f}").replace("%BODY%", body).replace("%ROOTSCRIPT%", root_script), encoding="utf-8")
json.dump({"inserts": [(p, n, i, round(O(p), 3)) for p, n, i in INSERTS], "total": TOTAL, "subs": SUBS},
          open(ROOT / "assets" / "data" / "edl.json", "w"), indent=1)
print(f"film {TOTAL:.1f} s ({int(TOTAL // 60)}:{TOTAL % 60:04.1f}), {len(SCENES)} scenes, subscribe at {[f'{int(t // 60)}:{t % 60:04.1f}' for t in SUBS]}")
