import { NextRequest, NextResponse } from "next/server";

const apiBase = (process.env.PROJETA_API_URL || "http://127.0.0.1:8000").replace(/\/$/, "");
type Context = { params: Promise<{ id: string }> };

export async function GET(request: NextRequest, context: Context) {
  return forward(request, context, "GET");
}

export async function POST(request: NextRequest, context: Context) {
  return forward(request, context, "POST");
}

async function forward(request: NextRequest, context: Context, method: "GET" | "POST") {
  const token = request.cookies.get("projeta_session")?.value;
  if (!token) return NextResponse.json({ detail: "Authentification requise." }, { status: 401 });
  const { id } = await context.params;
  if (!/^\d+$/.test(id)) return NextResponse.json({ detail: "Identifiant de projet invalide." }, { status: 400 });
  try {
    let url = `${apiBase}/api/v1/projects/${id}/governance`;
    let body: string | undefined;
    if (method === "POST") {
      const payload = await request.json();
      const routes: Record<string, string> = {
        risk: "risks",
        responsibility: "responsibilities",
        decision: "decisions"
      };
      const resource = routes[payload.kind];
      if (!resource) return NextResponse.json({ detail: "Type d'enregistrement de gouvernance invalide." }, { status: 400 });
      delete payload.kind;
      url += `/${resource}`;
      body = JSON.stringify(payload);
    }
    const upstream = await fetch(url, {
      method,
      headers: { Authorization: "Bearer " + token, ...(body ? { "Content-Type": "application/json" } : {}) },
      ...(body ? { body } : {}),
      cache: "no-store"
    });
    return NextResponse.json(await upstream.json().catch(() => null), { status: upstream.status });
  } catch {
    return NextResponse.json({ detail: "Le serveur PROJETA AI est indisponible." }, { status: 503 });
  }
}
