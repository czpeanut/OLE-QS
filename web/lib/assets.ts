// 附圖在 Supabase Storage 的物件鍵與讀取（鍵的算法與 apps/api/storage.py 相同：路徑的 SHA-1）。
import { createHash } from "crypto";
import { BUCKET } from "./supabase";

export function storageKey(rel: string): string {
  const h = createHash("sha1").update(rel.replace(/\\/g, "/"), "utf8").digest("hex");
  return `${h.slice(0, 2)}/${h.slice(2, 26)}.png`;
}

function objectUrl(rel: string): string {
  return `${process.env.SUPABASE_URL}/storage/v1/object/authenticated/${BUCKET}/${storageKey(rel)}`;
}

function auth(): Record<string, string> {
  const key = process.env.SUPABASE_SERVICE_ROLE_KEY ?? "";
  return { Authorization: `Bearer ${key}`, apikey: key };
}

export async function fetchAsset(rel: string): Promise<Response> {
  return fetch(objectUrl(rel), { headers: auth(), cache: "no-store" });
}

// 圖檔解析度（PNG 的 pHYs）；沒標的視為擷取管線的 220 dpi。重畫、放大過的圖解析度較高，換算後印出來才不會變大
const BASE_DPI = 220;
function pngDpi(b: Buffer): number {
  const i = b.indexOf("pHYs", 0, "latin1");
  if (i < 0 || b.length < i + 13 || b[i + 12] !== 1) return BASE_DPI;
  const dpi = b.readUInt32BE(i + 4) * 0.0254;
  return dpi > 290 && dpi < 460 ? dpi : BASE_DPI;   // 其他數值是轉檔工具亂寫的，不採用
}

// 只讀 PNG 檔頭拿寬高（換算成 220 dpi 的像素）：排版時把圖印回原卷上的實際大小，選項圖統一大小
type Size = { w: number; h: number };
const widthCache = new Map<string, Size>();
export async function pngWidths(files: string[]): Promise<Map<string, Size>> {
  const out = new Map<string, Size>();
  await Promise.all([...new Set(files)].map(async (f) => {
    if (widthCache.has(f)) { out.set(f, widthCache.get(f)!); return; }
    try {
      const r = await fetch(objectUrl(f), { headers: { ...auth(), Range: "bytes=0-255" }, cache: "no-store" });
      const b = Buffer.from(await r.arrayBuffer());
      if (b.length >= 24 && b.readUInt32BE(0) === 0x89504e47) {
        const k = BASE_DPI / pngDpi(b);
        const s = { w: Math.round(b.readUInt32BE(16) * k), h: Math.round(b.readUInt32BE(20) * k) };
        widthCache.set(f, s);
        out.set(f, s);
      }
    } catch { /* 拿不到寬度就用預設大小 */ }
  }));
  return out;
}
