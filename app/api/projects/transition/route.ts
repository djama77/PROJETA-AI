import { NextRequest, NextResponse } from "next/server";

const apiBase = (process.env.PROJETA_API_URL || "http://127.0.0.1:8000").replace(/\/$/, "");

export async function POST(request: NextRequest) {
  const token = request.cookies.get("projeta_session")?.value;
  if (!token) return NextResponse.json({ detail: "Authentification requise." }, { status: 401 });
  let payload: { project_id?: number; to_stage?: string; reason?: string };
  try { payload = await request.json(); } catch {
    return NextResponse.json({ detail: "Requête invalide." }, { status: 400 });
  }
  if (!payload.project_id || !payload.to_stage || !payload.reason) {
    return NextResponse.json({ detail: "Projet, étape cible et justification obligatoires." }, { status: 422 });
  }
  try {
    const upstream = await fetch(apiBase + "/api/v1/projects/" + payload.project_id + "/transition", {
      method: "POST",
      headers: { Authorization: "Bearer " + token, "Content-Type": "application/json" },
      body: JSON.stringify({ to_stage: payload.to_stage, reason: payload.reason }),
      cache: "no-store"
    });
    const data = await upstream.json().catch(() => null);
    return NextResponse.json(data, { status: upstream.status });
  } catch {
    return NextResponse.json({ detail: "Le serveur PROJETA AI est indisponible." }, { status: 503 });
  }
}
