from django.contrib import sitemaps
from django.urls import reverse
from .models import Blog, Destination, CasteCommunity, Festival, HiddenGem, Itinerary


class StaticViewSitemap(sitemaps.Sitemap):
    priority = 0.8
    changefreq = 'weekly'

    def items(self):
        return ['Home:home', 'Home:about', 'Home:gallery', 'Home:contact',
                'Home:destination_list', 'Home:adventure_list', 'Home:culture_list',
                'Home:event_list', 'Home:blog_list', 'Home:story_list',
                'Home:business_list', 'Home:package_list',
                # Phase 1 new URLs
                'Home:caste_community_list', 'Home:festival_list',
                'Home:hidden_gem_list', 'Home:itinerary_list']

    def location(self, item):
        return reverse(item)


class BlogSitemap(sitemaps.Sitemap):
    changefreq = 'weekly'
    priority = 0.6

    def items(self):
        return Blog.objects.filter(is_active=True)

    def lastmod(self, obj):
        return obj.updated_at


class DestinationSitemap(sitemaps.Sitemap):
    changefreq = 'monthly'
    priority = 0.9

    def items(self):
        return Destination.objects.filter(is_active=True)

    def lastmod(self, obj):
        return obj.updated_at


# Phase 1: New Sitemaps for SEO Content Clusters

class CasteCommunitySitemap(sitemaps.Sitemap):
    changefreq = 'monthly'
    priority = 0.8

    def items(self):
        return CasteCommunity.objects.filter(is_active=True)

    def lastmod(self, obj):
        return obj.updated_at


class FestivalSitemap(sitemaps.Sitemap):
    changefreq = 'yearly'
    priority = 0.7

    def items(self):
        return Festival.objects.filter(is_active=True)

    def lastmod(self, obj):
        return obj.updated_at


class HiddenGemSitemap(sitemaps.Sitemap):
    changefreq = 'monthly'
    priority = 0.85

    def items(self):
        return HiddenGem.objects.filter(is_active=True)

    def lastmod(self, obj):
        return obj.updated_at


class ItinerarySitemap(sitemaps.Sitemap):
    changefreq = 'monthly'
    priority = 0.9

    def items(self):
        return Itinerary.objects.filter(is_active=True)

    def lastmod(self, obj):
        return obj.updated_at
