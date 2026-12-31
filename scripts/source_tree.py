#!/usr/bin/env python3
"""列出雲端「國中」原卷資料夾 → out/src_pdf/tree.json [{相對路徑: 檔案 id}, 失敗清單]（約 1 分鐘）"""
import concurrent.futures as C, html, json, re, subprocess, time
from pathlib import Path
P = Path(__file__).resolve().parent.parent / "out/src_pdf/tree.json"; ROOT = "1P79myTJlYd3s0CRK-vlsVK0BNQ7djCJt"
def ls(i):
    for k in range(5):
        t = subprocess.run(["curl", "-sSL", "-m", "40", f"https://drive.google.com/embeddedfolderview?id={i}"], capture_output=True, text=True).stdout
        if "<title>" in t and "flip" in t: return [(m[1], "/folders/" in m[2], html.unescape(m[3])) for m in re.finditer(r'<div class="flip-entry" id="entry-([\w-]+)".*?<a href="([^"]+)".*?<div class="flip-entry-title">(.*?)</div>', t, re.S)]
        time.sleep(3 * (k + 1))
if __name__ == "__main__":
    P.parent.mkdir(parents=True, exist_ok=True); T, fail, lvl = {}, [], [("", ROOT)]
    with C.ThreadPoolExecutor(12) as ex:
        while lvl:
            nx = []
            for (p, _), r in zip(lvl, ex.map(lambda x: ls(x[1]), lvl)):
                if r is None: fail.append(p); continue
                for a, f, n in r: (nx.append(((p + "/" + n).strip("/"), a)) if f else T.__setitem__((p + "/" + n).strip("/"), a))
            lvl = nx
    P.write_text(json.dumps([T, fail], ensure_ascii=False)); print(len(T), "檔", len(fail), "失敗")
