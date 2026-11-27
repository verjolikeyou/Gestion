var CACHE_NAME = 'gestion-ankatso-2026-v5';

var PRECACHE_ASSETS = [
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

var FOOTER_LINK_RE = /<footer\s+class=["']site-footer["'][\s\S]*?<\/footer>/i;

function isHtmlResponse(response) {
  if (!response || !response.headers) {
    return false;
  }
  var contentType = response.headers.get('content-type') || '';
  return contentType.indexOf('text/html') !== -1;
}

function cloneHeadersWithoutLength(headers) {
  if (typeof Headers !== 'function' || !headers) {
    return { 'Content-Type': 'text/html; charset=utf-8' };
  }
  var next = new Headers(headers);
  if (typeof next.delete === 'function') {
    next.delete('content-length');
  }
  return next;
}

function sanitizeHtmlResponse(response) {
  if (!isHtmlResponse(response)) {
    return Promise.resolve(response);
  }

  return response.text().then(function (html) {
    var cleanedHtml = FOOTER_LINK_RE.test(html)
      ? html.replace(FOOTER_LINK_RE, '')
      : html;

    return new Response(cleanedHtml, {
      status: response.status,
      statusText: response.statusText,
      headers: cloneHeadersWithoutLength(response.headers),
    });
  });
}

function fetchWithTimeout(request, timeoutMs) {
  var limit = timeoutMs || 4000;

  if (typeof AbortController === 'function') {
    var controller = new AbortController();
    var timer = setTimeout(function () {
      try {
        controller.abort();
      } catch (e) {
        // Ignorer sur anciens WebViews
      }
    }, limit);

    return fetch(request, { signal: controller.signal })
      .then(function (res) {
        clearTimeout(timer);
        return res;
      })
      .catch(function (err) {
        clearTimeout(timer);
        throw err;
      });
  }

  return Promise.race([
    fetch(request),
    new Promise(function (_, reject) {
      setTimeout(function () {
        reject(new Error('timeout'));
      }, limit);
    }),
  ]);
}

function buildReloadRequest(assetUrl) {
  try {
    return new Request(assetUrl, { cache: 'reload' });
  } catch (e) {
    return assetUrl;
  }
}

function cacheAssetSafely(cache, assetUrl) {
  var req = buildReloadRequest(assetUrl);

  return fetchWithTimeout(req, 8000)
    .then(function (response) {
      if (!response || !response.ok || response.type === 'opaque') {
        return null;
      }
      return sanitizeHtmlResponse(response).then(function (prepared) {
        return cache.put(req, prepared);
      });
    })
    .catch(function () {
      // Asset optionnel absent ou hors ligne : ne jamais bloquer l'installation
      return null;
    });
}

function isNavigationRequest(request) {
  if (request.mode === 'navigate') {
    return true;
  }
  if (request.headers) {
    var accept = request.headers.get('accept') || '';
    if (accept.indexOf('text/html') !== -1) {
      return true;
    }
  }
  return false;
}

self.addEventListener('install', function (event) {
  event.waitUntil(
    caches
      .open(CACHE_NAME)
      .then(function (cache) {
        return Promise.all(
          PRECACHE_ASSETS.map(function (assetUrl) {
            return cacheAssetSafely(cache, assetUrl);
          })
        );
      })
      .then(function () {
        return self.skipWaiting();
      })
  );
});

self.addEventListener('activate', function (event) {
  event.waitUntil(
    caches
      .keys()
      .then(function (cacheNames) {
        return Promise.all(
          cacheNames
            .filter(function (name) {
              return name !== CACHE_NAME;
            })
            .map(function (name) {
              return caches.delete(name);
            })
        );
      })
      .then(function () {
        return self.clients.claim();
      })
  );
});

self.addEventListener('fetch', function (event) {
  var request = event.request;

  if (!request || request.method !== 'GET') {
    return;
  }

  var requestUrl = new URL(request.url);
  if (requestUrl.origin !== self.location.origin) {
    return;
  }

  if (requestUrl.pathname.slice(-6) === '/sw.js') {
    return;
  }

  // Mode 100% hors-ligne (Cache-First) compatible Android 5+ jusqu'aux dernières versions
  if (isNavigationRequest(request)) {
    event.respondWith(
      caches.open(CACHE_NAME).then(function (cache) {
        return cache
          .match(request, { ignoreSearch: true })
          .then(function (matched) {
            return matched || cache.match('./index.html');
          })
          .then(function (matched) {
            return matched || cache.match('./');
          })
          .then(function (cachedPage) {
            if (cachedPage) {
              return sanitizeHtmlResponse(cachedPage);
            }
            return fetchWithTimeout(request, 4000)
              .then(function (networkResponse) {
                if (networkResponse && networkResponse.ok) {
                  return sanitizeHtmlResponse(networkResponse).then(function (prepared) {
                    return Promise.all([
                      cache.put('./', prepared.clone()),
                      cache.put('./index.html', prepared.clone()),
                    ]).then(function () {
                      return prepared;
                    });
                  });
                }
                return networkResponse;
              })
              .catch(function () {
                return cache.match('./index.html').then(function (fallback) {
                  return (
                    fallback ||
                    cache.match('./') ||
                    new Response('Hors ligne', {
                      status: 503,
                      headers: { 'Content-Type': 'text/plain; charset=utf-8' },
                    })
                  );
                });
              });
          });
      })
    );
    return;
  }

  event.respondWith(
    caches.open(CACHE_NAME).then(function (cache) {
      return cache.match(request, { ignoreSearch: true }).then(function (cachedAsset) {
        if (cachedAsset) {
          return cachedAsset;
        }
        return fetchWithTimeout(request, 4000)
          .then(function (networkResponse) {
            if (networkResponse && networkResponse.ok && networkResponse.type === 'basic') {
              cache.put(request, networkResponse.clone());
            }
            return networkResponse;
          })
          .catch(function () {
            return new Response('', { status: 404 });
          });
      });
    })
  );
});
