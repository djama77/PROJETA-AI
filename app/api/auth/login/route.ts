import { NextRequest, NextResponse } from "next/server";

const apiBase = (process.env.PROJETA_API_URL || "http://127.0.0.1:8000").replace(/\/$/, "");

export async function POST(request: NextRequest) {
  let payload: { email?: string; password?: string };
  try {
    payload = await request.json();
  } catch {
    return NextResponse.json({ detail: "Requête invalide." }, { status: 400 });
  }
  if (!payload.email || !payload.password) {
    return NextResponse.json({ detail: "Adresse électronique et mot de passe obligatoires." }, { status: 422 });
  }

  let upstream: Response;
  try {
    upstream = await fetch(apiBase + "/api/v1/auth/login", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
      cache: "no-store"
    });
  } catch {
    return NextResponse.json({ detail: "Le serveur PROJETA AI est indisponible. Vérifiez la configuration de l'API." }, { status: 503 });
  }

  const data = await upstream.json().catch(() => ({}));
  if (!upstream.ok) {
    return NextResponse.json({ detail: data.detail || "Connexion impossible." }, { status: upstream.status });
  }

  const response = NextResponse.json({ user: data.user, role: data.role });
  const cookieOptions = {
    httpOnly: true,
    secure: process.env.NODE_ENV === "production",
    sameSite: "lax" as const,
    path: "/",
    maxAge: Number(data.expires_in) || 3600
  };
  response.cookies.set("projeta_session", data.access_token, cookieOptions);
  response.cookies.set("projeta_role", String(data.role || "viewer"), cookieOptions);
  return response;
}
