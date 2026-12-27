const CACHE_NAME = "jeda-report-v21";
const ASSETS = ["./", "./index.html", "./manifest.json", "./icon-app-192.png", "./logo-j.png", "./icon-j-192.png", "./icon-buka-512.png"];

// Pasang versi baru: semua file diambil langsung dari server, bukan simpanan browser.
self.addEventListener("install", (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME)
      .then((cache) => cache.addAll(ASSETS.map((u) => new Request(u, { cache: "reload" }))))
      .then(() => self.skipWaiting())
  );
});
self.addEventListener("activate", (event) => {
  // Simpanan milik aplikasi Jeda lain (alamat github.io yang sama) jangan ikut dihapus.
  event.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((k) => k.startsWith("jeda-report-") && k !== CACHE_NAME).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

// NETWORK-FIRST: file aplikasi SELALU dicek ke server ("no-cache"), jadi update
// langsung terpakai. Simpanan di HP hanya cadangan saat offline.
self.addEventListener("fetch", (event) => {
  const req = event.request;
  // PDF yang dibagikan ke Jeda Report dari menu share HP: simpan sementara di HP, lalu buka layar Bagikan.
  if (req.method === "POST" && new URL(req.url).pathname.endsWith("/terima-pdf")) {
    event.respondWith((async () => {
      try {
        const f = (await req.formData()).get("laporan");
        if (f) {
          const c = await caches.open("jeda-bagikan");
          await c.put("./pdf-bagikan", new Response(f, { headers: { "Content-Type": "application/pdf", "X-Nama": encodeURIComponent(f.name || "Laporan.pdf") } }));
        }
      } catch (e) {}
      return Response.redirect("./?bagikan=1", 303);
    })());
    return;
  }
  if (req.method !== "GET") return;
  const url = new URL(req.url), milikApp = url.origin === self.location.origin;
  // Data Apps Script selalu langsung ke jaringan (tidak disimpan).
  if (/script\.google|googleusercontent/.test(url.hostname)) return;
  event.respondWith(
    (milikApp ? fetch(req.url, { cache: "no-cache", credentials: "same-origin" }) : fetch(req))
      .then((res) => {
        if (res && (res.ok || res.type === "opaque")) {
          const copy = res.clone();
          caches.open(CACHE_NAME).then((cache) => cache.put(req, copy)).catch(() => {});
        }
        return res;
      })
      .catch(() => caches.open(CACHE_NAME).then((c) => c.match(req, { ignoreSearch: milikApp })).then((r) => r || (req.mode === "navigate" ? caches.open(CACHE_NAME).then((c) => c.match("./index.html")) : Response.error())))
  );
});
