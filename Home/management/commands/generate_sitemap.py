"""
Management command to generate and cache sitemap
Usage: python manage.py generate_sitemap
"""
from django.core.management.base import BaseCommand
from django.contrib.sitemaps import get_sitemaps
from django.template.loader import render_to_string
from django.conf import settings
import os


class Command(BaseCommand):
    help = 'Generate static sitemap.xml and robots.txt files'

    def handle(self, *args, **options):
        self.stdout.write('Generating sitemap...')
        
        # Get all sitemaps
        from Home.sitemaps import (
            StaticViewSitemap, BlogSitemap, DestinationSitemap,
            CasteCommunitySitemap, FestivalSitemap, HiddenGemSitemap, ItinerarySitemap
        )
        
        sitemaps = {
            'static': StaticViewSitemap(),
            'blog': BlogSitemap(),
            'destination': DestinationSitemap(),
            'caste_community': CasteCommunitySitemap(),
            'festival': FestivalSitemap(),
            'hidden_gem': HiddenGemSitemap(),
            'itinerary': ItinerarySitemap(),
        }
        
        # Generate sitemap index
        sitemap_index = render_to_string('sitemap_index.xml', {
            'sitemaps': sitemaps,
        })
        
        # Write sitemap index
        sitemap_dir = os.path.join(settings.STATIC_ROOT, 'sitemaps')
        os.makedirs(sitemap_dir, exist_ok=True)
        
        with open(os.path.join(sitemap_dir, 'sitemap_index.xml'), 'w') as f:
            f.write(sitemap_index)
        
        # Generate individual sitemaps
        for name, sitemap in sitemaps.items():
            urls = sitemap.get_urls()
            sitemap_xml = render_to_string('sitemap.xml', {
                'urlset': urls,
            })
            with open(os.path.join(sitemap_dir, f'sitemap_{name}.xml'), 'w') as f:
                f.write(sitemap_xml)
        
        # Generate robots.txt
        robots_txt = f"""User-agent: *
Allow: /

Sitemap: https://letsexplorebajhang.onrender.com/sitemap.xml
"""
        with open(os.path.join(settings.STATIC_ROOT, 'robots.txt'), 'w') as f:
            f.write(robots_txt)
        
        self.stdout.write(self.style.SUCCESS('Successfully generated sitemaps and robots.txt'))