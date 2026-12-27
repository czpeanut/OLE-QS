#!/usr/bin/env python3
"""高中英文原創題收錄：交付檔 → 統一格式＋題型標籤＋單元表。

  python scripts/build_senior_english.py <ALL.jsonl> <輸出資料夾>
輸出 ORIG_CLEAN.jsonl（可上站）、HOLD.jsonl（暫緩）；並寫 data/curriculum/senior.yaml 的「英語」與 senior_patterns/英語/*.yaml。
- 克漏字：格號一律改成題組內 (1)～(5)，題幹改「第 (n) 格」；篇章結構空格統一為畫線。
- 題型：文法題看解析最先講到的考點；詞彙題看詞性；其餘看題幹與選項。分不出來的留空，不硬塞。
詞性用 npm compromise（OLEQS_COMPROMISE 指向 node_modules 的上層）。
"""
import collections, json, os, re, subprocess, sys, tempfile
from pathlib import Path
import yaml
from senior_english_double import doubles
ROOT = Path(__file__).resolve().parent.parent
BOOKS = {1: ("英文1", 10, 1), 2: ("英文2", 10, 2), 3: ("英文3", 11, 1), 4: ("英文4", 11, 2), 5: ("英文5", 12, 1)}
UNITS = {"VOC": "詞彙與片語", "GRM": "語法與句型", "CLZ": "綜合測驗與文意選填", "RDG": "閱讀測驗與篇章結構", "TRN": "翻譯與寫作"}
TYPES = {
 "VOC": [("名詞", "依句意選出適當的名詞。"), ("動詞", "依句意選出適當的動詞。"), ("形容詞", "依句意選出適當的形容詞。"), ("副詞", "依句意選出適當的副詞。"), ("片語與慣用語", "動詞片語、介系詞片語與固定搭配。")],
 "GRM": [("時態", "簡單式、進行式、完成式與未來式的選用。"), ("被動語態", "含進行、完成被動與 be said to 句型。"), ("不定詞", "to V 的名詞、形容詞、副詞用法與虛主詞句型。"), ("動名詞", "V-ing 作主詞、受詞，以及介系詞 to 後的 V-ing。"), ("分詞作形容詞", "現在分詞與過去分詞修飾名詞、情緒動詞。"), ("分詞構句與 with 附帶狀況", "主動、被動、完成式分詞構句與獨立分詞構句。"), ("使役與感官動詞", "make、have、get、see、hear 等的受詞補語。"), ("助動詞", "推測、過去推測與 used to、had better、would rather。"), ("關係代名詞", "限定與非限定子句、what 與複合關係代名詞。"), ("關係副詞", "where、when、why、how 與介系詞＋which。"), ("名詞子句", "that、whether、疑問詞引導的子句與同位語。"), ("副詞子句與連接詞", "時間、條件、讓步、原因、目的、結果。"), ("假設語氣", "與現在、過去事實相反及 wish、as if、省略 if 倒裝。"), ("比較句型", "原級、比較級、最高級與倍數。"), ("主動詞一致與對等連接詞", "either…or、not only…but also、as well as 等。"), ("倒裝句", "否定副詞、only、so／neither 與地方副詞倒裝。"), ("強調句", "It is…that 分裂句與 do 強調。"), ("名詞、代名詞與數量詞", "可數與不可數、it 虛受詞、that／those 替代。"), ("介系詞與固定搭配", "介系詞、片語動詞與慣用句型。"), ("連接副詞與轉折語", "however、therefore、otherwise 等。"), ("詞性判斷", "依句中位置選用名詞、動詞、形容詞、副詞。")],
 "CLZ": [("詞彙與語意", "依上下文選出語意最適當的字詞。"), ("動詞形式與時態", "時態、語態、不定詞、動名詞與分詞的形式。"), ("連接詞與轉折語", "判斷前後文的邏輯關係。"), ("關係詞與名詞子句", "who、which、that、what 等的選用。"), ("介系詞", "介系詞的語意與搭配。"), ("片語與慣用語", "片語動詞與固定搭配。")],
 "RDG": [("主旨與標題", "全文或段落大意、最佳標題。"), ("細節理解", "依文章內容找出事實、原因與做法。"), ("推論", "由文章內容推知未明說的結論。"), ("字義與指涉", "由上下文判斷字義、代名詞指涉。"), ("寫作目的與組織", "作者目的、態度與段落功能。"), ("篇章結構", "選出最適合填入空格的句子或插入位置。")],
 "TRN": [("中譯英句意選擇", "選出文法正確且符合中文句意的英文句子。"), ("句子改寫與合併", "分詞構句、關係子句等的改寫與合併。"), ("段落銜接與結尾", "主題句、轉折句、發展句與結論句。")]}
CODE = {u: {n: f"T{i:02d}" for i, (n, _) in enumerate(t, 1)} for u, t in TYPES.items()}
GR = [  # (題型, 解析用語)；取最先出現者
 ("倒裝句", r"倒裝|Not until|Hardly|Scarcely|No sooner|否定副詞"), ("假設語氣", r"假設|as if|as though|\bwish\b|與.{0,6}事實相反|Were it not|If it (?:were|had)|But for|(?:high|about) time"),
 ("強調句", r"強調句|分裂句|強調構句|It (?:is|was)[^。]{0,25}that[^。]{0,8}強調|強調助動詞"), ("分詞構句與 with 附帶狀況", r"分詞構句|獨立分詞|附帶(?:狀況|狀態)|伴隨狀況|[「(]?[Ww]ith ?[＋+]"),
 ("使役與感官動詞", r"使役|感官動詞|(?:make|have|get|keep|leave|find|see|hear|watch) ?[＋+] ?(?:O|受詞|人|sb|sth)|受詞補語"), ("關係副詞", r"關係副詞|(?:in|at|on|for|during) which"),
 ("關係代名詞", r"關係代名詞|關代|關係子句|先行詞|複合關係|whoever|whatever|whichever|關係形容詞"), ("名詞子句", r"名詞子句|間接問句|同位語"),
 ("比較句型", r"比較級|比較對象|比較句|倍數|最高級|原級|the more|as ?(?:\.{2,3}|…) ?as|no more than"), ("被動語態", r"被動語態|被動式|被動完成|被動進行|be ?[＋+] ?p\.?p|表被動|被動關係|被動"),
 ("助動詞", r"助動詞|must have|should have|could have|can't have|used to|had better|would rather|ought to"), ("主動詞一致與對等連接詞", r"主動詞一致|動詞一致|主詞[^。，]{0,14}(?:單數|複數)|either|neither|not only|as well as|對等連接詞|\bboth\b|not ?(?:\.{2,3}|…) ?but"),
 ("副詞子句與連接詞", r"副詞子句|從屬連接詞|so ?(?:\.{2,3}|…)[^。]{0,3}that|such ?(?:\.{2,3}|…)[^。]{0,3}that|so that|in case|[Uu]nless|although|even though|as long as|Once|not ?(?:\.{2,3}|…) ?until|whereas|while|除非|連接詞"),
 ("動名詞", r"動名詞|介系詞 to|(?:接|用|\+|＋) ?V-?ing"), ("不定詞", r"不定詞|to ?[＋+]? ?V|to ?[＋+] ?原形|虛主詞|too ?(?:\.{2,3}|…) ?to|enough to"), ("分詞作形容詞", r"分詞(?:形容詞|作形容詞|當形容詞)|情緒動詞|複合形容詞|(?:現在|過去)分詞"),
 ("時態", r"時態|完成式|過去式|進行式|現在式|未來式"), ("名詞、代名詞與數量詞", r"代名詞|虛受詞|that of|those of|one another|反身|可數|數量|a number of|集合名詞"),
 ("連接副詞與轉折語", r"連接副詞|轉折|轉承"), ("介系詞與固定搭配", r"介系詞|片語|搭配|慣用|固定(?:句型|用法)"), ("詞性判斷", r"形容詞|副詞|名詞|詞性|原形動詞")]
SUB = set("although though while whereas because since unless until if once when before after as whenever wherever lest whether".split()) | {"even though", "even if", "as long as", "so that", "in case", "as soon as", "now that", "in order that", "provided that", "as if", "as though", "only if", "except that"}
ADV = set("however therefore otherwise nevertheless nonetheless moreover furthermore besides meanwhile instead thus hence consequently similarly likewise accordingly conversely additionally".split())
CONN = SUB | ADV | {"despite", "so", "but", "and", "yet", "or", "nor"}
CONNP = {"in addition", "as a result", "in contrast", "on the other hand", "for example", "for instance", "in fact", "as long as", "so that", "in case", "even if", "even though", "in spite of", "instead of", "because of", "due to", "thanks to", "rather than", "as soon as", "by contrast", "in other words", "provided that", "on the contrary", "after all", "above all", "as if", "as though", "in short", "in turn", "now that", "in order that", "by comparison", "at the same time", "for this reason", "that is"}
PREP = set("in on at by for with from to of about into onto over under between among through during against without within across along toward towards behind beyond beneath above below around near off out up down upon via as than like unlike throughout amid despite".split())
REL = set("who whom whose which that what where when why how whoever whatever whichever whether if it them they those".split())


def grm(r):
    e = r["explanation"]; best = []; o = [x["content"].strip().lower() for x in r["options"]]; S = set(o); a = o[ord(r["answer"][0]) - 65]; s = r["stem"]
    if len(S & {"other", "others", "the other", "the others", "another", "one another"}) >= 3: return "名詞、代名詞與數量詞"
    if re.search(r"no matter|無論", e, re.I) and re.search(r"no matter|\w+ever", " ".join([s] + o), re.I): return "副詞子句與連接詞"
    if a in ("so", "such") or re.search(r"\b(so|such)\b", a) and " that " in s and "倒裝" not in e: return "副詞子句與連接詞"
    if len(S & {"who", "whom", "whose", "which", "that", "what", "where", "when", "why", "how"}) >= 3:
        if re.search(r"強調句|分裂句|強調構句|It (?:is|was)", e): return "強調句"
        if re.search(r"同位語|名詞子句|間接問句", e) and not re.search(r"先行詞", e): return "名詞子句"
        if re.search(r"先行詞|關係|非限定|指代|代替", e): return "關係副詞" if a in ("where", "when", "why") else "關係代名詞"
    if len(S & ADV) >= 2 and a in ADV: return "連接副詞與轉折語"
    if len(S & (SUB | {"despite", "because of", "in spite of", "due to", "instead of"})) >= 3 and not re.search(r"倒裝|假設", e): return "副詞子句與連接詞"
    if len(S & PREP) >= 3: return "介系詞與固定搭配"
    if re.search(r"動詞[^。]{0,8}(?:單數|複數)|(?:單數|複數)(?:形)?(?:動詞|形式|be)", e[:90]) and len({stemkey(x) for x in o}) <= 3: return "主動詞一致與對等連接詞"
    if re.search(r"(?:might|may|must|should|could|can't|cannot) ?(?:/ ?\w+ )?have", e): return "助動詞" if "假設" not in e else "假設語氣"
    for i, (n, p) in enumerate(GR):
        m = re.search(p, e)
        if m: best.append((m.start() + (400 if n in ("詞性判斷", "介系詞與固定搭配") else 60 if n in ("時態", "分詞作形容詞", "被動語態", "名詞、代名詞與數量詞") else 0), i, n))
    if best: return min(best)[2]
    if re.search(r"by ?[＋+] ?V|for ?[＋+]|nothing but|句型|表示|意為", e): return "介系詞與固定搭配"
    return None


def stemkey(w): return re.sub(r"^(to |being |having |having been |be |been |is |are |was |were |has |have |had |will |would )+", "", w)[:4]


def clz(r):
    o = [x["content"].strip().lower() for x in r["options"]]; S = set(o); conn = {x for x in S if x in CONN or x in CONNP}
    if len({stemkey(x) for x in o}) == 1 or max(collections.Counter(stemkey(x) for x in o).values()) >= 3 and not S <= CONN: return "動詞形式與時態"
    if len(S & REL) >= 3 and not conn - REL: return "關係詞與名詞子句"
    if len(conn) >= 3: return "連接詞與轉折語"
    if len(S & REL) >= 3: return "關係詞與名詞子句"
    if len(S & PREP) >= 3: return "介系詞"
    if sum(" " in x for x in o) >= 3: return "片語與慣用語"
    return "詞彙與語意"


def rdg(r):
    s = r["stem"]
    if re.search(r"篇章結構|best (?:fit|fills?|complet)|For the blank|Where in the passage|best (?:be )?insert|most logically (?:fits?|fills?|completes?)|填入|which sentence (?:best |most )?(?:fit|fill|complet|belong)", s, re.I): return "篇章結構"
    if re.search(r"main idea|main point|mainly about|best title|title best|title for|primar(?:y|ily) (?:about|discuss|focus)|passage (?:mostly|mainly)|central (?:idea|theme|message)|best (?:summar|captur|express)\w*|summar", s, re.I): return "主旨與標題"
    if re.search(r"closest in meaning|what does .{0,60}refers? to|what does the (?:word|phrase|term|expression|metaphor)|meaning of|mean(?:s)? in|most likely mean|word .{0,30}mean|phrase .{0,40}mean", s, re.I): return "字義與指涉"
    if re.search(r"(?:main|primary) purpose|purpose of (?:the|this)|attitude|\btone\b|author (?:mention|use|compare|describe|include|cite|begin|refer|introduce|organi)|why does the (?:author|writer|passage)|how is the passage|organi[sz]ed", s, re.I): return "寫作目的與組織"
    if re.search(r"infer|impl(?:y|ied|ies)|suggest|conclude|most likely|probably|would (?:the|most)|can be (?:learned|concluded)", s, re.I): return "推論"
    return "細節理解"


def trn(r):
    s = r["stem"]
    if re.search(r"改寫|合併|精簡", s): return "句子改寫與合併"
    if re.search(r"段落|銜接|結論句|結尾|主題句|開頭|短文|短論|文章|下一句|寫作測驗|信件|轉折句|探討|討論", s[:60]) and not re.search(r"翻譯", s[:30]): return "段落銜接與結尾"
    return "中譯英句意選擇"


def pos_tags(rows):
    """填回答案後的詞性（compromise）＋中文釋義字尾。"""
    nd = Path(os.environ.get("OLEQS_COMPROMISE", "."))
    items = [[re.sub(r"_{3,}", r["_a"], r["stem"], count=1), r["_a"]] for r in rows]
    js = "const nlp=require('compromise');const J=JSON.parse(require('fs').readFileSync(0));console.log(JSON.stringify(J.map(([s,a])=>{const t=nlp(s).json({terms:{tags:true}}).flatMap(x=>x.terms);const k=a.toLowerCase();const h=t.find(x=>x.text.toLowerCase().replace(/[^a-z'-]/g,'')===k)||{tags:[]};return h.tags})))"
    p = subprocess.run(["node", "-e", js], input=json.dumps(items), capture_output=True, text=True, cwd=nd, check=True); return json.loads(p.stdout)


def voc(r, tags):
    a, e, s = r["_a"], r["explanation"], r["stem"]
    if " " in a or ";" in a or sum(" " in x["content"] for x in r["options"]) >= 2: return "片語與慣用語"
    m = re.search(rf"[（(]{r['answer'][0]}[）)]\s*(?:{re.escape(a)})?\s*[：:]?\s*([^；。，,;（(]+)", e, re.I); g = (m[1].strip() if m else ""); g = re.split(r"[、／/]", g)[0]
    b = re.split(r"_{3,}", s)[0].rstrip().lower(); nx = re.split(r"_{3,}", s)[-1].strip().lower()
    if g.endswith("的") and len(g) > 1: return "形容詞"
    if g.endswith("地") and len(g) > 2 and a.endswith("ly"): return "副詞"
    if re.search(r"\b(to|can|could|will|would|should|must|may|might|cannot|don't|doesn't|didn't|helps?|let|not)$", b) and not a.endswith("ly") and "Adjective" not in tags: return "動詞"
    for t, n in (("Adverb", "副詞"), ("Verb", "動詞"), ("Adjective", "形容詞"), ("Noun", "名詞")):
        if t in tags: return n
    if a.endswith("ly") or a.lower() in ADV: return "副詞"
    if a.lower() in PREP: return "片語與慣用語"
    return None


def clean_expl(e):
    e = re.sub(r"\s*\bB\dU\d+\s*(?:課文)?", "", e).replace("本題考的", "本題考")
    return re.sub(r"(?:為)?第[一二三四五六七八九十]課(?:核心|重要)?", lambda m: "為" if m[0].startswith("為") else "", re.sub(r"\(\d{2,4}\) (?=_)", "", e))


BL = "<u>　　　　</u>"
def build(src, out):
    R = [json.loads(l) for l in open(src, encoding="utf-8")]; hold = doubles(R); C = collections.Counter(); H, K, seen = [], [], set()
    keep_why = ("rather than", "建議動詞")
    hold = {i: w for i, w in hold.items() if w.startswith(keep_why)}; hold["orig_en_b3_EN-3-GRM_846"] = "debate 後 whether／if 皆可"
    G = collections.defaultdict(list)
    for r in R:
        if r["group_stem"] and r["unit"].endswith("CLZ"): G[r["group_stem"]].append(r)
    newg, blank = {}, {}
    for g, v in G.items():                                   # 克漏字格號 → (1)～(5)
        pat = re.compile(r"_*\s?[（(]\s?(\d+)\s?[）)]\s?_+|__(\d+)__"); nums = [m[1] or m[2] for m in pat.finditer(g)]
        assert len(nums) == 5 and len(set(nums)) == 5, (v[0]["id"], nums)
        t = pat.sub(lambda m: f" <u>　({nums.index(m[1] or m[2]) + 1})　</u> ", g); t = re.sub(r"[ \t]{2,}", " ", t); t = re.sub(r" ([,.;:?!])", r"\1", t); newg[g] = t.strip()
        v.sort(key=lambda r: int(r["id"].rsplit("_", 1)[1])); used = []
        for k, r in enumerate(v):
            m = re.match(r"（克漏字第\s?(\d+)\s?(?:篇第\s?(\d+)\s?)?格）", r["stem"]); n = (m[2] or m[1]) if m else None
            b = re.search(r"[（(_]\s?(\d+)\s?[）)_]", r["stem"][m.end() if m else 0:]); cand = [x for x in (b and b[1], n) if x]
            q = next((nums.index(x) + 1 for x in cand if x in nums), None) or (int(n) if n and int(n) <= 5 else None)
            blank[r["id"]] = q; used.append(q)
        assert sorted(used) == [1, 2, 3, 4, 5], (v[0]["id"], used, nums)
    vr = [r for r in R if r["unit"].endswith("VOC")]
    for r in vr: r["_a"] = r["options"][ord(r["answer"][0]) - 65]["content"].strip()
    tags = dict(zip((r["id"] for r in vr), pos_tags(vr)))
    for r in R:
        n, u = int(r["unit"][3]), r["unit"][-3:]; g, s = r["group_stem"], r["stem"]
        key = (re.sub(r"\W+|_", "", (g or "")), re.sub(r"\W+|_", "", s.lower()))
        if key in seen: hold[r["id"]] = "題幹與另一題相同"
        seen.add(key)
        if u == "CLZ" and g: ns, ng = f"第 ({blank[r['id']]}) 格應填入下列何者？", newg[g]
        else:
            ns = re.sub(r"_{3,}", "______", s); ng = g
            if ng: ng = re.sub(r"\[\s*_+\s*\]", BL, ng); ng = re.sub(r"__\((\d)\)__", r"<u>　(\1)　</u>", ng); ng = re.sub(r"(\[\d\]) _{3,}", r"\1 " + BL, ng); ng = re.sub(r"_{3,}", BL, ng); ng = re.sub(r"^Read the following passage[^\n]*\n+", "", ng)
        p = {"VOC": lambda: voc(r, tags[r["id"]]), "GRM": lambda: grm(r), "CLZ": lambda: clz(r), "RDG": lambda: rdg(r), "TRN": lambda: trn(r)}[u]()
        C[(u, p)] += 1; esc = lambda t: t.replace("$", "＄") if t and t.count("$") > 1 else t
        o = {"id": r["id"], "subject": "英語", "grade": BOOKS[n][1], "semester": BOOKS[n][2], "book": BOOKS[n][0], "unit": r["unit"], "unit_title": UNITS[u], "type": "single", "difficulty": r["difficulty"],
             "group_stem": esc(ng), "stem": esc(ns), "options": [{"label": x["label"], "content": esc(x["content"].strip())} for x in r["options"]], "answer": r["answer"], "explanation": clean_expl(r["explanation"]), "pattern": CODE[u][p] if p else None}
        if r["id"] in hold: o["hold_reason"] = hold[r["id"]]; H.append(o)
        else: K.append(o)
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    for f, L in (("ORIG_CLEAN.jsonl", K), ("HOLD.jsonl", H)): (out / f).write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in L), encoding="utf-8")
    print("可上站", len(K), "暫緩", len(H)); [print("  ", u, {p: C[(u, p)] for p in [x for x, _ in TYPES[u]] + [None]}) for u in TYPES]
    return K


def curriculum():
    f = ROOT / "data/curriculum/senior.yaml"; t = f.read_text(encoding="utf-8")
    if "\n  英語:" not in t:
        blk = "  英語:\n" + "".join(f"  - book: {b}\n    covers: {['', '高一上', '高一下', '高二上', '高二下', '高三上'][n]}\n    units:\n" + "".join(f"    - code: EN-{n}-{u}\n      chapter_title: {b}\n      title: {x}\n" for u, x in UNITS.items()) for n, (b, _, _) in BOOKS.items())
        f.write_text(t.rstrip("\n") + "\n" + blk, encoding="utf-8")
    y = yaml.safe_load(f.read_text(encoding="utf-8"))["subjects"]; assert "英語" in y and len(y) == 10
    d = ROOT / "data/curriculum/senior_patterns/英語"; d.mkdir(exist_ok=True)
    for n in BOOKS:
        for u, x in UNITS.items():
            yaml.safe_dump({"unit": {"subject": "英語", "code": f"EN-{n}-{u}", "title": x}, "status": "draft", "types": [{"code": CODE[u][k], "name": k, "desc": v} for k, v in TYPES[u]]}, open(d / f"EN-{n}-{u}.yaml", "w", encoding="utf-8"), allow_unicode=True, sort_keys=False)


if __name__ == "__main__":
    curriculum(); build(sys.argv[1], sys.argv[2])
