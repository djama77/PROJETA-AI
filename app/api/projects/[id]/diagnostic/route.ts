import { NextRequest, NextResponse } from "next/server";

const apiBase = (process.env.PROJETA_API_URL || "http://127.0.0.1:8000").replace(/\/$/, "");

type Context = { params: Promise<{ id: string }> };

async function forward(request: NextRequest, context: Context, method: "GET" | "PUT") {
  const token = request.cookies.get("projeta_session")?.value;
  if (!token) return NextResponse.json({ detail: "Authentification requise." }, { status: 401 });
  const { id } = await context.params;
  if (!/^\d+$/.test(id)) return NextResponse.json({ detail: "Identifiant de projet invalide." }, { status: 400 });
  try {
    const upstream = await fetch(`${apiBase}/api/v1/projects/${id}/diagnostic`, {
      method,
      headers: {
        Authorization: "Bearer " + token,
        ...(method === "PUT" ? { "Content-Type": "application/json" } : {})
      },
      ...(method === "PUT" ? { body: await request.text() } : {}),
      cache: "no-store"
    });
    const data = await upstream.json().catch(() => null);
    return NextResponse.json(data, { status: upstream.status });
  } catch {
    return NextResponse.json({ detail: "Le serveur PROJETA AI est indisponible." }, { status: 503 });
  }
}

export async function GET(request: NextRequest, context: Context) {
  return forward(request, context, "GET");
}

export async function PUT(request: NextRequest, context: Context) {
  return forward(request, context, "PUT");
}
