from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.contrib import messages
from django.db.models import Q, Count
from .models import *
from .forms import *


def home(request):
    destinations = Destination.objects.filter(is_active=True, is_featured=True)[:6]
    adventures = Adventure.objects.filter(is_active=True, is_featured=True)[:3]
    cultures = Culture.objects.filter(is_active=True, is_featured=True)[:4]
    events = Event.objects.filter(is_active=True, is_upcoming=True)[:3]
    blogs = Blog.objects.filter(is_active=True)[:3]
    testimonials = Testimonial.objects.filter(is_active=True, is_featured=True)[:5]
    galleries = Gallery.objects.filter(is_active=True)[:3]
    videos = VideoHighlight.objects.filter(is_active=True)[:3]
    weekly_featured = Destination.objects.filter(is_active=True, is_weekly_featured=True).first()
    stories = CommunityStory.objects.filter(is_active=True, status='approved')[:3]
    packages = TravelPackage.objects.filter(is_active=True, is_featured=True)[:3]
    monthly_theme = MonthlyTheme.objects.filter(is_active=True).first()

    context = {
        'destinations': destinations,
        'adventures': adventures,
        'cultures': cultures,
        'events': events,
        'blogs': blogs,
        'testimonials': testimonials,
        'galleries': galleries,
        'videos': videos,
        'weekly_featured': weekly_featured,
        'stories': stories,
        'packages': packages,
        'monthly_theme': monthly_theme,
        'contact_form': ContactForm(),
        'newsletter_form': NewsletterForm(),
    }
    return render(request, 'index.html', context)


def destination_list(request):
    destinations = Destination.objects.filter(is_active=True)
    query = request.GET.get('q')
    if query:
        destinations = destinations.filter(
            Q(title__icontains=query) | Q(description__icontains=query) | Q(location__icontains=query)
        )
    context = {'destinations': destinations}
    return render(request, 'destination_list.html', context)


def destination_detail(request, slug):
    destination = get_object_or_404(Destination, slug=slug, is_active=True)
    destination.visit_count += 1
    destination.save(update_fields=['visit_count'])
    related = Destination.objects.filter(is_active=True).exclude(id=destination.id)[:3]
    context = {
        'destination': destination,
        'related_destinations': related,
    }
    return render(request, 'destination_detail.html', context)


def adventure_list(request):
    adventures = Adventure.objects.filter(is_active=True)
    activity = request.GET.get('activity')
    if activity:
        adventures = adventures.filter(activity_type=activity)
    context = {
        'adventures': adventures,
        'activity_types': Adventure.ACTIVITY_TYPES,
    }
    return render(request, 'adventure_list.html', context)


def adventure_detail(request, slug):
    adventure = get_object_or_404(Adventure, slug=slug, is_active=True)
    related = Adventure.objects.filter(is_active=True, activity_type=adventure.activity_type).exclude(id=adventure.id)[:3]
    context = {'adventure': adventure, 'related_adventures': related}
    return render(request, 'adventure_detail.html', context)


def culture_list(request):
    cultures = Culture.objects.filter(is_active=True)
    ctype = request.GET.get('type')
    if ctype:
        cultures = cultures.filter(culture_type=ctype)
    context = {
        'cultures': cultures,
        'culture_types': Culture.CULTURE_TYPES,
    }
    return render(request, 'culture_list.html', context)


def culture_detail(request, slug):
    culture = get_object_or_404(Culture, slug=slug, is_active=True)
    related = Culture.objects.filter(is_active=True, culture_type=culture.culture_type).exclude(id=culture.id)[:3]
    context = {'culture': culture, 'related_items': related}
    return render(request, 'culture_detail.html', context)


def event_list(request):
    events = Event.objects.filter(is_active=True)
    context = {'events': events}
    return render(request, 'event_list.html', context)


def event_detail(request, slug):
    event = get_object_or_404(Event, slug=slug, is_active=True)
    related = Event.objects.filter(is_active=True).exclude(id=event.id)[:3]
    context = {'event': event, 'related_events': related}
    return render(request, 'event_detail.html', context)


def about(request):
    context = {
        'testimonials': Testimonial.objects.filter(is_active=True, is_featured=True)[:3],
        'milestones': [
            {'year': '2020', 'title': 'Founded', 'description': 'Explore Bajhang was established'},
            {'year': '2021', 'title': 'First Campaign', 'description': 'Launched Discover Bajhang campaign'},
            {'year': '2022', 'title': 'Community Growth', 'description': 'Reached 10K followers'},
            {'year': '2023', 'title': 'Website Launch', 'description': 'Official website launched'},
        ],
    }
    return render(request, 'about.html', context)


def gallery(request):
    galleries = Gallery.objects.filter(is_active=True)
    images = GalleryImage.objects.filter(gallery__is_active=True)[:30]
    videos = VideoHighlight.objects.filter(is_active=True)[:6]
    context = {
        'galleries': galleries,
        'images': images,
        'videos': videos,
    }
    return render(request, 'gallery.html', context)


def contact(request):
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Thank you! Your message has been sent.')
            return redirect('Home:contact')
    else:
        form = ContactForm()
    return render(request, 'contact.html', {'form': form})


def blog_list(request):
    blogs = Blog.objects.filter(is_active=True)
    categories = BlogCategory.objects.all()
    tags = Tag.objects.all()
    category_slug = request.GET.get('category')
    tag_slug = request.GET.get('tag')
    query = request.GET.get('q')

    if category_slug:
        blogs = blogs.filter(category__slug=category_slug)
    if tag_slug:
        blogs = blogs.filter(tags__slug=tag_slug)
    if query:
        blogs = blogs.filter(Q(title__icontains=query) | Q(content__icontains=query) | Q(short_description__icontains=query))

    context = {
        'blogs': blogs,
        'categories': categories,
        'tags': tags,
    }
    return render(request, 'blog_list.html', context)


def blog_detail(request, slug):
    blog = get_object_or_404(Blog, slug=slug, is_active=True)
    blog.visit_count += 1
    blog.save(update_fields=['visit_count'])

    if request.method == 'POST' and blog.allow_comments:
        form = BlogCommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.blog = blog
            comment.save()
            messages.success(request, 'Your comment has been submitted for approval.')
            return redirect('Home:blog_detail', slug=blog.slug)
    else:
        form = BlogCommentForm()

    related = Blog.objects.filter(is_active=True, category=blog.category).exclude(id=blog.id)[:3]
    context = {
        'blog': blog,
        'related_blogs': related,
        'comment_form': form,
        'comments': blog.comments.filter(is_approved=True),
    }
    return render(request, 'blog_detail.html', context)


def story_list(request):
    stories = CommunityStory.objects.filter(is_active=True, status='approved')
    context = {'stories': stories}
    return render(request, 'story_list.html', context)


def story_detail(request, slug):
    story = get_object_or_404(CommunityStory, slug=slug, is_active=True, status='approved')
    related = CommunityStory.objects.filter(is_active=True, status='approved').exclude(id=story.id)[:3]
    context = {'story': story, 'related_stories': related}
    return render(request, 'story_detail.html', context)


def submit_story(request):
    if request.method == 'POST':
        form = StoryForm(request.POST, request.FILES)
        if form.is_valid():
            story = form.save(commit=False)
            story.status = 'pending'
            story.save()
            messages.success(request, 'Your story has been submitted! It will be reviewed by our team.')
            return redirect('Home:story_list')
    else:
        form = StoryForm()
    return render(request, 'submit_story.html', {'form': form})


def business_list(request):
    businesses = Business.objects.filter(is_active=True)
    listing_type = request.GET.get('type')
    query = request.GET.get('q')

    if listing_type:
        businesses = businesses.filter(listing_type=listing_type)
    if query:
        businesses = businesses.filter(Q(title__icontains=query) | Q(description__icontains=query))
    context = {
        'businesses': businesses,
        'listing_types': Business.LISTING_TYPES,
    }
    return render(request, 'business_list.html', context)


def business_detail(request, slug):
    business = get_object_or_404(Business, slug=slug, is_active=True)
    if request.method == 'POST':
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.business = business
            review.save()
            messages.success(request, 'Thank you for your review!')
            return redirect('Home:business_detail', slug=business.slug)
    else:
        form = ReviewForm()
    context = {
        'business': business,
        'review_form': form,
        'reviews': business.reviews.filter(is_approved=True),
    }
    return render(request, 'business_detail.html', context)


def package_list(request):
    packages = TravelPackage.objects.filter(is_active=True)
    context = {'packages': packages}
    return render(request, 'package_list.html', context)


def package_detail(request, slug):
    package = get_object_or_404(TravelPackage, slug=slug, is_active=True)
    if request.method == 'POST':
        form = BookingForm(request.POST)
        if form.is_valid():
            booking = form.save(commit=False)
            booking.package = package
            booking.save()
            messages.success(request, 'Your inquiry has been submitted! We will contact you soon.')
            return redirect('Home:package_detail', slug=package.slug)
    else:
        form = BookingForm()
    context = {'package': package, 'booking_form': form}
    return render(request, 'package_detail.html', context)


def newsletter_subscribe(request):
    if request.method == 'POST':
        form = NewsletterForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Successfully subscribed to our newsletter!')
        else:
            messages.error(request, 'This email is already subscribed or invalid.')
    return redirect(request.META.get('HTTP_REFERER', '/'))


def search(request):
    query = request.GET.get('q', '')
    results = {
        'destinations': [],
        'blogs': [],
        'events': [],
        'stories': [],
        'adventures': [],
        'businesses': [],
        # Phase 1: New content clusters
        'communities': [],
        'festivals': [],
        'gems': [],
        'itineraries': [],
    }

    if query:
        results['destinations'] = Destination.objects.filter(
            is_active=True
        ).filter(Q(title__icontains=query) | Q(description__icontains=query) | Q(location__icontains=query))[:5]
        results['blogs'] = Blog.objects.filter(
            is_active=True
        ).filter(Q(title__icontains=query) | Q(content__icontains=query) | Q(short_description__icontains=query))[:5]
        results['events'] = Event.objects.filter(
            is_active=True
        ).filter(Q(title__icontains=query) | Q(description__icontains=query))[:5]
        results['stories'] = CommunityStory.objects.filter(
            is_active=True, status='approved'
        ).filter(Q(title__icontains=query) | Q(content__icontains=query))[:5]
        results['adventures'] = Adventure.objects.filter(
            is_active=True
        ).filter(Q(title__icontains=query) | Q(description__icontains=query))[:5]
        results['businesses'] = Business.objects.filter(
            is_active=True
        ).filter(Q(title__icontains=query) | Q(description__icontains=query))[:5]
        
        # Phase 1: New content clusters
        results['communities'] = CasteCommunity.objects.filter(
            is_active=True
        ).filter(Q(name__icontains=query) | Q(description__icontains=query) | Q(region__icontains=query) | Q(history__icontains=query))[:5]
        results['festivals'] = Festival.objects.filter(
            is_active=True
        ).filter(Q(name__icontains=query) | Q(description__icontains=query) | Q(location__icontains=query) | Q(districts__icontains=query))[:5]
        results['gems'] = HiddenGem.objects.filter(
            is_active=True
        ).filter(Q(name__icontains=query) | Q(description__icontains=query) | Q(district__icontains=query) | Q(how_to_reach__icontains=query))[:5]
        results['itineraries'] = Itinerary.objects.filter(
            is_active=True
        ).filter(Q(title__icontains=query) | Q(overview__icontains=query))[:5]

    context = {'query': query, 'results': results}
    return render(request, 'search.html', context)


def photo_contest(request):
    if request.method == 'POST':
        form = PhotoContestForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'Your photo has been submitted for the contest!')
            return redirect('Home:photo_contest')
    else:
        form = PhotoContestForm()
    entries = PhotoContest.objects.filter(is_approved=True)
    context = {'form': form, 'entries': entries}
    return render(request, 'photo_contest.html', context)


def poll_list(request):
    polls = Poll.objects.filter(is_active=True)
    context = {'polls': polls}
    return render(request, 'poll_list.html', context)


def quiz_list(request):
    quizzes = Quiz.objects.filter(is_active=True)
    return render(request, 'quiz_list.html', {'quizzes': quizzes})


def history(request):
    timeline = [
        {
            'year': 'Ancient Era',
            'title': 'Settled Valleys',
            'description': 'Bajhang\'s fertile valleys have been settled since ancient times. The region was an important stop on the trans-Himalayan trade route between India and Tibet, where salt, wool, and herbs were exchanged.',
        },
        {
            'year': 'Circa 1050 CE',
            'title': 'Byasikot Durbar',
            'description': 'Byasikot Durbar, believed to have been constructed around 1050 CE by King Shakti Singh in Kotdanda, Chhabispathibhera Rural Municipality, stands as one of Bajhang\'s oldest monuments and bears stone inscriptions recording the district\'s history.',
        },
        {
            'year': '1503 BS',
            'title': 'Kingdom of Bajhang',
            'description': 'Bajhang was established as a Kingdom (1503 BS) among the 22 semi-independent states of the Baise Rajya confederation. Its 61 thakuri kings ruled over the region, including Malai Bam and the famous King Shakti Singh who ordered the building of Byasikot Durbar.',
        },
        {
            'year': '1744-1810',
            'title': 'Unification of Nepal',
            'description': 'During the Gorkhali unification, Bajhang accepted Gorkha suzerainty as a dependent (vassal) state - one of the seven principalities incorporated as vassals, alongside Bajura, Darna, Jajarkot, Salyan, Mustang and Udayapur.',
        },
        {
            'year': '1848 BS',
            'title': 'Integration into Nepal',
            'description': 'The Kingdom of Bajhang was annexed to the Kingdom of Nepal in 1848 BS (1790-91 CE). Despite this, the royals of Bajhang retained special status for over a century, ruling their kingdom in a manner similar to a vassal state.',
        },
        {
            'year': '1877-1940',
            'title': 'Jaya Prithvi Bahadur Singh',
            'description': 'Jaya Prithvi Bahadur Singh, ruling from 23 August 1877 to 15 October 1940, was a humanist king who played a vital role in the enhancement of education in Nepal and is known as one of the pioneers of Nepali-language grammar.',
        },
        {
            'year': '1934',
            'title': 'Great Earthquake',
            'description': 'The destructive 1934 earthquake destroyed Byasikot Durbar. The then king Debijung Singh reconstructed the building with 10 rooms, and the palace was later renovated by Shanti Singh, sister of late king Birendra Shah, in 1999.',
        },
        {
            'year': '1999',
            'title': 'Maoist Period',
            'description': 'Maoist rebels torched the Durbar the following year and whisked away statues of historical value. Mellek Durbar, built around 1890 by Jaya Prithvi Bahadur Singh, has since turned into ruins due to lack of maintenance.',
        },
        {
            'year': 'Today',
            'title': 'Rediscovery',
            'description': 'Bajhang is now known for Saipal Himal (7,031m), the sacred Surma Sarovar Lake, the 12 lakes of Ramaroshan and Khaptad National Park - remote treasures drawing hikers, pilgrims and photographers who rediscover this ancient land.',
        },
    ]
    historic_sites = [
        {
            'name': 'Byasikot Durbar',
            'location': 'Kotdanda, Chhabispathibhera Rural Municipality',
            'description': 'Believed to have been constructed around 1050 CE by King Shakti Singh. The palace once had 25 rooms; after the 1934 earthquake it was rebuilt with 10 rooms by Debijung Singh, then renovated by Shanti Singh in 1999. The Maoist torching and loss of statues mark its darker chapter.',
        },
        {
            'name': 'Mellek Durbar',
            'location': 'Bajhang, Seti Valley',
            'description': 'Built around 1890 by Jaya Prithvi Bahadur Singh. Now a ruin, Mellek Durbar bears testimony to the humanist king whose legacy still inspires education and literacy in Nepal.',
        },
        {
            'name': 'Chainpur Bazar',
            'location': 'Chainpur, Bajhang',
            'description': 'The district headquarters, a historic market town on the Seti River. Chainpur has been the hub of Bajhang\'s commerce, pilgrimage and community life for centuries.',
        },
    ]
    from django.conf import settings
    media_url = settings.MEDIA_URL.rstrip('/')
    context = {
        'timeline': timeline,
        'historic_sites': historic_sites,
        'hero_img': f'{media_url}/destinations/hero/chainpur_bazaar.jpg',
        'photos': [
            {'url': f'{media_url}/destinations/gallery/city_of_chainpur.jpg', 'title': 'Chainpur City', 'caption': 'The historic district headquarters of Bajhang on the Seti River.', 'credit': 'Abhishek Thapa Kshetri (CC BY-SA 4.0)'},
            {'url': f'{media_url}/destinations/gallery/jhulange_pul.jpg', 'title': 'Jhulange Pul', 'caption': 'A traditional suspension bridge over the Seti of Bajhang, an ancient crossing point on the trans-Himalayan trade route.', 'credit': 'Abhishek Thapa Kshetri (CC BY-SA 4.0)'},
            {'url': f'{media_url}/destinations/gallery/pilgrims_heading_to_surma.jpg', 'title': 'Pilgrims to Surma Sarobar', 'caption': 'Devotees heading toward Surma Sarovar on a special occasion - a pilgrimage that binds the region together across centuries.', 'credit': 'Nsociety (CC BY-SA 4.0)'},
            {'url': f'{media_url}/destinations/gallery/jaljala_mountain_ba_jhang_02.jpg', 'title': 'Jaljala Mountain', 'caption': 'The way of Surma Sarobar threading through Jaljala Mountain - a journey through time and terrain.', 'credit': 'Cultural beauty of Bajhang (CC BY-SA 4.0)'},
        ],
    }
    return render(request, 'history.html', context)

def health(request):
    return JsonResponse({'status': 'ok'})


def faq(request):
    general_faqs = [
        ('How do I plan a trip to Bajhang?', 'Start by exploring our destinations and adventure pages, then contact us for customized travel packages and local guide services. Most treks begin from Chainpur, the district headquarters, and many remote sites require a local guide and camping equipment.'),
        ('What is the best time to visit Bajhang?', 'The best time to visit is during spring (March-May) and autumn (September-November) when the weather is pleasant and views are clear. Monsoon (June-August) brings heavy rain and landslide risk; winter brings snow at higher elevations.'),
        ('Are there local guides available?', 'Yes, we can connect you with experienced local guides who know the terrain, culture, and safety protocols. Check our Business Directory for guide collectives and travel agencies in Chainpur.'),
        ('Do I need permits for trekking in Bajhang?', 'For most of Bajhang you need a TIMS (Trekkers\' Information Management System) card. Restricted areas near the Tibetan border may require special permits - check with a local travel agency before you travel.'),
        ('How do I reach Bajhang?', 'The most common routes are: fly Kathmandu to Dhangadhi then drive to Chainpur; or take a bus/jeep from Kathmandu or Pokhara. Road conditions vary by season - plan an extra day for the journey.'),
        ('Where can I stay?', 'Bajhang has hotels, homestays and camping options. Chainpur has several hotels; villages like Talkot offer homestays. For remote treks (Saipal, Surma Sarovar) you will need to camp.'),
        ('What food is available?', 'Try local Bajhangi cuisine - Dhindo with ghee, local lentils, seasonal vegetables, and Sukuti (smoked dried meat). Restaurants in Chainpur also serve Nepali, Indian and Chinese dishes.'),
        ('Is Bajhang safe for solo travelers?', 'Bajhang is generally safe, but it is remote. Hire a local guide for high-altitude treks, acclimatize properly, tell someone your itinerary, and carry a basic first-aid kit and water purification.'),
    ]
    destination_faqs = DestinationFaq.objects.select_related('destination').all().order_by('destination__title', 'sort_order')
    context = {
        'general_faqs': general_faqs,
        'destination_faqs': destination_faqs,
    }
    return render(request, 'faq.html', context)


def privacy(request):
    return render(request, 'privacy.html')


def terms(request):
    return render(request, 'terms.html')


def _normalize_video_url(url):
    """Return an embeddable YouTube/Vimeo URL, or None for placeholder/invalid URLs."""
    if not url:
        return None
    from urllib.parse import urlparse, parse_qs
    u = urlparse(url)
    host = (u.netloc or '').lower()
    if 'example.com' in host:
        return None
    if 'youtube.com' in host:
        vid = (parse_qs(u.query).get('v') or [''])[0]
        if not vid or vid.lower().startswith('example'):
            return None
        return f'https://www.youtube.com/embed/{vid}'
    if 'youtu.be' in host:
        vid = u.path.lstrip('/')
        if not vid or vid.lower().startswith('example'):
            return None
        return f'https://www.youtube.com/embed/{vid}'
    if 'vimeo.com' in host:
        vid = u.path.rstrip('/').split('/')[-1]
        if not vid.isdigit():
            return None
        return f'https://player.vimeo.com/video/{vid}'
    return None


def _with_embed_urls(videos):
    result = []
    for v in videos:
        v.embed_url = _normalize_video_url(v.video_url)
        if v.embed_url:
            result.append(v)
    return result


def _rating_stats(content_type, content_id):
    from django.db.models import Avg, Count
    data = Rating.objects.filter(content_type=content_type, content_id=content_id).aggregate(
        average=Avg('rating'), count=Count('id'),
    )
    avg = data['average']
    return {'average': round(avg, 1) if avg is not None else None, 'count': data['count']}


def destination_detail(request, slug):
    destination = get_object_or_404(Destination, slug=slug, is_active=True)
    destination.visit_count += 1
    destination.save(update_fields=['visit_count'])
    related = Destination.objects.filter(is_active=True).exclude(id=destination.id)[:3]

    map_url = None
    if destination.latitude and destination.longitude:
        lat = float(destination.latitude)
        lng = float(destination.longitude)
        bbox = f'{lng - 0.15:.6f},{lat - 0.08:.6f},{lng + 0.15:.6f},{lat + 0.08:.6f}'
        map_url = f'https://www.openstreetmap.org/export/embed.html?bbox={bbox}&layer=mapnik&marker={lat:.6f},{lng:.6f}'

    context = {
        'destination': destination,
        'related_destinations': related,
        'map_url': map_url,
        'rating_stats': _rating_stats('destination', destination.id),
    }
    return render(request, 'destination_detail.html', context)


def home(request):
    destinations = Destination.objects.filter(is_active=True, is_featured=True)[:6]
    adventures = Adventure.objects.filter(is_active=True, is_featured=True)[:3]
    cultures = Culture.objects.filter(is_active=True, is_featured=True)[:4]
    events = Event.objects.filter(is_active=True, is_upcoming=True)[:3]
    blogs = Blog.objects.filter(is_active=True)[:3]
    testimonials = Testimonial.objects.filter(is_active=True, is_featured=True)[:5]
    galleries = Gallery.objects.filter(is_active=True)[:3]
    videos = _with_embed_urls(VideoHighlight.objects.filter(is_active=True)[:6])
    weekly_featured = Destination.objects.filter(is_active=True, is_weekly_featured=True).first()
    stories = CommunityStory.objects.filter(is_active=True, status='approved')[:3]
    packages = TravelPackage.objects.filter(is_active=True, is_featured=True)[:3]
    monthly_theme = MonthlyTheme.objects.filter(is_active=True).first()
    
    # ─── PHASE 1: NEW CONTENT FOR HOMEPAGE ───
    hidden_gems = HiddenGem.objects.filter(is_active=True, is_featured=True)[:4]
    communities = CasteCommunity.objects.filter(is_active=True, is_featured=True)[:3]
    festivals = Festival.objects.filter(is_active=True, is_featured=True)[:3]
    itineraries = Itinerary.objects.filter(is_active=True, is_featured=True)[:3]

    context = {
        'destinations': destinations,
        'adventures': adventures,
        'cultures': cultures,
        'events': events,
        'blogs': blogs,
        'testimonials': testimonials,
        'galleries': galleries,
        'videos': videos,
        'weekly_featured': weekly_featured,
        'stories': stories,
        'packages': packages,
        'monthly_theme': monthly_theme,
        'hidden_gems': hidden_gems,
        'communities': communities,
        'festivals': festivals,
        'itineraries': itineraries,
        'contact_form': ContactForm(),
        'newsletter_form': NewsletterForm(),
    }
    return render(request, 'index.html', context)


def gallery(request):
    galleries = Gallery.objects.filter(is_active=True)
    images = GalleryImage.objects.filter(gallery__is_active=True)[:30]
    videos = _with_embed_urls(VideoHighlight.objects.filter(is_active=True)[:6])
    context = {
        'galleries': galleries,
        'images': images,
        'videos': videos,
    }
    return render(request, 'gallery.html', context)


@require_POST
def poll_vote(request, poll_id):
    poll = get_object_or_404(Poll, id=poll_id, is_active=True)
    option_id = request.POST.get('option_id') or request.POST.get('option') or request.POST.get('poll_option')
    try:
        option = poll.options.get(id=int(option_id))
    except (TypeError, ValueError, PollOption.DoesNotExist):
        return JsonResponse({'success': False, 'error': 'Please choose an option first.'}, status=400)
    option.vote_count += 1
    option.save(update_fields=['vote_count'])
    total = sum(o.vote_count for o in poll.options.all())
    results = [
        {
            'id': o.id,
            'text': o.text,
            'votes': o.vote_count,
            'percent': round(100 * o.vote_count / total) if total else 0,
        }
        for o in poll.options.all()
    ]
    return JsonResponse({'success': True, 'results': results, 'total_votes': total})


def quiz_take(request, quiz_id):
    quiz = get_object_or_404(Quiz, id=quiz_id, is_active=True)
    questions = list(quiz.questions.all())
    if request.method == 'POST':
        score = 0
        answers = []
        for q in questions:
            chosen = request.POST.get(f'q{q.id}', '')
            correct = (chosen == q.correct_answer)
            score += 1 if correct else 0
            answers.append({'question': q.question, 'chosen': chosen, 'correct_answer': q.correct_answer, 'is_correct': correct})
        total = len(questions)
        percent = round(100 * score / total) if total else 0
        context = {'quiz': quiz, 'answers': answers, 'score': score, 'total': total, 'percent': percent, 'submitted': True}
        return render(request, 'quiz_take.html', context)
    context = {'quiz': quiz, 'questions': questions, 'submitted': False}
    return render(request, 'quiz_take.html', context)


@require_POST
def rate_destination(request, slug):
    destination = get_object_or_404(Destination, slug=slug, is_active=True)
    user_name = (request.POST.get('user_name') or 'Anonymous').strip()[:100]
    try:
        value = int(request.POST.get('rating', 0))
    except (TypeError, ValueError):
        value = 0
    if not (1 <= value <= 5):
        messages.error(request, 'Please choose a rating between 1 and 5 stars.')
    else:
        Rating.objects.create(content_type='destination', content_id=destination.id, user_name=user_name or 'Anonymous', rating=value)
        messages.success(request, 'Thank you for rating this destination!')
    return redirect('Home:destination_detail', slug=destination.slug)


# ─── PHASE 1: NEW VIEWS FOR SEO CONTENT CLUSTERS ───

def caste_community_list(request):
    communities = CasteCommunity.objects.filter(is_active=True)
    query = request.GET.get('q')
    region = request.GET.get('region')
    if query:
        communities = communities.filter(
            Q(name__icontains=query) | Q(description__icontains=query) | Q(region__icontains=query) | Q(history__icontains=query)
        )
    if region:
        communities = communities.filter(region__icontains=region)
    context = {
        'communities': communities,
        'regions': CasteCommunity.objects.filter(is_active=True).values_list('region', flat=True).distinct(),
        'query': query,
        'selected_region': region,
    }
    return render(request, 'caste_community_list.html', context)


def caste_community_detail(request, slug):
    community = get_object_or_404(CasteCommunity, slug=slug, is_active=True)
    community.visit_count += 1
    community.save(update_fields=['visit_count'])
    related = CasteCommunity.objects.filter(is_active=True).exclude(id=community.id)[:3]
    context = {
        'community': community,
        'related_communities': related,
    }
    return render(request, 'caste_community_detail.html', context)


def festival_list(request):
    festivals = Festival.objects.filter(is_active=True)
    ftype = request.GET.get('type')
    district = request.GET.get('district')
    if ftype:
        festivals = festivals.filter(festival_type=ftype)
    if district:
        festivals = festivals.filter(districts__icontains=district)
    
    # Sort by month/day
    festivals = festivals.order_by('start_month', 'start_day')
    
    context = {
        'festivals': festivals,
        'festival_types': Festival.FESTIVAL_TYPES,
        'selected_type': ftype,
        'selected_district': district,
    }
    return render(request, 'festival_list.html', context)


def festival_detail(request, slug):
    festival = get_object_or_404(Festival, slug=slug, is_active=True)
    related = Festival.objects.filter(is_active=True, festival_type=festival.festival_type).exclude(id=festival.id)[:3]
    context = {
        'festival': festival,
        'related_festivals': related,
    }
    return render(request, 'festival_detail.html', context)


def hidden_gem_list(request):
    gems = HiddenGem.objects.filter(is_active=True)
    gem_type = request.GET.get('type')
    district = request.GET.get('district')
    difficulty = request.GET.get('difficulty')
    query = request.GET.get('q')
    
    if gem_type:
        gems = gems.filter(gem_type=gem_type)
    if district:
        gems = gems.filter(district__icontains=district)
    if difficulty:
        gems = gems.filter(difficulty=difficulty)
    if query:
        gems = gems.filter(
            Q(name__icontains=query) | Q(description__icontains=query) | Q(district__icontains=query) | Q(how_to_reach__icontains=query)
        )
    
    # Get distinct districts for filter dropdown
    districts = HiddenGem.objects.filter(is_active=True).values_list('district', flat=True).distinct()
    
    context = {
        'gems': gems,
        'gem_types': HiddenGem.GEM_TYPES,
        'difficulty_levels': HiddenGem.DIFFICULTY_LEVELS,
        'districts': districts,
        'selected_type': gem_type,
        'selected_district': district,
        'selected_difficulty': difficulty,
        'query': query,
    }
    return render(request, 'hidden_gem_list.html', context)


def hidden_gem_detail(request, slug):
    gem = get_object_or_404(HiddenGem, slug=slug, is_active=True)
    gem.visit_count += 1
    gem.save(update_fields=['visit_count'])
    related = HiddenGem.objects.filter(is_active=True, district=gem.district).exclude(id=gem.id)[:3]
    if related.count() < 3:
        more = HiddenGem.objects.filter(is_active=True, gem_type=gem.gem_type).exclude(id=gem.id)[:3-related.count()]
        related = list(related) + list(more)
    
    context = {
        'gem': gem,
        'related_gems': related,
    }
    return render(request, 'hidden_gem_detail.html', context)


def itinerary_list(request):
    itineraries = Itinerary.objects.filter(is_active=True)
    region = request.GET.get('region')
    difficulty = request.GET.get('difficulty')
    query = request.GET.get('q')
    
    if region:
        itineraries = itineraries.filter(region=region)
    if difficulty:
        itineraries = itineraries.filter(difficulty=difficulty)
    if query:
        itineraries = itineraries.filter(
            Q(title__icontains=query) | Q(overview__icontains=query)
        )
    
    context = {
        'itineraries': itineraries,
        'regions': Itinerary.REGIONS,
        'difficulty_levels': Itinerary.DIFFICULTY_LEVELS,
        'selected_region': region,
        'selected_difficulty': difficulty,
        'query': query,
    }
    return render(request, 'itinerary_list.html', context)


def itinerary_detail(request, slug):
    itinerary = get_object_or_404(Itinerary, slug=slug, is_active=True)
    related = Itinerary.objects.filter(is_active=True, region=itinerary.region).exclude(id=itinerary.id)[:3]
    context = {
        'itinerary': itinerary,
        'related_itineraries': related,
    }
    return render(request, 'itinerary_detail.html', context)
