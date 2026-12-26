import { NextRequest, NextResponse } from "next/server";

const apiBase = (process.env.PROJETA_API_URL || "http://127.0.0.1:8000").replace(/\/$/, "");
type Context = { params: Promise<{ id: string }> };

export async function POST(request: NextRequest, context: Context) {
  const token = request.cookies.get("projeta_session")?.value;
  if (!token) return NextResponse.json({ detail: "Authentification requise." }, { status: 401 });
  const { id } = await context.params;
  if (!/^\d+$/.test(id)) return NextResponse.json({ detail: "Identifiant de dépense invalide." }, { status: 400 });
  try {
    const upstream = await fetch(`${apiBase}/api/v1/budget/expenditures/${id}/review`, {
      method: "POST",
      headers: { Authorization: "Bearer " + token, "Content-Type": "application/json" },
      body: await request.text(), cache: "no-store"
    });
    return NextResponse.json(await upstream.json().catch(() => null), { status: upstream.status });
  } catch {
    return NextResponse.json({ detail: "Le serveur PROJETA AI est indisponible." }, { status: 503 });
  }
}
