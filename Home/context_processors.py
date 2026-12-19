from .models import Category, Destination, Event, Blog, Gallery, SiteSetting, CasteCommunity, Festival, HiddenGem, Itinerary
import datetime

def site_settings(request):
    settings_dict = {
        'site_title': 'Explore Bajhang',
        'site_description': 'Discover the hidden beauty of Bajhang, Nepal',
        'site_url': 'https://letsexplorebajhang.onrender.com',
        'ga4_id': 'G-XXXXXXXXXX',
        'gtm_id': 'GTM-XXXXXXX',
        'adsense_client': 'ca-pub-XXXXXXXXXXXXXXXX',
    }

    try:
        for s in SiteSetting.objects.all():
            settings_dict[s.key] = s.value
    except:
        pass

    # Get unread notification count for authenticated users
    unread_notifications_count = 0
    if request.user.is_authenticated:
        try:
            unread_notifications_count = request.user.notifications.filter(is_read=False).count()
        except Exception:
            unread_notifications_count = 0

    return {
        'site_settings': settings_dict,
        'nav_categories': list(Category.objects.filter(is_active=True)[:6]),
        'featured_destinations': list(Destination.objects.filter(is_active=True, is_featured=True)[:3]),
        'upcoming_events': list(Event.objects.filter(is_active=True, is_upcoming=True)[:3]),
        'latest_blogs': list(Blog.objects.filter(is_active=True)[:3]),
        'galleries': list(Gallery.objects.filter(is_active=True)[:4]),
        'featured_communities': list(CasteCommunity.objects.filter(is_active=True, is_featured=True)[:3]),
        'featured_festivals': list(Festival.objects.filter(is_active=True, is_featured=True)[:3]),
        'featured_gems': list(HiddenGem.objects.filter(is_active=True, is_featured=True)[:3]),
        'featured_itineraries': list(Itinerary.objects.filter(is_active=True, is_featured=True)[:3]),
        'current_year': datetime.datetime.now().year,
        'unread_notifications_count': unread_notifications_count,
    }