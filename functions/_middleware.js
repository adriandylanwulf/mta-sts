// Keep the RFC 8461 policy as a direct, static HTTP 200 response.
const policyPath = "/.well-known/mta-sts.txt";

export function onRequest(context) {
  const { pathname } = new URL(context.request.url);
  if (pathname === policyPath) {
    return context.next();
  }
  return new Response(null, {
    status: 302,
    headers: {
      "Location": policyPath,
      "Cache-Control": "no-store",
    },
  });
}
