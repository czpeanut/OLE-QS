"""選項圖殘留標號（A）（B）與鄰格碎字：塗白、修裁或由原卷重裁"""
import json; from pathlib import Path
import remnant_lib as L
Z = json.loads(Path(__file__).with_suffix(".json").read_text()); DONE = list(Z)
def render(files): L.render(Z)
