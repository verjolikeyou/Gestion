# -*- coding: utf-8 -*-
"""
VerjoResultAccess - Flask Android / PC
Version : Résultat non disponible (avec intégration Google Search Console)

Installation :
python -m pip install flask

Lancement :
python main.py

PC : http://127.0.0.1:5000
Android : http://IP_DU_PC:5000
"""

from pathlib import Path

from flask import Flask, Response, request, render_template_string, send_from_directory

app = Flask(__name__)
app.config["SECRET_KEY"] = "verjo-result-access-local-2026"

BASE_DIR = Path(__file__).resolve().parent

SITE_URL = "https://verjolikeyou.github.io/Gestion/"
GOOGLE_VERIFICATION_FILE = "google6de0069661b79218.html"
GOOGLE_VERIFICATION_TOKEN = "google6de0069661b79218"
GOOGLE_VERIFICATION_CONTENT = "google-site-verification: google6de0069661b79218.html"

SITEMAP_XML = f'''<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url>
    <loc>{SITE_URL}</loc>
    <lastmod>2026-11-27</lastmod>
    <changefreq>daily</changefreq>
    <priority>1.0</priority>
  </url>
</urlset>
'''

MANIFEST_JSON_FALLBACK = r'''{
  "id": "/Gestion/",
  "name": "Résultat Gestion Ankatso 2026",
  "short_name": "Gestion",
  "description": "Résultat test d'accès en Gestion en 2026 — Ankatso.",
  "lang": "fr",
  "dir": "ltr",
  "start_url": "/Gestion/",
  "scope": "/Gestion/",
  "display": "standalone",
  "orientation": "any",
  "background_color": "#053c29",
  "theme_color": "#c8ac58",
  "icons": [
    {
      "src": "launchericon-192x192.png",
      "sizes": "192x192",
      "type": "image/png",
      "purpose": "any"
    },
    {
      "src": "launchericon-512x512.png",
      "sizes": "512x512",
      "type": "image/png",
      "purpose": "any"
    },
    {
      "src": "launchericon-512x512.png",
      "sizes": "512x512",
      "type": "image/png",
      "purpose": "maskable"
    }
  ]
}
'''

SW_JS_FALLBACK = r'''const CACHE_NAME = 'gestion-ankatso-2026-v3';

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
'''


PAGE = r'''<!doctype html>
<html lang="fr">

<head>
    <meta charset="utf-8">
    <meta name="viewport"
          content="width=device-width, initial-scale=1, viewport-fit=cover">

    <meta name="theme-color" content="#053c29">
    <meta name="mobile-web-app-capable" content="yes">
    <meta name="apple-mobile-web-app-capable" content="yes">
    <meta name="apple-mobile-web-app-status-bar-style" content="default">
    <meta name="apple-mobile-web-app-title" content="Gestion">
    <meta name="description"
          content="Consultation des résultats du test d'accès en 1ère année Gestion Ankatso — Session 2026.">
    <meta name="robots" content="index, follow">
    <meta name="google-site-verification" content="{{ google_verification_token }}">

    <link rel="canonical" href="{{ site_url }}">
    <link rel="manifest" href="./manifest.json">
    <link rel="icon" type="image/png" sizes="192x192" href="./launchericon-192x192.png">
    <link rel="apple-touch-icon" href="./launchericon-192x192.png">

    <meta property="og:type" content="website">
    <meta property="og:title" content="Résultat test d'accès en Gestion Ankatso en 2026">
    <meta property="og:description"
          content="Portail officiel de consultation des résultats du test d'accès en Gestion Ankatso (Session 2026).">
    <meta property="og:url" content="{{ site_url }}">

    <title>Résultat test d'accès en Gestion Ankatso en 2026</title>

    <style>

        :root {
            color-scheme: light;
            --blue: #2563eb;
            --blue2: #1d4ed8;
            --ink: #0f172a;
            --muted: #475569;
        }

        * {
            box-sizing: border-box;
        }

        html {
            min-height: 100%;
            width: 100%;
            overflow-x: hidden;
        }

        body {
            margin: 0;
            padding: clamp(10px, 2.5vw, 22px);
            padding-bottom: max(18px, env(safe-area-inset-bottom));
            width: 100%;
            min-height: 100vh;
            overflow-x: hidden;
            background: #f8fafc;
            color: var(--ink);
            font-family: Arial, Helvetica, sans-serif;
        }

        .page {
            width: 100%;
            max-width: 1200px;
            margin: 0 auto;
        }

        /* BOUTON AGRANDIR */

        .topbar {
            display: flex;
            justify-content: flex-end;
            align-items: center;
            min-height: 30px;
            margin-bottom: 7px;
        }

        .expand {
            display: inline-flex;
            align-items: center;
            justify-content: center;
            min-width: 38px;
            min-height: 34px;
            padding: 4px 10px;
            border: 1px solid #cbd5e1;
            border-radius: 7px;
            background: #e2e8f0;
            color: #1e293b;
            font-size: 20px;
            cursor: pointer;
        }

        /* EN-TETE */

        .header {
            display: flex;
            align-items: center;
            gap: 12px;
            width: 100%;
            min-width: 0;
            padding: clamp(12px, 2.5vw, 22px);
            border-radius: 10px;
            background: linear-gradient(
                100deg,
                var(--blue),
                var(--blue2)
            );
            color: white;
        }

        .header h1 {
            flex: 1;
            min-width: 0;
            margin: 0;
            font-size: clamp(17px, 2.4vw, 25px);
            line-height: 1.3;
            overflow-wrap: anywhere;
        }

        .logo {
            width: clamp(48px, 10vw, 100px);
            height: clamp(42px, 8vw, 80px);
            flex: 0 0 auto;
            object-fit: contain;
            border: 1px solid #cbd5e1;
            border-radius: 6px;
            background: white;
        }

        /* PRESENTATION */

        .intro {
            margin-top: 14px;
            padding: clamp(12px, 2.5vw, 20px);
            border: 1px solid #cbd5e1;
            border-radius: 9px;
            background: white;
            overflow-wrap: anywhere;
        }

        .session {
            display: inline-block;
            padding: 4px 8px;
            background: #1e293b;
            color: white;
            font-weight: bold;
            font-size: 14px;
        }

        .intro h2 {
            margin: 12px 0 6px;
            font-size: clamp(18px, 2.2vw, 23px);
            line-height: 1.3;
        }

        .intro p {
            margin: 0 0 10px;
            color: var(--muted);
            line-height: 1.5;
        }

        .intro h3 {
            margin: 8px 0 4px;
            font-size: 16px;
        }

        .intro ul {
            margin: 4px 0 0;
            padding-left: 22px;
            line-height: 1.5;
        }

        .intro li strong {
            color: var(--blue);
        }

        /* FORMULAIRE */

        .search-form {
            display: grid;
            grid-template-columns:
                minmax(160px, 1fr)
                minmax(180px, 2fr)
                minmax(180px, 2fr);

            gap: 10px;
            margin-top: 16px;
        }

        .field {
            min-width: 0;
            display: flex;
            flex-direction: column;
            gap: 5px;
        }

        .field label {
            font-weight: 600;
            font-size: 14px;
            color: #334155;
        }

        input, select {
            width: 100%;
            min-width: 0;
            min-height: 48px;
            padding: 10px 12px;
            border: 1px solid #cbd5e1;
            border-radius: 7px;
            background: white;
            color: #111827;
            font: inherit;
            font-size: 16px;
        }

        input:focus, select:focus {
            outline: 3px solid #bfdbfe;
            border-color: var(--blue);
        }

        .matricule {
            grid-column: 1 / -1;
        }

        .submit {
            grid-column: 1 / -1;
            width: 100%;
            min-height: 52px;
            border: 0;
            border-radius: 7px;
            background: #dc2626;
            color: white;
            font-size: clamp(17px, 2vw, 21px);
            font-weight: bold;
            cursor: pointer;
        }

        .submit:active {
            background: #991b1b;
            transform: translateY(1px);
        }

        /* ZONE CENTRALE : STYLE LISTWIDGET */

        .results {
            margin-top: 18px;
            padding: clamp(12px, 3vw, 24px);

            width: 100%;
            min-height: clamp(250px, 38vh, 380px);

            display: flex;
            align-items: center;
            justify-content: center;
            text-align: center;

            border: 2px solid #334155;
            border-radius: 12px;

            background: linear-gradient(
                145deg,
                #f1f5f9,
                #dbeafe
            );

            overflow: hidden;
        }

        /* CARTE DU MESSAGE */

        .unavailable-card {
            width: 100%;
            max-width: 700px;

            margin: auto;
            padding: clamp(20px, 4vw, 36px);

            border: 1px solid #dbeafe;
            border-radius: 18px;

            background: rgba(255, 255, 255, 0.97);

            box-shadow:
                0 12px 30px rgba(30, 64, 175, 0.12);
        }

        .notice-symbol {
            width: 62px;
            height: 62px;

            margin: 0 auto 15px;

            display: flex;
            align-items: center;
            justify-content: center;

            border-radius: 50%;

            background: #eff6ff;
            border: 2px solid #bfdbfe;

            color: #2563eb;

            font-family: Georgia, serif;
            font-size: 34px;
            font-weight: bold;
        }

        .notice-kicker {
            margin: 0 0 12px;

            color: #64748b;

            font-size: clamp(11px, 2vw, 13px);
            font-weight: 800;
            letter-spacing: 0.22em;
            text-transform: uppercase;
        }

        /* ECRITURE PRINCIPALE */

        .notice-title {
            margin: 0;

            color: #172554;

            font-family: Georgia, "Times New Roman", serif;

            font-size: clamp(25px, 5vw, 43px);

            font-weight: 700;
            line-height: 1.2;

            letter-spacing: 0.01em;

            overflow-wrap: anywhere;
        }

        .notice-title span {
            display: block;

            color: #2563eb;

            font-style: italic;
        }

        .notice-line {
            width: 80px;
            height: 4px;

            margin: 20px auto;

            border-radius: 10px;

            background: linear-gradient(
                90deg,
                #93c5fd,
                #2563eb
            );
        }

        .notice-message {
            max-width: 530px;

            margin: 0 auto;

            color: #475569;

            font-size: clamp(14px, 2.2vw, 17px);
            line-height: 1.7;

            overflow-wrap: anywhere;
        }

        .notice-foot {
            margin: 20px 0 0;

            color: #94a3b8;

            font-size: 11px;
            font-weight: 700;
            letter-spacing: 0.12em;

            text-transform: uppercase;
        }

        .site-footer {
            margin-top: 16px;
            padding: 10px 4px 4px;
            text-align: center;
            color: var(--muted);
            font-size: 13px;
        }

        .site-footer a {
            color: var(--blue);
            font-weight: 600;
            text-decoration: none;
        }

        .site-footer a:hover {
            text-decoration: underline;
        }

        /* RESPONSIVE ANDROID */

        @media (max-width: 650px) {

            body {
                padding: 10px;
                padding-bottom: max(
                    16px,
                    env(safe-area-inset-bottom)
                );
            }

            .header {
                gap: 8px;
                padding: 12px;
            }

            .header h1 {
                font-size: clamp(16px, 4.5vw, 20px);
            }

            .search-form {
                grid-template-columns: minmax(0, 1fr);
                gap: 9px;
            }

            .field,
            .matricule,
            .submit {
                grid-column: 1;
            }

            .field label {
                font-size: 14px;
            }

            input, select {
                min-height: 50px;
                font-size: 16px;
            }

            .intro {
                margin-top: 10px;
                padding: 13px;
            }

            .intro h2 {
                font-size: 19px;
            }

            .results {
                margin-top: 12px;
                padding: 10px;
                min-height: 260px;
            }

            .unavailable-card {
                padding: 20px 14px;
            }

            .notice-symbol {
                width: 50px;
                height: 50px;
                font-size: 27px;
                margin-bottom: 12px;
            }

            .notice-line {
                margin: 15px auto;
            }
        }

        @media (min-width: 651px) and (max-width: 850px) {

            .search-form {
                grid-template-columns:
                    minmax(0, 1fr)
                    minmax(0, 2fr);
            }

            .field:nth-child(3) {
                grid-column: 1 / -1;
            }
        }

    </style>

    <script>

        function toggleFullscreen() {

            if (!document.fullscreenElement) {

                document.documentElement
                    .requestFullscreen?.()
                    .catch(() => {});

            } else {

                document.exitFullscreen?.();

            }
        }

        if (
            "serviceWorker" in navigator &&
            (location.protocol === "https:" ||
             location.hostname === "localhost" ||
             location.hostname === "127.0.0.1")
        ) {
            window.addEventListener("load", () => {
                navigator.serviceWorker
                    .register("./sw.js", { scope: "./" })
                    .catch(() => {});
            });
        }

    </script>

</head>

<body>

<div class="page">

    <!-- AGRANDISSEMENT PC -->

    <div class="topbar">

        <button
            class="expand"
            type="button"
            onclick="toggleFullscreen()"
            aria-label="Agrandir ou restaurer"
            title="Agrandir / restaurer">

            ⛶

        </button>

    </div>


    <!-- EN-TETE -->

    <header class="header">

        <h1>
            Résultat test d'accès en Gestion Ankatso en 2026
        </h1>

        {% if logo_exists %}

        <img
            class="logo"
            src="{{ url_for('logo') }}"
            alt="Logo Gestion">

        {% endif %}

    </header>


    <!-- PRESENTATION -->

    <section class="intro">

        <span class="session">
            SESSION 2026
        </span>

        <h2>
            Test d'Accès en 1ère Année — Gestion
        </h2>

        <p>
            L'épreuve d'accès en première année de gestion
            vise à évaluer les acquis fondamentaux et les
            capacités d'analyse des candidats à travers
            deux épreuves d'évaluation.
        </p>

        <h3>
            Matières évaluées :
        </h3>

        <ul>

            <li>
                <strong>Culture Générale :</strong>
                Évaluation de la réflexion globale,
                de la logique et de l'ouverture sur le monde.
            </li>

            <li>
                <strong>Connaissances sur l'Entreprise :</strong>
                Évaluation des notions de base sur le
                fonctionnement et le monde des affaires.
            </li>

        </ul>

    </section>


    <!-- FORMULAIRE CONSERVE -->

    <form
        class="search-form"
        method="post"
        action="{{ request.path }}">

        <div class="field">

            <label for="centre">
                Centre
            </label>

            <select id="centre" name="centre">

                <option
                    value="Sélectionner le centre"
                    {% if centre == 'Sélectionner le centre' %}
                    selected
                    {% endif %}>

                    Sélectionner le centre

                </option>

                <option
                    value="Ankatso"
                    {% if centre == 'Ankatso' %}
                    selected
                    {% endif %}>

                    Ankatso

                </option>

            </select>

        </div>


        <div class="field">

            <label for="nom">
                Nom (mot-clé)
            </label>

            <input
                id="nom"
                name="nom"
                type="search"
                placeholder="Votre nom (ou mot-clé)"
                value="{{ nom }}"
                autocomplete="off">

        </div>


        <div class="field">

            <label for="prenom">
                Prénom (mot-clé)
            </label>

            <input
                id="prenom"
                name="prenom"
                type="search"
                placeholder="Votre prénom (ou mot-clé)"
                value="{{ prenom }}"
                autocomplete="off">

        </div>


        <div class="field matricule">

            <label for="matricule">
                Numéro matricule
            </label>

            <input
                id="matricule"
                name="matricule"
                type="search"
                placeholder="Ex : 278.g.tnr.30 (optionnel)"
                value="{{ matricule }}"
                autocomplete="off">

        </div>


        <button class="submit" type="submit">

            Valider la recherche

        </button>

    </form>


    <!-- PANNEAU CENTRAL TYPE QLISTWIDGET -->

    <section
        class="results"
        aria-live="polite"
        aria-label="Disponibilité des résultats">

        <div class="unavailable-card" role="status">

            <div class="notice-symbol" aria-hidden="true">
                i
            </div>

            <p class="notice-kicker">

                INFORMATION OFFICIELLE

            </p>

            <h2 class="notice-title">

                Résultat

                <span>
                    non disponible
                </span>

            </h2>

            <div class="notice-line"></div>

            <p class="notice-message">

                Les résultats ne sont pas encore disponibles
                à la consultation.

                Merci de revenir ultérieurement pour obtenir
                les informations mises à jour.

            </p>

            <p class="notice-foot">

                SESSION 2026 · GESTION · ANKATSO

            </p>

        </div>

    </section>

</div>

</body>
</html>
'''


# ROUTE DU LOGO
@app.route("/logo")
@app.route("/Gestion/logo")
@app.route("/gestion.jpg")
@app.route("/Gestion/gestion.jpg")
def logo():

    return send_from_directory(
        str(BASE_DIR),
        "gestion.jpg"
    )


# ICONES PWA (PNG CONSERVES)
@app.route("/launchericon-192x192.png")
@app.route("/Gestion/launchericon-192x192.png")
def launcher_icon_192():

    return send_from_directory(
        str(BASE_DIR),
        "launchericon-192x192.png",
        mimetype="image/png"
    )


@app.route("/launchericon-512x512.png")
@app.route("/Gestion/launchericon-512x512.png")
def launcher_icon_512():

    return send_from_directory(
        str(BASE_DIR),
        "launchericon-512x512.png",
        mimetype="image/png"
    )


# MANIFEST PWA
@app.route("/manifest.json")
@app.route("/Gestion/manifest.json")
def manifest():

    manifest_path = BASE_DIR / "manifest.json"

    if manifest_path.is_file():
        return send_from_directory(
            str(BASE_DIR),
            "manifest.json",
            mimetype="application/manifest+json; charset=utf-8"
        )

    return Response(
        MANIFEST_JSON_FALLBACK,
        mimetype="application/manifest+json; charset=utf-8"
    )


# SERVICE WORKER
@app.route("/sw.js")
@app.route("/Gestion/sw.js")
def service_worker():

    sw_path = BASE_DIR / "sw.js"

    if sw_path.is_file():
        return send_from_directory(
            str(BASE_DIR),
            "sw.js",
            mimetype="application/javascript; charset=utf-8"
        )

    return Response(
        SW_JS_FALLBACK,
        mimetype="application/javascript; charset=utf-8"
    )


# VERIFICATION GOOGLE SEARCH CONSOLE (FICHIER HTML)
@app.route(f"/{GOOGLE_VERIFICATION_FILE}")
@app.route(f"/Gestion/{GOOGLE_VERIFICATION_FILE}")
@app.route(f"/Tanjona/{GOOGLE_VERIFICATION_FILE}")
def google_verification():

    verification_path = BASE_DIR / GOOGLE_VERIFICATION_FILE

    if verification_path.is_file():
        return send_from_directory(
            str(BASE_DIR),
            GOOGLE_VERIFICATION_FILE,
            mimetype="text/html; charset=utf-8"
        )

    return Response(
        GOOGLE_VERIFICATION_CONTENT,
        mimetype="text/html; charset=utf-8"
    )


# SITEMAP XML
@app.route("/sitemap.xml")
@app.route("/Gestion/sitemap.xml")
@app.route("/Tanjona/sitemap.xml")
def sitemap():

    sitemap_path = BASE_DIR / "sitemap.xml"

    if sitemap_path.is_file():
        return send_from_directory(
            str(BASE_DIR),
            "sitemap.xml",
            mimetype="application/xml; charset=utf-8"
        )

    return Response(
        SITEMAP_XML,
        mimetype="application/xml; charset=utf-8"
    )


# ROBOTS.TXT
@app.route("/robots.txt")
@app.route("/Gestion/robots.txt")
def robots():

    robots_txt = (
        "User-agent: *\n"
        "Allow: /\n"
        f"Sitemap: {SITE_URL}sitemap.xml\n"
    )

    return Response(
        robots_txt,
        mimetype="text/plain; charset=utf-8"
    )


# PAGE PRINCIPALE
@app.route("/", methods=["GET", "POST"])
@app.route("/Gestion", methods=["GET", "POST"])
@app.route("/Gestion/", methods=["GET", "POST"])
def index():

    # Conservation des champs du formulaire.
    # Aucune donnée d'étudiant n'est chargée.

    centre = request.form.get(
        "centre",
        "Sélectionner le centre"
    ).strip()

    nom = request.form.get(
        "nom",
        ""
    ).strip()

    prenom = request.form.get(
        "prenom",
        ""
    ).strip()

    matricule = request.form.get(
        "matricule",
        ""
    ).strip()

    return render_template_string(

        PAGE,

        logo_exists=(
            BASE_DIR / "gestion.jpg"
        ).is_file(),

        site_url=SITE_URL,
        google_verification_token=GOOGLE_VERIFICATION_TOKEN,
        centre=centre,
        nom=nom,
        prenom=prenom,
        matricule=matricule

    )


# DEMARRAGE DU SERVEUR
if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=False
    )
