from django.contrib import admin
from django.contrib.admin import AdminSite
from django.utils.html import format_html
from django.db.models import Count, Sum, Q
from django.urls import path
from django.template.response import TemplateResponse
from .models import *


class MyAdminSite(AdminSite):
    site_header = "Explore Bajhang Admin"
    site_title = "Explore Bajhang Admin Portal"
    index_title = "Dashboard"
    index_template = 'admin/dashboard.html'

    def get_urls(self):
        urls = super().get_urls()
        management_urls = [
            path('dashboard/', self.admin_view(self.dashboard_view), name='dashboard'),
            path('manage/destinations/', self.admin_view(self.manage_destinations), name='manage_destinations'),
            path('manage/adventures/', self.admin_view(self.manage_adventures), name='manage_adventures'),
            path('manage/culture/', self.admin_view(self.manage_culture), name='manage_culture'),
            path('manage/events/', self.admin_view(self.manage_events), name='manage_events'),
            path('manage/blog/', self.admin_view(self.manage_blog), name='manage_blog'),
            path('manage/gallery/', self.admin_view(self.manage_gallery), name='manage_gallery'),
            path('manage/stories/', self.admin_view(self.manage_stories), name='manage_stories'),
            path('manage/businesses/', self.admin_view(self.manage_businesses), name='manage_businesses'),
            path('manage/packages/', self.admin_view(self.manage_packages), name='manage_packages'),
            path('manage/engagement/', self.admin_view(self.manage_engagement), name='manage_engagement'),
            path('manage/marketing/', self.admin_view(self.manage_marketing), name='manage_marketing'),
            path('manage/communications/', self.admin_view(self.manage_communications), name='manage_communications'),
            path('manage/settings/', self.admin_view(self.manage_settings), name='manage_settings'),
            # ─── PHASE 1: NEW MANAGEMENT PAGES ───
            path('manage/caste-communities/', self.admin_view(self.manage_caste_communities), name='manage_caste_communities'),
            path('manage/festivals/', self.admin_view(self.manage_festivals), name='manage_festivals'),
            path('manage/hidden-gems/', self.admin_view(self.manage_hidden_gems), name='manage_hidden_gems'),
            path('manage/itineraries/', self.admin_view(self.manage_itineraries), name='manage_itineraries'),
            path('manage/affiliate-partners/', self.admin_view(self.manage_affiliate_partners), name='manage_affiliate_partners'),
        ]
        return management_urls + urls

    def _render_manage_page(self, request, title, icon, stats, sections, actions=None, nav_links=None, description=None):
        context = {
            'page_title': title,
            'page_icon': icon,
            'page_description': description,
            'stats': stats,
            'sections': sections,
            'actions': actions or [],
            'nav_links': nav_links or [],
            'has_permission': request.user.is_active and request.user.is_staff,
            'site_header': self.site_header,
            'site_title': self.site_title,
        }
        return TemplateResponse(request, 'admin/manage_page.html', context)

    def dashboard_view(self, request):
        context = {
            'stats': {
                'destinations': Destination.objects.filter(is_active=True).count(),
                'featured_destinations': Destination.objects.filter(is_active=True, is_featured=True).count(),
                'adventures': Adventure.objects.filter(is_active=True).count(),
                'cultures': Culture.objects.filter(is_active=True).count(),
                'events': Event.objects.filter(is_active=True, is_upcoming=True).count(),
                'blogs': Blog.objects.filter(is_active=True).count(),
                'galleries': Gallery.objects.filter(is_active=True).count(),
                'gallery_images': GalleryImage.objects.count(),
                'stories': CommunityStory.objects.filter(is_active=True, status='approved').count(),
                'pending_stories': CommunityStory.objects.filter(status='pending').count(),
                'businesses': Business.objects.filter(is_active=True).count(),
                'packages': TravelPackage.objects.filter(is_active=True).count(),
                'subscribers': NewsletterSubscriber.objects.filter(is_active=True).count(),
                'unread_messages': ContactMessage.objects.filter(is_read=False).count(),
                'pending_reviews': BusinessReview.objects.filter(is_approved=False).count(),
            },
            'recent_destinations': Destination.objects.filter(is_active=True).order_by('-created_at')[:5],
            'recent_messages': ContactMessage.objects.order_by('-created_at')[:5],
            'recent_bookings': BookingInquiry.objects.order_by('-created_at')[:5],
            'has_permission': request.user.is_active and request.user.is_staff,
            'site_header': self.site_header,
            'site_title': self.site_title,
        }
        return TemplateResponse(request, 'admin/dashboard.html', context)

    # ─── DESTINATIONS MANAGEMENT ───
    def manage_destinations(self, request):
        destinations = Destination.objects.filter(is_active=True)
        total = destinations.count()
        featured = destinations.filter(is_featured=True).count()
        weekly = destinations.filter(is_weekly_featured=True).count()
        total_images = DestinationImage.objects.count()
        total_faqs = DestinationFaq.objects.count()

        stats = [
            {'count': total, 'label': 'Total Destinations', 'icon': 'fas fa-map-marker-alt', 'color': '#1B5E20'},
            {'count': featured, 'label': 'Featured', 'icon': 'fas fa-star', 'color': '#FF8F00', 'subtitle': f'{weekly} weekly featured'},
            {'count': total_images, 'label': 'Gallery Images', 'icon': 'fas fa-images', 'color': '#4FC3F7'},
            {'count': total_faqs, 'label': 'FAQs', 'icon': 'fas fa-question-circle', 'color': '#9c27b0'},
        ]

        actions = [
            {'url': '/admin/Home/destination/add/', 'icon': 'fas fa-plus', 'label': 'Add Destination'},
            {'url': '/admin/Home/destinationimage/add/', 'icon': 'fas fa-image', 'label': 'Add Image'},
            {'url': '/admin/Home/destinationfaq/add/', 'icon': 'fas fa-question', 'label': 'Add FAQ'},
        ]

        recent = destinations.order_by('-created_at')[:7]
        sections = [{
            'title': 'Recent Destinations',
            'icon': 'fas fa-map-pin',
            'manage_url': '/admin/Home/destination/',
            'add_url': '/admin/Home/destination/add/',
            'add_label': 'Destination',
            'items': [
                {
                    'title': d.title,
                    'meta': d.location or 'Bajhang',
                    'date': d.created_at.strftime('%b %d, %Y') if d.created_at else '',
                    'edit_url': f'/admin/Home/destination/{d.id}/change/',
                    'badge': 'Featured' if d.is_featured else ('Weekly' if d.is_weekly_featured else ''),
                } for d in recent
            ],
        }, {
            'title': 'Recent Images',
            'icon': 'fas fa-images',
            'manage_url': '/admin/Home/destinationimage/',
            'add_url': '/admin/Home/destinationimage/add/',
            'add_label': 'Image',
            'items': [
                {
                    'title': img.alt_text or f'Image #{img.id}',
                    'meta': img.destination.title,
                    'date': '',
                    'edit_url': f'/admin/Home/destinationimage/{img.id}/change/',
                } for img in DestinationImage.objects.order_by('-id')[:7]
            ],
        }, {
            'title': 'Recent FAQs',
            'icon': 'fas fa-question-circle',
            'manage_url': '/admin/Home/destinationfaq/',
            'add_url': '/admin/Home/destinationfaq/add/',
            'add_label': 'FAQ',
            'items': [
                {
                    'title': faq.question[:50],
                    'meta': faq.destination.title,
                    'date': '',
                    'edit_url': f'/admin/Home/destinationfaq/{faq.id}/change/',
                } for faq in DestinationFaq.objects.order_by('-id')[:7]
            ],
        }]

        nav_links = [
            {'url': '/admin/manage/adventures/', 'icon': 'fas fa-hiking', 'label': 'Adventures', 'count': Adventure.objects.filter(is_active=True).count()},
            {'url': '/admin/manage/culture/', 'icon': 'fas fa-landmark', 'label': 'Culture', 'count': Culture.objects.filter(is_active=True).count()},
            {'url': '/admin/manage/events/', 'icon': 'fas fa-calendar', 'label': 'Events', 'count': Event.objects.filter(is_active=True).count()},
        ]

        return self._render_manage_page(request, 'Destinations Management', 'fas fa-map-marker-alt', stats, sections, actions, nav_links)

    # ─── ADVENTURES MANAGEMENT ───
    def manage_adventures(self, request):
        adventures = Adventure.objects.filter(is_active=True)
        total = adventures.count()
        featured = adventures.filter(is_featured=True).count()
        total_images = AdventureImage.objects.count()

        activity_counts = {t[0]: adventures.filter(activity_type=t[0]).count() for t in Adventure.ACTIVITY_TYPES}

        stats = [
            {'count': total, 'label': 'Total Adventures', 'icon': 'fas fa-hiking', 'color': '#1B5E20'},
            {'count': featured, 'label': 'Featured', 'icon': 'fas fa-star', 'color': '#FF8F00'},
            {'count': total_images, 'label': 'Gallery Images', 'icon': 'fas fa-images', 'color': '#4FC3F7'},
            {'count': len([a for a in activity_counts.values() if a > 0]), 'label': 'Activity Types', 'icon': 'fas fa-tags', 'color': '#9c27b0'},
        ]

        actions = [
            {'url': '/admin/Home/adventure/add/', 'icon': 'fas fa-plus', 'label': 'Add Adventure'},
            {'url': '/admin/Home/adventureimage/add/', 'icon': 'fas fa-image', 'label': 'Add Image'},
        ]

        recent = adventures.order_by('-created_at')[:7]
        sections = [{
            'title': 'Recent Adventures',
            'icon': 'fas fa-mountain',
            'manage_url': '/admin/Home/adventure/',
            'add_url': '/admin/Home/adventure/add/',
            'add_label': 'Adventure',
            'items': [
                {
                    'title': a.title,
                    'meta': f'{a.get_difficulty_display()} | {a.duration}',
                    'date': a.created_at.strftime('%b %d, %Y') if a.created_at else '',
                    'edit_url': f'/admin/Home/adventure/{a.id}/change/',
                    'badge': a.get_activity_type_display() if a.activity_type else '',
                } for a in recent
            ],
        }, {
            'title': 'Activity Type Breakdown',
            'icon': 'fas fa-chart-pie',
            'manage_url': '/admin/Home/adventure/',
            'items': [
                {
                    'title': label,
                    'meta': f'{activity_counts.get(key, 0)} adventures',
                    'date': '',
                    'edit_url': f'/admin/Home/adventure/?activity_type__exact={key}',
                } for key, label in Adventure.ACTIVITY_TYPES if activity_counts.get(key, 0) > 0
            ],
        }]

        nav_links = [
            {'url': '/admin/manage/destinations/', 'icon': 'fas fa-map-marker-alt', 'label': 'Destinations', 'count': Destination.objects.filter(is_active=True).count()},
            {'url': '/admin/manage/culture/', 'icon': 'fas fa-landmark', 'label': 'Culture', 'count': Culture.objects.filter(is_active=True).count()},
            {'url': '/admin/manage/events/', 'icon': 'fas fa-calendar', 'label': 'Events', 'count': Event.objects.filter(is_active=True).count()},
        ]

        return self._render_manage_page(request, 'Adventures Management', 'fas fa-hiking', stats, sections, actions, nav_links, 'Manage trekking, camping, cycling, and other adventure activities in Bajhang.')

    # ─── CULTURE MANAGEMENT ───
    def manage_culture(self, request):
        cultures = Culture.objects.filter(is_active=True)
        total = cultures.count()
        featured = cultures.filter(is_featured=True).count()

        type_counts = {t[0]: cultures.filter(culture_type=t[0]).count() for t in Culture.CULTURE_TYPES}

        stats = [
            {'count': total, 'label': 'Total Entries', 'icon': 'fas fa-landmark', 'color': '#1B5E20'},
            {'count': featured, 'label': 'Featured', 'icon': 'fas fa-star', 'color': '#FF8F00'},
            {'count': len([t for t in type_counts.values() if t > 0]), 'label': 'Culture Types', 'icon': 'fas fa-tags', 'color': '#4FC3F7'},
        ]

        actions = [
            {'url': '/admin/Home/culture/add/', 'icon': 'fas fa-plus', 'label': 'Add Culture'},
        ]

        recent = cultures.order_by('-created_at')[:10]
        sections = [{
            'title': 'Recent Culture Entries',
            'icon': 'fas fa-theater-masks',
            'manage_url': '/admin/Home/culture/',
            'add_url': '/admin/Home/culture/add/',
            'add_label': 'Culture Entry',
            'items': [
                {
                    'title': c.title,
                    'meta': c.get_culture_type_display() or c.culture_type,
                    'date': c.created_at.strftime('%b %d, %Y') if c.created_at else '',
                    'edit_url': f'/admin/Home/culture/{c.id}/change/',
                    'badge': 'Featured' if c.is_featured else '',
                } for c in recent
            ],
        }, {
            'title': 'Culture Types',
            'icon': 'fas fa-list',
            'manage_url': '/admin/Home/culture/',
            'items': [
                {
                    'title': label,
                    'meta': f'{type_counts.get(key, 0)} entries',
                    'date': '',
                    'edit_url': f'/admin/Home/culture/?culture_type__exact={key}',
                } for key, label in Culture.CULTURE_TYPES if type_counts.get(key, 0) > 0
            ],
        }]

        nav_links = [
            {'url': '/admin/manage/destinations/', 'icon': 'fas fa-map-marker-alt', 'label': 'Destinations', 'count': Destination.objects.filter(is_active=True).count()},
            {'url': '/admin/manage/events/', 'icon': 'fas fa-calendar', 'label': 'Events', 'count': Event.objects.filter(is_active=True).count()},
            {'url': '/admin/manage/blog/', 'icon': 'fas fa-blog', 'label': 'Blog', 'count': Blog.objects.filter(is_active=True).count()},
        ]

        return self._render_manage_page(request, 'Culture & Heritage Management', 'fas fa-landmark', stats, sections, actions, nav_links)

    # ─── EVENTS MANAGEMENT ───
    def manage_events(self, request):
        events = Event.objects.filter(is_active=True)
        total = events.count()
        upcoming = events.filter(is_upcoming=True).count()
        featured = events.filter(is_featured=True).count()

        stats = [
            {'count': total, 'label': 'Total Events', 'icon': 'fas fa-calendar', 'color': '#1B5E20'},
            {'count': upcoming, 'label': 'Upcoming', 'icon': 'fas fa-clock', 'color': '#4FC3F7'},
            {'count': featured, 'label': 'Featured', 'icon': 'fas fa-star', 'color': '#FF8F00'},
        ]

        actions = [
            {'url': '/admin/Home/event/add/', 'icon': 'fas fa-plus', 'label': 'Add Event'},
        ]

        recent = events.order_by('start_date')[:7]
        sections = [{
            'title': 'Upcoming Events',
            'icon': 'fas fa-calendar-alt',
            'manage_url': '/admin/Home/event/',
            'add_url': '/admin/Home/event/add/',
            'add_label': 'Event',
            'items': [
                {
                    'title': e.title,
                    'meta': f'{e.start_date.strftime("%b %d, %Y")} | {e.location}',
                    'date': e.start_date.strftime('%b %d') if e.start_date else '',
                    'edit_url': f'/admin/Home/event/{e.id}/change/',
                    'badge': 'Upcoming' if e.is_upcoming else '',
                } for e in recent
            ],
        }, {
            'title': 'Past Events',
            'icon': 'fas fa-history',
            'manage_url': '/admin/Home/event/',
            'items': [
                {
                    'title': e.title,
                    'meta': f'{e.start_date.strftime("%b %d, %Y")} | {e.location}',
                    'date': e.start_date.strftime('%b %d') if e.start_date else '',
                    'edit_url': f'/admin/Home/event/{e.id}/change/',
                } for e in Event.objects.filter(is_active=True, is_upcoming=False).order_by('-start_date')[:7]
            ],
        }]

        nav_links = [
            {'url': '/admin/manage/destinations/', 'icon': 'fas fa-map-marker-alt', 'label': 'Destinations', 'count': Destination.objects.filter(is_active=True).count()},
            {'url': '/admin/manage/blog/', 'icon': 'fas fa-blog', 'label': 'Blog', 'count': Blog.objects.filter(is_active=True).count()},
            {'url': '/admin/manage/gallery/', 'icon': 'fas fa-images', 'label': 'Gallery', 'count': Gallery.objects.filter(is_active=True).count()},
        ]

        return self._render_manage_page(request, 'Events Management', 'fas fa-calendar-alt', stats, sections, actions, nav_links)

    # ─── BLOG MANAGEMENT ───
    def manage_blog(self, request):
        blogs = Blog.objects.filter(is_active=True)
        total = blogs.count()
        featured = blogs.filter(is_featured=True).count()
        total_comments = BlogComment.objects.count()
        pending_comments = BlogComment.objects.filter(is_approved=False).count()
        total_categories = BlogCategory.objects.count()

        stats = [
            {'count': total, 'label': 'Blog Posts', 'icon': 'fas fa-blog', 'color': '#1B5E20'},
            {'count': featured, 'label': 'Featured', 'icon': 'fas fa-star', 'color': '#FF8F00'},
            {'count': total_categories, 'label': 'Categories', 'icon': 'fas fa-folder', 'color': '#4FC3F7'},
            {'count': pending_comments, 'label': 'Pending Comments', 'icon': 'fas fa-comments', 'color': '#dc3545', 'subtitle': f'{total_comments} total'},
        ]

        actions = [
            {'url': '/admin/Home/blog/add/', 'icon': 'fas fa-plus', 'label': 'Write Blog'},
            {'url': '/admin/Home/blogcategory/add/', 'icon': 'fas fa-folder-plus', 'label': 'Add Category'},
            {'url': '/admin/Home/tag/add/', 'icon': 'fas fa-tag', 'label': 'Add Tag'},
        ]

        recent = blogs.order_by('-published_at')[:7]
        sections = [{
            'title': 'Recent Blog Posts',
            'icon': 'fas fa-newspaper',
            'manage_url': '/admin/Home/blog/',
            'add_url': '/admin/Home/blog/add/',
            'add_label': 'Blog Post',
            'items': [
                {
                    'title': b.title,
                    'meta': f'{b.category.name if b.category else "Uncategorized"} | {b.visit_count} views',
                    'date': b.published_at.strftime('%b %d, %Y') if b.published_at else '',
                    'edit_url': f'/admin/Home/blog/{b.id}/change/',
                    'badge': 'Featured' if b.is_featured else '',
                } for b in recent
            ],
        }, {
            'title': 'Pending Comments',
            'icon': 'fas fa-comment-dots',
            'manage_url': '/admin/Home/blogcomment/',
            'items': [
                {
                    'title': c.name,
                    'meta': f'on "{c.blog.title[:40]}"' if c.blog else '',
                    'date': c.created_at.strftime('%b %d, %Y') if c.created_at else '',
                    'edit_url': f'/admin/Home/blogcomment/{c.id}/change/',
                } for c in BlogComment.objects.filter(is_approved=False).order_by('-created_at')[:7]
            ],
        }, {
            'title': 'Categories',
            'icon': 'fas fa-folder-open',
            'manage_url': '/admin/Home/blogcategory/',
            'add_url': '/admin/Home/blogcategory/add/',
            'add_label': 'Category',
            'items': [
                {
                    'title': c.name,
                    'meta': f'{c.blogs.count()} posts' if hasattr(c, 'blogs') else '',
                    'date': '',
                    'edit_url': f'/admin/Home/blogcategory/{c.id}/change/',
                } for c in BlogCategory.objects.all()[:7]
            ],
        }]

        nav_links = [
            {'url': '/admin/manage/stories/', 'icon': 'fas fa-book-open', 'label': 'Stories', 'count': CommunityStory.objects.filter(is_active=True).count()},
            {'url': '/admin/manage/gallery/', 'icon': 'fas fa-images', 'label': 'Gallery', 'count': Gallery.objects.filter(is_active=True).count()},
            {'url': '/admin/manage/events/', 'icon': 'fas fa-calendar', 'label': 'Events', 'count': Event.objects.filter(is_active=True).count()},
        ]

        return self._render_manage_page(request, 'Blog Management', 'fas fa-blog', stats, sections, actions, nav_links, 'Manage blog posts, categories, tags, and moderate comments.')

    # ─── GALLERY & MEDIA MANAGEMENT ───
    def manage_gallery(self, request):
        galleries = Gallery.objects.filter(is_active=True)
        total = galleries.count()
        total_images = GalleryImage.objects.count()
        total_videos = VideoHighlight.objects.filter(is_active=True).count()
        featured_videos = VideoHighlight.objects.filter(is_active=True, is_featured=True).count()

        stats = [
            {'count': total, 'label': 'Galleries', 'icon': 'fas fa-images', 'color': '#1B5E20'},
            {'count': total_images, 'label': 'Gallery Images', 'icon': 'fas fa-image', 'color': '#4FC3F7'},
            {'count': total_videos, 'label': 'Video Highlights', 'icon': 'fas fa-video', 'color': '#FF8F00'},
            {'count': featured_videos, 'label': 'Featured Videos', 'icon': 'fas fa-star', 'color': '#9c27b0'},
        ]

        actions = [
            {'url': '/admin/Home/gallery/add/', 'icon': 'fas fa-plus', 'label': 'Add Gallery'},
            {'url': '/admin/Home/galleryimage/add/', 'icon': 'fas fa-image', 'label': 'Add Image'},
            {'url': '/admin/Home/videohighlight/add/', 'icon': 'fas fa-video', 'label': 'Add Video'},
        ]

        sections = [{
            'title': 'Recent Galleries',
            'icon': 'fas fa-images',
            'manage_url': '/admin/Home/gallery/',
            'add_url': '/admin/Home/gallery/add/',
            'add_label': 'Gallery',
            'items': [
                {
                    'title': g.title,
                    'meta': f'{g.images.count()} images',
                    'date': g.created_at.strftime('%b %d, %Y') if g.created_at else '',
                    'edit_url': f'/admin/Home/gallery/{g.id}/change/',
                } for g in galleries.order_by('-created_at')[:7]
            ],
        }, {
            'title': 'Recent Images',
            'icon': 'fas fa-image',
            'manage_url': '/admin/Home/galleryimage/',
            'add_url': '/admin/Home/galleryimage/add/',
            'add_label': 'Image',
            'items': [
                {
                    'title': img.alt_text or f'Image #{img.id}',
                    'meta': img.gallery.title if img.gallery else '',
                    'date': '',
                    'edit_url': f'/admin/Home/galleryimage/{img.id}/change/',
                    'badge': 'Video' if img.is_video else '',
                } for img in GalleryImage.objects.order_by('-id')[:7]
            ],
        }, {
            'title': 'Video Highlights',
            'icon': 'fas fa-video',
            'manage_url': '/admin/Home/videohighlight/',
            'add_url': '/admin/Home/videohighlight/add/',
            'add_label': 'Video',
            'items': [
                {
                    'title': v.title,
                    'meta': v.duration or '',
                    'date': v.created_at.strftime('%b %d, %Y') if v.created_at else '',
                    'edit_url': f'/admin/Home/videohighlight/{v.id}/change/',
                    'badge': 'Featured' if v.is_featured else '',
                } for v in VideoHighlight.objects.filter(is_active=True).order_by('-created_at')[:7]
            ],
        }]

        nav_links = [
            {'url': '/admin/manage/stories/', 'icon': 'fas fa-book-open', 'label': 'Stories', 'count': CommunityStory.objects.filter(is_active=True).count()},
            {'url': '/admin/manage/blog/', 'icon': 'fas fa-blog', 'label': 'Blog', 'count': Blog.objects.filter(is_active=True).count()},
        ]

        return self._render_manage_page(request, 'Gallery & Media Management', 'fas fa-images', stats, sections, actions, nav_links)

    # ─── COMMUNITY STORIES MANAGEMENT ───
    def manage_stories(self, request):
        stories = CommunityStory.objects.filter(is_active=True)
        total = stories.count()
        approved = stories.filter(status='approved').count()
        pending = CommunityStory.objects.filter(status='pending').count()
        rejected = CommunityStory.objects.filter(status='rejected').count()
        featured = stories.filter(is_featured=True).count()

        stats = [
            {'count': total, 'label': 'Total Stories', 'icon': 'fas fa-book-open', 'color': '#1B5E20'},
            {'count': approved, 'label': 'Approved', 'icon': 'fas fa-check-circle', 'color': '#198754'},
            {'count': pending, 'label': 'Pending Review', 'icon': 'fas fa-clock', 'color': '#FF8F00'},
            {'count': featured, 'label': 'Featured', 'icon': 'fas fa-star', 'color': '#4FC3F7'},
        ]

        actions = [
            {'url': '/admin/Home/communitystory/add/', 'icon': 'fas fa-plus', 'label': 'Add Story'},
        ]

        sections = [{
            'title': 'Pending Approval',
            'icon': 'fas fa-clock',
            'manage_url': '/admin/Home/communitystory/?status__exact=pending',
            'empty_label': 'pending stories',
            'items': [
                {
                    'title': s.title,
                    'meta': f'By {s.author_name}',
                    'date': s.created_at.strftime('%b %d, %Y') if s.created_at else '',
                    'edit_url': f'/admin/Home/communitystory/{s.id}/change/',
                } for s in CommunityStory.objects.filter(status='pending').order_by('-created_at')[:7]
            ],
        }, {
            'title': 'Recent Approved Stories',
            'icon': 'fas fa-check-circle',
            'manage_url': '/admin/Home/communitystory/',
            'add_url': '/admin/Home/communitystory/add/',
            'add_label': 'Story',
            'items': [
                {
                    'title': s.title,
                    'meta': f'By {s.author_name}',
                    'date': s.created_at.strftime('%b %d, %Y') if s.created_at else '',
                    'edit_url': f'/admin/Home/communitystory/{s.id}/change/',
                    'badge': 'Featured' if s.is_featured else '',
                } for s in stories.filter(status='approved').order_by('-created_at')[:7]
            ],
        }]

        nav_links = [
            {'url': '/admin/manage/blog/', 'icon': 'fas fa-blog', 'label': 'Blog', 'count': Blog.objects.filter(is_active=True).count()},
            {'url': '/admin/manage/gallery/', 'icon': 'fas fa-images', 'label': 'Gallery', 'count': Gallery.objects.filter(is_active=True).count()},
            {'url': '/admin/manage/engagement/', 'icon': 'fas fa-poll', 'label': 'Engagement', 'count': Poll.objects.filter(is_active=True).count()},
        ]

        return self._render_manage_page(request, 'Community Stories Management', 'fas fa-book-open', stats, sections, actions, nav_links, 'Manage community-submitted stories, approve pending entries, and feature top stories.')

    # ─── BUSINESS DIRECTORY MANAGEMENT ───
    def manage_businesses(self, request):
        businesses = Business.objects.filter(is_active=True)
        total = businesses.count()
        featured = businesses.filter(is_featured=True).count()
        premium = businesses.filter(is_premium=True).count()
        total_reviews = BusinessReview.objects.count()
        pending_reviews = BusinessReview.objects.filter(is_approved=False).count()
        total_categories = BusinessCategory.objects.count()

        stats = [
            {'count': total, 'label': 'Total Businesses', 'icon': 'fas fa-building', 'color': '#1B5E20'},
            {'count': featured, 'label': 'Featured', 'icon': 'fas fa-star', 'color': '#FF8F00'},
            {'count': premium, 'label': 'Premium Listings', 'icon': 'fas fa-crown', 'color': '#9c27b0'},
            {'count': pending_reviews, 'label': 'Pending Reviews', 'icon': 'fas fa-star-half-alt', 'color': '#dc3545', 'subtitle': f'{total_reviews} total'},
        ]

        listing_counts = {t[0]: businesses.filter(listing_type=t[0]).count() for t in Business.LISTING_TYPES}

        actions = [
            {'url': '/admin/Home/business/add/', 'icon': 'fas fa-plus', 'label': 'Add Business'},
            {'url': '/admin/Home/businesscategory/add/', 'icon': 'fas fa-folder-plus', 'label': 'Add Category'},
        ]

        sections = [{
            'title': 'Recent Businesses',
            'icon': 'fas fa-store',
            'manage_url': '/admin/Home/business/',
            'add_url': '/admin/Home/business/add/',
            'add_label': 'Business',
            'items': [
                {
                    'title': b.title,
                    'meta': f'{b.get_listing_type_display()} | ★ {b.average_rating} ({b.review_count})',
                    'date': b.created_at.strftime('%b %d, %Y') if b.created_at else '',
                    'edit_url': f'/admin/Home/business/{b.id}/change/',
                    'badge': 'Premium' if b.is_premium else ('Featured' if b.is_featured else ''),
                } for b in businesses.order_by('-created_at')[:7]
            ],
        }, {
            'title': 'Pending Reviews',
            'icon': 'fas fa-star-half-alt',
            'manage_url': '/admin/Home/businessreview/',
            'items': [
                {
                    'title': r.author_name,
                    'meta': f'on "{r.business.title[:40]}"' if r.business else '',
                    'date': r.created_at.strftime('%b %d, %Y') if r.created_at else '',
                    'edit_url': f'/admin/Home/businessreview/{r.id}/change/',
                } for r in BusinessReview.objects.filter(is_approved=False).order_by('-created_at')[:7]
            ],
        }, {
            'title': 'Business Categories',
            'icon': 'fas fa-tags',
            'manage_url': '/admin/Home/businesscategory/',
            'add_url': '/admin/Home/businesscategory/add/',
            'add_label': 'Category',
            'items': [
                {
                    'title': c.name,
                    'meta': f'{c.businesses.count()} businesses' if hasattr(c, 'businesses') else '',
                    'date': '',
                    'edit_url': f'/admin/Home/businesscategory/{c.id}/change/',
                } for c in BusinessCategory.objects.all()[:7]
            ],
        }]

        nav_links = [
            {'url': '/admin/manage/packages/', 'icon': 'fas fa-suitcase', 'label': 'Packages', 'count': TravelPackage.objects.filter(is_active=True).count()},
            {'url': '/admin/manage/destinations/', 'icon': 'fas fa-map-marker-alt', 'label': 'Destinations', 'count': Destination.objects.filter(is_active=True).count()},
            {'url': '/admin/manage/communications/', 'icon': 'fas fa-envelope', 'label': 'Messages', 'count': ContactMessage.objects.filter(is_read=False).count()},
        ]

        return self._render_manage_page(request, 'Business Directory Management', 'fas fa-building', stats, sections, actions, nav_links, 'Manage business listings, approve reviews, and organize categories.')

    # ─── TRAVEL PACKAGES MANAGEMENT ───
    def manage_packages(self, request):
        packages = TravelPackage.objects.filter(is_active=True)
        total = packages.count()
        featured = packages.filter(is_featured=True).count()
        total_bookings = BookingInquiry.objects.count()
        unread_bookings = BookingInquiry.objects.filter(is_read=False).count()

        stats = [
            {'count': total, 'label': 'Total Packages', 'icon': 'fas fa-suitcase', 'color': '#1B5E20'},
            {'count': featured, 'label': 'Featured', 'icon': 'fas fa-star', 'color': '#FF8F00'},
            {'count': total_bookings, 'label': 'Total Bookings', 'icon': 'fas fa-calendar-check', 'color': '#4FC3F7'},
            {'count': unread_bookings, 'label': 'Unread Inquiries', 'icon': 'fas fa-envelope', 'color': '#dc3545'},
        ]

        actions = [
            {'url': '/admin/Home/travelpackage/add/', 'icon': 'fas fa-plus', 'label': 'Add Package'},
        ]

        sections = [{
            'title': 'Recent Packages',
            'icon': 'fas fa-suitcase-rolling',
            'manage_url': '/admin/Home/travelpackage/',
            'add_url': '/admin/Home/travelpackage/add/',
            'add_label': 'Package',
            'items': [
                {
                    'title': p.title,
                    'meta': f'{p.duration} | NPR {"{:.0f}".format(p.discounted_price or p.price)}',
                    'date': p.created_at.strftime('%b %d, %Y') if p.created_at else '',
                    'edit_url': f'/admin/Home/travelpackage/{p.id}/change/',
                    'badge': 'Featured' if p.is_featured else '',
                } for p in packages.order_by('-created_at')[:7]
            ],
        }, {
            'title': 'Recent Booking Inquiries',
            'icon': 'fas fa-calendar-check',
            'manage_url': '/admin/Home/bookinginquiry/',
            'items': [
                {
                    'title': b.name,
                    'meta': f'{b.package.title if b.package else "General Inquiry"} | {b.guests} guests',
                    'date': b.created_at.strftime('%b %d, %Y') if b.created_at else '',
                    'edit_url': f'/admin/Home/bookinginquiry/{b.id}/change/',
                    'badge': 'New' if not b.is_read else '',
                } for b in BookingInquiry.objects.order_by('-created_at')[:7]
            ],
        }]

        nav_links = [
            {'url': '/admin/manage/destinations/', 'icon': 'fas fa-map-marker-alt', 'label': 'Destinations', 'count': Destination.objects.filter(is_active=True).count()},
            {'url': '/admin/manage/businesses/', 'icon': 'fas fa-building', 'label': 'Businesses', 'count': Business.objects.filter(is_active=True).count()},
            {'url': '/admin/manage/communications/', 'icon': 'fas fa-envelope', 'label': 'Messages', 'count': ContactMessage.objects.filter(is_read=False).count()},
        ]

        return self._render_manage_page(request, 'Travel Packages Management', 'fas fa-suitcase', stats, sections, actions, nav_links, 'Manage travel packages and view booking inquiries.')

    # ─── ENGAGEMENT MANAGEMENT ───
    def manage_engagement(self, request):
        total_polls = Poll.objects.filter(is_active=True).count()
        total_quizzes = Quiz.objects.filter(is_active=True).count()
        total_contest = PhotoContest.objects.count()
        pending_contest = PhotoContest.objects.filter(is_approved=False).count()
        winner_contest = PhotoContest.objects.filter(is_winner=True).count()

        stats = [
            {'count': total_polls, 'label': 'Active Polls', 'icon': 'fas fa-poll', 'color': '#1B5E20'},
            {'count': total_quizzes, 'label': 'Active Quizzes', 'icon': 'fas fa-question-circle', 'color': '#4FC3F7'},
            {'count': total_contest, 'label': 'Contest Entries', 'icon': 'fas fa-camera', 'color': '#FF8F00'},
            {'count': pending_contest, 'label': 'Pending Approval', 'icon': 'fas fa-clock', 'color': '#dc3545', 'subtitle': f'{winner_contest} winners'},
        ]

        actions = [
            {'url': '/admin/Home/poll/add/', 'icon': 'fas fa-plus', 'label': 'Add Poll'},
            {'url': '/admin/Home/quiz/add/', 'icon': 'fas fa-plus-circle', 'label': 'Add Quiz'},
            {'url': '/admin/Home/photocontest/add/', 'icon': 'fas fa-camera', 'label': 'Add Contest'},
        ]

        sections = [{
            'title': 'Active Polls',
            'icon': 'fas fa-poll-h',
            'manage_url': '/admin/Home/poll/',
            'add_url': '/admin/Home/poll/add/',
            'add_label': 'Poll',
            'items': [
                {
                    'title': p.question[:50],
                    'meta': f'{p.options.count()} options | Ends: {p.ends_at.strftime("%b %d") if p.ends_at else "Never"}',
                    'date': p.created_at.strftime('%b %d, %Y') if p.created_at else '',
                    'edit_url': f'/admin/Home/poll/{p.id}/change/',
                } for p in Poll.objects.filter(is_active=True).order_by('-created_at')[:7]
            ],
        }, {
            'title': 'Active Quizzes',
            'icon': 'fas fa-question',
            'manage_url': '/admin/Home/quiz/',
            'add_url': '/admin/Home/quiz/add/',
            'add_label': 'Quiz',
            'items': [
                {
                    'title': q.title,
                    'meta': f'{q.questions.count()} questions',
                    'date': q.created_at.strftime('%b %d, %Y') if q.created_at else '',
                    'edit_url': f'/admin/Home/quiz/{q.id}/change/',
                } for q in Quiz.objects.filter(is_active=True).order_by('-created_at')[:7]
            ],
        }, {
            'title': 'Photo Contest Entries',
            'icon': 'fas fa-camera-retro',
            'manage_url': '/admin/Home/photocontest/',
            'add_url': '/admin/Home/photocontest/add/',
            'add_label': 'Entry',
            'items': [
                {
                    'title': p.title,
                    'meta': f'By {p.author_name} | {p.vote_count} votes',
                    'date': p.created_at.strftime('%b %d, %Y') if p.created_at else '',
                    'edit_url': f'/admin/Home/photocontest/{p.id}/change/',
                    'badge': 'Winner!' if p.is_winner else ('Pending' if not p.is_approved else ''),
                } for p in PhotoContest.objects.order_by('-vote_count')[:7]
            ],
        }]

        nav_links = [
            {'url': '/admin/manage/stories/', 'icon': 'fas fa-book-open', 'label': 'Stories', 'count': CommunityStory.objects.filter(is_active=True).count()},
            {'url': '/admin/manage/marketing/', 'icon': 'fas fa-share-alt', 'label': 'Marketing', 'count': SocialMediaPost.objects.count()},
            {'url': '/admin/manage/settings/', 'icon': 'fas fa-cog', 'label': 'Settings'},
        ]

        return self._render_manage_page(request, 'Engagement Management', 'fas fa-poll', stats, sections, actions, nav_links, 'Manage polls, quizzes, and photo contests.')

    # ─── MARKETING MANAGEMENT ───
    def manage_marketing(self, request):
        social_posts = SocialMediaPost.objects.all()
        total_social = social_posts.count()
        published = social_posts.filter(status='published').count()
        scheduled = social_posts.filter(status='scheduled').count()
        drafts = social_posts.filter(status='draft').count()
        total_themes = MonthlyTheme.objects.filter(is_active=True).count()
        total_weekly = WeeklyTheme.objects.count()

        stats = [
            {'count': total_social, 'label': 'Social Posts', 'icon': 'fas fa-share-alt', 'color': '#1B5E20'},
            {'count': published, 'label': 'Published', 'icon': 'fas fa-check-circle', 'color': '#198754'},
            {'count': scheduled, 'label': 'Scheduled', 'icon': 'fas fa-clock', 'color': '#4FC3F7'},
            {'count': drafts, 'label': 'Drafts', 'icon': 'fas fa-pen', 'color': '#FF8F00', 'subtitle': f'{total_themes} active themes'},
        ]

        platform_counts = {p[0]: social_posts.filter(platform=p[0]).count() for p in SocialMediaPost.PLATFORM_CHOICES}

        actions = [
            {'url': '/admin/Home/socialmediapost/add/', 'icon': 'fas fa-plus', 'label': 'New Post'},
            {'url': '/admin/Home/monthlytheme/add/', 'icon': 'fas fa-calendar-plus', 'label': 'New Theme'},
        ]

        sections = [{
            'title': 'Recent Social Posts',
            'icon': 'fas fa-share-alt',
            'manage_url': '/admin/Home/socialmediapost/',
            'add_url': '/admin/Home/socialmediapost/add/',
            'add_label': 'Post',
            'items': [
                {
                    'title': p.title,
                    'meta': f'{p.get_platform_display()} | {p.get_post_type_display()}',
                    'date': p.scheduled_date.strftime('%b %d, %Y') if p.scheduled_date else '',
                    'edit_url': f'/admin/Home/socialmediapost/{p.id}/change/',
                    'badge': p.get_status_display(),
                } for p in social_posts.order_by('-scheduled_date', '-created_at')[:7]
            ],
        }, {
            'title': 'Active Monthly Themes',
            'icon': 'fas fa-calendar-alt',
            'manage_url': '/admin/Home/monthlytheme/',
            'add_url': '/admin/Home/monthlytheme/add/',
            'add_label': 'Theme',
            'items': [
                {
                    'title': t.title,
                    'meta': f'{t.month} {t.year} | {t.weekly_themes.count()} weeks',
                    'date': '',
                    'edit_url': f'/admin/Home/monthlytheme/{t.id}/change/',
                } for t in MonthlyTheme.objects.filter(is_active=True).order_by('-year', '-id')[:7]
            ],
        }, {
            'title': 'Platform Distribution',
            'icon': 'fas fa-chart-bar',
            'manage_url': '/admin/Home/socialmediapost/',
            'items': [
                {
                    'title': label,
                    'meta': f'{platform_counts.get(key, 0)} posts',
                    'date': '',
                    'edit_url': f'/admin/Home/socialmediapost/?platform__exact={key}',
                } for key, label in SocialMediaPost.PLATFORM_CHOICES if platform_counts.get(key, 0) > 0
            ],
        }]

        nav_links = [
            {'url': '/admin/manage/engagement/', 'icon': 'fas fa-poll', 'label': 'Engagement', 'count': Poll.objects.filter(is_active=True).count()},
            {'url': '/admin/manage/blog/', 'icon': 'fas fa-blog', 'label': 'Blog', 'count': Blog.objects.filter(is_active=True).count()},
            {'url': '/admin/manage/gallery/', 'icon': 'fas fa-images', 'label': 'Gallery', 'count': Gallery.objects.filter(is_active=True).count()},
        ]

        return self._render_manage_page(request, 'Marketing & Planning Management', 'fas fa-share-alt', stats, sections, actions, nav_links, 'Manage social media posts, monthly themes, and weekly content plans.')

    # ─── COMMUNICATIONS MANAGEMENT ───
    def manage_communications(self, request):
        total_messages = ContactMessage.objects.count()
        unread_messages = ContactMessage.objects.filter(is_read=False).count()
        total_subscribers = NewsletterSubscriber.objects.count()
        active_subscribers = NewsletterSubscriber.objects.filter(is_active=True).count()

        stats = [
            {'count': total_messages, 'label': 'Total Messages', 'icon': 'fas fa-envelope', 'color': '#1B5E20'},
            {'count': unread_messages, 'label': 'Unread', 'icon': 'fas fa-envelope-open', 'color': '#dc3545'},
            {'count': total_subscribers, 'label': 'Subscribers', 'icon': 'fas fa-users', 'color': '#4FC3F7'},
            {'count': active_subscribers, 'label': 'Active Subscribers', 'icon': 'fas fa-user-check', 'color': '#198754'},
        ]

        actions = [
            {'url': '/admin/Home/contactmessage/', 'icon': 'fas fa-inbox', 'label': 'View Messages'},
            {'url': '/admin/Home/newslettersubscriber/', 'icon': 'fas fa-mail-bulk', 'label': 'Manage Subscribers'},
        ]

        sections = [{
            'title': 'Unread Messages',
            'icon': 'fas fa-envelope',
            'manage_url': '/admin/Home/contactmessage/?is_read__exact=0',
            'empty_label': 'unread messages',
            'items': [
                {
                    'title': m.name,
                    'meta': m.subject or 'No subject',
                    'date': m.created_at.strftime('%b %d, %Y') if m.created_at else '',
                    'edit_url': f'/admin/Home/contactmessage/{m.id}/change/',
                    'badge': 'New',
                } for m in ContactMessage.objects.filter(is_read=False).order_by('-created_at')[:7]
            ],
        }, {
            'title': 'Recent Subscribers',
            'icon': 'fas fa-user-plus',
            'manage_url': '/admin/Home/newslettersubscriber/',
            'items': [
                {
                    'title': s.email,
                    'meta': 'Active' if s.is_active else 'Inactive',
                    'date': s.subscribed_at.strftime('%b %d, %Y') if s.subscribed_at else '',
                    'edit_url': f'/admin/Home/newslettersubscriber/{s.id}/change/',
                } for s in NewsletterSubscriber.objects.order_by('-subscribed_at')[:7]
            ],
        }, {
            'title': 'All Messages',
            'icon': 'fas fa-inbox',
            'manage_url': '/admin/Home/contactmessage/',
            'items': [
                {
                    'title': m.name,
                    'meta': m.subject or 'No subject',
                    'date': m.created_at.strftime('%b %d, %Y') if m.created_at else '',
                    'edit_url': f'/admin/Home/contactmessage/{m.id}/change/',
                } for m in ContactMessage.objects.order_by('-created_at')[:7]
            ],
        }]

        nav_links = [
            {'url': '/admin/manage/businesses/', 'icon': 'fas fa-building', 'label': 'Businesses', 'count': Business.objects.filter(is_active=True).count()},
            {'url': '/admin/manage/packages/', 'icon': 'fas fa-suitcase', 'label': 'Packages', 'count': TravelPackage.objects.filter(is_active=True).count()},
            {'url': '/admin/manage/settings/', 'icon': 'fas fa-cog', 'label': 'Settings'},
        ]

        return self._render_manage_page(request, 'Communications Management', 'fas fa-envelope', stats, sections, actions, nav_links, 'View contact messages and manage newsletter subscribers.')

    # ─── SETTINGS MANAGEMENT ───
    def manage_settings(self, request):
        settings_count = SiteSetting.objects.count()
        ad_spaces = AdSpace.objects.filter(is_active=True).count()
        testimonials = Testimonial.objects.filter(is_active=True).count()
        categories = Category.objects.filter(is_active=True).count()

        stats = [
            {'count': settings_count, 'label': 'Site Settings', 'icon': 'fas fa-cog', 'color': '#1B5E20'},
            {'count': ad_spaces, 'label': 'Active Ad Spaces', 'icon': 'fas fa-ad', 'color': '#FF8F00'},
            {'count': testimonials, 'label': 'Testimonials', 'icon': 'fas fa-quote-right', 'color': '#4FC3F7'},
            {'count': categories, 'label': 'Categories', 'icon': 'fas fa-folder', 'color': '#9c27b0'},
        ]

        actions = [
            {'url': '/admin/Home/sitesetting/add/', 'icon': 'fas fa-plus', 'label': 'Add Setting'},
            {'url': '/admin/Home/adspace/add/', 'icon': 'fas fa-ad', 'label': 'Add Ad'},
            {'url': '/admin/Home/testimonial/add/', 'icon': 'fas fa-quote-left', 'label': 'Add Testimonial'},
        ]

        total_ratings = Rating.objects.count()

        stats = [
            {'count': settings_count, 'label': 'Site Settings', 'icon': 'fas fa-cog', 'color': '#1B5E20'},
            {'count': ad_spaces, 'label': 'Active Ad Spaces', 'icon': 'fas fa-ad', 'color': '#FF8F00'},
            {'count': testimonials, 'label': 'Testimonials', 'icon': 'fas fa-quote-right', 'color': '#4FC3F7'},
            {'count': categories + total_ratings, 'label': 'Categories & Ratings', 'icon': 'fas fa-folder', 'color': '#9c27b0', 'subtitle': f'{total_ratings} ratings'},
        ]

        actions = [
            {'url': '/admin/Home/sitesetting/add/', 'icon': 'fas fa-plus', 'label': 'Add Setting'},
            {'url': '/admin/Home/adspace/add/', 'icon': 'fas fa-ad', 'label': 'Add Ad'},
            {'url': '/admin/Home/testimonial/add/', 'icon': 'fas fa-quote-left', 'label': 'Add Testimonial'},
            {'url': '/admin/Home/rating/add/', 'icon': 'fas fa-star', 'label': 'Add Rating'},
        ]

        sections = [{
            'title': 'Site Settings',
            'icon': 'fas fa-cogs',
            'manage_url': '/admin/Home/sitesetting/',
            'add_url': '/admin/Home/sitesetting/add/',
            'add_label': 'Setting',
            'items': [
                {
                    'title': s.key,
                    'meta': s.value[:50] if s.value else '',
                    'date': '',
                    'edit_url': f'/admin/Home/sitesetting/{s.id}/change/',
                } for s in SiteSetting.objects.all()[:7]
            ],
        }, {
            'title': 'Active Ad Spaces',
            'icon': 'fas fa-ad',
            'manage_url': '/admin/Home/adspace/',
            'add_url': '/admin/Home/adspace/add/',
            'add_label': 'Ad',
            'items': [
                {
                    'title': a.title,
                    'meta': a.get_position_display() if a.position else '',
                    'date': '',
                    'edit_url': f'/admin/Home/adspace/{a.id}/change/',
                } for a in AdSpace.objects.filter(is_active=True)[:7]
            ],
        }, {
            'title': 'Featured Testimonials',
            'icon': 'fas fa-quote-right',
            'manage_url': '/admin/Home/testimonial/',
            'add_url': '/admin/Home/testimonial/add/',
            'add_label': 'Testimonial',
            'items': [
                {
                    'title': t.name,
                    'meta': f'★ {t.rating}/5 | {t.title or ""}',
                    'date': t.created_at.strftime('%b %d, %Y') if t.created_at else '',
                    'edit_url': f'/admin/Home/testimonial/{t.id}/change/',
                    'badge': 'Featured' if t.is_featured else '',
                } for t in Testimonial.objects.filter(is_active=True).order_by('-is_featured', '-created_at')[:7]
            ],
        }]

        nav_links = [
            {'url': '/admin/manage/communications/', 'icon': 'fas fa-envelope', 'label': 'Messages', 'count': ContactMessage.objects.filter(is_read=False).count()},
            {'url': '/admin/manage/marketing/', 'icon': 'fas fa-share-alt', 'label': 'Marketing', 'count': SocialMediaPost.objects.count()},
        ]

        return self._render_manage_page(request, 'Settings & Configuration', 'fas fa-cog', stats, sections, actions, nav_links, 'Manage site settings, ad spaces, testimonials, categories, and tags.')

    # ─── PHASE 1: NEW MANAGEMENT VIEWS ───

    def manage_caste_communities(self, request):
        communities = CasteCommunity.objects.filter(is_active=True)
        total = communities.count()
        featured = communities.filter(is_featured=True).count()
        total_images = CasteCommunityImage.objects.count()

        stats = [
            {'count': total, 'label': 'Total Communities', 'icon': 'fas fa-users', 'color': '#1B5E20'},
            {'count': featured, 'label': 'Featured', 'icon': 'fas fa-star', 'color': '#FF8F00'},
            {'count': total_images, 'label': 'Gallery Images', 'icon': 'fas fa-images', 'color': '#4FC3F7'},
        ]

        actions = [
            {'url': '/admin/Home/castecommunity/add/', 'icon': 'fas fa-plus', 'label': 'Add Community'},
        ]

        recent = communities.order_by('-created_at')[:10]
        sections = [{
            'title': 'Recent Communities',
            'icon': 'fas fa-user-friends',
            'manage_url': '/admin/Home/castecommunity/',
            'add_url': '/admin/Home/castecommunity/add/',
            'add_label': 'Community',
            'items': [
                {
                    'title': c.name,
                    'meta': f'{c.region} | {c.visit_count} views',
                    'date': c.created_at.strftime('%b %d, %Y') if c.created_at else '',
                    'edit_url': f'/admin/Home/castecommunity/{c.id}/change/',
                    'badge': 'Featured' if c.is_featured else '',
                } for c in recent
            ],
        }, {
            'title': 'Recent Images',
            'icon': 'fas fa-images',
            'manage_url': '/admin/Home/castecommunityimage/',
            'add_url': '/admin/Home/castecommunityimage/add/',
            'add_label': 'Image',
            'items': [
                {
                    'title': img.alt_text or f'Image #{img.id}',
                    'meta': img.community.name,
                    'date': '',
                    'edit_url': f'/admin/Home/castecommunityimage/{img.id}/change/',
                } for img in CasteCommunityImage.objects.order_by('-id')[:7]
            ],
        }]

        nav_links = [
            {'url': '/admin/manage/culture/', 'icon': 'fas fa-landmark', 'label': 'Culture', 'count': Culture.objects.filter(is_active=True).count()},
            {'url': '/admin/manage/festivals/', 'icon': 'fas fa-calendar-alt', 'label': 'Festivals', 'count': Festival.objects.filter(is_active=True).count()},
            {'url': '/admin/manage/hidden-gems/', 'icon': 'fas fa-gem', 'label': 'Hidden Gems', 'count': HiddenGem.objects.filter(is_active=True).count()},
        ]

        return self._render_manage_page(request, 'Caste Communities Management', 'fas fa-users', stats, sections, actions, nav_links, 'Manage caste/community profiles, histories, traditions, and cultural heritage of Far West Nepal.')

    def manage_festivals(self, request):
        festivals = Festival.objects.filter(is_active=True)
        total = festivals.count()
        featured = festivals.filter(is_featured=True).count()
        recurring = festivals.filter(is_recurring=True).count()
        total_images = FestivalImage.objects.count()

        type_counts = {t[0]: festivals.filter(festival_type=t[0]).count() for t in Festival.FESTIVAL_TYPES}

        stats = [
            {'count': total, 'label': 'Total Festivals', 'icon': 'fas fa-calendar-alt', 'color': '#1B5E20'},
            {'count': featured, 'label': 'Featured', 'icon': 'fas fa-star', 'color': '#FF8F00'},
            {'count': recurring, 'label': 'Recurring', 'icon': 'fas fa-sync', 'color': '#4FC3F7'},
            {'count': total_images, 'label': 'Gallery Images', 'icon': 'fas fa-images', 'color': '#9c27b0'},
        ]

        actions = [
            {'url': '/admin/Home/festival/add/', 'icon': 'fas fa-plus', 'label': 'Add Festival'},
        ]

        # Upcoming festivals (by month/day)
        from datetime import date
        today = date.today()
        upcoming = festivals.filter(
            models.Q(start_month__gt=today.month) |
            models.Q(start_month=today.month, start_day__gte=today.day)
        ).order_by('start_month', 'start_day')[:7]

        sections = [{
            'title': 'Upcoming Festivals',
            'icon': 'fas fa-calendar-day',
            'manage_url': '/admin/Home/festival/',
            'add_url': '/admin/Home/festival/add/',
            'add_label': 'Festival',
            'items': [
                {
                    'title': f.name,
                    'meta': f'{f.get_festival_type_display()} | {f.start_month:02d}-{f.start_day:02d} | {f.location}',
                    'date': f'{f.start_month:02d}-{f.start_day:02d}',
                    'edit_url': f'/admin/Home/festival/{f.id}/change/',
                    'badge': 'Featured' if f.is_featured else '',
                } for f in upcoming
            ],
        }, {
            'title': 'Festival Types',
            'icon': 'fas fa-tags',
            'manage_url': '/admin/Home/festival/',
            'items': [
                {
                    'title': label,
                    'meta': f'{type_counts.get(key, 0)} festivals',
                    'date': '',
                    'edit_url': f'/admin/Home/festival/?festival_type__exact={key}',
                } for key, label in Festival.FESTIVAL_TYPES if type_counts.get(key, 0) > 0
            ],
        }, {
            'title': 'Recent Images',
            'icon': 'fas fa-images',
            'manage_url': '/admin/Home/festivalimage/',
            'add_url': '/admin/Home/festivalimage/add/',
            'add_label': 'Image',
            'items': [
                {
                    'title': img.alt_text or f'Image #{img.id}',
                    'meta': img.festival.name,
                    'date': '',
                    'edit_url': f'/admin/Home/festivalimage/{img.id}/change/',
                } for img in FestivalImage.objects.order_by('-id')[:7]
            ],
        }]

        nav_links = [
            {'url': '/admin/manage/culture/', 'icon': 'fas fa-landmark', 'label': 'Culture', 'count': Culture.objects.filter(is_active=True).count()},
            {'url': '/admin/manage/caste-communities/', 'icon': 'fas fa-users', 'label': 'Communities', 'count': CasteCommunity.objects.filter(is_active=True).count()},
            {'url': '/admin/manage/events/', 'icon': 'fas fa-calendar', 'label': 'Events', 'count': Event.objects.filter(is_active=True).count()},
        ]

        return self._render_manage_page(request, 'Festivals Management', 'fas fa-calendar-alt', stats, sections, actions, nav_links, 'Manage festivals and cultural celebrations across Far West Nepal with dates, rituals, and significance.')

    def manage_hidden_gems(self, request):
        gems = HiddenGem.objects.filter(is_active=True)
        total = gems.count()
        featured = gems.filter(is_featured=True).count()
        hidden = gems.filter(is_hidden=True).count()
        total_images = HiddenGemImage.objects.count()

        type_counts = {t[0]: gems.filter(gem_type=t[0]).count() for t in HiddenGem.GEM_TYPES}
        district_counts = gems.values('district').annotate(count=models.Count('id')).order_by('-count')
        difficulty_counts = {d[0]: gems.filter(difficulty=d[0]).count() for d in HiddenGem.DIFFICULTY_LEVELS}

        stats = [
            {'count': total, 'label': 'Total Hidden Gems', 'icon': 'fas fa-gem', 'color': '#1B5E20'},
            {'count': featured, 'label': 'Featured', 'icon': 'fas fa-star', 'color': '#FF8F00'},
            {'count': hidden, 'label': 'Truly Hidden', 'icon': 'fas fa-eye-slash', 'color': '#4FC3F7'},
            {'count': total_images, 'label': 'Gallery Images', 'icon': 'fas fa-images', 'color': '#9c27b0'},
        ]

        actions = [
            {'url': '/admin/Home/hiddengem/add/', 'icon': 'fas fa-plus', 'label': 'Add Hidden Gem'},
        ]

        recent = gems.order_by('-created_at')[:10]
        sections = [{
            'title': 'Recent Hidden Gems',
            'icon': 'fas fa-map-pin',
            'manage_url': '/admin/Home/hiddengem/',
            'add_url': '/admin/Home/hiddengem/add/',
            'add_label': 'Gem',
            'items': [
                {
                    'title': g.name,
                    'meta': f'{g.get_gem_type_display()} | {g.district} | {g.get_difficulty_display()}',
                    'date': g.created_at.strftime('%b %d, %Y') if g.created_at else '',
                    'edit_url': f'/admin/Home/hiddengem/{g.id}/change/',
                    'badge': 'Featured' if g.is_featured else ('Hidden' if g.is_hidden else ''),
                } for g in recent
            ],
        }, {
            'title': 'By District',
            'icon': 'fas fa-map-marked-alt',
            'manage_url': '/admin/Home/hiddengem/',
            'items': [
                {
                    'title': d['district'],
                    'meta': f'{d["count"]} gems',
                    'date': '',
                    'edit_url': f'/admin/Home/hiddengem/?district__exact={d["district"]}',
                } for d in district_counts[:10]
            ],
        }, {
            'title': 'By Type',
            'icon': 'fas fa-tags',
            'manage_url': '/admin/Home/hiddengem/',
            'items': [
                {
                    'title': label,
                    'meta': f'{type_counts.get(key, 0)} gems',
                    'date': '',
                    'edit_url': f'/admin/Home/hiddengem/?gem_type__exact={key}',
                } for key, label in HiddenGem.GEM_TYPES if type_counts.get(key, 0) > 0
            ],
        }, {
            'title': 'By Difficulty',
            'icon': 'fas fa-signal',
            'manage_url': '/admin/Home/hiddengem/',
            'items': [
                {
                    'title': label,
                    'meta': f'{difficulty_counts.get(key, 0)} gems',
                    'date': '',
                    'edit_url': f'/admin/Home/hiddengem/?difficulty__exact={key}',
                } for key, label in HiddenGem.DIFFICULTY_LEVELS if difficulty_counts.get(key, 0) > 0
            ],
        }]

        nav_links = [
            {'url': '/admin/manage/destinations/', 'icon': 'fas fa-map-marker-alt', 'label': 'Destinations', 'count': Destination.objects.filter(is_active=True).count()},
            {'url': '/admin/manage/adventures/', 'icon': 'fas fa-hiking', 'label': 'Adventures', 'count': Adventure.objects.filter(is_active=True).count()},
            {'url': '/admin/manage/itineraries/', 'icon': 'fas fa-route', 'label': 'Itineraries', 'count': Itinerary.objects.filter(is_active=True).count()},
        ]

        return self._render_manage_page(request, 'Hidden Gems Management', 'fas fa-gem', stats, sections, actions, nav_links, 'Manage off-the-beaten-path destinations across Sudurpashchim Province - lakes, viewpoints, villages, temples, and more.')

    def manage_itineraries(self, request):
        itineraries = Itinerary.objects.filter(is_active=True)
        total = itineraries.count()
        featured = itineraries.filter(is_featured=True).count()
        total_images = ItineraryImage.objects.count()

        region_counts = {r[0]: itineraries.filter(region=r[0]).count() for r in Itinerary.REGIONS}
        difficulty_counts = {d[0]: itineraries.filter(difficulty=d[0]).count() for d in Itinerary.DIFFICULTY_LEVELS}

        stats = [
            {'count': total, 'label': 'Total Itineraries', 'icon': 'fas fa-route', 'color': '#1B5E20'},
            {'count': featured, 'label': 'Featured', 'icon': 'fas fa-star', 'color': '#FF8F00'},
            {'count': total_images, 'label': 'Gallery Images', 'icon': 'fas fa-images', 'color': '#4FC3F7'},
        ]

        actions = [
            {'url': '/admin/Home/itinerary/add/', 'icon': 'fas fa-plus', 'label': 'Add Itinerary'},
        ]

        recent = itineraries.order_by('-created_at')[:10]
        sections = [{
            'title': 'Recent Itineraries',
            'icon': 'fas fa-map-marked-alt',
            'manage_url': '/admin/Home/itinerary/',
            'add_url': '/admin/Home/itinerary/add/',
            'add_label': 'Itinerary',
            'items': [
                {
                    'title': i.title,
                    'meta': f'{i.duration_days} days | {i.get_region_display()} | {i.get_difficulty_display()}',
                    'date': i.created_at.strftime('%b %d, %Y') if i.created_at else '',
                    'edit_url': f'/admin/Home/itinerary/{i.id}/change/',
                    'badge': 'Featured' if i.is_featured else '',
                } for i in recent
            ],
        }, {
            'title': 'By Region',
            'icon': 'fas fa-globe',
            'manage_url': '/admin/Home/itinerary/',
            'items': [
                {
                    'title': label,
                    'meta': f'{region_counts.get(key, 0)} itineraries',
                    'date': '',
                    'edit_url': f'/admin/Home/itinerary/?region__exact={key}',
                } for key, label in Itinerary.REGIONS if region_counts.get(key, 0) > 0
            ],
        }, {
            'title': 'By Difficulty',
            'icon': 'fas fa-signal',
            'manage_url': '/admin/Home/itinerary/',
            'items': [
                {
                    'title': label,
                    'meta': f'{difficulty_counts.get(key, 0)} itineraries',
                    'date': '',
                    'edit_url': f'/admin/Home/itinerary/?difficulty__exact={key}',
                } for key, label in Itinerary.DIFFICULTY_LEVELS if difficulty_counts.get(key, 0) > 0
            ],
        }]

        nav_links = [
            {'url': '/admin/manage/destinations/', 'icon': 'fas fa-map-marker-alt', 'label': 'Destinations', 'count': Destination.objects.filter(is_active=True).count()},
            {'url': '/admin/manage/hidden-gems/', 'icon': 'fas fa-gem', 'label': 'Hidden Gems', 'count': HiddenGem.objects.filter(is_active=True).count()},
            {'url': '/admin/manage/adventures/', 'icon': 'fas fa-hiking', 'label': 'Adventures', 'count': Adventure.objects.filter(is_active=True).count()},
        ]

        return self._render_manage_page(request, 'Itineraries Management', 'fas fa-route', stats, sections, actions, nav_links, 'Manage multi-day travel itineraries for Bajhang, Saipal, Api, Khaptad, Ramaroshan, and Far West Nepal.')

    def manage_affiliate_partners(self, request):
        partners = AffiliatePartner.objects.all()
        total = partners.count()
        active = partners.filter(is_active=True).count()
        featured = partners.filter(is_featured=True).count()

        type_counts = {t[0]: partners.filter(partner_type=t[0]).count() for t in AffiliatePartner.PARTNER_TYPES}

        stats = [
            {'count': total, 'label': 'Total Partners', 'icon': 'fas fa-handshake', 'color': '#1B5E20'},
            {'count': active, 'label': 'Active', 'icon': 'fas fa-check-circle', 'color': '#198754'},
            {'count': featured, 'label': 'Featured', 'icon': 'fas fa-star', 'color': '#FF8F00'},
        ]

        actions = [
            {'url': '/admin/Home/affiliatepartner/add/', 'icon': 'fas fa-plus', 'label': 'Add Partner'},
        ]

        recent = partners.order_by('-created_at')[:10]
        sections = [{
            'title': 'Recent Partners',
            'icon': 'fas fa-link',
            'manage_url': '/admin/Home/affiliatepartner/',
            'add_url': '/admin/Home/affiliatepartner/add/',
            'add_label': 'Partner',
            'items': [
                {
                    'title': p.name,
                    'meta': f'{p.get_partner_type_display()} | {p.commission_rate}',
                    'date': p.created_at.strftime('%b %d, %Y') if p.created_at else '',
                    'edit_url': f'/admin/Home/affiliatepartner/{p.id}/change/',
                    'badge': 'Featured' if p.is_featured else ('Active' if p.is_active else 'Inactive'),
                } for p in recent
            ],
        }, {
            'title': 'By Type',
            'icon': 'fas fa-tags',
            'manage_url': '/admin/Home/affiliatepartner/',
            'items': [
                {
                    'title': label,
                    'meta': f'{type_counts.get(key, 0)} partners',
                    'date': '',
                    'edit_url': f'/admin/Home/affiliatepartner/?partner_type__exact={key}',
                } for key, label in AffiliatePartner.PARTNER_TYPES if type_counts.get(key, 0) > 0
            ],
        }]

        nav_links = [
            {'url': '/admin/manage/businesses/', 'icon': 'fas fa-building', 'label': 'Businesses', 'count': Business.objects.filter(is_active=True).count()},
            {'url': '/admin/manage/marketing/', 'icon': 'fas fa-share-alt', 'label': 'Marketing', 'count': SocialMediaPost.objects.count()},
            {'url': '/admin/manage/settings/', 'icon': 'fas fa-cog', 'label': 'Settings'},
        ]

        return self._render_manage_page(request, 'Affiliate Partners Management', 'fas fa-handshake', stats, sections, actions, nav_links, 'Manage affiliate partnerships for monetization - booking platforms, gear shops, insurance, guides, and more.')


admin_site = MyAdminSite(name='admin')


class DestinationImageInline(admin.TabularInline):
    model = DestinationImage
    extra = 1
    max_num = 20

class DestinationFaqInline(admin.TabularInline):
    model = DestinationFaq
    extra = 1

class AdventureImageInline(admin.TabularInline):
    model = AdventureImage
    extra = 1

class GalleryImageInline(admin.TabularInline):
    model = GalleryImage
    extra = 1

class StoryImageInline(admin.TabularInline):
    model = StoryImage
    extra = 1

class BusinessImageInline(admin.TabularInline):
    model = BusinessImage
    extra = 1

class PollOptionInline(admin.TabularInline):
    model = PollOption
    extra = 2

class QuizQuestionInline(admin.TabularInline):
    model = QuizQuestion
    extra = 2

class WeeklyThemeInline(admin.TabularInline):
    model = WeeklyTheme
    extra = 1


# ─── PHASE 1: NEW MODEL INLINES ───
class CasteCommunityImageInline(admin.TabularInline):
    model = CasteCommunityImage
    extra = 1
    max_num = 15


class FestivalImageInline(admin.TabularInline):
    model = FestivalImage
    extra = 1
    max_num = 15


class HiddenGemImageInline(admin.TabularInline):
    model = HiddenGemImage
    extra = 1
    max_num = 20


class ItineraryImageInline(admin.TabularInline):
    model = ItineraryImage
    extra = 1
    max_num = 20


@admin.register(Destination)
class DestinationAdmin(admin.ModelAdmin):
    list_display = ['title', 'location', 'is_featured', 'is_weekly_featured', 'visit_count', 'is_active']
    list_filter = ['is_featured', 'is_weekly_featured', 'is_active']
    search_fields = ['title', 'description', 'location']
    prepopulated_fields = {'slug': ('title',)}
    inlines = [DestinationImageInline, DestinationFaqInline]
    list_per_page = 20
    date_hierarchy = 'created_at'


@admin.register(Adventure)
class AdventureAdmin(admin.ModelAdmin):
    list_display = ['title', 'activity_type', 'difficulty', 'duration', 'location', 'is_featured', 'is_active']
    list_filter = ['activity_type', 'difficulty', 'is_featured', 'is_active']
    search_fields = ['title', 'location', 'description']
    prepopulated_fields = {'slug': ('title',)}
    inlines = [AdventureImageInline]
    list_per_page = 20


@admin.register(Culture)
class CultureAdmin(admin.ModelAdmin):
    list_display = ['title', 'culture_type', 'is_featured', 'is_active']
    list_filter = ['culture_type', 'is_featured', 'is_active']
    search_fields = ['title', 'description']
    prepopulated_fields = {'slug': ('title',)}
    list_per_page = 20


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ['title', 'start_date', 'location', 'is_upcoming', 'is_featured', 'is_active']
    list_filter = ['is_upcoming', 'is_featured', 'is_active']
    search_fields = ['title', 'location', 'description']
    prepopulated_fields = {'slug': ('title',)}
    date_hierarchy = 'start_date'
    list_per_page = 20


@admin.register(Blog)
class BlogAdmin(admin.ModelAdmin):
    list_display = ['title', 'category', 'author', 'published_at', 'is_featured', 'visit_count', 'is_active']
    list_filter = ['category', 'is_featured', 'is_active', 'published_at']
    search_fields = ['title', 'content', 'short_description']
    prepopulated_fields = {'slug': ('title',)}
    date_hierarchy = 'published_at'
    list_per_page = 20


@admin.register(BlogCategory)
class BlogCategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'description']
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Gallery)
class GalleryAdmin(admin.ModelAdmin):
    list_display = ['title', 'created_at', 'image_count']
    prepopulated_fields = {'slug': ('title',)}
    inlines = [GalleryImageInline]

    def image_count(self, obj):
        return obj.images.count()
    image_count.short_description = 'Images'


@admin.register(GalleryImage)
class GalleryImageAdmin(admin.ModelAdmin):
    list_display = ['gallery', 'alt_text', 'is_video', 'sort_order']
    list_filter = ['gallery', 'is_video']
    search_fields = ['alt_text', 'caption']


@admin.register(VideoHighlight)
class VideoHighlightAdmin(admin.ModelAdmin):
    list_display = ['title', 'duration', 'is_featured', 'is_active']
    list_filter = ['is_featured', 'is_active']
    search_fields = ['title', 'description']


@admin.register(Testimonial)
class TestimonialAdmin(admin.ModelAdmin):
    list_display = ['name', 'title', 'rating', 'is_featured', 'is_active']
    list_filter = ['rating', 'is_featured', 'is_active']
    list_editable = ['is_featured']


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ['name', 'email', 'subject', 'is_read', 'created_at']
    list_filter = ['is_read']
    search_fields = ['name', 'email', 'subject', 'message']
    date_hierarchy = 'created_at'
    list_per_page = 20
    actions = ['mark_as_read']

    @admin.action(description='Mark selected as read')
    def mark_as_read(self, request, queryset):
        queryset.update(is_read=True)


@admin.register(CommunityStory)
class CommunityStoryAdmin(admin.ModelAdmin):
    list_display = ['title', 'author_name', 'status', 'is_featured', 'created_at']
    list_filter = ['status', 'is_featured']
    search_fields = ['title', 'author_name', 'content']
    list_editable = ['status', 'is_featured']
    inlines = [StoryImageInline]
    actions = ['approve_stories']

    @admin.action(description='Approve selected stories')
    def approve_stories(self, request, queryset):
        queryset.update(status='approved')


@admin.register(Business)
class BusinessAdmin(admin.ModelAdmin):
    list_display = ['title', 'listing_type', 'is_featured', 'is_premium', 'average_rating', 'is_active']
    list_filter = ['listing_type', 'is_featured', 'is_premium', 'is_active']
    search_fields = ['title', 'description', 'address']
    inlines = [BusinessImageInline]
    list_per_page = 20


@admin.register(BusinessCategory)
class BusinessCategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'icon', 'is_active']
    prepopulated_fields = {'slug': ('name',)}


@admin.register(BusinessReview)
class BusinessReviewAdmin(admin.ModelAdmin):
    list_display = ['author_name', 'business', 'rating', 'is_approved', 'created_at']
    list_filter = ['rating', 'is_approved']
    list_editable = ['is_approved']
    actions = ['approve_reviews']

    @admin.action(description='Approve selected reviews')
    def approve_reviews(self, request, queryset):
        queryset.update(is_approved=True)


@admin.register(TravelPackage)
class TravelPackageAdmin(admin.ModelAdmin):
    list_display = ['title', 'destination', 'duration', 'price', 'discounted_price', 'is_featured', 'is_active']
    list_filter = ['destination', 'is_featured', 'is_active']
    list_editable = ['is_featured']
    list_per_page = 20


@admin.register(BookingInquiry)
class BookingInquiryAdmin(admin.ModelAdmin):
    list_display = ['name', 'email', 'phone', 'package', 'guests', 'is_read', 'created_at']
    list_filter = ['is_read', 'package']
    search_fields = ['name', 'email', 'message']
    date_hierarchy = 'created_at'
    list_per_page = 20
    actions = ['mark_as_read']

    @admin.action(description='Mark as read')
    def mark_as_read(self, request, queryset):
        queryset.update(is_read=True)


@admin.register(NewsletterSubscriber)
class NewsletterSubscriberAdmin(admin.ModelAdmin):
    list_display = ['email', 'is_active', 'subscribed_at']
    list_filter = ['is_active']


@admin.register(MonthlyTheme)
class MonthlyThemeAdmin(admin.ModelAdmin):
    list_display = ['title', 'month', 'year', 'is_active']
    list_filter = ['is_active', 'year']
    prepopulated_fields = {'slug': ('title',)}
    inlines = [WeeklyThemeInline]


@admin.register(WeeklyTheme)
class WeeklyThemeAdmin(admin.ModelAdmin):
    list_display = ['title', 'monthly_theme', 'week_number']
    list_filter = ['monthly_theme']


@admin.register(SocialMediaPost)
class SocialMediaPostAdmin(admin.ModelAdmin):
    list_display = ['title', 'platform', 'post_type', 'status', 'scheduled_date']
    list_filter = ['platform', 'post_type', 'status']
    list_editable = ['status']
    search_fields = ['title', 'caption']


@admin.register(Poll)
class PollAdmin(admin.ModelAdmin):
    list_display = ['question', 'is_active', 'ends_at']
    inlines = [PollOptionInline]


@admin.register(Quiz)
class QuizAdmin(admin.ModelAdmin):
    list_display = ['title', 'is_active']
    inlines = [QuizQuestionInline]


@admin.register(PhotoContest)
class PhotoContestAdmin(admin.ModelAdmin):
    list_display = ['title', 'author_name', 'is_winner', 'is_approved', 'vote_count']
    list_filter = ['is_winner', 'is_approved']
    list_editable = ['is_approved', 'is_winner']
    actions = ['approve_entries']

    @admin.action(description='Approve selected entries')
    def approve_entries(self, request, queryset):
        queryset.update(is_approved=True)


@admin.register(AdSpace)
class AdSpaceAdmin(admin.ModelAdmin):
    list_display = ['title', 'position', 'is_active', 'start_date', 'end_date']
    list_filter = ['position', 'is_active']


@admin.register(SiteSetting)
class SiteSettingAdmin(admin.ModelAdmin):
    list_display = ['key', 'value']
    search_fields = ['key']


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'icon', 'is_active']
    list_editable = ['is_active']
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug']
    prepopulated_fields = {'slug': ('name',)}


@admin.register(BlogComment)
class BlogCommentAdmin(admin.ModelAdmin):
    list_display = ['name', 'blog', 'is_approved', 'created_at']
    list_filter = ['is_approved']
    list_editable = ['is_approved']
    actions = ['approve_comments']

    @admin.action(description='Approve selected comments')
    def approve_comments(self, request, queryset):
        queryset.update(is_approved=True)


# ─── PHASE 1: NEW MODEL ADMIN CLASSES ───

@admin.register(CasteCommunity)
class CasteCommunityAdmin(admin.ModelAdmin):
    list_display = ['name', 'region', 'is_featured', 'visit_count', 'is_active']
    list_filter = ['is_featured', 'is_active']
    search_fields = ['name', 'region', 'description', 'history']
    prepopulated_fields = {'slug': ('name',)}
    inlines = [CasteCommunityImageInline]
    list_per_page = 20
    list_editable = ['is_featured']
    date_hierarchy = 'created_at'


@admin.register(CasteCommunityImage)
class CasteCommunityImageAdmin(admin.ModelAdmin):
    list_display = ['community', 'alt_text', 'sort_order']
    list_filter = ['community']
    search_fields = ['alt_text', 'caption']


@admin.register(Festival)
class FestivalAdmin(admin.ModelAdmin):
    list_display = ['name', 'festival_type', 'start_month', 'start_day', 'location', 'is_featured', 'is_active']
    list_filter = ['festival_type', 'is_featured', 'is_active', 'is_recurring']
    search_fields = ['name', 'description', 'location', 'districts']
    prepopulated_fields = {'slug': ('name',)}
    inlines = [FestivalImageInline]
    list_per_page = 20
    list_editable = ['is_featured']
    date_hierarchy = 'created_at'


@admin.register(FestivalImage)
class FestivalImageAdmin(admin.ModelAdmin):
    list_display = ['festival', 'alt_text', 'sort_order']
    list_filter = ['festival']
    search_fields = ['alt_text', 'caption']


@admin.register(HiddenGem)
class HiddenGemAdmin(admin.ModelAdmin):
    list_display = ['name', 'gem_type', 'district', 'municipality', 'difficulty', 'altitude', 'is_featured', 'is_hidden', 'is_active']
    list_filter = ['gem_type', 'district', 'difficulty', 'is_featured', 'is_hidden', 'is_active']
    search_fields = ['name', 'district', 'municipality', 'description', 'how_to_reach']
    prepopulated_fields = {'slug': ('name',)}
    inlines = [HiddenGemImageInline]
    list_per_page = 20
    list_editable = ['is_featured', 'is_hidden']
    date_hierarchy = 'created_at'


@admin.register(HiddenGemImage)
class HiddenGemImageAdmin(admin.ModelAdmin):
    list_display = ['gem', 'alt_text', 'sort_order']
    list_filter = ['gem']
    search_fields = ['alt_text', 'caption']


@admin.register(Itinerary)
class ItineraryAdmin(admin.ModelAdmin):
    list_display = ['title', 'duration_days', 'region', 'difficulty', 'best_season', 'is_featured', 'is_active']
    list_filter = ['region', 'difficulty', 'is_featured', 'is_active']
    search_fields = ['title', 'overview', 'day_by_day']
    prepopulated_fields = {'slug': ('title',)}
    inlines = [ItineraryImageInline]
    list_per_page = 20
    list_editable = ['is_featured']
    date_hierarchy = 'created_at'


@admin.register(ItineraryImage)
class ItineraryImageAdmin(admin.ModelAdmin):
    list_display = ['itinerary', 'alt_text', 'day_number', 'sort_order']
    list_filter = ['itinerary']
    search_fields = ['alt_text', 'caption']


@admin.register(AffiliatePartner)
class AffiliatePartnerAdmin(admin.ModelAdmin):
    list_display = ['name', 'partner_type', 'commission_rate', 'is_active', 'is_featured']
    list_filter = ['partner_type', 'is_active', 'is_featured']
    search_fields = ['name', 'description', 'affiliate_url']
    prepopulated_fields = {'slug': ('name',)}
    list_per_page = 20
    list_editable = ['is_active', 'is_featured']
    date_hierarchy = 'created_at'


# Register all models with custom admin site
admin_site.register(Destination, DestinationAdmin)
admin_site.register(Adventure, AdventureAdmin)
admin_site.register(Culture, CultureAdmin)
admin_site.register(Event, EventAdmin)
admin_site.register(Blog, BlogAdmin)
admin_site.register(BlogCategory, BlogCategoryAdmin)
admin_site.register(Gallery, GalleryAdmin)
admin_site.register(GalleryImage, GalleryImageAdmin)
admin_site.register(VideoHighlight, VideoHighlightAdmin)
admin_site.register(Testimonial, TestimonialAdmin)
admin_site.register(ContactMessage, ContactMessageAdmin)
admin_site.register(CommunityStory, CommunityStoryAdmin)
admin_site.register(Business, BusinessAdmin)
admin_site.register(BusinessCategory, BusinessCategoryAdmin)
admin_site.register(BusinessReview, BusinessReviewAdmin)
admin_site.register(TravelPackage, TravelPackageAdmin)
admin_site.register(BookingInquiry, BookingInquiryAdmin)
admin_site.register(NewsletterSubscriber, NewsletterSubscriberAdmin)
admin_site.register(MonthlyTheme, MonthlyThemeAdmin)
admin_site.register(WeeklyTheme, WeeklyThemeAdmin)
admin_site.register(SocialMediaPost, SocialMediaPostAdmin)
admin_site.register(Poll, PollAdmin)
admin_site.register(Quiz, QuizAdmin)
admin_site.register(PhotoContest, PhotoContestAdmin)
admin_site.register(AdSpace, AdSpaceAdmin)
admin_site.register(SiteSetting, SiteSettingAdmin)
admin_site.register(Category, CategoryAdmin)
admin_site.register(Tag, TagAdmin)
admin_site.register(BlogComment, BlogCommentAdmin)
admin_site.register(Rating)

# ─── PHASE 1: NEW MODELS REGISTRATION ───
admin_site.register(CasteCommunity, CasteCommunityAdmin)
admin_site.register(CasteCommunityImage, CasteCommunityImageAdmin)
admin_site.register(Festival, FestivalAdmin)
admin_site.register(FestivalImage, FestivalImageAdmin)
admin_site.register(HiddenGem, HiddenGemAdmin)
admin_site.register(HiddenGemImage, HiddenGemImageAdmin)
admin_site.register(Itinerary, ItineraryAdmin)
admin_site.register(ItineraryImage, ItineraryImageAdmin)
admin_site.register(AffiliatePartner, AffiliatePartnerAdmin)

# ─── PHASE 5: USER ACCOUNT MODELS REGISTRATION ───
from .models_user import (
    User, UserAddress, TravelPreference, UserBookmark, UserVisit,
    UserWishlist, UserNotification, UserFollow, UserReview, ReviewHelpfulness
)

# Need to unregister the default User admin first
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin
from django.contrib.admin.exceptions import NotRegistered
try:
    admin_site.unregister(User)
except NotRegistered:
    pass

@admin.register(User)
class CustomUserAdmin(DjangoUserAdmin):
    list_display = ['email', 'username', 'get_full_name', 'is_travel_expert', 'is_active', 'is_staff', 'date_joined']
    list_filter = ['is_travel_expert', 'is_active', 'is_staff', 'is_superuser', 'email_verified', 'phone_verified']
    search_fields = ['email', 'username', 'first_name', 'last_name', 'bio']
    readonly_fields = ['id', 'created_at', 'updated_at', 'last_login', 'date_joined', 'last_activity', 'trust_score']
    list_per_page = 20
    date_hierarchy = 'date_joined'
    
    fieldsets = (
        (None, {'fields': ('email', 'username', 'password')}),
        ('Personal Info', {'fields': ('first_name', 'last_name', 'bio', 'avatar', 'date_of_birth', 'gender', 'nationality', 'languages')}),
        ('Contact', {'fields': ('phone', 'whatsapp', 'website')}),
        ('Travel Preferences', {'fields': ('travel_styles', 'preferred_regions', 'max_altitude', 'fitness_level', 'dietary_restrictions', 'medical_conditions')}),
        ('Budget & Planning', {'fields': ('typical_budget_range', 'preferred_accommodation')}),
        ('Notification Preferences', {'fields': ('email_notifications', 'push_notifications', 'newsletter_subscribed', 'newsletter_frequency', 'booking_updates', 'price_alerts', 'festival_reminders', 'community_updates')}),
        ('Privacy', {'fields': ('profile_visibility', 'show_email', 'show_phone', 'show_travel_history', 'show_wishlist')}),
        ('Verification & Trust', {'fields': ('email_verified', 'phone_verified', 'identity_verified', 'is_travel_expert', 'expert_since', 'trust_score')}),
        ('Permissions', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Important Dates', {'fields': ('last_login', 'last_login_ip', 'last_activity', 'created_at', 'updated_at', 'date_joined')}),
    )
    
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'username', 'password1', 'password2'),
        }),
    )


@admin.register(UserAddress)
class UserAddressAdmin(admin.ModelAdmin):
    list_display = ['user', 'address_type', 'full_name', 'city', 'state', 'country', 'is_default']
    list_filter = ['address_type', 'is_default', 'country']
    search_fields = ['user__email', 'full_name', 'city', 'state']
    list_per_page = 20
    list_editable = ['is_default']


@admin.register(TravelPreference)
class TravelPreferenceAdmin(admin.ModelAdmin):
    list_display = ['user', 'trekking_score', 'cultural_score', 'adventure_score', 'trip_duration_preference']
    search_fields = ['user__email', 'user__username']
    list_per_page = 20


@admin.register(UserBookmark)
class UserBookmarkAdmin(admin.ModelAdmin):
    list_display = ['user', 'content_type', 'object_id', 'tags_display', 'created_at']
    list_filter = ['content_type', 'tags']
    search_fields = ['user__email', 'note']
    list_per_page = 20
    date_hierarchy = 'created_at'
    
    def tags_display(self, obj):
        return ', '.join(obj.tags) if obj.tags else '-'
    tags_display.short_description = 'Tags'


@admin.register(UserVisit)
class UserVisitAdmin(admin.ModelAdmin):
    list_display = ['user', 'content_type', 'object_id', 'visit_type', 'visited_at', 'rating', 'is_public']
    list_filter = ['content_type', 'visit_type', 'is_public']
    search_fields = ['user__email', 'review']
    list_per_page = 20
    date_hierarchy = 'visited_at'


@admin.register(UserWishlist)
class UserWishlistAdmin(admin.ModelAdmin):
    list_display = ['user', 'title', 'status', 'priority', 'target_start_date', 'is_public']
    list_filter = ['status', 'priority', 'is_public']
    search_fields = ['user__email', 'title', 'description']
    list_per_page = 20
    list_editable = ['status', 'priority']
    date_hierarchy = 'created_at'


@admin.register(UserNotification)
class UserNotificationAdmin(admin.ModelAdmin):
    list_display = ['user', 'notification_type', 'priority', 'title', 'is_read', 'is_archived', 'created_at']
    list_filter = ['notification_type', 'priority', 'is_read', 'is_archived']
    search_fields = ['user__email', 'title', 'message']
    list_per_page = 20
    list_editable = ['is_read', 'is_archived']
    date_hierarchy = 'created_at'
    readonly_fields = ['created_at']


@admin.register(UserFollow)
class UserFollowAdmin(admin.ModelAdmin):
    list_display = ['follower', 'followed', 'created_at']
    search_fields = ['follower__email', 'followed__email']
    list_per_page = 20
    date_hierarchy = 'created_at'


@admin.register(UserReview)
class UserReviewAdmin(admin.ModelAdmin):
    list_display = ['user', 'review_type', 'object_id', 'overall_rating', 'is_published', 'moderation_status', 'created_at']
    list_filter = ['review_type', 'moderation_status', 'is_published', 'is_featured']
    search_fields = ['user__email', 'title', 'detailed_review']
    list_per_page = 20
    list_editable = ['is_published', 'moderation_status']
    date_hierarchy = 'created_at'
    readonly_fields = ['helpful_count', 'not_helpful_count', 'created_at', 'updated_at']


@admin.register(ReviewHelpfulness)
class ReviewHelpfulnessAdmin(admin.ModelAdmin):
    list_display = ['review', 'user', 'vote', 'created_at']
    list_filter = ['vote']
    list_per_page = 20


# Register Phase 5 models
admin_site.register(User, CustomUserAdmin)
admin_site.register(UserAddress, UserAddressAdmin)
admin_site.register(TravelPreference, TravelPreferenceAdmin)
admin_site.register(UserBookmark, UserBookmarkAdmin)
admin_site.register(UserVisit, UserVisitAdmin)
admin_site.register(UserWishlist, UserWishlistAdmin)
admin_site.register(UserNotification, UserNotificationAdmin)
admin_site.register(UserFollow, UserFollowAdmin)
admin_site.register(UserReview, UserReviewAdmin)
admin_site.register(ReviewHelpfulness, ReviewHelpfulnessAdmin)
