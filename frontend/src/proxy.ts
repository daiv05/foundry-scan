import { NextRequest, NextResponse } from 'next/server'
import { timingSafeEqual } from 'node:crypto'

/**
 * Compares two strings in constant time.
 *
 * @param a First value.
 * @param b Second value.
 * @returns True when both values are identical.
 */
function safeEqual(a: string, b: string): boolean {
  const left = Buffer.from(a)
  const right = Buffer.from(b)
  return left.length === right.length && timingSafeEqual(left, right)
}

/**
 * Gates every request behind HTTP Basic authentication when
 * APP_AUTH_USER and APP_AUTH_PASSWORD are set; passes through otherwise.
 *
 * @param request Incoming request.
 * @returns A 401 challenge or the untouched request flow.
 */
export function proxy(request: NextRequest) {
  const user = process.env.APP_AUTH_USER
  const password = process.env.APP_AUTH_PASSWORD
  if (!user || !password) return NextResponse.next()

  const header = request.headers.get('authorization') ?? ''
  if (header.startsWith('Basic ')) {
    const decoded = Buffer.from(header.slice(6), 'base64').toString('utf8')
    const sep = decoded.indexOf(':')
    if (sep > -1) {
      const userOk = safeEqual(decoded.slice(0, sep), user)
      const passOk = safeEqual(decoded.slice(sep + 1), password)
      if (userOk && passOk) return NextResponse.next()
    }
  }

  return new NextResponse('Authentication required', {
    status: 401,
    headers: { 'WWW-Authenticate': 'Basic realm="FoundryScan", charset="UTF-8"' },
  })
}

export const config = {
  matcher: ['/((?!_next/static|_next/image|favicon.ico).*)'],
}
