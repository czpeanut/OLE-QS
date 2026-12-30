"""題組共用圖夾帶題文：原卷去題文重裁"""
import json; from pathlib import Path
import remnant_lib as L
Z = json.loads(Path(__file__).with_suffix(".json").read_text()); DONE = list(Z)
def render(files): L.render(Z)
