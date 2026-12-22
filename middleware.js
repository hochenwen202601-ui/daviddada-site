export default function middleware(request) {
  const url = new URL(request.url);
  if (url.hostname === 'daviddada.jachyi.com') {
    url.protocol = 'https:';
    url.hostname = 'david.jachyi.com';
    url.port = '';
    return Response.redirect(url.toString(), 308);
  }
}

export const config = {
  matcher: '/(.*)',
};
