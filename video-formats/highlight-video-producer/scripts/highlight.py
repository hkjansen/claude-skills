#!/usr/bin/env python3
"""
Highlight Video Producer toolkit.

One config (segments.json) drives everything. Subcommands:
  probe       Show source video resolution / fps / duration / CJK fonts.
  labels      Render a top-left topic label PNG per segment.
  cut         Trim each segment and overlay its label  (use --range to batch).
  concat      Concatenate the labeled segments into one highlight reel.
  recut-srt   Re-time the source SRT onto the highlight timeline.
  subs        Burn styled subtitles (from a highlight-timeline SRT) per segment (--range to batch).
  subs-concat Concatenate the subtitled segments.
  clip        Cut one standalone clip (no config needed).

Encoding is uniform so segments concat with -c copy:
  H.264 veryfast CRF 21, yuv420p, AAC 160k/44.1k stereo, +faststart.

NOTE on long encodes: a shell call may time out (~45s) and background jobs do
NOT survive between calls. Encode in BATCHES with --range "1-4", "5-7", ...
(~5 min of footage per call), then concat.
"""
import argparse, json, os, re, subprocess, sys

FONT_TTC = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
# Face index inside the .ttc: 2=SC, 3=TC, 4=HK (HK Traditional, default for HK audience)
FONT_INDEX = {"HK": 4, "TC": 3, "SC": 2, "JP": 0, "KR": 1}

# ---------- time helpers ----------
def tsec(v):
    if isinstance(v, (int, float)): return float(v)
    v = str(v).strip().replace(",", ".")
    if re.fullmatch(r"\d+(\.\d+)?", v): return float(v)
    parts = [float(p) for p in v.split(":")]
    while len(parts) < 3: parts = [0.0] + parts
    h, m, s = parts[-3], parts[-2], parts[-1]
    return h * 3600 + m * 60 + s

def fmt_srt(t):
    if t < 0: t = 0
    ms = round(t * 1000); h = ms // 3600000; ms %= 3600000
    m = ms // 60000; ms %= 60000; s = ms // 1000; ms %= 1000
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"

def fmt_ass(t):
    if t < 0: t = 0
    cs = round(t * 100); h = cs // 360000; cs %= 360000
    m = cs // 6000; cs %= 6000; s = cs // 100; cs %= 100
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"

def run(cmd):
    print("+", " ".join(str(c) for c in cmd))
    subprocess.run(cmd, check=True)

# ---------- config ----------
def load_cfg(path):
    cfg = json.load(open(path, encoding="utf-8"))
    segs = cfg["segments"]
    off = 0.0
    for i, s in enumerate(segs):
        s.setdefault("id", f"{i+1:02d}")
        s["_start"] = tsec(s["start"]); s["_end"] = tsec(s["end"])
        s["_dur"] = round(s["_end"] - s["_start"], 3)
        s["_off"] = round(off, 3); off += s["_dur"]
        if s["_dur"] <= 0:
            raise SystemExit(f"Segment {s['id']} has non-positive duration ({s['start']}->{s['end']})")
    cfg["_total"] = round(off, 3)
    cfg.setdefault("fps", 30)
    cfg.setdefault("label_xy", [44, 40])
    cfg.setdefault("font_variant", "HK")
    return cfg

def pick_range(segs, rng):
    if not rng: return segs
    a, b = rng.split("-") if "-" in rng else (rng, rng)
    a, b = int(a), int(b)
    return segs[a-1:b]

# ---------- label rendering ----------
def render_labels(cfg, outdir):
    from PIL import Image, ImageDraw, ImageFont
    st = cfg.get("label_style", {})
    DARK_RED  = tuple(st.get("accent_rgba",  [158, 27, 27, 255]))
    CHARCOAL  = tuple(st.get("panel_rgba",   [34, 34, 36, 235]))
    TEXT      = tuple(st.get("text_rgba",    [242, 242, 242, 255]))
    HAIR      = tuple(st.get("border_rgba",  [90, 90, 92, 180]))
    FS  = st.get("font_size", 34); PX = st.get("pad_x", 26); PY = st.get("pad_y", 16)
    AW  = st.get("accent_w", 8);   GAP = st.get("gap", 18); RAD = st.get("radius", 10)
    S = 3  # supersample
    idx = FONT_INDEX.get(cfg["font_variant"], 4)
    font = ImageFont.truetype(FONT_TTC, FS * S, index=idx)
    os.makedirs(outdir, exist_ok=True)
    for seg in cfg["segments"]:
        text = seg["text"]
        tmp = Image.new("RGBA", (10, 10)); d = ImageDraw.Draw(tmp)
        bbox = d.textbbox((0, 0), text, font=font); tw = bbox[2] - bbox[0]
        asc, desc = font.getmetrics(); th = asc + desc
        aw, gap, px, py, rad = AW*S, GAP*S, PX*S, PY*S, RAD*S
        W = aw + gap + tw + px; H = th + py*2
        img = Image.new("RGBA", (W, H), (0,0,0,0)); d = ImageDraw.Draw(img)
        d.rounded_rectangle([0,0,W-1,H-1], radius=rad, fill=CHARCOAL, outline=HAIR, width=max(1,S))
        d.rounded_rectangle([0,0,aw+rad,H-1], radius=rad, fill=DARK_RED)
        d.rectangle([aw,0,aw+rad,H-1], fill=CHARCOAL)
        d.text((aw+gap-bbox[0], py-bbox[1]), text, font=font, fill=TEXT)
        img = img.resize((W//S, H//S), Image.LANCZOS)
        p = os.path.join(outdir, f"label_{seg['id']}.png")
        img.save(p); print("label:", p, img.size)

# ---------- segment cutting (+label overlay) ----------
def enc_args(cfg):
    return ["-r", str(cfg["fps"]), "-c:v", "libx264", "-preset", "veryfast", "-crf", "21",
            "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-ac", "2", "-movflags", "+faststart"]

def cut(cfg, src, labels_dir, outdir, rng):
    os.makedirs(outdir, exist_ok=True)
    x, y = cfg["label_xy"]
    for seg in pick_range(cfg["segments"], rng):
        lbl = os.path.join(labels_dir, f"label_{seg['id']}.png")
        out = os.path.join(outdir, f"seg_{seg['id']}.mp4")
        run(["ffmpeg","-y","-v","error","-ss",str(seg["_start"]),"-t",str(seg["_dur"]),"-i",src,
             "-i",lbl,"-filter_complex",f"[0:v][1:v]overlay={x}:{y},format=yuv420p",
             *enc_args(cfg), out])
        print("cut:", out)

def concat_dir(cfg, segs_dir, out, prefix="seg_"):
    lst = os.path.join(segs_dir, "_concat.txt")
    with open(lst, "w") as f:
        for seg in cfg["segments"]:
            p = os.path.abspath(os.path.join(segs_dir, f"{prefix}{seg['id']}.mp4"))
            f.write(f"file '{p}'\n")
    run(["ffmpeg","-y","-v","error","-f","concat","-safe","0","-i",lst,"-c","copy",out])
    print("concat ->", out)

# ---------- SRT parsing / recut ----------
def parse_srt(path):
    raw = open(path, encoding="utf-8-sig").read()
    cues = []
    for b in re.split(r"\n\s*\n", raw.strip()):
        ls = b.strip().split("\n")
        ti = next((i for i, l in enumerate(ls) if "-->" in l), None)
        if ti is None: continue
        m = re.search(r"(\d{1,2}:\d{2}:\d{2}[,.]\d{1,3})\s*-->\s*(\d{1,2}:\d{2}:\d{2}[,.]\d{1,3})", ls[ti])
        if not m: continue
        text = "\n".join(x for x in ls[ti+1:] if x.strip())
        if text.strip():
            cues.append((tsec(m.group(1)), tsec(m.group(2)), text.strip()))
    return cues

def recut_srt(cfg, src_srt, out_srt):
    cues = parse_srt(src_srt); out = []; n = 0
    for seg in cfg["segments"]:
        S, E, O = seg["_start"], seg["_end"], seg["_off"]
        for cs, ce, txt in cues:
            a, b = max(cs, S), min(ce, E)
            if a < b:
                n += 1
                out.append(f"{n}\n{fmt_srt(a-S+O)} --> {fmt_srt(b-S+O)}\n{txt}\n")
    open(out_srt, "w", encoding="utf-8").write("\n".join(out))
    print(f"recut-srt -> {out_srt} ({n} cues, ends {fmt_srt(cfg['_total'])})")

# ---------- styled ASS ----------
def ass_header(cfg):
    st = cfg.get("subtitle_style", {})
    font   = st.get("font", "Noto Sans CJK " + cfg["font_variant"])
    size   = st.get("font_size", 46)
    primary= st.get("primary", "&H00FFFFFF")     # white text  &HAABBGGRR
    box    = st.get("box_colour", "&H4D000000")  # dim black box (~70% opaque)
    bold   = -1 if st.get("bold", True) else 0
    border = st.get("box_pad", 9)                # BorderStyle=3 padding
    align  = st.get("alignment", 2)              # 2 = bottom centre
    ml = st.get("margin_l", 60); mr = st.get("margin_r", 60); mv = st.get("margin_v", 46)
    return ("[Script Info]\nScriptType: v4.00+\nPlayResX: 1280\nPlayResY: 720\n"
            "WrapStyle: 0\nScaledBorderAndShadow: yes\nYCbCr Matrix: TV.601\n\n"
            "[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, "
            "OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, "
            "Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
            f"Style: Default,{font},{size},{primary},&H000000FF,{box},&H00000000,{bold},0,0,0,"
            f"100,100,0,0,3,{border},0,{align},{ml},{mr},{mv},1\n\n"
            "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n")

def write_seg_ass(cfg, hl_srt, seg, path):
    cues = parse_srt(hl_srt); O, D = seg["_off"], seg["_dur"]
    lines = []
    for cs, ce, txt in cues:
        a, b = max(cs, O), min(ce, O + D)
        if a < b:
            t = txt.replace("\n", "\\N")
            lines.append(f"Dialogue: 0,{fmt_ass(a-O)},{fmt_ass(b-O)},Default,,0,0,0,,{t}")
    open(path, "w", encoding="utf-8").write(ass_header(cfg) + "\n".join(lines) + "\n")
    return len(lines)

def subs(cfg, segs_dir, hl_srt, outdir, rng):
    os.makedirs(outdir, exist_ok=True)
    for seg in pick_range(cfg["segments"], rng):
        ass = os.path.join(outdir, f"subs_{seg['id']}.ass")
        n = write_seg_ass(cfg, hl_srt, seg, ass)
        src = os.path.join(segs_dir, f"seg_{seg['id']}.mp4")
        out = os.path.join(outdir, f"seg_{seg['id']}.mp4")
        run(["ffmpeg","-y","-v","error","-i",src,"-vf",f"subtitles={ass}",
             "-c:v","libx264","-preset","veryfast","-crf","21","-c:a","copy",
             "-movflags","+faststart",out])
        print(f"subs seg {seg['id']}: {n} cues -> {out}")

# ---------- standalone clip ----------
def clip(src, start, end, out, fps):
    s = tsec(start); d = tsec(end) - s
    run(["ffmpeg","-y","-v","error","-ss",str(s),"-t",str(d),"-i",src,
         "-r",str(fps),"-c:v","libx264","-preset","veryfast","-crf","21","-pix_fmt","yuv420p",
         "-c:a","aac","-b:a","160k","-ar","44100","-ac","2","-movflags","+faststart",out])
    print("clip ->", out)

def probe(src):
    run(["ffprobe","-v","error","-select_streams","v:0","-show_entries",
         "stream=width,height,r_frame_rate,codec_name","-of","default=noprint_wrappers=1",src])
    run(["ffprobe","-v","error","-show_entries","format=duration","-of","default=noprint_wrappers=1",src])
    subprocess.run("fc-list | grep -i 'CJK HK' | head", shell=True)

# ---------- CLI ----------
def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sp = sub.add_parser("probe");      sp.add_argument("--src", required=True)
    sp = sub.add_parser("labels");     sp.add_argument("--config", required=True); sp.add_argument("--outdir", default="labels")
    sp = sub.add_parser("cut");        sp.add_argument("--config", required=True); sp.add_argument("--src", required=True); sp.add_argument("--labels", default="labels"); sp.add_argument("--outdir", default="segs"); sp.add_argument("--range", default=None)
    sp = sub.add_parser("concat");     sp.add_argument("--config", required=True); sp.add_argument("--segs", default="segs"); sp.add_argument("--out", required=True); sp.add_argument("--prefix", default="seg_")
    sp = sub.add_parser("recut-srt");  sp.add_argument("--config", required=True); sp.add_argument("--src-srt", required=True); sp.add_argument("--out", required=True)
    sp = sub.add_parser("subs");       sp.add_argument("--config", required=True); sp.add_argument("--segs", default="segs"); sp.add_argument("--srt", required=True); sp.add_argument("--outdir", default="segs_sub"); sp.add_argument("--range", default=None)
    sp = sub.add_parser("subs-concat");sp.add_argument("--config", required=True); sp.add_argument("--segs", default="segs_sub"); sp.add_argument("--out", required=True)
    sp = sub.add_parser("clip");       sp.add_argument("--src", required=True); sp.add_argument("--start", required=True); sp.add_argument("--end", required=True); sp.add_argument("--out", required=True); sp.add_argument("--fps", default=30)
    a = ap.parse_args()
    if a.cmd == "probe": probe(a.src)
    elif a.cmd == "labels": render_labels(load_cfg(a.config), a.outdir)
    elif a.cmd == "cut": cut(load_cfg(a.config), a.src, a.labels, a.outdir, a.range)
    elif a.cmd == "concat": concat_dir(load_cfg(a.config), a.segs, a.out, a.prefix)
    elif a.cmd == "recut-srt": recut_srt(load_cfg(a.config), a.src_srt, a.out)
    elif a.cmd == "subs": subs(load_cfg(a.config), a.segs, a.srt, a.outdir, a.range)
    elif a.cmd == "subs-concat": concat_dir(load_cfg(a.config), a.segs, a.out, "seg_")
    elif a.cmd == "clip": clip(a.src, a.start, a.end, a.out, a.fps)

if __name__ == "__main__":
    main()
