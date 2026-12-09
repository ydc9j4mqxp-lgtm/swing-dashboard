// 交易規章 v1 戰情室：App 離線殼。只管本站檔案（網頁/圖示），一律先走網路拿最新版，斷網才用上次存的。
// 幣安、CoinGecko 等外部即時資料完全不經過這裡、不存快取。
const CACHE = 'v1-dash-shell-1';
const SHELL = ['./', './manifest.webmanifest', './icon-192.png', './icon-512.png', './apple-touch-icon.png'];
self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(SHELL)).then(() => self.skipWaiting()));
});
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET' || new URL(req.url).origin !== self.location.origin) return;
  e.respondWith(
    fetch(req, { cache: 'no-store' }).then(res => {
      if (res.ok && (req.mode === 'navigate' || SHELL.some(p => req.url.endsWith(p.slice(1))))) {
        const copy = res.clone(); caches.open(CACHE).then(c => c.put(req.mode === 'navigate' ? './' : req, copy));
      }
      return res;
    }).catch(() => caches.match(req.mode === 'navigate' ? './' : req).then(r => r || caches.match('./')))
  );
});
