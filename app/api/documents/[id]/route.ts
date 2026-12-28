import { NextRequest, NextResponse } from "next/server";

const apiBase = (process.env.PROJETA_API_URL || "http://127.0.0.1:8000").replace(/\/$/, "");
type Context = { params: Promise<{ id: string }> };

export async function GET(request: NextRequest, context: Context) {
  return forward(request, context, "GET");
}
export async function DELETE(request: NextRequest, context: Context) {
  return forward(request, context, "DELETE");
}

async function forward(request: NextRequest, context: Context, method: "GET" | "DELETE") {
  const token = request.cookies.get("projeta_session")?.value;
  if (!token) return NextResponse.json({ detail: "Authentification requise." }, { status: 401 });
  const { id } = await context.params;
  if (!/^\d+$/.test(id)) return NextResponse.json({ detail: "Identifiant de document invalide." }, { status: 400 });
  try {
    const upstream = await fetch(`${apiBase}/api/v1/documents/${id}`, {
      method, headers: { Authorization: "Bearer " + token }, cache: "no-store"
    });
    if (upstream.status === 204) return new NextResponse(null, { status: 204 });
    return NextResponse.json(await upstream.json().catch(() => null), { status: upstream.status });
  } catch {
    return NextResponse.json({ detail: "Le serveur PROJETA AI est indisponible." }, { status: 503 });
  }
}
