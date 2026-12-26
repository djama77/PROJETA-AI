import { NextRequest, NextResponse } from "next/server";

const protectedPaths = ["/", "/documents", "/projects"];

export function middleware(request: NextRequest) {
  const pathname = request.nextUrl.pathname;
  const isProtected = protectedPaths.some(path => pathname === path || (path !== "/" && pathname.startsWith(path + "/")));
  if (!isProtected) return NextResponse.next();

  const token = request.cookies.get("projeta_session")?.value;
  if (!token) {
    const login = new URL("/login", request.url);
    login.searchParams.set("next", pathname);
    return NextResponse.redirect(login);
  }
  return NextResponse.next();
}

export const config = {
  matcher: ["/", "/documents/:path*", "/projects/:path*"]
};
