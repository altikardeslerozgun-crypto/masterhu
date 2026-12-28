/* Masterhu lisans sayacı (Cloudflare Worker)
   Bir lisans kodunun kaç cihazda açıldığını tutar. Kod en fazla, Lisans Merkezi'nde seçilen cihaz hakkı kadar cihazda açılır.

   Gerekenler (kurulum: KURULUM.md):
   - SAYAC     : KV alanı (cihaz listeleri burada durur)
   - LISTE     : lisanslar.json dosyasının tam adresi
   - YONETICI  : gizli yönetici anahtarı (32 harf ve rakam), Lisans Merkezi'ndekinin aynısı
   - SINIR     : (isteğe bağlı) lisansta cihaz hakkı yazmıyorsa kaç cihaz; yoksa 4

   Yollar:
   POST /cihaz       {kod, cihaz, tur}  -> {ok:true} | {ok:false, neden:"dolu", sinir} | {ok:false, neden:"kod"}
   GET  /yonetici?s=ANAHTAR              -> {liste:[{id, no, ad, sinir, cihazlar:[{c, tur, ilk, son}]}]}
   GET  /yonetici?s=ANAHTAR&sil=ID&c=CIHAZ  bu cihazı listeden siler, yeni listeyi döndürür */

const BAS = {
  "access-control-allow-origin": "*",
  "access-control-allow-methods": "GET, POST, OPTIONS",
  "access-control-allow-headers": "content-type",
  "content-type": "application/json; charset=utf-8",
  "cache-control": "no-store",
};
const J = (o, durum = 200) => new Response(JSON.stringify(o), { status: durum, headers: BAS });
const enc = (s) => new TextEncoder().encode(s);
const b8 = (s) => Uint8Array.from(atob(s), (c) => c.charCodeAt(0));
const duz = (s) => String(s || "").toUpperCase().replace(/[^A-Z0-9]/g, "");

/* lisans kodundan kimlik ve şifre anahtarı: programdaki ve Lisans Merkezi'ndekinin aynısı */
async function kodTur(kod) {
  const k = await crypto.subtle.importKey("raw", enc(kod), "HKDF", false, ["deriveBits", "deriveKey"]);
  const h = (i) => ({ name: "HKDF", hash: "SHA-256", salt: enc("masterhu-lisans"), info: enc(i) });
  const b = new Uint8Array(await crypto.subtle.deriveBits(h("kimlik"), k, 128));
  return {
    id: [...b].map((x) => x.toString(16).padStart(2, "0")).join(""),
    k: await crypto.subtle.deriveKey(h("anahtar"), k, { name: "AES-GCM", length: 256 }, false, ["decrypt"]),
  };
}

let onbellek = { z: 0, l: null };
async function liste(env) {
  if (onbellek.l && Date.now() - onbellek.z < 60000) return onbellek.l;
  const r = await fetch(env.LISTE + "?z=" + Date.now(), { cf: { cacheTtl: 0 } });
  if (!r.ok) return onbellek.l;
  const j = await r.json();
  onbellek = { z: Date.now(), l: j.l || {} };
  return onbellek.l;
}

async function lisansOku(env, kod) {
  const L = await liste(env);
  if (!L) return { hata: "liste" };
  const { id, k } = await kodTur(kod);
  const s = Object.hasOwn(L, id) ? L[id] : "";
  if (!s) return { hata: "kod" };
  try {
    const [a, b] = s.split(".");
    const o = JSON.parse(new TextDecoder().decode(await crypto.subtle.decrypt({ name: "AES-GCM", iv: b8(a) }, k, b8(b))));
    return { id, p: JSON.parse(o.p) };
  } catch (_) {
    return { hata: "kod" };
  }
}

function esit(a, b) {
  a = String(a || "");
  b = String(b || "");
  if (a.length !== b.length || !a.length) return false;
  let f = 0;
  for (let i = 0; i < a.length; i++) f |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return f === 0;
}

async function yoneticiListe(env) {
  const out = [];
  let cursor;
  do {
    const r = await env.SAYAC.list({ prefix: "l:", cursor });
    for (const x of r.keys) {
      const v = JSON.parse((await env.SAYAC.get(x.name)) || "null");
      if (v) out.push({ id: x.name.slice(2), no: v.no, ad: v.ad, sinir: v.sinir, cihazlar: v.cihazlar || [] });
    }
    cursor = r.list_complete ? null : r.cursor;
  } while (cursor);
  out.sort((a, b) => (a.no || 0) - (b.no || 0));
  return out;
}

export default {
  async fetch(req, env) {
    const u = new URL(req.url);
    if (req.method === "OPTIONS") return new Response(null, { headers: BAS });

    if (u.pathname === "/cihaz" && req.method === "POST") {
      let g;
      try {
        g = await req.json();
      } catch (_) {
        return J({ ok: false, neden: "istek" }, 400);
      }
      const kod = duz(g.kod), c = String(g.cihaz || "");
      const tur = ["tarayici", "android"].includes(g.tur) ? g.tur : "tarayici";
      if (kod.length !== 25 || !/^[0-9a-f]{32}$/.test(c)) return J({ ok: false, neden: "istek" }, 400);
      const l = await lisansOku(env, kod);
      if (l.hata === "liste") return J({ ok: false, neden: "liste" }, 502);
      if (l.hata) return J({ ok: false, neden: "kod" });
      if (l.p.iptal) return J({ ok: false, neden: "iptal" });
      const sinir = Math.max(1, Math.min(50, +l.p.c || +env.SINIR || 4));
      const ad = "l:" + l.id;
      const r = JSON.parse((await env.SAYAC.get(ad)) || "null") || { cihazlar: [] };
      r.ad = l.p.ad;
      r.no = l.p.no;
      r.sinir = sinir;
      const simdi = new Date().toISOString();
      const x = r.cihazlar.find((y) => y.c === c);
      if (x) {
        x.son = simdi;
        x.tur = tur;
      } else {
        if (r.cihazlar.length >= sinir) return J({ ok: false, neden: "dolu", sinir });
        r.cihazlar.push({ c, tur, ilk: simdi, son: simdi });
      }
      await env.SAYAC.put(ad, JSON.stringify(r));
      return J({ ok: true, sinir, kalan: sinir - r.cihazlar.length });
    }

    if (u.pathname === "/yonetici" && req.method === "GET") {
      if (!esit(u.searchParams.get("s"), env.YONETICI)) return J({ ok: false, neden: "anahtar" }, 403);
      const sil = u.searchParams.get("sil"), c = u.searchParams.get("c");
      if (sil && c && /^[0-9a-f]{32}$/.test(sil)) {
        const ad = "l:" + sil;
        const r = JSON.parse((await env.SAYAC.get(ad)) || "null");
        if (r) {
          r.cihazlar = (r.cihazlar || []).filter((y) => y.c !== c);
          await env.SAYAC.put(ad, JSON.stringify(r));
        }
      }
      return J({ liste: await yoneticiListe(env) });
    }

    return J({ ok: false, neden: "yol" }, 404);
  },
};
