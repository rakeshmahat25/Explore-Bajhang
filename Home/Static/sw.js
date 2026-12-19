/**
 * Service Worker for Explore Bajhang
 * Provides offline caching and performance optimization
 */

const CACHE_NAME = 'explore-bajhang-v1';
const STATIC_CACHE = 'static-v1';
const IMAGE_CACHE = 'images-v1';
const API_CACHE = 'api-v1';

// Assets to cache immediately
const PRECACHE_ASSETS = [
    '/',
    '/static/css/style.css',
    '/static/js/scripts.js',
    '/static/images/logo.png',
    '/static/images/bajhang.jpg',
];

// Cache strategies
const CACHE_STRATEGIES = {
    // Cache first for static assets
    static: 'cache-first',
    // Network first for HTML pages
    html: 'network-first',
    // Stale while revalidate for images
    images: 'stale-while-revalidate',
    // Network only for API
    api: 'network-only',
};

self.addEventListener('install', (event) => {
    event.waitUntil(
        caches.open(STATIC_CACHE)
            .then((cache) => {
                console.log('Caching static assets');
                return cache.addAll(PRECACHE_ASSETS);
            })
            .then(() => self.skipWaiting())
    );
});

self.addEventListener('activate', (event) => {
    event.waitUntil(
        caches.keys().then((cacheNames) => {
            return Promise.all(
                cacheNames
                    .filter((name) => name !== STATIC_CACHE && name !== IMAGE_CACHE && name !== API_CACHE)
                    .map((name) => caches.delete(name))
            );
        }).then(() => self.clients.claim())
    );
});

self.addEventListener('fetch', (event) => {
    const { request } = event;
    const url = new URL(request.url);

    // Skip non-GET requests
    if (request.method !== 'GET') {
        return;
    }

    // Skip chrome-extension and other non-http(s) schemes
    if (!url.protocol.startsWith('http')) {
        return;
    }

    // Determine cache strategy based on request
    let strategy = 'network-first';

    if (request.destination === 'image') {
        strategy = 'stale-while-revalidate';
    } else if (request.destination === 'style' || request.destination === 'script' || request.destination === 'font') {
        strategy = 'cache-first';
    } else if (url.pathname.startsWith('/api/') || url.pathname.startsWith('/admin/')) {
        strategy = 'network-only';
    } else if (request.mode === 'navigate' || request.headers.get('accept')?.includes('text/html')) {
        strategy = 'network-first';
    }

    event.respondWith(handleRequest(request, strategy));
});

async function handleRequest(request, strategy) {
    const cacheName = getCacheName(request);

    switch (strategy) {
        case 'cache-first':
            return cacheFirst(request, cacheName);
        case 'network-first':
            return networkFirst(request, cacheName);
        case 'stale-while-revalidate':
            return staleWhileRevalidate(request, cacheName);
        case 'network-only':
            return networkOnly(request);
        default:
            return networkFirst(request, cacheName);
    }
}

function getCacheName(request) {
    if (request.destination === 'image') return IMAGE_CACHE;
    if (request.destination === 'style' || request.destination === 'script' || request.destination === 'font') return STATIC_CACHE;
    return API_CACHE;
}

async function cacheFirst(request, cacheName) {
    const cache = await caches.open(cacheName);
    const cached = await cache.match(request);

    if (cached) {
        return cached;
    }

    try {
        const response = await fetch(request);
        if (response.ok) {
            cache.put(request, response.clone());
        }
        return response;
    } catch (error) {
        return new Response('Offline', { status: 503 });
    }
}

async function networkFirst(request, cacheName) {
    const cache = await caches.open(cacheName);

    try {
        const response = await fetch(request);
        if (response.ok) {
            cache.put(request, response.clone());
        }
        return response;
    } catch (error) {
        const cached = await cache.match(request);
        if (cached) {
            return cached;
        }
        // Return offline page for navigation requests
        if (request.mode === 'navigate') {
            return cache.match('/');
        }
        return new Response('Offline', { status: 503 });
    }
}

async function staleWhileRevalidate(request, cacheName) {
    const cache = await caches.open(cacheName);
    const cached = await cache.match(request);

    const fetchPromise = fetch(request).then((response) => {
        if (response.ok) {
            cache.put(request, response.clone());
        }
        return response;
    }).catch(() => cached);

    return cached || fetchPromise;
}

async function networkOnly(request) {
    try {
        return await fetch(request);
    } catch (error) {
        return new Response('Offline', { status: 503 });
    }
}

// Background sync for form submissions
self.addEventListener('sync', (event) => {
    if (event.tag === 'sync-forms') {
        event.waitUntil(syncForms());
    }
});

async function syncForms() {
    // Implementation for offline form sync
    console.log('Syncing forms...');
}

// Push notifications
self.addEventListener('push', (event) => {
    if (!event.data) return;

    const data = event.data.json();
    const options = {
        body: data.body,
        icon: '/static/images/logo.png',
        badge: '/static/images/logo.png',
        vibrate: [100, 50, 100],
        data: {
            url: data.url || '/'
        },
        actions: [
            { action: 'open', title: 'Open' },
            { action: 'close', title: 'Close' }
        ]
    };

    event.waitUntil(
        self.registration.showNotification(data.title, options)
    );
});

self.addEventListener('notificationclick', (event) => {
    event.notification.close();

    if (event.action === 'open' || !event.action) {
        event.waitUntil(
            clients.openWindow(event.notification.data.url)
        );
    }
});