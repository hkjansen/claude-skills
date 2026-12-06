# Write the SRT (script wording on the final timing) and the voice-over script (timecoded, per scene).
#   python3 write_docs.py <project dir> <out prefix> [--names '{"s0":"開場鈎子",...}']
# Produces <prefix>.srt and VO_SCRIPT_9x16.md next to it. Hidden (@@) lines are included and marked 不出字幕.
import json, os, sys

proj, prefix = sys.argv[1], sys.argv[2]
names = json.loads(sys.argv[sys.argv.index("--names") + 1]) if "--names" in sys.argv else {}
d = json.load(open(os.path.join(proj, "tools/timing.json"), encoding="utf-8"))
def srt(t):
    ms = int(round(t * 1000)); return f"{ms//3600000:02d}:{ms//60000%60:02d}:{ms//1000%60:02d},{ms%1000:03d}"
def mmss(t):
    ms = int(round(t * 1000)); return f"{ms//60000%60:02d}:{ms//1000%60:02d}"
caps = d["captions"]
open(prefix + ".srt", "w", encoding="utf-8").write("\n".join(f"{i}\n{srt(c[0])} --> {srt(c[0]+c[1])}\n{c[2]}\n" for i, c in enumerate(caps, 1)))
L = ["# 配音稿（9:16 Doodle Story）", "", "每句旁白在時間碼開始時讀出。字幕已燒入影片；用廣東話配音時，意思不變即可，畫面文字不會因此修改。開場鈎子讀得緊湊一點。標「不出字幕」的句子照樣要讀。", ""]
for sid in d["starts"]:
    st = d["starts"][sid]; en = st + d["durs"][sid]; src = d.get("sources", {}).get(sid, "")
    L += [f"## {sid.upper()}｜{names.get(sid, '')}（{mmss(st)}–{mmss(en)}）" + (f"　〔{src}〕" if src else ""), ""]
    L += [f"- `{mmss(c[0])}` {c[2]}" + ("（不出字幕）" if c[3] else "") for c in caps if st - 0.01 <= c[0] < en - 0.01]
    L.append("")
open(os.path.join(os.path.dirname(prefix) or ".", "VO_SCRIPT_9x16.md"), "w", encoding="utf-8").write("\n".join(L))
print("wrote", prefix + ".srt", "and VO_SCRIPT_9x16.md")
