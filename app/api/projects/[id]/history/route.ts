import { NextRequest, NextResponse } from "next/server";

const apiBase = (process.env.PROJETA_API_URL || "http://127.0.0.1:8000").replace(/\/$/, "");

export async function GET(request: NextRequest, context: { params: Promise<{ id: string }> }) {
  const token = request.cookies.get("projeta_session")?.value;
  if (!token) return NextResponse.json({ detail: "Authentification requise." }, { status: 401 });
  const { id } = await context.params;
  if (!/^\d+$/.test(id)) return NextResponse.json({ detail: "Identifiant de projet invalide." }, { status: 400 });
  try {
    const headers = { Authorization: "Bearer " + token };
    const [versionsResponse, lifecycleResponse] = await Promise.all([
      fetch(apiBase + "/api/v1/projects/" + id + "/versions", { headers, cache: "no-store" }),
      fetch(apiBase + "/api/v1/projects/" + id + "/lifecycle", { headers, cache: "no-store" })
    ]);
    const [versions, lifecycle] = await Promise.all([
      versionsResponse.json().catch(() => []),
      lifecycleResponse.json().catch(() => [])
    ]);
    const failed = !versionsResponse.ok ? versionsResponse : lifecycleResponse;
    if (!versionsResponse.ok || !lifecycleResponse.ok) {
      return NextResponse.json({ detail: "Impossible de charger l'historique du projet." }, { status: failed.status });
    }
    return NextResponse.json({ versions, lifecycle });
  } catch {
    return NextResponse.json({ detail: "Le serveur PROJETA AI est indisponible." }, { status: 503 });
  }
}
