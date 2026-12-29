"""題組共用圖裁錯頁（用到別題的圖）：由原卷正確頁重裁"""
import json; from pathlib import Path
import remnant_lib as L
Z = json.loads(Path(__file__).with_suffix(".json").read_text()); DONE = list(Z)
def render(files): L.render(Z)
