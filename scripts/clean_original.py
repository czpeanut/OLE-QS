#!/usr/bin/env python3
"""高中原創類題清理：統一格式、修可機械修的問題、手動改寫已點名的荒謬選項、其餘有疑慮的題分流到「待重寫」。

  python scripts/clean_original.py --book1 <FIXED+新增的 jsonl…> --book2 <book2 jsonl…> --out <輸出資料夾>
輸出：ORIG_CLEAN.jsonl（可用）、ORIG_PENDING.jsonl（待重寫，不可用）、CLEAN_REPORT.md
格式依 docs/QUESTION_SPEC.md：type、explanation、options 物件清單、difficulty 整數 1～5。
"""
import argparse, collections, json, re, sys
from pathlib import Path

NORM = {"single_choice": "single", "multiple_choice": "multiple"}
HUM = {"歷史", "地理", "公民與社會", "國文"}
CTRL = {"\x07": "\\a", "\x08": "\\b", "\x0c": "\\f", "\x0b": "\\v", "\x09": "\\t", "\x0d": "\\r"}
DIFF = {"易": 2, "基礎": 2, "easy": 2, "中": 3, "中等": 3, "中階": 3, "medium": 3, "中高": 4, "進階": 4, "難": 4, "hard": 4, "高階": 5}
# 已點名的荒謬錯誤選項：id → {選項代號: 新內容}
REWRITE = {
 "orig_hi_b1_HI-1-2-3_642": {"A": "清代渡臺禁令解除後來自閩粵沿海的大批漢人移民", "C": "日治初期隨殖民政府來臺的大批日本內地農業移民", "D": "戰後自東南亞返臺的華僑與留學生為主的移民潮"},
 "orig_hi_b1_HI-1-2-2_832": {"A": "漢人與原住民族之間因土地開墾而起的番界衝突", "B": "官府與民間之間因稅賦過重而起的民變", "C": "地主與佃農之間因租佃條件而起的糾紛"},
 "orig_hi_b1_HI-1-3-2_995": {"A": "為了配合《北京條約》將臺灣全島開放為英國專屬租界", "B": "清廷為便於徵收海關稅而把臺灣改設為通商自治區", "D": "因為臺灣的茶葉與樟腦出口值已超過全中國其他各省的總和"},
 "orig_hi_b1_HI-1-0-1_1190": {"C": "後人依回憶編纂而成的二手研究著作", "D": "由後世史家整理出版的官方統計資料彙編"},
 "orig_hi_b1_HI-1-0-1_2121": {"D": "屬於後世學者以考古方法重建的二次分析結果"},
 "orig_hi_b1_HI-1-0-1_2137": {"C": "口述歷史由於受訪者多半記憶模糊，因此不被史學界視為有效的研究材料", "D": "官方檔案因出自政府機關，所以比口述訪談更為客觀可靠，無須再交叉考證"},
 "orig_hi_b1_HI-1-4-3_2150": {"C": "美國打算趁機要求臺灣割讓澎湖作為永久海軍基地", "D": "美國為了取得臺灣的稻米與糖業進口以供應駐日美軍"},
 "orig_ge_b1_GE-1-2-2_135": {"D": "優點：能同時保持面積與方位的完全正確；缺點：只適合繪製中緯度的小範圍地區"},
 "orig_ge_b1_GE-1-2-3_140": {"B": "因為面量圖只適合表示連續分布的自然現象，不適用於行政區統計資料", "C": "因為縣市人口總數經過四捨五入後會失去精確性，所以必須改用折線圖表示"},
 "orig_ge_b1_GE-1-2-2_329": {"C": "該投影在極區能維持面積與形狀都不變形", "D": "該投影能讓各大陸的面積比例完全正確"},
 "orig_ge_b1_GE-1-1-2_351": {"A": "屬於第二手資料，因為衛星影像需經政府部門統一發布才可取得", "B": "屬於第二手資料，因為影像只是地面調查結果的再整理", "D": "兩者皆非，遙測判讀只能算作地理資料的推論結果"},
 "orig_ge_b1_GE-1-2-3_430": {"A": "該地圖只能顯示絕對數量，無法呈現比例或密度", "C": "面量圖只適合表示點狀分布的現象，不能用於行政區統計"},
 "orig_ge_b1_GE-1-1-1_1054": {"C": "保持全球各緯度面積比例正確，但經緯線全部變成曲線", "D": "使赤道附近形狀嚴重壓縮，而極區形狀保持正確"},
 "orig_ge_b1_GE-1-2-2_1329": {"D": "保持各地方向與距離同時正確，但全球面積比例失真"},
 "orig_ge_b1_GE-1-1-2_1451": {"D": "等值線只能表示連續變化的現象，不能用於地形高度"},
 "orig_ge_b1_GE-1-3-2_1475": {"A": "僅能提供靜態的黑白紙本地圖，不能搭配即時資料更新"},
 "orig_ge_b1_GE-1-3-2_1557": {"C": "朝西北（偏北坡向）", "D": "朝東（偏東坡向）"},
 "orig_ge_b1_GE-1-4-2_1870": {"C": "風力吹蝕與石灰岩地層溶蝕崩塌"},
 "orig_ci_b1_CI-1-3-2_480": {"A": "規定每個國家只能保留一個官方經營的社群網站，藉以統一資訊來源", "B": "要求大型社群平台在特定時段強制關閉推薦功能", "C": "規定使用者必須實名上傳所有個人內容，否則平台須刪除帳號"},
 "orig_zh_b1_ZH-1-13-9_56": {"C": "刻意以排比增加篇幅，使文章顯得氣勢磅礴"},
 "orig_zh_b1_ZH-1-13-9_65": {"A": "顯示作者以判斷句強調客觀說明，缺乏個人情感", "D": "使全文語氣變得嚴肅而富有訓誡意味"},
 "orig_zh_b1_ZH-1-4-1_264": {"B": "十九世紀歐洲社會主義運動中勞工階級的組織抗爭史實"},
 "orig_zh_b1_ZH-1-2-1_524": {"B": "顯示詩人刻意重複句式以增添全詩的敘事性", "C": "藉由重複降低詩句的情感強度，使讀者不易產生共鳴"},
 "orig_zh_b1_ZH-1-13-9_743": {"A": "以誇張的長句營造激昂慷慨的論辯氣勢", "B": "藉「也」字的重複展現作者對仕途升遷的強烈渴望", "D": "以刻意單調的句式突顯滁州景色的荒涼寂寞"},
 "orig_zh_b1_ZH-1-13-6_1097": {"C": "第一人稱小說的敘事者必須同時是故事裡的主角，不能是配角", "D": "第一人稱敘事比第三人稱全知視角更適合同時交代多條故事線"},
 "orig_zh_b1_ZH-1-3-1_1545": {"B": "描寫行人趕路時的急迫與匆忙", "D": "以反覆用字突顯遊子的不耐煩與焦躁"},
 "orig_zh_b1_ZH-1-13-7_2089": {"D": "認為海洋資源只要不過度捕撈便可任意利用，無須顧及祖靈與禁忌"},
 "orig_hi_b2_HI-2-6-2_277": {"D": "這四座城市原本是中央直轄的政治中心，便於中央就近控管"},
 "orig_hi_b2_HI-2-6-1_369": {"C": "將各地國軍部隊整編為共軍並接受蘇聯顧問指揮"},
 "orig_hi_b2_HI-2-6-1_3236": {"A": "北進攻占海參崴以切斷蘇聯遠東補給線", "C": "出兵登陸澳洲本土以建立南方補給基地"},
}
BOOKMAP = {"第一冊": "國文1（必修）", "第二冊": "國文2（必修）", "第三冊": "國文3（必修）", "第四冊": "國文4（必修）", "第五冊": "國文5（必修）",
           "選修統整": "選修國文（古今閱讀與國寫統整）"}
sys.path.insert(0, str(Path(__file__).resolve().parent))
from original_rewrites import REWRITE_MORE  # noqa: E402

REWRITE.update(REWRITE_MORE)
EXT = re.compile(r"自動|永遠|完全沒有|毫無|一律|全部都|只能|不可能|強迫多數|湊足|詞彙貧乏")


def _unit_book():
    import yaml
    y = yaml.safe_load((Path(__file__).resolve().parent.parent / "data/curriculum/senior.yaml").read_text(encoding="utf-8"))["subjects"]
    return {str(u["code"]): b["book"] for bs in y.values() for b in bs for u in b["units"]}


UNIT_BOOK = _unit_book()


def load(paths):
    out = []
    for p in paths:
        for l in Path(p).read_text(encoding="utf-8").splitlines():
            if l.strip():
                out.append(json.loads(l))
    return out


def fix_text(s):
    if not isinstance(s, str):
        return s
    for k, v in CTRL.items():
        s = s.replace(k, v)
    s = s.replace("\\\\mathrm", "\\mathrm").replace("\\\\frac", "\\frac")
    for _ in range(3):
        s = s.replace("的常見情形", "").replace("主要僅", "僅").replace("較難能", "較難")
    return s


ART = [(r"之主要表現(?:形式|特徵)(?=[，。；、）]|$)", ""), (r"相當(?=不|沒有|自動|無|零|一模|同化|十分)", ""),
       (r"(?:十分|相當)相同", "相同"),
       (r"的相關條件與敘述(?:之進一步(?:詳細)?說明)?", ""), (r"之進一步(?:詳細)?說明(?=[，。；、）]|$)", "")]  # 第二冊 41–79 波只加在錯誤選項的填充語


def fix_opt(s, batch):
    """第一冊／第二冊類題選項裡，先前剔除極端詞時留下的機械替換痕跡。"""
    if batch != "full":
        for p, v in ART:
            s = re.sub(p, v, s)
    return s


def norm(r, batch):
    o = {"id": r["id"], "subject": r["subject"], "grade": r["grade"], "semester": r["semester"], "book": r["book"],
         "unit": r["unit"], "unit_title": r["unit_title"], "batch": batch}
    t = r.get("type") or r.get("question_type")
    o["type"] = NORM.get(t, t)
    opts = r.get("options")
    if isinstance(opts, dict):
        opts = [{"label": k, "content": v} for k, v in opts.items()]
    elif opts and isinstance(opts[0], str):
        opts = [{"label": chr(65 + i), "content": v} for i, v in enumerate(opts)]
    o["options"] = [{"label": x["label"], "content": fix_opt(fix_text(x["content"]), batch)} for x in opts or []]
    a = r["answer"]
    o["answer"] = a if isinstance(a, list) else (re.findall(r"[A-E]", a) if o["type"] in ("single", "multiple") else [a])
    o["stem"] = fix_text(r["stem"])
    o["group_stem"] = fix_text(r.get("group_stem"))
    o["explanation"] = fix_text(r.get("explanation") or r.get("solution") or "")
    for k in ("pattern", "pattern_name", "scoring_rule"):
        if r.get(k) is not None:
            o[k] = r[k]
    d = r["difficulty"]
    o["difficulty_calibrated"] = r.get("difficulty_calibrated", True)
    if isinstance(d, str) and not d.isdigit():
        o["difficulty"] = DIFF[d]
        o["difficulty_calibrated"] = False
    else:
        o["difficulty"] = int(d)
    return o


def trim_expl(expl, labels):
    """改寫選項後，刪掉解說裡逐項評論到舊選項的句子。"""
    pat = "|".join(labels)
    keep = [ln for ln in expl.split("\n") if not re.match(r"^\s*[-•*]?\s*[（(]\s*(?:%s)\s*[）)]" % pat, ln)]
    e = "\n".join(keep).strip()
    m = re.search(r"故選\s*[（(][A-E][）)]。?", e)
    if re.search(r"[（(]\s*(?:%s)\s*[）)]" % pat, e):
        e = e[:m.end()] if m and not re.search(r"[（(]\s*(?:%s)\s*[）)]" % pat, e[:m.start()]) else re.split(r"[（(]\s*(?:%s)\s*[）)]" % pat, e)[0].rstrip("，；、 ") + "。"
    elif m and re.search(r"[（(][A-E][）)]", e[m.end():]):
        e = e[:m.end()]
    return e


def fill_missing(raws):
    """少數題缺年級、學期、單元名稱：由同單元的其他題補。"""
    info = {}
    for r in raws:
        if "grade" in r and "semester" in r and r.get("unit_title"):
            info.setdefault(r["unit"], (r["grade"], r["semester"], r["unit_title"]))
    n = 0
    for r in raws:
        if "grade" not in r or "semester" not in r or not r.get("unit_title"):
            g, s_, t = info[r["unit"]]
            r.setdefault("grade", g)
            r.setdefault("semester", s_)
            r["unit_title"] = r.get("unit_title") or t
            n += 1
        if r.get("pattern") in ("None", "none", ""):
            r.pop("pattern", None)
            r.pop("pattern_name", None)
    return n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--book1", nargs="+", required=True)
    ap.add_argument("--book2", nargs="+", required=True)
    ap.add_argument("--full", nargs="*", default=[], help="全科原創題庫成品（含簡答題）")
    ap.add_argument("--pool", nargs="*", default=[], help="新題池（依冊別逐波產出的原創題）")
    ap.add_argument("--prior", nargs="*", default=[], help="已上線（或已處理）的題：只用來去重與 id 避撞，不輸出")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    raw1, raw2, raw3, raw4 = load(a.book1), load(a.book2), load(a.full), load(a.pool)
    prior = load(a.prior)
    print(f"補年級／學期／單元名稱 {fill_missing(raw1 + raw2 + raw3 + raw4)} 題")
    rows = ([norm(r, "book1") for r in raw1] + [norm(r, "book2") for r in raw2] + [norm(r, "full") for r in raw3]
            + [norm(r, "pool") for r in raw4])
    seen, uniq = {re.sub(r"\s", "", r["stem"]) for r in prior}, []
    for r in rows:                                   # 跨批次題幹相同只留第一份
        k = re.sub(r"\s", "", r["stem"])
        if k in seen:
            continue
        seen.add(k)
        uniq.append(r)
    print(f"跨批次重複題幹移除 {len(rows) - len(uniq)} 題")
    rows = uniq
    ids = {r["id"] for r in prior}
    for r in rows:                                   # 不同批次剛好同一個 id（題目不同）：後來的加批次後綴
        if r["id"] in ids:
            r["id"] = f"{r['id']}_{r['batch']}"
        ids.add(r["id"])
    for r in rows:
        r["book"] = UNIT_BOOK.get(r["unit"], BOOKMAP.get(r["book"], r["book"]))      # 冊次以標準單元表為準
    st = collections.Counter()
    # 手動改寫
    for r in rows:
        rw = REWRITE.get(r["id"])
        if rw:
            for x in r["options"]:
                if x["label"] in rw:
                    x["content"] = rw[x["label"]]
            r["explanation"] = trim_expl(r["explanation"], list(rw))
            st["手動改寫荒謬選項"] += 1
    # 難度5 但解說太短（未校準批次）→ 降為 3
    for r in rows:
        if not r["difficulty_calibrated"] and r["difficulty"] == 5 and len(r["explanation"]) <= 110:
            r["difficulty"] = 3
            st["難度5短解說降為3"] += 1
    # 題幹骨架重複：同組只留 2 題
    sk = collections.defaultdict(list)
    for r in prior + rows:
        sk[(r["subject"], r["unit"], re.sub(r"\s", "", re.sub(r"\d+(\.\d+)?", "0", r["stem"]))[:140])].append(r)
    drop = set()
    for g in sk.values():
        if len(g) >= 3:
            for r in g[2:]:
                drop.add(r["id"])
    clean, pending = [], []
    for r in rows:
        why = []
        if r["id"] in drop and r["batch"] != "full":
            why.append("題幹骨架重複（換數字變形題）")
        if r["batch"] != "full" and r["subject"] in HUM and r["type"] == "single" and r["answer"] and r["id"] not in REWRITE:
            ans = r["answer"][0]
            bad = [x["label"] for x in r["options"] if x["label"] != ans and EXT.search(x["content"])]
            if bad:
                why.append("錯誤選項含極端用語或荒謬敘述：選項 " + "、".join(bad))
        if re.search(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", r["stem"] + r["explanation"] + "".join(x["content"] for x in r["options"])):
            why.append("仍有控制字元")
        if not r["explanation"].strip():
            if r["type"] == "essay" and re.search(r"評分|要點", json.dumps(r["answer"], ensure_ascii=False)):
                r["explanation"] = "本題為簡答題，作答重點與評分標準見參考答案。"
            else:
                why.append("沒有解說")
        if r["type"] in ("single", "multiple") and any(x not in [o["label"] for o in r["options"]] for x in r["answer"]):
            why.append("答案不在選項內")
        if why:
            r["pending_reason"] = "；".join(why)
            pending.append(r)
            for w in why:
                st["待重寫：" + w.split("：")[0]] += 1
        else:
            clean.append(r)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    for name, S in (("ORIG_CLEAN.jsonl", clean), ("ORIG_PENDING.jsonl", pending)):
        (out / name).write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in S), encoding="utf-8")
    cnt = collections.Counter(r["subject"] for r in clean)
    rep = ["# 原創類題清理報告", "", f"輸入 {len(rows):,} 題 → 可用 {len(clean):,} 題、待重寫 {len(pending):,} 題", "",
           "| 處理 | 題數 |", "|---|---:|"] + [f"| {k} | {v:,} |" for k, v in sorted(st.items())]
    rep += ["", "可用題各科題數：" + "、".join(f"{k} {v:,}" for k, v in sorted(cnt.items()))]
    (out / "CLEAN_REPORT.md").write_text("\n".join(rep) + "\n", encoding="utf-8")
    print("\n".join(rep))


if __name__ == "__main__":
    main()
