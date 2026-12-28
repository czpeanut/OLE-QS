"""網點還原成平整灰色（逐張審過的白名單 docs/agent/FIGURE_DESCREEN.json）。輸出倍率與目前線上版本相同。"""
import json, sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import cv2
from figure_clean import clean
from figure_descreen import descreen
from tag_png_dpi import tag
ROOT = Path(__file__).resolve().parents[2]; DONE = json.loads((ROOT / "docs/agent/FIGURE_DESCREEN.json").read_text())
def render(F):
    for f in F:
        p = ROOT / "out/descreen_src" / f   # 還原前的底圖
        if not p.is_file():
            q = ROOT / "out/redraw/png" / f; q = q if q.is_file() else ROOT / "out/figs" / f; p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(q.read_bytes())
        g = cv2.cvtColor(cv2.imread(str(p)), cv2.COLOR_BGR2GRAY); b, _ = descreen(g); c = ROOT / "out/clean/png" / f; k = 2 if c.is_file() and cv2.imread(str(c)).shape[1] > g.shape[1] * 1.5 else 1
        if k == 2: d, _ = clean(cv2.cvtColor(b, cv2.COLOR_GRAY2BGR)); b = d if d is not None and d.shape[1] == g.shape[1] * 2 else cv2.resize(b, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
        o = ROOT / "out/redraw/png" / f; o.parent.mkdir(parents=True, exist_ok=True); o.write_bytes(tag(cv2.imencode(".png", b)[1].tobytes(), 440 if k == 2 else 220))
