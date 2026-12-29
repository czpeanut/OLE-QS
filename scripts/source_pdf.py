#!/usr/bin/env python3
"""下載國中原卷到 out/src_pdf/<doc_id>.pdf（目錄表 out/src_pdf/tree.json＝{相對路徑: 檔案 id}）
  python scripts/source_pdf.py <doc_id 清單.json>"""
import concurrent.futures as C, json, subprocess, sys, time
from pathlib import Path
R = Path(__file__).resolve().parent.parent; O = R / "out/src_pdf"; T = json.loads((O / "tree.json").read_text())[0]
def src(d):
    for l in open(R / f"data/bank/{d}.yaml", encoding="utf-8"):
        if "source_file:" in l: return l.split(":", 1)[1].strip().strip("'\"")
def get(d):
    p = O / f"{d}.pdf"
    if p.is_file() and p.read_bytes()[:4] == b"%PDF": return d, "ok"
    i = T.get(src(d) or "")
    if not i: return d, "無檔 " + str(src(d))
    for k in range(4):
        subprocess.run(["curl", "-sSL", "-m", "120", "-o", str(p), f"https://drive.usercontent.google.com/download?id={i}&export=download&confirm=t"], capture_output=True)
        if p.is_file() and p.read_bytes()[:4] == b"%PDF": return d, "ok"
        time.sleep(4 * (k + 1))
    p.unlink(missing_ok=True); return d, "失敗"
if __name__ == "__main__":
    L = json.loads(open(sys.argv[1]).read())
    with C.ThreadPoolExecutor(8) as x: r = list(x.map(get, L))
    print(len(r), "成功", sum(b == "ok" for _, b in r)); [print(*a) for a in r if a[1] != "ok"]
