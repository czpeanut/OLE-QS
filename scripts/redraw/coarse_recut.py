"""粗糙附圖批次由原卷高解析重裁（source_upgrade）；清單由 coarse_gate.py 產生，圖由 coarse_run.py recut 產生。要重做：先由雲端 backup/ 取回底圖放 out/figs"""
import json; from pathlib import Path
import remnant_lib as L
DONE = json.loads(Path(__file__).with_suffix(".json").read_text())
def render(files):
    miss = [f for f in files if not (L.OUT / f).is_file()]
    if miss: raise SystemExit(f"缺 {len(miss)} 張，先跑 coarse_run.py recut")
