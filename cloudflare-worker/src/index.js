/**
 * Dede email-outbox scheduler.
 *
 * Cloudflare Workers Free runs this handler on a Cron Trigger. The Worker
 * contains no customer data and no email credentials; it only invokes the
 * protected Django processor with a secret stored in Cloudflare Workers.
 */

async function processOutbox(env) {
  const response = await fetch(`${env.DJANGO_EMAIL_WORKER_URL}?limit=25`, {
    method: "POST",
    headers: {
      "X-Worker-Token": env.WORKER_TOKEN,
      "Accept": "application/json",
    },
  });

  if (!response.ok) {
    throw new Error(`Django outbox processor returned HTTP ${response.status}`);
  }
  return response.json();
}

export default {
  async scheduled(controller, env, ctx) {
    ctx.waitUntil(processOutbox(env));
  },

  async fetch(request, env) {
    const url = new URL(request.url);
    if (request.method === "GET" && url.pathname === "/health") {
      return new Response(JSON.stringify({ status: "ok" }), {
        headers: { "content-type": "application/json" },
      });
    }
    if (request.method === "POST" && url.pathname === "/run") {
      try {
        const result = await processOutbox(env);
        return Response.json(result);
      } catch (error) {
        return Response.json({ status: "error", detail: error.message }, { status: 502 });
      }
    }
    return new Response("Not found", { status: 404 });
  },
};
