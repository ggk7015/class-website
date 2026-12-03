const CACHE_NAME = 'class2c-v2';
const BASE = new URL('./', self.location).pathname;
const ASSETS = [
  BASE,
  BASE + 'index.html',
  BASE + 'manifest.json',
  BASE + 'assets/index-BPkk0UXa.css',
  BASE + 'assets/index-BjvpCzoM.js',
  BASE + 'assets/icons/favicon.ico',
  BASE + 'assets/icons/icon-192.png',
  BASE + 'assets/icons/icon-512.png',
  BASE + 'assets/icons/icon-512-maskable.png',
  BASE + 'assets/icons/apple-touch-icon.png'
];

self.addEventListener('install', event => {
  event.waitUntil(
    caches.open(CACHE_NAME)
      .then(cache => cache.addAll(ASSETS))
      .then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', event => {
  event.waitUntil(
    caches.keys().then(keys =>
      Promise.all(keys.filter(key => key.startsWith('class2c-') && key !== CACHE_NAME).map(key => caches.delete(key)))
    ).then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', event => {
  if (event.request.method !== 'GET' || new URL(event.request.url).origin !== self.location.origin) return;
  event.respondWith(
    caches.match(event.request).then(cached => {
      if (cached) return cached;
      return fetch(event.request).then(response => {
        if (response.ok) {
          const clone = response.clone();
          caches.open(CACHE_NAME).then(cache => cache.put(event.request, clone));
        }
        return response;
      }).catch(() => {
        if (event.request.mode === 'navigate') return caches.match(BASE + 'index.html');
        return Response.error();
      });
    })
  );
});
