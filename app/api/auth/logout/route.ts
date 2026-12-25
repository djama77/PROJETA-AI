import { NextRequest, NextResponse } from "next/server";

const apiBase = (process.env.PROJETA_API_URL || "http://127.0.0.1:8000").replace(/\/$/, "");

export async function POST(request: NextRequest) {
  const token = request.cookies.get("projeta_session")?.value;
  let revocationSucceeded = false;

  if (token) {
    try {
      const upstream = await fetch(apiBase + "/api/v1/auth/logout", {
        method: "POST",
        headers: { Authorization: "Bearer " + token },
        cache: "no-store"
      });
      // A 401 means the token is already invalid or expired, so there is
      // nothing left to revoke. Other failures are reported to the client.
      revocationSucceeded = upstream.ok || upstream.status === 401;
    } catch {
      revocationSucceeded = false;
    }
  } else {
    revocationSucceeded = true;
  }

  const response = NextResponse.json(
    revocationSucceeded
      ? { success: true, revoked: Boolean(token) }
      : { success: false, revoked: false, detail: "La session locale est fermée, mais le serveur n'a pas confirmé la révocation du jeton." },
    { status: revocationSucceeded ? 200 : 502 }
  );
  const cookieOptions = {
    httpOnly: true,
    secure: process.env.NODE_ENV === "production",
    sameSite: "lax" as const,
    path: "/",
    maxAge: 0
  };
  response.cookies.set("projeta_session", "", cookieOptions);
  response.cookies.set("projeta_role", "", cookieOptions);
  return response;
}
