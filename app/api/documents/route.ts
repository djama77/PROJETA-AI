import { NextRequest, NextResponse } from "next/server";

const apiBase = (process.env.PROJETA_API_URL || "http://127.0.0.1:8000").replace(/\/$/, "");

export async function GET(request: NextRequest) {
  const token = request.cookies.get("projeta_session")?.value;
  if (!token) return NextResponse.json({ detail: "Authentification requise." }, { status: 401 });
  try {
    const upstream = await fetch(`${apiBase}/api/v1/documents${new URL(request.url).search}`, {
      headers: { Authorization: "Bearer " + token }, cache: "no-store"
    });
    return NextResponse.json(await upstream.json().catch(() => null), { status: upstream.status });
  } catch {
    return NextResponse.json({ detail: "Le serveur PROJETA AI est indisponible." }, { status: 503 });
  }
}

export async function POST(request: NextRequest) {
  const token = request.cookies.get("projeta_session")?.value;
  if (!token) return NextResponse.json({ detail: "Authentification requise." }, { status: 401 });
  try {
    const form = await request.formData();
    if (!(form.get("file") instanceof File)) return NextResponse.json({ detail: "Fichier manquant." }, { status: 400 });
    const upstream = await fetch(`${apiBase}/api/v1/documents`, {
      method: "POST", headers: { Authorization: "Bearer " + token }, body: form, cache: "no-store"
    });
    return NextResponse.json(await upstream.json().catch(() => null), { status: upstream.status });
  } catch {
    return NextResponse.json({ detail: "Le téléversement du document a échoué." }, { status: 503 });
  }
}
