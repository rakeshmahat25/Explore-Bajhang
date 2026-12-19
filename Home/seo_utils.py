"""
SEO Utilities for Explore Bajhang - Phase 6
Technical SEO, structured data, sitemaps, social meta tags
"""
import json
from django.utils.html import strip_tags
from django.utils.text import Truncator
from django.conf import settings
from django.urls import reverse
from django.contrib.sitemaps import Sitemap

# ping_google moved in Django 4.0+
try:
    from django.contrib.sitemaps import ping_google
except ImportError:
    def ping_google(sitemap_url=None, ping_url="https://www.google.com/ping"):
        """Ping Google sitemap - fallback for Django 4.0+"""
        import urllib.request
        import urllib.parse
        params = {'sitemap': sitemap_url} if sitemap_url else {}
        url = ping_url + '?' + urllib.parse.urlencode(params)
        try:
            urllib.request.urlopen(url, timeout=10)
            return True, "Google pinged successfully"
        except Exception as e:
            return False, str(e)


def truncate_text(text, max_length=160):
    """Truncate text to max length, preserving word boundaries."""
    if not text:
        return ""
    return Truncator(strip_tags(text)).chars(max_length)


def get_base_url(request=None):
    """Get base URL for absolute URLs."""
    if request:
        return request.build_absolute_uri('/')[:-1]
    return getattr(settings, 'SITE_URL', 'https://explorebajhang.com')


# ─── Structured Data Generators ───

def generate_organization_schema(request=None):
    """Generate Organization schema for the website."""
    base_url = get_base_url(request)
    return {
        "@context": "https://schema.org",
        "@type": "TravelAgency",
        "name": "Explore Bajhang",
        "alternateName": "Explore Far West Nepal",
        "description": "Discover the hidden beauty of Bajhang, Nepal. Explore breathtaking landscapes, rich cultural heritage, adventure destinations, and local experiences in Far West Nepal.",
        "url": base_url,
        "logo": f"{base_url}/static/images/logo.png",
        "image": f"{base_url}/static/images/logo.png",
        "sameAs": [
            "https://www.facebook.com/letsexplorebajhang",
            "https://www.instagram.com/letsexplorebajhang",
            "https://www.youtube.com/@explorebajhang",
            "https://www.tiktok.com/@letsexplorebajhang"
        ],
        "address": {
            "@type": "PostalAddress",
            "addressLocality": "Chainpur",
            "addressRegion": "Bajhang",
            "addressCountry": "NP",
            "postalCode": "10600"
        },
        "contactPoint": {
            "@type": "ContactPoint",
            "telephone": "+977-97-XXX-XXXX",
            "contactType": "customer service",
            "availableLanguage": ["English", "Nepali", "Hindi"],
            "hoursAvailable": "Mo-Su 09:00-18:00"
        },
        "priceRange": "$$",
        "currenciesAccepted": "NPR, USD",
        "paymentAccepted": "Cash, Credit Card, Bank Transfer, Online",
        "areaServed": {
            "@type": "GeoCircle",
            "geoMidpoint": {
                "@type": "GeoCoordinates",
                "latitude": 29.55,
                "longitude": 81.20
            },
            "geoRadius": "150000"
        }
    }


def generate_breadcrumb_schema(breadcrumbs, request=None):
    """
    Generate BreadcrumbList schema.
    breadcrumbs: list of dicts with 'name' and 'url' keys
    """
    base_url = get_base_url(request)
    items = []
    for i, crumb in enumerate(breadcrumbs, 1):
        url = crumb['url']
        if not url.startswith('http'):
            url = f"{base_url}{url}"
        items.append({
            "@type": "ListItem",
            "position": i,
            "name": crumb['name'],
            "item": url
        })
    return {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": items
    }


def generate_tourist_attraction_schema(obj, request=None):
    """Generate TouristAttraction schema for destinations, hidden gems, etc."""
    base_url = get_base_url(request)
    
    schema = {
        "@context": "https://schema.org",
        "@type": "TouristAttraction",
        "name": obj.title if hasattr(obj, 'title') else obj.name,
        "description": truncate_text(obj.short_description if hasattr(obj, 'short_description') else obj.description),
        "image": f"{base_url}{obj.hero_image.url}" if hasattr(obj, 'hero_image') and obj.hero_image else f"{base_url}/static/images/logo.png",
    }
    
    # Address
    location = obj.location if hasattr(obj, 'location') else (obj.district if hasattr(obj, 'district') else 'Bajhang')
    schema["address"] = {
        "@type": "PostalAddress",
        "addressLocality": location,
        "addressRegion": "Sudurpashchim",
        "addressCountry": "NP"
    }
    
    # Geo coordinates
    if hasattr(obj, 'latitude') and hasattr(obj, 'longitude') and obj.latitude and obj.longitude:
        schema["geo"] = {
            "@type": "GeoCoordinates",
            "latitude": float(obj.latitude),
            "longitude": float(obj.longitude)
        }
    
    # URL
    if hasattr(obj, 'slug'):
        if hasattr(obj, '_meta') and obj._meta.model_name == 'destination':
            schema["url"] = f"{base_url}/destination/{obj.slug}/"
        elif hasattr(obj, '_meta') and obj._meta.model_name == 'hiddengem':
            schema["url"] = f"{base_url}/gem/{obj.slug}/"
        elif hasattr(obj, '_meta') and obj._meta.model_name == 'castecommunity':
            schema["url"] = f"{base_url}/community/{obj.slug}/"
        elif hasattr(obj, '_meta') and obj._meta.model_name == 'festival':
            schema["url"] = f"{base_url}/festival/{obj.slug}/"
        elif hasattr(obj, '_meta') and obj._meta.model_name == 'itinerary':
            schema["url"] = f"{base_url}/itinerary/{obj.slug}/"
    
    return schema


def generate_festival_schema(festival, request=None):
    """Generate Festival/Event schema for festivals."""
    base_url = get_base_url(request)
    
    start_date = f"2026-{festival.start_month:02d}-{festival.start_day:02d}"
    if festival.end_month and festival.end_day:
        end_date = f"2026-{festival.end_month:02d}-{festival.end_day:02d}"
    else:
        end_date = start_date
    
    return {
        "@context": "https://schema.org",
        "@type": "Festival",
        "name": festival.name,
        "description": truncate_text(festival.short_description),
        "image": f"{base_url}{festival.image.url}" if festival.image else f"{base_url}/static/images/logo.png",
        "startDate": start_date,
        "endDate": end_date,
        "location": {
            "@type": "Place",
            "name": festival.location,
            "address": {
                "@type": "PostalAddress",
                "addressLocality": festival.location,
                "addressRegion": festival.districts or "Sudurpashchim",
                "addressCountry": "NP"
            }
        } if festival.location else None,
        "eventStatus": "https://schema.org/EventScheduled" if festival.is_recurring else "https://schema.org/EventCancelled",
        "offers": {
            "@type": "Offer",
            "price": "0",
            "priceCurrency": "NPR",
            "availability": "https://schema.org/InStock"
        },
        "url": f"{base_url}/festival/{festival.slug}/"
    }


def generate_itinerary_schema(itinerary, request=None):
    """Generate TouristTrip schema for itineraries."""
    base_url = get_base_url(request)
    
    trip_segments = []
    for day in itinerary.day_by_day:
        trip_segments.append({
            "@type": "TouristTripSegment",
            "dayNumber": day.get('day', 1),
            "name": day.get('title', f"Day {day.get('day', 1)}"),
            "description": day.get('description', ''),
            "distance": f"{day.get('distance_km', 0)} km",
            "elevationGain": f"{day.get('altitude_gain', 0)} m",
            "overnightStay": day.get('overnight', '')
        })
    
    return {
        "@context": "https://schema.org",
        "@type": "TouristTrip",
        "name": itinerary.title,
        "description": truncate_text(itinerary.overview),
        "image": f"{base_url}{itinerary.hero_image.url}" if itinerary.hero_image else f"{base_url}/static/images/logo.png",
        "itinerary": trip_segments,
        "duration": f"P{itinerary.duration_days}D",
        "offers": {
            "@type": "Offer",
            "price": itinerary.price_estimate or "Contact for pricing",
            "priceCurrency": "NPR",
            "availability": "https://schema.org/InStock"
        },
        "url": f"{base_url}/itinerary/{itinerary.slug}/"
    }


def generate_article_schema(blog, request=None):
    """Generate Article schema for blog posts."""
    base_url = get_base_url(request)
    
    return {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": blog.title,
        "description": truncate_text(blog.short_description),
        "image": f"{base_url}{blog.featured_image.url}" if blog.featured_image else f"{base_url}/static/images/logo.png",
        "datePublished": blog.published_at.isoformat() if blog.published_at else None,
        "dateModified": blog.updated_at.isoformat() if blog.updated_at else None,
        "author": {
            "@type": "Person",
            "name": blog.author.get_full_name() if blog.author else "Explore Bajhang Team"
        },
        "publisher": {
            "@type": "Organization",
            "name": "Explore Bajhang",
            "logo": {
                "@type": "ImageObject",
                "url": f"{base_url}/static/images/logo.png"
            }
        },
        "mainEntityOfPage": {
            "@type": "WebPage",
            "@id": f"{base_url}/blog/{blog.slug}/"
        },
        "url": f"{base_url}/blog/{blog.slug}/"
    }


def generate_webpage_schema(page_title, page_description, page_url, request=None):
    """Generate generic WebPage schema."""
    base_url = get_base_url(request)
    
    return {
        "@context": "https://schema.org",
        "@type": "WebPage",
        "name": page_title,
        "description": truncate_text(page_description),
        "url": f"{base_url}{page_url}",
        "isPartOf": {
            "@type": "WebSite",
            "name": "Explore Bajhang",
            "url": base_url
        }
    }


def render_json_ld(schema_dict):
    """Render schema dict as JSON-LD script tag."""
    from django.utils.safestring import mark_safe
    return mark_safe(f'<script type="application/ld+json">\n{json.dumps(schema_dict, indent=2, ensure_ascii=False)}\n</script>')


# ─── Social Media Meta Tags ───

def generate_open_graph_tags(obj, request=None, custom_tags=None):
    """Generate Open Graph meta tags for any content object."""
    base_url = get_base_url(request)
    
    tags = {
        'og:type': 'website',
        'og:url': custom_tags.get('url') if custom_tags and custom_tags.get('url') else f"{base_url}{request.path if request else ''}",
        'og:title': custom_tags.get('title') if custom_tags else (obj.title if hasattr(obj, 'title') else 'Explore Bajhang'),
        'og:description': custom_tags.get('description') if custom_tags else truncate_text(obj.short_description if hasattr(obj, 'short_description') else obj.description if hasattr(obj, 'description') else 'Discover the hidden beauty of Bajhang, Nepal'),
        'og:image': custom_tags.get('image') if custom_tags and custom_tags.get('image') else (f"{base_url}{obj.hero_image.url}" if hasattr(obj, 'hero_image') and obj.hero_image else f"{base_url}/static/images/logo.png"),
        'og:site_name': 'Explore Bajhang',
        'og:locale': 'en_US',
    }
    
    # Add article-specific tags for blog posts
    if hasattr(obj, '_meta') and obj._meta.model_name == 'blog':
        tags['og:type'] = 'article'
        tags['article:published_time'] = obj.published_at.isoformat() if obj.published_at else ''
        tags['article:modified_time'] = obj.updated_at.isoformat() if obj.updated_at else ''
        tags['article:author'] = obj.author.get_full_name() if obj.author else 'Explore Bajhang Team'
        if obj.category:
            tags['article:section'] = obj.category.name
        if obj.tags.exists():
            tags['article:tag'] = ', '.join([t.name for t in obj.tags.all()])
    
    return tags


def generate_twitter_card_tags(obj, request=None, custom_tags=None):
    """Generate Twitter Card meta tags."""
    base_url = get_base_url(request)
    
    tags = {
        'twitter:card': 'summary_large_image',
        'twitter:url': custom_tags.get('url') if custom_tags and custom_tags.get('url') else f"{base_url}{request.path if request else ''}",
        'twitter:title': custom_tags.get('title') if custom_tags else (obj.title if hasattr(obj, 'title') else 'Explore Bajhang'),
        'twitter:description': custom_tags.get('description') if custom_tags else truncate_text(obj.short_description if hasattr(obj, 'short_description') else obj.description if hasattr(obj, 'description') else 'Discover the hidden beauty of Bajhang, Nepal'),
        'twitter:image': custom_tags.get('image') if custom_tags and custom_tags.get('image') else (f"{base_url}{obj.hero_image.url}" if hasattr(obj, 'hero_image') and obj.hero_image else f"{base_url}/static/images/logo.png"),
        'twitter:site': '@explorebajhang',
        'twitter:creator': '@explorebajhang',
    }
    return tags


def render_meta_tags(tags_dict):
    """Render meta tags dictionary as HTML meta tags."""
    from django.utils.safestring import mark_safe
    html = []
    for name, content in tags_dict.items():
        if content:
            if name.startswith('og:') or name.startswith('twitter:') or name.startswith('article:'):
                html.append(f'<meta property="{name}" content="{content}">')
            else:
                html.append(f'<meta name="{name}" content="{content}">')
    return mark_safe('\n'.join(html))


# ─── Sitemap Utilities ───

def ping_search_engines(sitemap_url=None):
    """Ping search engines about sitemap updates."""
    sitemap_url = sitemap_url or f"{getattr(settings, 'SITE_URL', 'https://explorebajhang.com')}/sitemap.xml"
    try:
        ping_google(sitemap_url)
        return True, "Google pinged successfully"
    except Exception as e:
        return False, str(e)


def generate_robots_txt(request=None):
    """Generate robots.txt content."""
    base_url = get_base_url(request)
    sitemap_url = f"{base_url}/sitemap.xml"
    
    return f"""User-agent: *
Allow: /

# Sitemaps
Sitemap: {sitemap_url}

# Disallow admin and private areas
Disallow: /admin/
Disallow: /accounts/
Disallow: /api/
Disallow: /search/
Disallow: /media/
Disallow: /static/
Disallow: /*?*

# Crawl-delay for polite crawling
Crawl-delay: 10

# Host
Host: {base_url.replace('https://', '').replace('http://', '')}
"""


# ─── Canonical URL Helpers ───

def get_canonical_url(request, custom_path=None):
    """Generate canonical URL for current page."""
    base_url = get_base_url(request)
    path = custom_path or request.path
    return f"{base_url}{path}"


def generate_hreflang_tags(request, languages=None):
    """Generate hreflang tags for multilingual support."""
    base_url = get_base_url(request)
    languages = languages or ['en', 'ne']
    
    tags = []
    for lang in languages:
        tags.append(f'<link rel="alternate" hreflang="{lang}" href="{base_url}/{lang}{request.path}">')
    
    # x-default
    tags.append(f'<link rel="alternate" hreflang="x-default" href="{base_url}{request.path}">')
    
    return '\n'.join(tags)


# ─── Performance & Core Web Vitals ───

def generate_preload_hints(request):
    """Generate preload hints for critical resources."""
    base_url = get_base_url(request)
    hints = [
        f'<link rel="preload" href="{base_url}/static/css/style.css" as="style">',
        f'<link rel="preload" href="{base_url}/static/js/scripts.js" as="script">',
        f'<link rel="preload" href="https://fonts.gstatic.com/s/inter/v18/UcCO3FwrK3iLTeHuS_fvQtMwCp50KnMw2boKoduKmMEVuLyfAZ9hiJ-Ek-_EeA.woff2" as="font" type="font/woff2" crossorigin>',
        f'<link rel="preload" href="https://fonts.gstatic.com/s/playfairdisplay/v30/nuFvD-vYSZviVYUb_rj3ij__anPXJzDwcbmjWBN2PKdFvUDXbtY.woff2" as="font" type="font/woff2" crossorigin>',
    ]
    return '\n'.join(hints)


def generate_dns_prefetch_tags():
    """Generate DNS prefetch tags for external domains."""
    domains = [
        'https://fonts.googleapis.com',
        'https://fonts.gstatic.com',
        'https://cdn.jsdelivr.net',
        'https://cdnjs.cloudflare.com',
        'https://pagead2.googlesyndication.com',
        'https://www.googletagmanager.com',
        'https://www.google-analytics.com',
        'https://www.facebook.com',
        'https://connect.facebook.net',
        'https://platform.twitter.com',
    ]
    return '\n'.join([f'<link rel="dns-prefetch" href="{domain}">' for domain in domains])


# ─── Content Optimization ───

def optimize_image_alt_text(obj, field_name='hero_image'):
    """Generate optimized alt text for images."""
    if hasattr(obj, field_name) and getattr(obj, field_name):
        image = getattr(obj, field_name)
        if hasattr(image, 'alt_text') and image.alt_text:
            return image.alt_text
    
    # Generate from object title
    title = obj.title if hasattr(obj, 'title') else (obj.name if hasattr(obj, 'name') else 'Explore Bajhang')
    return f"{title} - Explore Bajhang"


def generate_image_schema(obj, request=None):
    """Generate ImageObject schema for hero images."""
    base_url = get_base_url(request)
    if not (hasattr(obj, 'hero_image') and obj.hero_image):
        return None
    
    return {
        "@context": "https://schema.org",
        "@type": "ImageObject",
        "contentUrl": f"{base_url}{obj.hero_image.url}",
        "description": optimize_image_alt_text(obj),
        "license": f"{base_url}/terms/",
        "acquireLicensePage": f"{base_url}/terms/"
    }


# ─── SEO Audit Helpers ───

def check_meta_tags(html_content):
    """Check if required meta tags are present."""
    checks = {
        'title': '<title>' in html_content and '</title>' in html_content,
        'meta_description': 'meta name="description"' in html_content,
        'og_title': 'og:title' in html_content,
        'og_description': 'og:description' in html_content,
        'og_image': 'og:image' in html_content,
        'og_url': 'og:url' in html_content,
        'twitter_card': 'twitter:card' in html_content,
        'twitter_title': 'twitter:title' in html_content,
        'twitter_description': 'twitter:description' in html_content,
        'twitter_image': 'twitter:image' in html_content,
        'canonical': 'rel="canonical"' in html_content,
        'viewport': 'viewport' in html_content,
        'charset': 'charset' in html_content,
    }
    return checks


def calculate_seo_score(checks):
    """Calculate SEO score from meta tag checks."""
    passed = sum(1 for v in checks.values() if v)
    total = len(checks)
    return round((passed / total) * 100)