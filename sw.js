const CACHE_NAME = 'gestion-ankatso-2026-v3';

const PRECACHE_ASSETS = [
  './',
  './index.html',
  './manifest.json',
  './launchericon-192x192.png',
  './launchericon-512x512.png',
  './gestion.jpg',
  './google6de0069661b79218.html',
  './sitemap.xml',
  './robots.txt',
];

const FOOTER_LINK_RE = /<footer\s+class=["']site-footer["'][\s\S]*?<\/footer>/i;

async function sanitizeHtmlResponse(response) {
  const contentType = response.headers.get('content-type') || '';
  if (!contentType.includes('text/html')) {
    return response;
  }

  const html = await response.text();
  if (!FOOTER_LINK_RE.test(html)) {
    return new Response(html, {
      status: response.status,
      statusText: response.statusText,
      headers: response.headers,
    });
  }

  const cleanedHtml = html.replace(FOOTER_LINK_RE, '');
  const headers = new Headers(response.headers);
  headers.delete('content-length');

  return new Response(cleanedHtml, {
    status: response.status,
    statusText: response.statusText,
    headers,
  });
}

async function fetchWithTimeout(request, timeoutMs = 4000) {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), timeoutMs);
  try {
    return await fetch(request, { signal: controller.signal });
  } finally {
    clearTimeout(timer);
  }
}

async function cacheAssetSafely(cache, assetUrl) {
  try {
    const request = new Request(assetUrl, { cache: 'reload' });
    const response = await fetchWithTimeout(request, 8000);
    if (response && response.ok && response.type !== 'opaque') {
      const prepared = await sanitizeHtmlResponse(response);
      await cache.put(request, prepared.clone());
      if (assetUrl === './' || assetUrl === './index.html') {
        await cache.put('./', prepared.clone());
        await cache.put('./index.html', prepared.clone());
      }
    }
  } catch {
    // Asset optionnel absent ou hors ligne : on ignore sans bloquer l'installation
  }
}

self.addEventListener('install', (event) => {
  event.waitUntil(
    caches
      .open(CACHE_NAME)
      .then((cache) =>
        Promise.allSettled(
          PRECACHE_ASSETS.map((assetUrl) => cacheAssetSafely(cache, assetUrl))
        )
      )
      .then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches
      .keys()
      .then((cacheNames) =>
        Promise.all(
          cacheNames
            .filter((name) => name !== CACHE_NAME)
            .map((name) => caches.delete(name))
        )
      )
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', (event) => {
  const { request } = event;

  if (request.method !== 'GET') {
    return;
  }

  const requestUrl = new URL(request.url);
  if (requestUrl.origin !== self.location.origin) {
    return;
  }

  if (requestUrl.pathname.endsWith('/sw.js')) {
    return;
  }

  // Mode 100% hors-ligne (Cache-First) : aucune consommation réseau après mise en cache
  if (request.mode === 'navigate') {
    event.respondWith(
      (async () => {
        const cache = await caches.open(CACHE_NAME);
        const cachedPage =
          (await cache.match(request, { ignoreSearch: true })) ||
          (await cache.match('./index.html')) ||
          (await cache.match('./'));

        if (cachedPage) {
          return sanitizeHtmlResponse(cachedPage);
        }

        try {
          const networkResponse = await fetchWithTimeout(request, 4000);
          if (networkResponse && networkResponse.ok) {
            const prepared = await sanitizeHtmlResponse(networkResponse);
            await cache.put('./', prepared.clone());
            await cache.put('./index.html', prepared.clone());
            return prepared;
          }
          return networkResponse;
        } catch {
          return (
            (await cache.match('./index.html')) ||
            (await cache.match('./')) ||
            Response.error()
          );
        }
      })()
    );
    return;
  }

  event.respondWith(
    (async () => {
      const cache = await caches.open(CACHE_NAME);
      const cachedAsset = await cache.match(request, { ignoreSearch: true });
      if (cachedAsset) {
        return cachedAsset;
      }

      try {
        const networkResponse = await fetchWithTimeout(request, 4000);
        if (networkResponse && networkResponse.ok && networkResponse.type === 'basic') {
          await cache.put(request, networkResponse.clone());
        }
        return networkResponse;
      } catch {
        return Response.error();
      }
    })()
  );
});
