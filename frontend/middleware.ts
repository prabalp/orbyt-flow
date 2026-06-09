import { NextRequest, NextResponse } from "next/server";
import { headers } from "next/headers";

import { auth } from "@/lib/auth";

const CHAT_REDIRECT = "/chat/new";

export async function middleware(request: NextRequest) {
  const { pathname } = request.nextUrl;

  const session = await auth.api.getSession({
    headers: await headers(),
  });

  const isAuthPage = pathname === "/login" || pathname === "/signup";
  const isChatRoute = pathname.startsWith("/chat");

  if (isChatRoute && !session) {
    return NextResponse.redirect(new URL("/login", request.url));
  }

  if (isAuthPage && session) {
    return NextResponse.redirect(new URL(CHAT_REDIRECT, request.url));
  }

  return NextResponse.next();
}

export const config = {
  runtime: "nodejs",
  matcher: ["/chat/:path*", "/login", "/signup"],
};
