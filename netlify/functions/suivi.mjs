// Chiffres privés du site. Seule l'empreinte de la clé est ici : la clé elle-même ne doit jamais être écrite dans ce dépôt public.
import { getStore } from "@netlify/blobs";
import { createHash, timingSafeEqual } from "node:crypto";
const EMPREINTE = Buffer.from("008f7063635cbe0c64c023bbdce084982b386200a709b0c34f47d8c8becef557", "hex");
const vide = () => ({ visite: 0, page: 0, appel: 0, whatsapp: 0, devis: 0 });
export default async (req) => {
  const h = { "cache-control": "no-store", "x-robots-tag": "noindex" };
  const recu = createHash("sha256").update(req.headers.get("x-cle") || "").digest();
  if (!timingSafeEqual(recu, EMPREINTE)) return new Response("Accès refusé", { status: 401, headers: h });
  const { blobs } = await getStore("suivi").list();
  const jours = {};
  for (const { key } of blobs) {
    const [j, t, s, p] = key.split("/");
    const d = (jours[j] ??= { ...vide(), sources: {}, pages: {} });
    if (!(t in vide())) continue;
    d[t]++;
    if (t === "visite") d.sources[s] = (d.sources[s] || 0) + 1;
    if (t === "visite" || t === "page") { const u = p.replaceAll("~", "/"); d.pages[u] = (d.pages[u] || 0) + 1; }
  }
  return Response.json({ jours }, { headers: h });
};
export const config = { path: "/api/suivi" };
