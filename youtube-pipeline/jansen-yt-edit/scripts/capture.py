# Captures real website screenshots (with highlight boxes for the quoted lines) over Chrome DevTools.
# Run from the HyperFrames project folder; shots are listed in tools/shots.json:
#   {"<id>": {"url": "...", "snippets": ["exact text to box", ...], "wait": 6, "anchor": 0.42, "w": 1440, "h": 900, "dpr": 1.5}}
#   uv run --with websocket-client python <skill>/scripts/capture.py text  <id|all>   -> assets/shots/<id>.txt (page text, to pick snippets)
#   uv run --with websocket-client python <skill>/scripts/capture.py shot  <id|all>   -> assets/shots/<id>.png + <id>.json (highlight boxes)
# Each shot scrolls its first snippet to ANCHOR of the viewport, hides cookie/consent overlays from the picture
# (nothing is accepted or declined), and records every snippet's line boxes in screenshot pixels.
import json, os, subprocess, sys, time, urllib.request
import websocket

ROOT = os.getcwd()
OUT = os.path.join(ROOT, "assets", "shots")
os.makedirs(OUT, exist_ok=True)
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
PORT, W, H, DPR, ANCHOR = 9333, 1440, 900, 1.5, 0.42
SHOTS = json.load(open(os.path.join(ROOT, "tools", "shots.json")))

HIDE_OVERLAYS = r"""
(() => {
  const words = /cookie|consent|privacy choices|onetrust|truste|gdpr|banner/i;
  for (const el of document.querySelectorAll('body *')) {
    const cs = getComputedStyle(el);
    if ((cs.position === 'fixed' || cs.position === 'sticky') && words.test((el.id || '') + ' ' + (el.className || '') + ' ' + (el.getAttribute('aria-label') || '') + ' ' + el.innerText.slice(0, 300))) {
      if (el.innerText.length < 2500) el.style.setProperty('display', 'none', 'important');
    }
  }
  document.documentElement.style.overflow = ''; document.body.style.overflow = '';
})();
"""

FIND = r"""
((snips, anchor, doScroll) => {
  // whitespace-insensitive search over visible text nodes; returns line boxes in CSS px of the viewport
  const chars = [];
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  let prevSpace = true;
  while (walker.nextNode()) {
    const n = walker.currentNode, p = n.parentElement;
    if (!p || p.closest('script,style,noscript') || !p.getClientRects().length) continue;
    for (let i = 0; i < n.data.length; i++) {
      const c = n.data[i], sp = /\s/.test(c);
      if (sp && prevSpace) continue;
      chars.push([sp ? ' ' : c, n, i]); prevSpace = sp;
    }
  }
  const full = chars.map(x => x[0]).join('');
  const out = [];
  snips.forEach((snip, k) => {
    const q = snip.replace(/\s+/g, ' ').trim(), idx = full.indexOf(q);
    if (idx < 0) { out.push({snippet: snip, found: false}); return; }
    const r = document.createRange(), a = chars[idx], b = chars[idx + q.length - 1];
    r.setStart(a[1], a[2]); r.setEnd(b[1], b[2] + 1);
    if (doScroll && k === 0) { document.documentElement.style.scrollBehavior = 'auto';
      const bb = r.getBoundingClientRect(); window.scrollTo({top: scrollY + bb.top - innerHeight * anchor, behavior: 'instant'}); }
    out.push({snippet: snip, found: true,
      lines: Array.from(r.getClientRects()).filter(q => q.width > 2).map(q => [q.left, q.top, q.width, q.height])});
  });
  return out;
})
"""


class Tab:
    def __init__(self):
        targets = json.load(urllib.request.urlopen(f"http://127.0.0.1:{PORT}/json"))
        page = next(t for t in targets if t["type"] == "page")
        self.ws = websocket.create_connection(page["webSocketDebuggerUrl"], timeout=60, suppress_origin=True)
        self.i = 0

    def call(self, method, **params):
        self.i += 1
        self.ws.send(json.dumps({"id": self.i, "method": method, "params": params}))
        while True:
            m = json.loads(self.ws.recv())
            if m.get("id") == self.i:
                if "error" in m:
                    raise RuntimeError(m["error"])
                return m.get("result", {})

    def js(self, expr):
        r = self.call("Runtime.evaluate", expression=expr, returnByValue=True, awaitPromise=True)
        return r.get("result", {}).get("value")


def main():
    mode, which = sys.argv[1], sys.argv[2]
    ids = list(SHOTS) if which == "all" else which.split(",")
    prof = os.path.join(ROOT, ".chrome-profile")
    chrome = subprocess.Popen([CHROME, "--headless=new", f"--remote-debugging-port={PORT}", f"--user-data-dir={prof}",
                               "--hide-scrollbars", "--lang=en-US", f"--window-size={W},{H}", "about:blank"],
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(50):
            try:
                urllib.request.urlopen(f"http://127.0.0.1:{PORT}/json"); break
            except Exception:
                time.sleep(0.2)
        tab = Tab()
        tab.call("Page.enable")
        tab.call("Emulation.setDeviceMetricsOverride", width=W, height=H, deviceScaleFactor=DPR, mobile=False)
        for sid in ids:
            s = SHOTS[sid]
            w, h = s.get("w", W), s.get("h", H)
            dpr = s.get("dpr", DPR)
            tab.call("Emulation.setDeviceMetricsOverride", width=w, height=h, deviceScaleFactor=dpr, mobile=False)
            tab.call("Page.navigate", url=s["url"])
            time.sleep(s.get("wait", 6))
            tab.js(HIDE_OVERLAYS)
            if mode == "text":
                txt = tab.js("document.body.innerText")
                links = tab.js("Array.from(document.querySelectorAll('a[href*=\"/watch?v=\"]')).map(a=>(a.title||a.getAttribute('aria-label')||a.innerText||'').trim().slice(0,120)+' | '+a.href).filter(x=>x.length>20).slice(0,60).join('\\n')")
                open(os.path.join(OUT, f"{sid}.txt"), "w").write((txt or "") + "\n\n--- links ---\n" + (links or ""))
                print(sid, len(txt or ""), "chars")
                continue
            if s.get("scroll") is not None:
                tab.js(f"window.scrollTo(0, {s['scroll']})")
            snips = json.dumps(s.get("snippets", []))
            if s.get("snippets"):
                tab.js(f"({FIND})({snips}, {s.get('anchor', ANCHOR)}, true)")
            time.sleep(1.5)
            tab.js(HIDE_OVERLAYS)
            boxes = tab.js(f"({FIND})({snips}, 0, false)") if s.get("snippets") else []
            shot = tab.call("Page.captureScreenshot", format="png", captureBeyondViewport=False)
            import base64
            open(os.path.join(OUT, f"{sid}.png"), "wb").write(base64.b64decode(shot["data"]))
            for b in boxes:
                if b.get("found"):
                    b["lines"] = [[round(v * dpr) for v in q] for q in b["lines"]]
            json.dump({"id": sid, "url": s["url"], "size": [int(w * dpr), int(h * dpr)], "boxes": boxes},
                      open(os.path.join(OUT, f"{sid}.json"), "w"), indent=1, ensure_ascii=False)
            print(sid, "ok", [(b["snippet"][:30], b.get("found")) for b in boxes])
    finally:
        chrome.terminate()


main()
