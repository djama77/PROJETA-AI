import { NextRequest, NextResponse } from "next/server";

const apiBase = (process.env.PROJETA_API_URL || "http://127.0.0.1:8000").replace(/\/$/, "");

export async function GET(request: NextRequest) {
  const token = request.cookies.get("projeta_session")?.value;
  if (!token) return NextResponse.json({ detail: "Session absente." }, { status: 401 });
  try {
    const upstream = await fetch(apiBase + "/api/v1/auth/me", {
      headers: { Authorization: "Bearer " + token },
      cache: "no-store"
    });
    const data = await upstream.json().catch(() => ({}));
    if (!upstream.ok) {
      const response = NextResponse.json({ detail: data.detail || "Session expirée." }, { status: upstream.status });
      if (upstream.status === 401) { response.cookies.delete("projeta_session"); response.cookies.delete("projeta_role"); }
      return response;
    }
    return NextResponse.json({ user: data, role: request.cookies.get("projeta_role")?.value || "viewer" });
  } catch {
    return NextResponse.json({ detail: "Le serveur PROJETA AI est indisponible." }, { status: 503 });
  }
}
