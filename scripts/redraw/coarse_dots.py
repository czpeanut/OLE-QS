"""精修圖補回被誤清的點線與灰底點（figure_dots.py 產生）"""
import json; from pathlib import Path
import remnant_lib as L
DONE = list(json.loads(Path(__file__).with_suffix(".json").read_text()))
def render(files):
    miss = [f for f in files if not (L.OUT / f).is_file()]
    if miss: raise SystemExit(f"缺 {len(miss)} 張，先跑 figure_dots.py")
