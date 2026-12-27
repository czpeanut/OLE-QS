#!/usr/bin/env python3
"""上傳前先在本機把 sort_key、parent_id 填好（名次接在線上現有最大值之後），免得上傳後再整庫重排。
  OLEQS_ORIG_DB=out/xxx.db python scripts/orig_sort_local.py"""
import collections, os, re, sqlite3, sys
from pathlib import Path
import requests
sys.path.insert(0, str(Path(__file__).parent))
from senior_upload import env
from build_sort_keys import STEP, fmt_of, natural
B, H = env(); con = sqlite3.connect(os.environ["OLEQS_ORIG_DB"]); con.row_factory = sqlite3.Row
def top(f):
    r = requests.get(f"{B}/rest/v1/question", params={"select": "sort_key", "sort_key": f"lt.{(f + 1) * STEP}", "order": "sort_key.desc", "limit": 1}, headers=H, timeout=120); r.raise_for_status(); return max(f * STEP, r.json()[0]["sort_key"])
if "sort_key" not in [r[1] for r in con.execute("pragma table_info(question)")]: con.execute("alter table question add column sort_key integer")
pat = dict(con.execute("select question_id, value from tag where axis='pattern'").fetchall()); T = lambda i: int((re.search(r":T(\d+)", pat.get(i, "")) or [0, 99])[1])
R = con.execute("select q.*, d.subject, d.grade, d.semester from question q join document d on d.id=q.document_id").fetchall(); K, G = {}, collections.defaultdict(list)
for r in R:
    f = fmt_of(r["subject"], r["type"], bool(r["group_stem"])); K[r["id"]] = (f, r["grade"], r["semester"], natural(r["unit_code"]), r["difficulty"] or 9, T(r["id"]), r["document_id"], r["number"])
    if r["group_stem"]: G[(r["document_id"], r["group_stem"])].append(r["id"])
P = {}
for m in G.values():
    a = min(m, key=lambda i: K[i][-1])
    for i in m: P[i] = a; K[i] = K[a][:-1] + (K[i][-1],) if i != a else K[a]
n = {f: top(f) for f in {k[0] for k in K.values()}}; print("起點", n)
# 題組內依題號相鄰：排序鍵先比題組首題
order = sorted(K, key=lambda i: (K[P.get(i, i)], K[i][-1])); up = []
for i in order: n[K[i][0]] += 1; up.append((n[K[i][0]], P.get(i), i))
con.executemany("update question set sort_key=?, parent_id=? where id=?", up); con.commit(); print("完成", len(up), "題組", len(G), collections.Counter(len(v) for v in G.values()))
