"""題幹圖夾帶題文、圖號、選項列：原卷去題文重裁或塗白修裁"""
import json; from pathlib import Path
import remnant_lib as L
Z = json.loads(Path(__file__).with_suffix(".json").read_text()); DONE = list(Z)
def render(files): L.render(Z)
