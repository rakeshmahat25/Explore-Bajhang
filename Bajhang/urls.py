from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.contrib.sitemaps.views import sitemap
from django.views.static import serve
from django.urls import re_path
from Home.sitemaps import StaticViewSitemap, BlogSitemap, DestinationSitemap
from Home.admin import admin_site
from Home.views import health

sitemaps = {
    'static': StaticViewSitemap,
    'blog': BlogSitemap,
    'destination': DestinationSitemap,
}

urlpatterns = [
    path('admin/', admin_site.urls),
    path('', include(('Home.urls', 'Home'), namespace='Home')),
    path('sitemap.xml', sitemap, {'sitemaps': sitemaps}, name='sitemap'),
    path('health/', health, name='health'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

# Serve user-uploaded media files in production too. In production (gunicorn),
# WhiteNoise (configured in wsgi.py) intercepts /media/ first; this route is
# only used by the development server (runserver).
urlpatterns += [
    re_path(r'^media/(?P<path>.*)$', serve, {'document_root': settings.MEDIA_ROOT}),
]
