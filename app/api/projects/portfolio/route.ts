import { NextRequest, NextResponse } from "next/server";

const apiBase = (process.env.PROJETA_API_URL || "http://127.0.0.1:8000").replace(/\/$/, "");

export async function GET(request: NextRequest) {
  const token = request.cookies.get("projeta_session")?.value;
  if (!token) return NextResponse.json({ detail: "Authentification requise." }, { status: 401 });
  const query = request.nextUrl.searchParams.toString();
  try {
    const upstream = await fetch(apiBase + "/api/v1/projects/portfolio" + (query ? "?" + query : ""), {
      headers: { Authorization: "Bearer " + token },
      cache: "no-store"
    });
    const data = await upstream.json().catch(() => null);
    return NextResponse.json(data, { status: upstream.status });
  } catch {
    return NextResponse.json({ detail: "Le serveur PROJETA AI est indisponible." }, { status: 503 });
  }
}
