import { NextRequest, NextResponse } from "next/server";
import { db, BUCKET } from "@/lib/supabase";

export const dynamic = "force-dynamic";

const STATE_PATH = "figure-review/state.json";
const LATEST_REPORT_PATH = "figure-review/latest_report.json";

async function readJsonFromBucket<T>(path: string): Promise<T | null> {
  const { data, error } = await db().storage.from(BUCKET).download(path);
  if (error || !data) return null;
  try {
    return JSON.parse(await data.text()) as T;
  } catch {
    return null;
  }
}

async function writeJsonToBucket(path: string, payload: unknown): Promise<string | null> {
  const body = Buffer.from(JSON.stringify(payload, null, 2), "utf-8");
  const { error } = await db()
    .storage.from(BUCKET)
    .upload(path, body, { contentType: "application/json; charset=utf-8", upsert: true });
  return error ? error.message : null;
}

export async function GET(req: NextRequest) {
  try {
    const includeReport = req.nextUrl.searchParams.get("report") === "1" || req.nextUrl.searchParams.get("include") === "report";
    const stateDoc = await readJsonFromBucket<{ updated_at?: string; state?: Record<string, unknown> }>(STATE_PATH);
    const latestReport = includeReport ? await readJsonFromBucket<Record<string, unknown>>(LATEST_REPORT_PATH) : undefined;
    return NextResponse.json(
      {
        ok: true,
        updated_at: stateDoc?.updated_at ?? null,
        state: stateDoc?.state ?? {},
        ...(includeReport ? { latest_report: latestReport ?? null } : {}),
      },
      { headers: { "Cache-Control": "no-store" } }
    );
  } catch (e) {
    const msg = e instanceof Error ? e.message : String(e);
    return NextResponse.json({ ok: false, error: msg }, { status: 500 });
  }
}

export async function POST(req: NextRequest) {
  try {
    const body = (await req.json()) as {
      action?: "save" | "submit_report";
      state?: Record<string, unknown>;
      report?: Record<string, unknown>;
    };
    const now = new Date().toISOString();
    const stateObj = body.state && typeof body.state === "object" ? body.state : {};

    const err1 = await writeJsonToBucket(STATE_PATH, { updated_at: now, state: stateObj });
    if (err1) return NextResponse.json({ ok: false, error: err1 }, { status: 500 });

    if (body.action === "submit_report" && body.report) {
      const reportPayload = { submitted_at: now, ...body.report };
      const err2 = await writeJsonToBucket(LATEST_REPORT_PATH, reportPayload);
      if (err2) return NextResponse.json({ ok: false, error: err2 }, { status: 500 });

      const stamp = now.replace(/[:.]/g, "-");
      await writeJsonToBucket(`figure-review/reports/${stamp}.json`, reportPayload);
    }

    return NextResponse.json(
      { ok: true, saved_at: now, submitted: body.action === "submit_report" },
      { headers: { "Cache-Control": "no-store" } }
    );
  } catch (e) {
    const msg = e instanceof Error ? e.message : String(e);
    return NextResponse.json({ ok: false, error: msg }, { status: 500 });
  }
}
