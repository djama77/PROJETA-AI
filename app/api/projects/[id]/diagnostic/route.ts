import { NextRequest, NextResponse } from "next/server";

const apiBase = (process.env.PROJETA_API_URL || "http://127.0.0.1:8000").replace(/\/$/, "");

async function forward(request: NextRequest, context: { params: Promise<{ id: string }> }, method: "GET" | "POST") {
  const token = request.cookies.get("projeta_session")?.value;
  if (!token) return NextResponse.json({ detail: "Authentification requise." }, { status: 401 });
  const { id } = await context.params;
  if (!/^\d+$/.test(id)) return NextResponse.json({ detail: "Identifiant de projet invalide." }, { status: 400 });
  const payload = method === "POST" ? await request.json().catch(() => null) : null;
  if (method === "POST" && (!payload || !["items", "stakeholders", "needs"].includes(payload.kind))) {
    return NextResponse.json({ detail: "Type de donnée diagnostique invalide." }, { status: 422 });
  }
  const endpoint = method === "GET"
    ? "/api/v1/projects/" + id + "/diagnostic"
    : "/api/v1/diagnostic/" + payload.kind;
  const body = method === "POST" ? { ...payload.data, project_id: Number(id) } : undefined;
  try {
    const upstream = await fetch(apiBase + endpoint, {
      method,
      headers: { Authorization: "Bearer " + token, ...(method === "POST" ? { "Content-Type": "application/json" } : {}) },
      ...(method === "POST" ? { body: JSON.stringify(body) } : {}),
      cache: "no-store"
    });
    const data = await upstream.json().catch(() => null);
    return NextResponse.json(data, { status: upstream.status });
  } catch {
    return NextResponse.json({ detail: "Le serveur PROJETA AI est indisponible." }, { status: 503 });
  }
}

export async function GET(request: NextRequest, context: { params: Promise<{ id: string }> }) {
  return forward(request, context, "GET");
}
export async function POST(request: NextRequest, context: { params: Promise<{ id: string }> }) {
  return forward(request, context, "POST");
}
