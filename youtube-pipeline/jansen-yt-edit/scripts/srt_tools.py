"""Caption tools for Jansen's YouTube edits.

  uv run -q --with jieba --with opencc-python-reimplemented python -W ignore srt_tools.py check <file.srt> [--glossary g.txt] [--maxw 17]
  uv run -q --with jieba --with opencc-python-reimplemented python -W ignore srt_tools.py clean <in.srt> <out.srt> [--glossary g.txt]
  uv run -q --with jieba --with opencc-python-reimplemented python -W ignore srt_tools.py wrap "<caption text>" [--maxw 17]

check  reports, changes nothing:
  - Cantonese characters (hard gate: 書面語 only)
  - 詞語 split across a break: between two cues, or at a "|" / newline inside a cue.
    Both fixes are printed (whole word to the earlier line, or to the later line); pick by context.
  - trailing ，/。, connector-only cues (原來/所以/因為 …), cues wider than --maxw
clean  mechanical fixes only: glossary replacements, trailing ，/。 stripped, connector-only cues merged
       into the next cue. It never moves words across breaks; that needs a reading of the context.
wrap   prints the caption broken into lines at safe points (between words, preferring punctuation).

Build scripts can import segment(), safe_breaks(), wrap() and split_cue() so burned-in captions
never break inside a word either.

Glossary file (optional), one entry per line:
  wrong => right        replace everywhere (ASR mishears, e.g. 5分色Show => 5.6 Sol High)
  詞語                   a word that must never be split (product names, 社交媒體 …)
"""
import logging, re, sys
from pathlib import Path

import jieba
from opencc import OpenCC

jieba.setLogLevel(logging.ERROR)
_t2s = OpenCC("t2s")

BANNED = "嘅冇俾佢哋咁喺唔睇諗咩啲嘢咗嚟嗰係喇喎囉"
BANNED_OK = re.compile("關係|維係|係數|喇叭|喇嘛|囉嗦")   # standard words that contain a banned character
CONNECTORS = {"原來", "所以", "因為", "然後", "但是", "不過", "其實", "那", "那麼", "於是", "而且", "即是", "就是", "好"}
PUNCT_BREAK = "，、：；！？）」』…"
_KEEP = set()


def load_glossary(path):
    reps = []
    if not path:
        return reps
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if "=>" in line:
            a, b = [x.strip() for x in line.split("=>", 1)]
            reps.append((a, b))
            keep_word(b)
        else:
            keep_word(line)
    return reps


def keep_word(w):
    """Never split w. Registered in simplified form because segmentation runs on a t2s copy."""
    for part in re.findall(r"[一-鿿]+", w):
        if len(part) > 1:
            jieba.add_word(_t2s.convert(part), freq=200000)
    _KEEP.add(w)


def width(s):
    return sum(1 if ord(c) > 0x2E80 else 0.55 for c in s)


def segment(text):
    """Words of text, in Traditional characters. jieba's dictionary is Simplified, so segment a
    character-for-character t2s copy and slice the original by the same offsets."""
    simp = _t2s.convert(text)
    if len(simp) != len(text):          # t2s is 1:1 for almost everything; fall back to per-char if not
        simp = "".join(_t2s.convert(c) if len(_t2s.convert(c)) == 1 else c for c in text)
    out, i = [], 0
    for w in jieba.cut(simp, HMM=True):
        out.append(text[i:i + len(w)])
        i += len(w)
    return out


def safe_breaks(text):
    """Indices where a line may break (never inside a word or a glossary term)."""
    pos, i = set(), 0
    for w in segment(text):
        i += len(w)
        pos.add(i)
    for k in _KEEP:
        for m in re.finditer(re.escape(k), text):
            pos -= set(range(m.start() + 1, m.end()))
    pos.discard(len(text))
    return sorted(p for p in pos if 0 < p < len(text))


def wrap(text, maxw=17, lines=2):
    """Break text into at most `lines` lines no wider than maxw, only at safe points.
    Prefers punctuation, then the most balanced split."""
    if width(text) <= maxw or lines <= 1:
        return [text]
    best = None
    for p in safe_breaks(text):
        l, r = text[:p].rstrip(), text[p:].lstrip()
        if not l or not r:
            continue
        over = max(0, width(l) - maxw) + max(0, width(r) - maxw * (lines - 1))
        score = (over, 0 if text[p - 1] in PUNCT_BREAK else 1, abs(width(l) - width(r)))
        if best is None or score < best[0]:
            best = (score, p)
    if best is None:
        return [text]
    p = best[1]
    return [text[:p].rstrip("，").rstrip()] + wrap(text[p:].lstrip(), maxw, lines - 1)


def split_cue(text, a, b, maxw=17):
    """Split one long cue into several (each ≤ maxw) at safe points; time is shared by width.
    '|' in text forces a break there."""
    if "|" not in text and width(text) <= maxw:
        return [(text, a, b)]
    if "|" in text:
        k = text.index("|")
        left, right = text[:k], text[k + 1:]
    else:
        parts = wrap(text, maxw, lines=2)
        left, right = parts[0], text[len(parts[0]):].lstrip("，").strip()
        if not right:
            return [(text, a, b)]
    left, right = left.rstrip("，").strip(), right.strip()
    t = a + (b - a) * width(left) / (width(left) + width(right))
    return split_cue(left, a, t, maxw) + split_cue(right, t, b, maxw)


def straddles(left, right):
    """If a word runs across the break between left and right, return (word, chars on left, chars on right)."""
    if not left or not right:
        return None
    joined = left + right
    edge, i = len(left), 0
    for w in segment(joined):
        if i < edge < i + len(w):
            if re.fullmatch(r"[A-Za-z0-9.\s]+", w):      # Latin words are split by spaces, not by us
                return None
            return w, edge - i, i + len(w) - edge
        i += len(w)
    for k in _KEEP:
        for m in re.finditer(re.escape(k), joined):
            if m.start() < edge < m.end():
                return k, edge - m.start(), m.end() - edge
    return None


# ---------------------------------------------------------------- SRT io
def t2s_(t):
    h, m, r = t.strip().replace(".", ",").split(":")
    s, ms = r.split(",")
    return (int(h) * 3600 + int(m) * 60 + int(s)) + int(ms) / 1000


def s2t(x):
    ms = int(round(x * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def read_srt(path):
    cues = []
    for blk in re.split(r"\n\s*\n", Path(path).read_text(encoding="utf-8-sig").strip()):
        lines = blk.split("\n")
        if len(lines) < 3 or "-->" not in lines[1]:
            continue
        a, b = lines[1].split("-->")
        cues.append([t2s_(a), t2s_(b), "\n".join(l.strip() for l in lines[2:])])
    return cues


def write_srt(path, cues):
    Path(path).write_text("".join(f"{i}\n{s2t(a)} --> {s2t(b)}\n{t}\n\n" for i, (a, b, t) in enumerate(cues, 1)),
                          encoding="utf-8")


# ---------------------------------------------------------------- commands
def check(path, maxw):
    cues = read_srt(path)
    issues = 0

    def say(n, kind, msg):
        nonlocal issues
        issues += 1
        print(f"#{n:<4} {kind:<10} {msg}")

    for n, (a, b, text) in enumerate(cues, 1):
        flat = text.replace("\n", "")
        hits = [c for c in BANNED_OK.sub("", flat) if c in BANNED]
        if hits:
            say(n, "CANTONESE", f"{''.join(hits)} in 「{flat}」")
        if flat.endswith(("，", "。")):
            say(n, "END-PUNCT", f"「{flat}」")
        if flat.strip("，。 ") in CONNECTORS:
            say(n, "CONNECTOR", f"「{flat}」 stands alone; merge into the next cue")
        for line in text.replace("|", "\n").split("\n"):
            if width(line) > maxw:
                say(n, "TOO-WIDE", f"{width(line):.1f} > {maxw}: 「{line}」")
        # breaks inside the cue
        segs = re.split(r"[|\n]", text)
        for k in range(len(segs) - 1):
            s = straddles(segs[k], segs[k + 1])
            if s:
                say(n, "WORD-SPLIT", _fixes(segs[k], segs[k + 1], *s, inside=True))
        # break between this cue and the next
        if n < len(cues):
            nxt = cues[n][2]
            last = re.split(r"[|\n]", text)[-1]
            first = re.split(r"[|\n]", nxt)[0]
            s = straddles(last, first)
            if s:
                say(n, "WORD-SPLIT", f"#{n}→#{n + 1}  " + _fixes(last, first, *s, inside=False))
    print(f"\n{len(cues)} cues, {issues} issue(s)")
    return issues


def _fixes(left, right, word, nl, nr, inside):
    a = f"「{left[:-nl]}」|「{word}{right[nr:]}」"
    b = f"「{left}{right[:nr]}」|「{right[nr:]}」"
    return (f"「{word}」 split as 「{left[-nl:]}」+「{right[:nr]}」  → word to later line: {a}   or to earlier line: {b}"
            "  (choose by meaning; keep each line readable alone)")


def clean(src, dst, reps):
    cues = read_srt(src)
    out = []
    for a, b, text in cues:
        for x, y in reps:
            text = text.replace(x, y)
        text = re.sub(r"[，。]+(?=\n|$)", "", text.strip())
        out.append([a, b, text])
    merged, carry = [], None
    for a, b, text in out:
        if carry:
            a, text = carry[0], carry[1] + text
            carry = None
        if text.strip() in CONNECTORS:
            carry = (a, text.strip())
            continue
        merged.append([a, b, text])
    if carry:
        merged.append([carry[0], carry[0] + 0.5, carry[1]])
    write_srt(dst, merged)
    print(f"{len(cues)} cues -> {len(merged)}; glossary replacements: {len(reps)}; wrote {dst}")


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    opts = {"--maxw": "17", "--glossary": None}
    args = []
    it = iter(argv[1:])
    for x in it:
        if x in opts:
            opts[x] = next(it)
        else:
            args.append(x)
    reps = load_glossary(opts["--glossary"])
    maxw = float(opts["--maxw"])
    cmd = argv[0]
    if cmd == "check":
        return 1 if check(args[0], maxw) else 0
    if cmd == "clean":
        clean(args[0], args[1], reps)
        return 0
    if cmd == "wrap":
        print("\n".join(wrap(args[0], maxw)))
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
