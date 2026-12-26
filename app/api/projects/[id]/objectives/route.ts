import { NextRequest, NextResponse } from "next/server";
const apiBase = (process.env.PROJETA_API_URL || "http://127.0.0.1:8000").replace(/\/$/, "");
export async function GET(request: NextRequest, context: { params: Promise<{ id: string }> }) {
  return forward(request, context, "GET");
}
export async function POST(request: NextRequest, context: { params: Promise<{ id: string }> }) {
  return forward(request, context, "POST");
}
async function forward(request: NextRequest, context: { params: Promise<{ id: string }> }, method: "GET" | "POST") {
  const token = request.cookies.get("projeta_session")?.value;
  if (!token) return NextResponse.json({ detail: "Authentification requise." }, { status: 401 });
  const { id } = await context.params;
  if (!/^\d+$/.test(id)) return NextResponse.json({ detail: "Identifiant invalide." }, { status: 400 });
  try {
    const url = method === "GET" ? `${apiBase}/api/v1/projects/${id}/objectives` : `${apiBase}/api/v1/objectives`;
    const body = method === "POST" ? { ...(await request.json()), project_id: Number(id) } : undefined;
    const upstream = await fetch(url, { method, headers: { Authorization: "Bearer " + token, ...(body ? { "Content-Type": "application/json" } : {}) }, ...(body ? { body: JSON.stringify(body) } : {}), cache: "no-store" });
    return NextResponse.json(await upstream.json().catch(() => null), { status: upstream.status });
  } catch { return NextResponse.json({ detail: "Serveur indisponible." }, { status: 503 }); }
}
