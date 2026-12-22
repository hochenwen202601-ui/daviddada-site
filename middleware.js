export default function middleware(request) {
  const host = request.headers.get('host') || '';
  if (host === 'daviddada.jachyi.com') {
    const url = new URL(request.url);
    url.protocol = 'https:';
    url.host = 'david.jachyi.com';
    return Response.redirect(url.toString(), 308);
  }
}

export const config = {
  matcher: '/:path*',
};
