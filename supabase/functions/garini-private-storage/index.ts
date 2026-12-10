const bucket = "garini-private";
const maximum = 8 * 1024 * 1024;
const expectedDigest = "0f140ebb85808e2125a6c2ec8f738dd5a13a862101e16befce9061231ebfb47e";

Deno.serve(async (request: Request) => {
  const token = request.headers.get("x-garini-storage-token") || "";
  if (token.length !== 64) return new Response(null, { status: 403 });
  const digest = new Uint8Array(await crypto.subtle.digest("SHA-256", new TextEncoder().encode(token)));
  const actual = Array.from(digest, b => b.toString(16).padStart(2, "0")).join("");
  let difference = 0;
  for (let i = 0; i < actual.length; i++) difference |= actual.charCodeAt(i) ^ expectedDigest.charCodeAt(i);
  if (difference !== 0) return new Response(null, { status: 403 });

  const name = new URL(request.url).pathname.split("/").pop() || "";
  const root = Deno.env.get("SUPABASE_URL") + "/storage/v1";
  const key = Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!;
  const auth = { apikey: key, Authorization: "Bearer " + key };
  if (name === "initialize" && request.method === "POST") {
    const current = await fetch(root + "/bucket/" + bucket, { headers: auth });
    if (current.ok) {
      const settings = await current.json();
      return new Response(null, {status: settings.public === false ? 204 : 409});
    }
    const created = await fetch(root + "/bucket", {
      method: "POST", headers: { ...auth, "Content-Type": "application/json" },
      body: JSON.stringify({ id: bucket, name: bucket, public: false, file_size_limit: maximum })
    });
    return new Response(null, { status: created.ok ? 201 : 502 });
  }
  if (!/^[0-9a-f]{32}\.[a-z0-9]{1,8}$/.test(name)) return new Response(null, {status: 404});
  if (!["GET","POST","DELETE"].includes(request.method)) return new Response(null, {status: 405});
  const headers = new Headers(auth);
  let body;
  if (request.method === "POST") {
    const length = Number(request.headers.get("Content-Length"));
    if (!length || length > maximum) return new Response(null, {status: 413});
    body = await request.arrayBuffer();
    if (body.byteLength > maximum) return new Response(null, {status: 413});
    headers.set("Content-Type",request.headers.get("Content-Type") || "application/octet-stream");
  }
  const result = await fetch(root + "/object/" + bucket + "/" + name, {
    method: request.method, headers, body
  });
  return new Response(result.ok && request.method === "GET" ? result.body : null, {
    status: result.status, headers: { "Cache-Control": "no-store" }
  });
});
