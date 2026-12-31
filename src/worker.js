// Duo SSM · Worker Cloudflare
// Servește site-ul static și primește formularul de contact (POST /api/contact),
// pe care îl trimite pe email prin Resend.
//
// Setări (Cloudflare → Workers → duossm → Settings → Variables and Secrets):
//   RESEND_API_KEY  secret, cheia API din Resend (nu o pune niciodată în cod)
//   MAIL_TO         opțional, destinatarul (implicit office@duossm.ro)
//   MAIL_FROM       opțional, expeditorul (implicit "Formular Duo SSM <formular@duossm.ro>")

const LIMITS = { nume: 100, firma: 150, telefon: 40, mesaj: 3000 };

const json = (status, data) =>
  new Response(JSON.stringify(data), {
    status,
    headers: { "Content-Type": "application/json; charset=utf-8", "Cache-Control": "no-store" },
  });

const clean = (v, max) => String(v ?? "").replace(/\r/g, "").trim().slice(0, max);

async function readBody(request) {
  const type = request.headers.get("Content-Type") || "";
  if (type.includes("application/json")) return await request.json();
  const fd = await request.formData();
  return Object.fromEntries(fd.entries());
}

async function handleContact(request, env) {
  if (request.method !== "POST") return json(405, { ok: false, error: "method" });

  // Acceptă doar trimiteri de pe același site.
  const origin = request.headers.get("Origin");
  if (origin && new URL(origin).host !== new URL(request.url).host) {
    return json(403, { ok: false, error: "origin" });
  }

  let body;
  try {
    body = await readBody(request);
  } catch {
    return json(400, { ok: false, error: "body" });
  }

  // Câmp capcană pentru roboți: oamenii nu îl văd, deci rămâne gol.
  if (body._gotcha) return json(200, { ok: true });

  const d = {};
  for (const k of Object.keys(LIMITS)) d[k] = clean(body[k], LIMITS[k]);

  if (!d.nume || !d.telefon) return json(400, { ok: false, error: "campuri" });
  if (!/^[+\d][\d\s().\/-]{5,}$/.test(d.telefon)) return json(400, { ok: false, error: "telefon" });
  if (body.acord !== "da" && body.acord !== true) return json(400, { ok: false, error: "acord" });

  if (!env.RESEND_API_KEY) return json(503, { ok: false, error: "config" });

  const text = [
    "Cerere nouă de ofertă de pe duossm.ro",
    "",
    `Nume: ${d.nume}`,
    `Firmă: ${d.firma || "-"}`,
    `Telefon: ${d.telefon}`,
    "",
    "Mesaj:",
    d.mesaj || "-",
    "",
    "Persoana și-a dat acordul pentru a fi contactată (formularul de pe site).",
  ].join("\n");

  const res = await fetch("https://api.resend.com/emails", {
    method: "POST",
    headers: {
      Authorization: `Bearer ${env.RESEND_API_KEY}`,
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      from: env.MAIL_FROM || "Formular Duo SSM <formular@duossm.ro>",
      to: [env.MAIL_TO || "office@duossm.ro"],
      subject: `Cerere ofertă: ${d.nume}${d.firma ? " - " + d.firma : ""}`,
      text,
    }),
  });

  if (!res.ok) {
    console.error("Resend", res.status, await res.text());
    return json(502, { ok: false, error: "trimitere" });
  }
  return json(200, { ok: true });
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.pathname === "/api/contact") return handleContact(request, env);
    return env.ASSETS.fetch(request);
  },
};
