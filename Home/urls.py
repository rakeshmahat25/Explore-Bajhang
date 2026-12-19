from django.urls import path, include
from . import views
from .feeds import BlogFeed
from .search_views import autocomplete, advanced_search, related_content
from .monitoring import health_check, readiness_check, liveness_check, metrics

urlpatterns = [
    path('', views.home, name='home'),
    path('about/', views.about, name='about'),
    path('history/', views.history, name='history'),
    path('faq/', views.faq, name='faq'),
    path('privacy/', views.privacy, name='privacy'),
    path('terms/', views.terms, name='terms'),
    path('gallery/', views.gallery, name='gallery'),
    path('contact/', views.contact, name='contact'),

    # Destinations
    path('destinations/', views.destination_list, name='destination_list'),
    path('destination/<slug:slug>/', views.destination_detail, name='destination_detail'),
    path('destination/', views.destination_list, name='destination'),

    # Adventures
    path('adventures/', views.adventure_list, name='adventure_list'),
    path('adventure/<slug:slug>/', views.adventure_detail, name='adventure_detail'),

    # Culture
    path('culture/', views.culture_list, name='culture_list'),
    path('culture/<slug:slug>/', views.culture_detail, name='culture_detail'),

    # Events
    path('events/', views.event_list, name='event_list'),
    path('event/<slug:slug>/', views.event_detail, name='event_detail'),

    # Blog
    path('blog/', views.blog_list, name='blog_list'),
    path('blog/<slug:slug>/', views.blog_detail, name='blog_detail'),
    path('blog/feed/', BlogFeed(), name='blog_feed'),

    # Stories
    path('stories/', views.story_list, name='story_list'),
    path('story/<slug:slug>/', views.story_detail, name='story_detail'),
    path('submit-story/', views.submit_story, name='submit_story'),

    # Business Directory
    path('businesses/', views.business_list, name='business_list'),
    path('business/<slug:slug>/', views.business_detail, name='business_detail'),

    # Packages
    path('packages/', views.package_list, name='package_list'),
    path('package/<slug:slug>/', views.package_detail, name='package_detail'),

    # Features
    path('newsletter/subscribe/', views.newsletter_subscribe, name='newsletter_subscribe'),
    path('search/', views.search, name='search'),
    path('photo-contest/', views.photo_contest, name='photo_contest'),
    path('polls/', views.poll_list, name='poll_list'),
    path('polls/<int:poll_id>/vote/', views.poll_vote, name='poll_vote'),
    path('quizzes/', views.quiz_list, name='quiz_list'),
    path('quiz/<int:quiz_id>/', views.quiz_take, name='quiz_take'),
    path('destination/<slug:slug>/rate/', views.rate_destination, name='rate_destination'),

    # ─── PHASE 1: NEW CONTENT CLUSTERS ───
    # Caste Communities
    path('communities/', views.caste_community_list, name='caste_community_list'),
    path('community/<slug:slug>/', views.caste_community_detail, name='caste_community_detail'),

    # Festivals
    path('festivals/', views.festival_list, name='festival_list'),
    path('festival/<slug:slug>/', views.festival_detail, name='festival_detail'),

    # Hidden Gems
    path('gems/', views.hidden_gem_list, name='hidden_gem_list'),
    path('gem/<slug:slug>/', views.hidden_gem_detail, name='hidden_gem_detail'),

    # Itineraries
    path('itineraries/', views.itinerary_list, name='itinerary_list'),
    path('itinerary/<slug:slug>/', views.itinerary_detail, name='itinerary_detail'),

    # ─── PHASE 3: ADVANCED SEARCH & DISCOVERY ───
    path('search/autocomplete/', autocomplete, name='search_autocomplete'),
    path('search/advanced/', advanced_search, name='advanced_search'),
    path('search/related/<str:content_type>/<int:content_id>/', related_content, name='related_content'),

    # ─── PHASE 4: MONITORING & HEALTH ───
    path('health/', health_check, name='health_check'),
    path('health/ready/', readiness_check, name='readiness_check'),
    path('health/live/', liveness_check, name='liveness_check'),
    path('metrics/', metrics, name='metrics'),


]
