// Compte une page vue, un appel, un WhatsApp ou une demande de devis. Aucun cookie, aucune adresse IP, aucune donnée sur la personne.
import { getStore } from "@netlify/blobs";
const TYPES = new Set(["visite", "page", "appel", "whatsapp", "devis"]);
const SOURCES = new Set(["direct", "google", "bing", "reseaux", "autre", "interne"]);
const ROBOT = /bot|crawl|spider|slurp|headless|lighthouse|preview|monitor/i;
export default async (req) => {
  const fin = (s) => new Response(null, { status: s });
  if (req.method !== "POST") return fin(405);
  if (ROBOT.test(req.headers.get("user-agent") || "")) return fin(204);
  const texte = await req.text();
  if (texte.length > 300) return fin(400);
  let d; try { d = JSON.parse(texte); } catch { return fin(400); }
  if (!d || !TYPES.has(d.t) || !SOURCES.has(d.s) || typeof d.p !== "string" || !/^\/[a-z0-9\/-]{0,90}$/.test(d.p)) return fin(400);
  const jour = new Date().toLocaleDateString("sv-SE", { timeZone: "Europe/Paris" });
  // Toute l'info est dans le nom de la clé : pas de compteur partagé, donc rien ne se perd si deux personnes arrivent ensemble.
  await getStore("suivi").set([jour, d.t, d.s, d.p.replaceAll("/", "~"), crypto.randomUUID()].join("/"), "1");
  return fin(204);
};
export const config = { path: "/api/passage" };
