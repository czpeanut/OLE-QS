"""題幹圖配錯或夾到選項：由原卷重裁 5 張、修裁 6 張"""
import json; from pathlib import Path
import remnant_lib as L
Z = json.loads(Path(__file__).with_suffix(".json").read_text()); DONE = list(Z)
def render(files): L.render(Z)
