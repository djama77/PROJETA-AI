import { NextRequest, NextResponse } from "next/server";

const apiBase = (process.env.PROJETA_API_URL || "http://127.0.0.1:8000").replace(/\/$/, "");
type Context = { params: Promise<{ id: string }> };

export async function GET(request: NextRequest, context: Context) {
  const token = request.cookies.get("projeta_session")?.value;
  if (!token) return NextResponse.json({ detail: "Authentification requise." }, { status: 401 });
  const { id } = await context.params;
  if (!/^\d+$/.test(id)) return NextResponse.json({ detail: "Identifiant de document invalide." }, { status: 400 });
  try {
    const upstream = await fetch(`${apiBase}/api/v1/documents/${id}/download`, {
      headers: { Authorization: "Bearer " + token }, cache: "no-store"
    });
    if (!upstream.ok) return NextResponse.json(await upstream.json().catch(() => ({ detail: "Téléchargement impossible." })), { status: upstream.status });
    const headers = new Headers();
    headers.set("Content-Type", upstream.headers.get("content-type") || "application/octet-stream");
    const disposition = upstream.headers.get("content-disposition");
    if (disposition) headers.set("Content-Disposition", disposition);
    return new Response(upstream.body, { status: 200, headers });
  } catch {
    return NextResponse.json({ detail: "Le téléchargement du document a échoué." }, { status: 503 });
  }
}
