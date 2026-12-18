// 從 Supabase 查題目，整理成網頁與排版共用的形狀（欄位與 apps/api/main.py 的 question_json 相同）。
import { db } from "./supabase";
import { bookName, MERGED, patternName } from "./taxonomy";
import { cleanStem, render as md } from "./mathfmt";
import blockedIds from "./data/copyright_blocked.json";
import figureBlockedIds from "./data/figure_blocked.json";

export const COPYRIGHT_BLOCKED = new Set<string>([
  ...(blockedIds as string[]),
  ...(figureBlockedIds as string[]),
]);

// Supabase 還沒加 sort_key 欄位時（deploy/supabase/sort_key.sql），退回原卷順序
let sortReady = true;
const noSortKey = (e: { message: string } | null) => !!e && /sort_key/.test(e.message);
const cols = () => (sortReady ? SELECT : SELECT.replace(",sort_key", ""));

const SELECT = [
  "id,document_id,section_ord,number,type,stem_md,group_stem,answer,answer_status,answer_source,explanation_md,score,status,shared_asset_key,difficulty,sort_key",
  "ptag:tag!question_id(axis,value)",
  "unit_publisher,unit_subject,unit_code,unit_title,unit_chapter",
  "document!document_id!inner(id,subject,grade,semester,academic_year_roc)",
  "option(label,content_md,asset_file,ord)",
  "asset!question_id(key,label,kind,file,markdown,alt)",
  "question_source(city,school_short,school,academic_year_roc,relation,ord)",
].join(",");

export interface Asset { key: string; label: string | null; kind: string; file: string | null; markdown: string | null; alt: string | null; text?: string | null }
export interface Q {
  id: string; document_id: string; type: string; number: number; stem: string; stem_html: string;
  group_stem: string | null; group_stem_html: string; answer: string[] | null; answer_status: string; answer_source: string | null;
  explanation: string | null; score: number | null; shared_asset_key: string | null; shared_asset: Asset | null;
  options: { label: string; content: string; content_html: string; asset_file: string | null }[];
  assets: Asset[]; citation: string; book: string; subject: string;
  unit: { publisher: string | null; subject: string | null; code: string; title: string | null; chapter: string | null } | null;
  difficulty: number | null; pattern: { key: string; name: string } | null;
  // 排序位置；除以 10,000,000 的商是作答形式：0 選擇、1 填充、2 應用、3 其他、9 國文字音字義（scripts/build_sort_keys.py）
  sort_key: number | null;
}

// eslint-disable-next-line
type Row = Record<string, any>;

function citation(sources: Row[]): string {
  const mark: Record<string, string> = { adapted: "改編 ", duplicate: "另見 " };
  const tail: Record<string, string> = { fixed: " (修正)" };       // 高中題經人工修正（題幹、選項、答案或解析有改過）
  return [...sources].sort((a, b) => a.ord - b.ord)
    .map((s) => s.relation === "generated" ? "[原創]" : `[${mark[s.relation] ?? ""}${[s.city, s.school_short || s.school, s.academic_year_roc].filter(Boolean).join(" ")}${tail[s.relation] ?? ""}]`)
    .join(" ") || "（來源未標註）";
}

async function shape(rows: Row[]): Promise<Q[]> {
  // 共用素材（閱讀短文、共用圖）掛在文件上，另外查
  const wants = rows.filter((r) => r.shared_asset_key);
  const shared = new Map<string, Asset>();
  if (wants.length) {
    const { data } = await db().from("asset").select("document_id,key,label,kind,file,markdown,alt,text")
      .in("document_id", [...new Set(wants.map((r) => r.document_id))])
      .in("key", [...new Set(wants.map((r) => r.shared_asset_key))]).is("question_id", null);
    for (const a of data ?? []) shared.set(`${a.document_id}|${a.key}`, a as Asset);
  }
  return rows.map((r) => {
    const d = r.document;
    return {
      id: r.id, document_id: r.document_id, type: r.type, number: r.number,
      stem: r.stem_md, stem_html: md(cleanStem(r.stem_md)),
      group_stem: r.group_stem, group_stem_html: md(r.group_stem),
      answer: r.answer, answer_status: r.answer_status, answer_source: r.answer_source,
      explanation: r.explanation_md, score: r.score, shared_asset_key: r.shared_asset_key,
      shared_asset: r.shared_asset_key ? shared.get(`${r.document_id}|${r.shared_asset_key}`) ?? null : null,
      options: [...(r.option ?? [])].sort((a: Row, b: Row) => a.ord - b.ord)
        .map((o: Row) => ({ label: o.label, content: o.content_md, content_html: md(o.content_md), asset_file: o.asset_file })),
      assets: [...(r.asset ?? [])].sort((a: Row, b: Row) => (a.key < b.key ? -1 : 1)),
      citation: citation(r.question_source ?? []), book: bookName(d.grade, d.semester), subject: d.subject,
      unit: r.unit_code ? { publisher: r.unit_publisher, subject: r.unit_subject, code: r.unit_code, title: r.unit_title, chapter: r.unit_chapter } : null,
      difficulty: r.difficulty ?? null, pattern: pattern(r.ptag, d.subject, r.unit_subject), sort_key: r.sort_key ?? null,
    };
  });
}

function pattern(tags: Row[] | null, subject?: string, sub?: string | null): { key: string; name: string } | null {
  const t = (tags ?? []).find((x) => x.axis === "pattern");
  const name = t ? patternName(t.value, subject, sub) : null;
  return t && name ? { key: t.value, name } : null;
}

const quote = (v: string) => `"${v.replace(/"/g, '\\"')}"`;

export interface Filters {
  subject?: string; sub?: string; grade?: number; semester?: number; year?: number; publisher?: string;
  units?: string[]; types?: string[]; answer?: string[]; hasFigure?: boolean | null; q?: string;
  patterns?: string[]; difficulty?: number[];
  limit: number; offset: number;
}

export async function search(f: Filters): Promise<{ total: number; items: Q[] }> {
  const r = await query(f);
  if (noSortKey(r.error) && sortReady) { sortReady = false; return search(f) }
  if (r.error) throw new Error(r.error.message);
  const raw = ((r.data ?? []) as Row[]).filter((row) => !COPYRIGHT_BLOCKED.has(row.id));
  const dropped = ((r.data ?? []) as Row[]).length - raw.length;
  return { total: Math.max(0, (r.count ?? 0) - dropped), items: await shape(raw) };
}

async function query(f: Filters) {
  let qb = filtered(f, cols(), true);
  // 選擇 → 填充 → 應用 → 其他，各題型由易到難（sort_key 由 scripts/build_sort_keys.py 算好）
  if (sortReady) qb = qb.order("sort_key", { nullsFirst: false });
  return qb.order("document_id").order("section_ord").order("number").range(f.offset, f.offset + f.limit - 1);
}

// 篩選條件（選題清單與隨機選題共用）；select 要含 document!document_id!inner(...)
export function filtered(f: Omit<Filters, "limit" | "offset">, base: string, count = false) {
  let select = base;
  if (f.q) select += ",question_search!inner(body)";
  if (f.hasFigure === true) select += ",fig:asset!question_id!inner(id)";
  if (f.hasFigure === false) select += ",nofig:asset!question_id(id)";
  if (f.patterns?.length) select += ",pf:tag!question_id!inner(value)";
  let qb = db().from("question").select(select, count ? { count: "exact" } : undefined).neq("status", "rejected");
  if (f.subject) qb = qb.eq("document.subject", f.subject);
  if (f.grade) qb = qb.eq("document.grade", f.grade);
  if (f.semester) qb = qb.eq("document.semester", f.semester);
  if (f.year) qb = qb.eq("document.academic_year_roc", f.year);
  if (f.sub) qb = qb.eq("unit_subject", f.sub);
  if (f.units?.length) {
    // 歷史、地理、公民的節次代號會重複，要連同子科比對
    qb = qb.or(f.units.map((k) => { const [s, c] = k.split("|"); return `and(unit_subject.eq.${quote(s)},unit_code.eq.${quote(c)})`; }).join(","));
    if (f.publisher && f.subject && !MERGED.has(f.subject) && f.subject !== "英語" && !(f.grade && f.grade >= 10))
      qb = qb.eq("unit_publisher", f.publisher);     // 高中是跨版本的標準單元，不分版本
  }
  if (f.types?.length) qb = qb.in("type", f.types);
  if (f.patterns?.length) qb = qb.in("pf.value", f.patterns);
  if (f.difficulty?.length) qb = qb.in("difficulty", f.difficulty);
  if (f.answer?.length) qb = qb.in("answer_status", f.answer.map((a) => (a === "ai" ? "ai_generated" : a)));
  if (f.hasFigure === false) qb = qb.is("nofig", null);
  if (f.q) qb = qb.ilike("question_search.body", `%${f.q.replace(/[%_\\]/g, (c) => "\\" + c)}%`);
  return qb;
}

export async function byIds(ids: string[]): Promise<Map<string, Q>> {
  const safeIds = ids.filter((id) => !COPYRIGHT_BLOCKED.has(id));
  const out = new Map<string, Q>();
  for (let i = 0; i < safeIds.length; i += 100) {
    let { data, error } = await db().from("question").select(cols()).in("id", safeIds.slice(i, i + 100));
    if (noSortKey(error) && sortReady) {
      sortReady = false;
      ({ data, error } = await db().from("question").select(cols()).in("id", safeIds.slice(i, i + 100)));
    }
    if (error) throw new Error(error.message);
    for (const q of await shape((data ?? []) as Row[])) out.set(q.id, q);
  }
  return out;
}
