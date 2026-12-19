"""
Analytics & Tracking Utilities for Explore Bajhang - Phase 6
Google Analytics 4, Google Tag Manager, Custom Events, Enhanced Ecommerce
"""
import json
from django.conf import settings
from django.utils.safestring import mark_safe
from django.urls import reverse


def get_ga4_measurement_id():
    """Get GA4 measurement ID from settings."""
    return getattr(settings, 'GA4_MEASUREMENT_ID', 'G-XXXXXXXXXX')


def get_gtm_container_id():
    """Get GTM container ID from settings."""
    return getattr(settings, 'GTM_CONTAINER_ID', 'GTM-XXXXXXX')


def get_adsense_client_id():
    """Get AdSense client ID from settings."""
    return getattr(settings, 'ADSENSE_CLIENT_ID', 'ca-pub-XXXXXXXXXXXXXXXX')


# ─── GA4 Configuration ───

def render_ga4_config(measurement_id=None, debug=False):
    """Render GA4 configuration script."""
    measurement_id = measurement_id or get_ga4_measurement_id()
    
    config = {
        'send_page_view': True,
        'cookie_flags': 'SameSite=None;Secure',
        'anonymize_ip': True,
        'allow_google_signals': True,
        'allow_ad_personalization_signals': True,
    }
    
    if debug:
        config['debug_mode'] = True
    
    return mark_safe(f'''
<!-- Google tag (gtag.js) -->
<script async src="https://www.googletagmanager.com/gtag/js?id={measurement_id}"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){{dataLayer.push(arguments);}}
  gtag('js', new Date());
  gtag('config', '{measurement_id}', {json.dumps(config, indent=2)});
</script>
''')


def render_gtm_head(container_id=None):
    """Render GTM head script."""
    container_id = container_id or get_gtm_container_id()
    
    return mark_safe(f'''
<!-- Google Tag Manager -->
<script>(function(w,d,s,l,i){{w[l]=w[l]||[];w[l].push({{'gtm.start':
new Date().getTime(),event:'gtm.js'}});var f=d.getElementsByTagName(s)[0],
j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src=
'https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);
}})(window,document,'script','dataLayer','{container_id}');</script>
<!-- End Google Tag Manager -->
''')


def render_gtm_body(container_id=None):
    """Render GTM body noscript."""
    container_id = container_id or get_gtm_container_id()
    
    return mark_safe(f'''
<!-- Google Tag Manager (noscript) -->
<noscript><iframe src="https://www.googletagmanager.com/ns.html?id={container_id}"
height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>
<!-- End Google Tag Manager (noscript) -->
''')


# ─── Consent Mode (GDPR/CCPA) ───

def render_consent_mode():
    """Render consent mode for GDPR/CCPA compliance."""
    return mark_safe('''
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){dataLayer.push(arguments);}
  gtag('consent', 'default', {
    'analytics_storage': 'denied',
    'ad_storage': 'denied',
    'ad_user_data': 'denied',
    'ad_personalization': 'denied',
    'wait_for_update': 500
  });
  
  // Function to update consent (call from cookie banner)
  window.updateConsent = function(analytics, ads, adUserData, adPersonalization) {
    gtag('consent', 'update', {
      'analytics_storage': analytics ? 'granted' : 'denied',
      'ad_storage': ads ? 'granted' : 'denied',
      'ad_user_data': adUserData ? 'granted' : 'denied',
      'ad_personalization': adPersonalization ? 'granted' : 'denied'
    });
  };
</script>
''')


def render_cookie_consent_banner():
    """Render cookie consent banner HTML."""
    return '''
<!-- Cookie Consent Banner -->
<div id="cookie-consent-banner" class="cookie-consent-banner fixed-bottom" style="display: none; z-index: 9999;">
    <div class="container">
        <div class="row align-items-center">
            <div class="col-md-8 col-lg-9">
                <h6 class="mb-1"><i class="fas fa-cookie-bite text-warning me-2"></i>We value your privacy</h6>
                <p class="small text-muted mb-0">We use cookies to enhance your experience, analyze site traffic, and personalize content. By clicking "Accept All", you consent to our use of cookies. <a href="/privacy/" class="text-decoration-underline">Read our Privacy Policy</a></p>
            </div>
            <div class="col-md-4 col-lg-3 text-md-end mt-3 mt-md-0">
                <button type="button" class="btn btn-outline-secondary btn-sm me-2" id="cookie-reject">Reject All</button>
                <button type="button" class="btn btn-primary btn-sm me-2" id="cookie-customize">Customize</button>
                <button type="button" class="btn btn-success btn-sm" id="cookie-accept">Accept All</button>
            </div>
        </div>
        
        <!-- Customize Modal -->
        <div class="cookie-customize-modal modal fade" id="cookieCustomizeModal" tabindex="-1" aria-hidden="true">
            <div class="modal-dialog modal-dialog-centered">
                <div class="modal-content">
                    <div class="modal-header">
                        <h5 class="modal-title">Cookie Preferences</h5>
                        <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
                    </div>
                    <div class="modal-body">
                        <div class="mb-3">
                            <div class="form-check form-switch">
                                <input class="form-check-input" type="checkbox" id="consent-necessary" checked disabled>
                                <label class="form-check-label fw-bold" for="consent-necessary">Necessary Cookies</label>
                            </div>
                            <small class="text-muted d-block mb-2">Required for the website to function properly. Cannot be disabled.</small>
                        </div>
                        <div class="mb-3">
                            <div class="form-check form-switch">
                                <input class="form-check-input" type="checkbox" id="consent-analytics" {% if request.COOKIES.analytics_consent == 'true' %}checked{% endif %}>
                                <label class="form-check-label fw-bold" for="consent-analytics">Analytics Cookies</label>
                            </div>
                            <small class="text-muted d-block mb-2">Help us understand how visitors interact with our site (Google Analytics).</small>
                        </div>
                        <div class="mb-3">
                            <div class="form-check form-switch">
                                <input class="form-check-input" type="checkbox" id="consent-ads" {% if request.COOKIES.ads_consent == 'true' %}checked{% endif %}>
                                <label class="form-check-label fw-bold" for="consent-ads">Advertising Cookies</label>
                            </div>
                            <small class="text-muted d-block mb-2">Used to display relevant ads and measure ad performance (Google AdSense).</small>
                        </div>
                        <div class="mb-3">
                            <div class="form-check form-switch">
                                <input class="form-check-input" type="checkbox" id="consent-personalization" {% if request.COOKIES.personalization_consent == 'true' %}checked{% endif %}>
                                <label class="form-check-label fw-bold" for="consent-personalization">Personalization Cookies</label>
                            </div>
                            <small class="text-muted d-block mb-2">Remember your preferences and provide personalized content.</small>
                        </div>
                    </div>
                    <div class="modal-footer">
                        <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Cancel</button>
                        <button type="button" class="btn btn-primary" id="cookie-save-preferences">Save Preferences</button>
                    </div>
                </div>
            </div>
        </div>
    </div>
</div>

<style>
.cookie-consent-banner {
    background: white;
    border-top: 3px solid var(--color-primary);
    box-shadow: 0 -4px 20px rgba(0,0,0,0.1);
    padding: 1rem;
    animation: slideUp 0.3s ease;
}

@keyframes slideUp {
    from { transform: translateY(100%); opacity: 0; }
    to { transform: translateY(0); opacity: 1; }
}

.cookie-consent-banner.hidden {
    display: none !important;
}
</style>

<script>
document.addEventListener('DOMContentLoaded', function() {
    const banner = document.getElementById('cookie-consent-banner');
    const acceptBtn = document.getElementById('cookie-accept');
    const rejectBtn = document.getElementById('cookie-reject');
    const customizeBtn = document.getElementById('cookie-customize');
    const saveBtn = document.getElementById('cookie-save-preferences');
    
    // Check if consent already given
    const consentGiven = localStorage.getItem('cookie_consent');
    if (!consentGiven) {
        setTimeout(() => {
            banner.style.display = 'block';
        }, 1000);
    }
    
    // Accept all
    acceptBtn.addEventListener('click', function() {
        setConsent({
            necessary: true,
            analytics: true,
            ads: true,
            personalization: true
        });
        hideBanner();
    });
    
    // Reject all (only necessary)
    rejectBtn.addEventListener('click', function() {
        setConsent({
            necessary: true,
            analytics: false,
            ads: false,
            personalization: false
        });
        hideBanner();
    });
    
    // Customize
    customizeBtn.addEventListener('click', function() {
        const modal = new bootstrap.Modal(document.getElementById('cookieCustomizeModal'));
        modal.show();
    });
    
    // Save preferences
    saveBtn.addEventListener('click', function() {
        const analytics = document.getElementById('consent-analytics').checked;
        const ads = document.getElementById('consent-ads').checked;
        const personalization = document.getElementById('consent-personalization').checked;
        
        setConsent({
            necessary: true,
            analytics: analytics,
            ads: ads,
            personalization: personalization
        });
        
        bootstrap.Modal.getInstance(document.getElementById('cookieCustomizeModal')).hide();
        hideBanner();
    });
    
    function setConsent(consent) {
        localStorage.setItem('cookie_consent', JSON.stringify(consent));
        document.cookie = `analytics_consent=${consent.analytics}; max-age=31536000; path=/; SameSite=Lax`;
        document.cookie = `ads_consent=${consent.ads}; max-age=31536000; path=/; SameSite=Lax`;
        document.cookie = `personalization_consent=${consent.personalization}; max-age=31536000; path=/; SameSite=Lax`;
        
        // Update Google Consent Mode
        if (typeof gtag !== 'undefined') {
            gtag('consent', 'update', {
                'analytics_storage': consent.analytics ? 'granted' : 'denied',
                'ad_storage': consent.ads ? 'granted' : 'denied',
                'ad_user_data': consent.ads ? 'granted' : 'denied',
                'ad_personalization': consent.personalization ? 'granted' : 'denied'
            });
        }
        
        // Load analytics if consented
        if (consent.analytics && !window.analyticsLoaded) {
            loadAnalytics();
        }
    }
    
    function hideBanner() {
        banner.style.display = 'none';
    }
    
    function loadAnalytics() {
        window.analyticsLoaded = true;
        console.log('Analytics enabled by user consent');
    }
    
    // Load saved preferences into modal
    const savedConsent = localStorage.getItem('cookie_consent');
    if (savedConsent) {
        try {
            const consent = JSON.parse(savedConsent);
            document.getElementById('consent-analytics').checked = consent.analytics;
            document.getElementById('consent-ads').checked = consent.ads;
            document.getElementById('consent-personalization').checked = consent.personalization;
        } catch (e) {
            console.warn('Invalid cookie consent data');
        }
    }
});
</script>
'''


# ─── Enhanced Ecommerce Events ───

def render_enhanced_ecommerce_purchase(transaction_data):
    """
    Render enhanced ecommerce purchase event.
    transaction_data: dict with transaction_id, value, currency, items[]
    """
    return mark_safe(f'''
<script>
  gtag('event', 'purchase', {json.dumps(transaction_data, indent=2)});
</script>
''')


def render_enhanced_ecommerce_view_item(item_data):
    """Render view_item event for enhanced ecommerce."""
    return mark_safe(f'''
<script>
  gtag('event', 'view_item', {json.dumps(item_data, indent=2)});
</script>
''')


def render_enhanced_ecommerce_add_to_cart(item_data):
    """Render add_to_cart event for enhanced ecommerce."""
    return mark_safe(f'''
<script>
  gtag('event', 'add_to_cart', {json.dumps(item_data, indent=2)});
</script>
''')


def render_enhanced_ecommerce_begin_checkout(checkout_data):
    """Render begin_checkout event for enhanced ecommerce."""
    return mark_safe(f'''
<script>
  gtag('event', 'begin_checkout', {json.dumps(checkout_data, indent=2)});
</script>
''')


def render_enhanced_ecommerce_add_payment_info(payment_data):
    """Render add_payment_info event."""
    return mark_safe(f'''
<script>
  gtag('event', 'add_payment_info', {json.dumps(payment_data, indent=2)});
</script>
''')


def generate_item_data(item_id, name, category, price, quantity=1, currency='NPR', **kwargs):
    """Generate standardized item data for enhanced ecommerce."""
    data = {
        'item_id': item_id,
        'item_name': name,
        'item_category': category,
        'price': price,
        'quantity': quantity,
        'currency': currency,
    }
    data.update(kwargs)
    return data


def generate_tour_package_item(package, quantity=1):
    """Generate item data for a tour package."""
    return generate_item_data(
        item_id=f"package_{package.id}",
        name=package.title,
        category='Travel Package',
        price=float(package.discounted_price or package.price),
        quantity=quantity,
        item_brand='Explore Bajhang',
        item_variant=package.duration,
    )


def generate_affiliate_click_event(partner_name, partner_type, destination_url):
    """Generate affiliate click event data."""
    return {
        'event_name': 'affiliate_click',
        'partner_name': partner_name,
        'partner_type': partner_type,
        'destination_url': destination_url,
        'page_path': '/',  # Will be overridden by actual page
    }


def generate_search_event(search_term, results_count, category=None):
    """Generate search event data."""
    data = {
        'event_name': 'search',
        'search_term': search_term,
        'results_count': results_count,
    }
    if category:
        data['search_category'] = category
    return data


def generate_content_engagement_event(content_type, content_id, action, **kwargs):
    """Generate content engagement event (read, share, bookmark, etc.)."""
    data = {
        'event_name': f'content_{action}',
        'content_type': content_type,
        'content_id': content_id,
    }
    data.update(kwargs)
    return data


def generate_scroll_depth_event(depth_percentage, page_path):
    """Generate scroll depth event."""
    return {
        'event_name': 'scroll_depth',
        'depth_percentage': depth_percentage,
        'page_path': page_path,
    }


def generate_timing_event(name, value, category='performance'):
    """Generate timing event for performance monitoring."""
    return {
        'event_name': 'timing_complete',
        'name': name,
        'value': value,
        'event_category': category,
    }


# ─── Custom Events Helper Class ───

class AnalyticsEvent:
    """Helper class to build and render analytics events."""
    
    def __init__(self, event_name, params=None):
        self.event_name = event_name
        self.params = params or {}
    
    def add_param(self, key, value):
        self.params[key] = value
        return self
    
    def add_user_property(self, key, value):
        """Add user property for GA4."""
        self.params[f'user_property_{key}'] = value
        return self
    
    def render(self):
        """Render as gtag event script."""
        return mark_safe(f'''
<script>
  gtag('event', '{self.event_name}', {json.dumps(self.params, indent=2)});
</script>
''')


# ─── Custom Dimensions/Metrics for GA4 ───

CUSTOM_DIMENSIONS = {
    'content_type': 'dimension1',
    'content_id': 'dimension2',
    'author_id': 'dimension3',
    'category': 'dimension4',
    'region': 'dimension5',
    'difficulty': 'dimension6',
    'season': 'dimension7',
    'user_type': 'dimension8',  # new/returning
    'travel_style': 'dimension9',
    'booking_stage': 'dimension10',
}

CUSTOM_METRICS = {
    'reading_time': 'metric1',
    'scroll_depth': 'metric2',
    'video_plays': 'metric3',
    'image_views': 'metric4',
    'affiliate_clicks': 'metric5',
    'booking_value': 'metric6',
}


# ─── Event Builders for Common Actions ───

def event_page_view(page_path, page_title, content_type=None, content_id=None):
    """Build page view event with custom dimensions."""
    params = {
        'page_path': page_path,
        'page_title': page_title,
    }
    if content_type:
        params['content_type'] = content_type
    if content_id:
        params['content_id'] = content_id
    return AnalyticsEvent('page_view', params)


def event_destination_view(destination):
    """Event for destination page view."""
    return AnalyticsEvent('destination_view', {
        'destination_id': destination.id,
        'destination_title': destination.title,
        'destination_slug': destination.slug,
        'location': destination.location,
        'best_season': destination.best_season,
    })


def event_hidden_gem_view(gem):
    """Event for hidden gem page view."""
    return AnalyticsEvent('hidden_gem_view', {
        'gem_id': gem.id,
        'gem_title': gem.name,
        'gem_slug': gem.slug,
        'gem_type': gem.gem_type,
        'district': gem.district,
        'difficulty': gem.difficulty,
    })


def event_festival_view(festival):
    """Event for festival page view."""
    return AnalyticsEvent('festival_view', {
        'festival_id': festival.id,
        'festival_title': festival.name,
        'festival_slug': festival.slug,
        'festival_type': festival.festival_type,
        'start_month': festival.start_month,
        'start_day': festival.start_day,
    })


def event_itinerary_view(itinerary):
    """Event for itinerary page view."""
    return AnalyticsEvent('itinerary_view', {
        'itinerary_id': itinerary.id,
        'itinerary_title': itinerary.title,
        'itinerary_slug': itinerary.slug,
        'duration_days': itinerary.duration_days,
        'region': itinerary.region,
        'difficulty': itinerary.difficulty,
        'price_estimate': itinerary.price_estimate,
    })


def event_blog_view(blog):
    """Event for blog post view."""
    return AnalyticsEvent('blog_view', {
        'blog_id': blog.id,
        'blog_title': blog.title,
        'blog_slug': blog.slug,
        'category': blog.category.name if blog.category else None,
        'reading_time': blog.reading_time,
    })


def event_booking_start(package=None, destination=None):
    """Event for booking flow start."""
    params = {'event_name': 'booking_start'}
    if package:
        params.update({
            'package_id': package.id,
            'package_title': package.title,
            'package_price': float(package.discounted_price or package.price),
        })
    if destination:
        params['destination'] = destination.title
    return AnalyticsEvent('booking_start', params)


def event_booking_complete(booking_id, value, currency='NPR', package=None):
    """Event for completed booking."""
    return AnalyticsEvent('purchase', {
        'transaction_id': str(booking_id),
        'value': value,
        'currency': currency,
        'items': [{
            'item_id': f"package_{package.id}" if package else "booking",
            'item_name': package.title if package else "Booking",
            'price': float(value),
            'quantity': 1,
            'currency': currency,
        }],
    })


def event_affiliate_click(partner_name, partner_type, destination_url, page_path):
    """Event for affiliate link click."""
    return AnalyticsEvent('affiliate_click', {
        'partner_name': partner_name,
        'partner_type': partner_type,
        'destination_url': destination_url,
        'page_path': page_path,
    })


def event_newsletter_signup(email, source='footer'):
    """Event for newsletter signup."""
    return AnalyticsEvent('newsletter_signup', {
        'method': 'email',
        'source': source,
        'list_name': 'Hidden Gem Friday' if source == 'footer' else 'Monthly Explorer',
    })


def event_search(search_term, results_count, category=None):
    """Event for search."""
    params = {
        'search_term': search_term,
        'results_count': results_count,
    }
    if category:
        params['search_category'] = category
    return AnalyticsEvent('search', params)


def event_content_share(content_type, content_id, method='native'):
    """Event for content sharing."""
    return AnalyticsEvent('share', {
        'content_type': content_type,
        'content_id': content_id,
        'method': method,  # native, copy_link, facebook, twitter, whatsapp
    })


def event_bookmark_add(content_type, content_id):
    """Event for adding bookmark."""
    return AnalyticsEvent('add_bookmark', {
        'content_type': content_type,
        'content_id': content_id,
    })


def event_review_submit(review):
    """Event for review submission."""
    return AnalyticsEvent('review_submit', {
        'review_id': review.id,
        'review_type': review.review_type,
        'object_id': review.object_id,
        'rating': review.overall_rating,
    })


def event_wishlist_add(wishlist):
    """Event for wishlist addition."""
    return AnalyticsEvent('add_to_wishlist', {
        'wishlist_id': wishlist.id,
        'wishlist_title': wishlist.title,
        'destinations_count': len(wishlist.destinations) if wishlist.destinations else 0,
        'status': wishlist.status,
    })


def event_itinerary_save(itinerary):
    """Event for saving itinerary."""
    return AnalyticsEvent('save_itinerary', {
        'itinerary_id': itinerary.id,
        'itinerary_title': itinerary.title,
        'duration_days': itinerary.duration_days,
    })


# ─── Render Helpers ───

def render_event(event_obj):
    """Render analytics event object as script."""
    if hasattr(event_obj, 'render'):
        return event_obj.render()
    return mark_safe(f'<script>gtag("event", "{event_obj.event_name}", {json.dumps(event_obj.params)});</script>')


def render_multiple_events(events):
    """Render multiple events in one script block."""
    if not events:
        return ''
    scripts = []
    for event in events:
        if hasattr(event, 'params'):
            scripts.append(f'gtag("event", "{event.event_name}", {json.dumps(event.params)});')
        else:
            scripts.append(f'gtag("event", "{event.event_name}", {json.dumps(event.params)});')
    return mark_safe(f'<script>\n  {"\n  ".join(scripts)}\n</script>')