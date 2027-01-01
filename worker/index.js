// Site AquaPro chez Cloudflare : les pages viennent du dossier "site", ce fichier ne gère que /api/ (compteur de visites et formulaire de devis).
// Dépôt public : ne jamais écrire ici la clé de la page de suivi, seulement son empreinte.
const TYPES = new Set(["visite", "page", "appel", "whatsapp", "devis"]);
const SOURCES = new Set(["direct", "google", "bing", "reseaux", "autre", "interne"]);
const ROBOT = /bot|crawl|spider|slurp|headless|lighthouse|preview|monitor/i;
const EMPREINTE = "008f7063635cbe0c64c023bbdce084982b386200a709b0c34f47d8c8becef557";
const fin = (s) => new Response(null, { status: s });

// Compte une page vue, un appel, un WhatsApp ou une demande de devis. Aucun cookie, aucune adresse IP, aucune donnée sur la personne.
async function passage(req, env) {
  if (req.method !== "POST") return fin(405);
  if (ROBOT.test(req.headers.get("user-agent") || "")) return fin(204);
  const texte = await req.text();
  if (texte.length > 300) return fin(400);
  let d; try { d = JSON.parse(texte); } catch { return fin(400); }
  if (!d || !TYPES.has(d.t) || !SOURCES.has(d.s) || typeof d.p !== "string" || !/^\/[a-z0-9\/-]{0,90}$/.test(d.p)) return fin(400);
  const jour = new Date().toLocaleDateString("sv-SE", { timeZone: "Europe/Paris" });
  await env.DB.prepare("INSERT INTO passages (jour,type,source,page,n) VALUES (?,?,?,?,1) ON CONFLICT DO UPDATE SET n=n+1").bind(jour, d.t, d.s, d.p).run();
  return fin(204);
}

// Chiffres privés : même réponse que l'ancienne version chez Netlify.
async function suivi(req, env) {
  const headers = { "cache-control": "no-store", "x-robots-tag": "noindex" };
  const h = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(req.headers.get("x-cle") || ""));
  if ([...new Uint8Array(h)].map((o) => o.toString(16).padStart(2, "0")).join("") !== EMPREINTE) return new Response("Accès refusé", { status: 401, headers });
  const { results } = await env.DB.prepare("SELECT jour,type,source,page,n FROM passages").all();
  const jours = {};
  for (const { jour, type, source, page, n } of results) {
    const d = (jours[jour] ??= { visite: 0, page: 0, appel: 0, whatsapp: 0, devis: 0, sources: {}, pages: {} });
    d[type] += n;
    if (type === "visite") d.sources[source] = (d.sources[source] || 0) + n;
    if (type === "visite" || type === "page") d.pages[page] = (d.pages[page] || 0) + n;
  }
  return Response.json({ jours }, { headers });
}

// Envoie la demande de devis par e-mail. Répond "ok" seulement si l'e-mail est parti : sinon le site propose WhatsApp ou l'appel au client.
async function devis(req, env) {
  if (req.method !== "POST") return fin(405);
  const origine = req.headers.get("origin");
  if (origine && origine !== new URL(req.url).origin) return fin(403);
  const brut = await req.text();
  if (brut.length > 20000) return fin(413);
  const f = new URLSearchParams(brut), v = (n, max = 200) => (f.get(n) || "").trim().slice(0, max);
  if (v("site-web")) return fin(204); // piège à robots
  const ligne = (n) => v(n).replace(/[\r\n]+/g, " ");
  if (!v("nom") || !v("telephone") || !v("ville") || !v("message")) return fin(400);
  const text = [
    "Nouvelle demande de devis depuis aquapro-express.fr", "",
    `Nom : ${ligne("nom")}${ligne("societe") ? ` (${ligne("societe")})` : ""}`, `Client : ${ligne("client")}`, `Téléphone : ${ligne("telephone")}`,
    `Ville : ${ligne("ville")}`, `Besoin : ${ligne("besoin")}`, `Délai : ${ligne("delai")}`, "", v("message", 5000),
  ].join("\n");
  try {
    await env.EMAIL.send({ from: { email: env.EXPEDITEUR, name: "Site AquaPro" }, to: env.DESTINATAIRE, subject: `Devis : ${ligne("besoin")}, ${ligne("ville")}`, text });
  } catch (e) {
    console.error("E-mail de devis non envoyé", e?.code || e?.message);
    return fin(502);
  }
  return fin(204);
}

export default {
  async fetch(req, env) {
    const { pathname } = new URL(req.url);
    if (pathname === "/api/passage") return passage(req, env);
    if (pathname === "/api/suivi") return suivi(req, env);
    if (pathname === "/api/devis") return devis(req, env);
    return env.ASSETS.fetch(req);
  },
};
