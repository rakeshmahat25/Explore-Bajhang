"""
Advanced search views with faceted search, autocomplete, and recommendations
"""
from django.http import JsonResponse
from django.views.decorators.http import require_GET
from django.db.models import Q, Count
from django.core.paginator import Paginator
from .models import (
    Destination, HiddenGem, Blog, Festival, CasteCommunity, 
    Itinerary, Adventure, Event, Business
)


def serialize_destination(obj):
    return {
        'id': obj.id,
        'type': 'destination',
        'title': obj.title,
        'slug': obj.slug,
        'location': obj.location,
        'short_description': obj.short_description,
        'image': obj.hero_image.url if obj.hero_image else None,
        'best_season': obj.best_season,
        'visit_count': obj.visit_count,
        'url': f'/destination/{obj.slug}/',
    }


def serialize_hidden_gem(obj):
    return {
        'id': obj.id,
        'type': 'gem',
        'title': obj.name,
        'slug': obj.slug,
        'district': obj.district,
        'gem_type': obj.gem_type,
        'gem_type_display': obj.get_gem_type_display(),
        'difficulty': obj.difficulty,
        'difficulty_display': obj.get_difficulty_display(),
        'altitude': obj.altitude,
        'short_description': obj.short_description,
        'image': obj.hero_image.url if obj.hero_image else None,
        'url': f'/gem/{obj.slug}/',
    }


def serialize_festival(obj):
    return {
        'id': obj.id,
        'type': 'festival',
        'title': obj.name,
        'slug': obj.slug,
        'location': obj.location,
        'districts': obj.districts,
        'festival_type': obj.festival_type,
        'festival_type_display': obj.get_festival_type_display(),
        'start_month': obj.start_month,
        'start_day': obj.start_day,
        'end_month': obj.end_month,
        'end_day': obj.end_day,
        'short_description': obj.short_description,
        'image': obj.image.url if obj.image else None,
        'url': f'/festival/{obj.slug}/',
    }


def serialize_community(obj):
    return {
        'id': obj.id,
        'type': 'community',
        'title': obj.name,
        'slug': obj.slug,
        'region': obj.region,
        'short_description': obj.short_description,
        'image': obj.hero_image.url if obj.hero_image else None,
        'visit_count': obj.visit_count,
        'url': f'/community/{obj.slug}/',
    }


def serialize_itinerary(obj):
    return {
        'id': obj.id,
        'type': 'itinerary',
        'title': obj.title,
        'slug': obj.slug,
        'region': obj.region,
        'region_display': obj.get_region_display(),
        'duration_days': obj.duration_days,
        'difficulty': obj.difficulty,
        'difficulty_display': obj.get_difficulty_display(),
        'best_season': obj.best_season,
        'price_estimate': obj.price_estimate,
        'overview': obj.overview,
        'image': obj.hero_image.url if obj.hero_image else None,
        'url': f'/itinerary/{obj.slug}/',
    }


def serialize_blog(obj):
    return {
        'id': obj.id,
        'type': 'blog',
        'title': obj.title,
        'slug': obj.slug,
        'category': obj.category.name if obj.category else None,
        'published_at': obj.published_at.isoformat() if obj.published_at else None,
        'reading_time': obj.reading_time,
        'short_description': obj.short_description,
        'image': obj.featured_image.url if obj.featured_image else None,
        'url': f'/blog/{obj.slug}/',
    }


def serialize_adventure(obj):
    return {
        'id': obj.id,
        'type': 'adventure',
        'title': obj.title,
        'slug': obj.slug,
        'activity_type': obj.activity_type,
        'activity_type_display': obj.get_activity_type_display(),
        'difficulty': obj.difficulty,
        'difficulty_display': obj.get_difficulty_display(),
        'duration': obj.duration,
        'location': obj.location,
        'short_description': obj.short_description,
        'image': obj.hero_image.url if obj.hero_image else None,
        'url': f'/adventure/{obj.slug}/',
    }


def serialize_event(obj):
    return {
        'id': obj.id,
        'type': 'event',
        'title': obj.title,
        'slug': obj.slug,
        'location': obj.location,
        'start_date': obj.start_date.isoformat() if obj.start_date else None,
        'end_date': obj.end_date.isoformat() if obj.end_date else None,
        'short_description': obj.short_description,
        'image': obj.image.url if obj.image else None,
        'url': f'/event/{obj.slug}/',
    }


@require_GET
def autocomplete(request):
    """Autocomplete suggestions for search input."""
    query = request.GET.get('q', '').strip()
    if len(query) < 2:
        return JsonResponse({'suggestions': []})

    suggestions = []

    # Destinations
    destinations = Destination.objects.filter(
        is_active=True
    ).filter(
        Q(title__icontains=query) | Q(location__icontains=query)
    )[:5]
    for d in destinations:
        suggestions.append({
            'type': 'destination',
            'label': d.title,
            'subtitle': d.location or 'Bajhang',
            'url': f'/destination/{d.slug}/',
            'icon': 'map-marker-alt'
        })

    # Hidden Gems
    gems = HiddenGem.objects.filter(
        is_active=True
    ).filter(
        Q(name__icontains=query) | Q(district__icontains=query) | Q(gem_type__icontains=query)
    )[:5]
    for g in gems:
        suggestions.append({
            'type': 'gem',
            'label': g.name,
            'subtitle': f'{g.get_gem_type_display()} • {g.district}',
            'url': f'/gem/{g.slug}/',
            'icon': 'gem'
        })

    # Festivals
    festivals = Festival.objects.filter(
        is_active=True
    ).filter(
        Q(name__icontains=query) | Q(location__icontains=query)
    )[:3]
    for f in festivals:
        suggestions.append({
            'type': 'festival',
            'label': f.name,
            'subtitle': f'{f.start_day} {f.start_month:02d} • {f.location}',
            'url': f'/festival/{f.slug}/',
            'icon': 'calendar-alt'
        })

    # Communities
    communities = CasteCommunity.objects.filter(
        is_active=True
    ).filter(
        Q(name__icontains=query) | Q(region__icontains=query)
    )[:3]
    for c in communities:
        suggestions.append({
            'type': 'community',
            'label': c.name,
            'subtitle': c.region or 'Far West Nepal',
            'url': f'/community/{c.slug}/',
            'icon': 'users'
        })

    # Itineraries
    itineraries = Itinerary.objects.filter(
        is_active=True
    ).filter(
        Q(title__icontains=query) | Q(region__icontains=query)
    )[:3]
    for i in itineraries:
        suggestions.append({
            'type': 'itinerary',
            'label': i.title,
            'subtitle': f'{i.duration_days} days • {i.get_region_display()}',
            'url': f'/itinerary/{i.slug}/',
            'icon': 'route'
        })

    # Blogs
    blogs = Blog.objects.filter(
        is_active=True
    ).filter(
        Q(title__icontains=query) | Q(category__name__icontains=query)
    )[:3]
    for b in blogs:
        suggestions.append({
            'type': 'blog',
            'label': b.title,
            'subtitle': b.category.name if b.category else 'Blog',
            'url': f'/blog/{b.slug}/',
            'icon': 'blog'
        })

    return JsonResponse({'suggestions': suggestions[:10]})


@require_GET
def advanced_search(request):
    """Advanced faceted search with filters and pagination."""
    query = request.GET.get('q', '').strip()
    content_type = request.GET.get('type', 'all')
    district = request.GET.get('district')
    gem_type = request.GET.get('gem_type')
    difficulty = request.GET.get('difficulty')
    region = request.GET.get('region')
    festival_type = request.GET.get('festival_type')
    community_region = request.GET.get('community_region')
    page = int(request.GET.get('page', 1))
    per_page = int(request.GET.get('per_page', 12))

    results = {}
    facets = {}

    # Base querysets
    if content_type in ['all', 'destination']:
        qs = Destination.objects.filter(is_active=True)
        if query:
            qs = qs.filter(Q(title__icontains=query) | Q(description__icontains=query) | Q(location__icontains=query))
        if district:
            qs = qs.filter(location__icontains=district)
        results['destinations'] = [serialize_destination(obj) for obj in qs[:per_page]]
        facets['destinations'] = qs.count()

    if content_type in ['all', 'gem']:
        qs = HiddenGem.objects.filter(is_active=True)
        if query:
            qs = qs.filter(Q(name__icontains=query) | Q(description__icontains=query) | Q(district__icontains=query) | Q(how_to_reach__icontains=query))
        if district:
            qs = qs.filter(district__icontains=district)
        if gem_type:
            qs = qs.filter(gem_type=gem_type)
        if difficulty:
            qs = qs.filter(difficulty=difficulty)
        results['gems'] = [serialize_hidden_gem(obj) for obj in qs[:per_page]]
        facets['gems'] = qs.count()

    if content_type in ['all', 'festival']:
        qs = Festival.objects.filter(is_active=True)
        if query:
            qs = qs.filter(Q(name__icontains=query) | Q(description__icontains=query) | Q(location__icontains=query) | Q(districts__icontains=query))
        if festival_type:
            qs = qs.filter(festival_type=festival_type)
        if district:
            qs = qs.filter(districts__icontains=district)
        results['festivals'] = [serialize_festival(obj) for obj in qs[:per_page]]
        facets['festivals'] = qs.count()

    if content_type in ['all', 'community']:
        qs = CasteCommunity.objects.filter(is_active=True)
        if query:
            qs = qs.filter(Q(name__icontains=query) | Q(description__icontains=query) | Q(region__icontains=query) | Q(history__icontains=query))
        if community_region:
            qs = qs.filter(region__icontains=community_region)
        results['communities'] = [serialize_community(obj) for obj in qs[:per_page]]
        facets['communities'] = qs.count()

    if content_type in ['all', 'itinerary']:
        qs = Itinerary.objects.filter(is_active=True)
        if query:
            qs = qs.filter(Q(title__icontains=query) | Q(overview__icontains=query))
        if region:
            qs = qs.filter(region=region)
        if difficulty:
            qs = qs.filter(difficulty=difficulty)
        results['itineraries'] = [serialize_itinerary(obj) for obj in qs[:per_page]]
        facets['itineraries'] = qs.count()

    if content_type in ['all', 'blog']:
        qs = Blog.objects.filter(is_active=True)
        if query:
            qs = qs.filter(Q(title__icontains=query) | Q(content__icontains=query) | Q(short_description__icontains=query))
        results['blogs'] = [serialize_blog(obj) for obj in qs[:per_page]]
        facets['blogs'] = qs.count()

    if content_type in ['all', 'adventure']:
        qs = Adventure.objects.filter(is_active=True)
        if query:
            qs = qs.filter(Q(title__icontains=query) | Q(description__icontains=query) | Q(location__icontains=query))
        results['adventures'] = [serialize_adventure(obj) for obj in qs[:per_page]]
        facets['adventures'] = qs.count()

    if content_type in ['all', 'event']:
        qs = Event.objects.filter(is_active=True)
        if query:
            qs = qs.filter(Q(title__icontains=query) | Q(description__icontains=query) | Q(location__icontains=query))
        results['events'] = [serialize_event(obj) for obj in qs[:per_page]]
        facets['events'] = qs.count()

    # Get facet values for filters
    if content_type in ['all', 'gem']:
        facets['gem_types'] = list(HiddenGem.objects.filter(is_active=True).values('gem_type').annotate(count=Count('id')).order_by('-count'))
        facets['districts'] = list(HiddenGem.objects.filter(is_active=True).values('district').annotate(count=Count('id')).order_by('-count'))
        facets['difficulties'] = list(HiddenGem.objects.filter(is_active=True).values('difficulty').annotate(count=Count('id')).order_by('-count'))

    if content_type in ['all', 'festival']:
        facets['festival_types'] = list(Festival.objects.filter(is_active=True).values('festival_type').annotate(count=Count('id')).order_by('-count'))

    if content_type in ['all', 'community']:
        facets['community_regions'] = list(CasteCommunity.objects.filter(is_active=True).values('region').annotate(count=Count('id')).order_by('-count'))

    if content_type in ['all', 'itinerary']:
        facets['regions'] = list(Itinerary.objects.filter(is_active=True).values('region').annotate(count=Count('id')).order_by('-count'))
        facets['itinerary_difficulties'] = list(Itinerary.objects.filter(is_active=True).values('difficulty').annotate(count=Count('id')).order_by('-count'))

    # Pagination info
    total_results = sum(len(v) for v in results.values())
    total_pages = (total_results + per_page - 1) // per_page

    return JsonResponse({
        'results': results,
        'facets': facets,
        'pagination': {
            'current_page': page,
            'per_page': per_page,
            'total_results': total_results,
            'total_pages': total_pages,
            'has_next': page < total_pages,
            'has_prev': page > 1,
        },
        'query': query,
        'filters': {
            'type': content_type,
            'district': district,
            'gem_type': gem_type,
            'difficulty': difficulty,
            'region': region,
            'festival_type': festival_type,
            'community_region': community_region,
        }
    })


@require_GET
def related_content(request, content_type, content_id):
    """Get related content recommendations."""
    limit = int(request.GET.get('limit', 5))
    recommendations = []

    if content_type == 'destination':
        try:
            dest = Destination.objects.get(id=content_id, is_active=True)
            # Same district
            related = Destination.objects.filter(is_active=True, location__icontains=dest.location).exclude(id=dest.id)[:limit]
            for r in related:
                recommendations.append({
                    'type': 'destination',
                    'title': r.title,
                    'subtitle': r.location,
                    'url': f'/destination/{r.slug}/',
                    'image': r.hero_image.url if r.hero_image else None,
                    'reason': 'Same region'
                })

            # Similar gems
            gems = HiddenGem.objects.filter(is_active=True, district__icontains=dest.location)[:limit]
            for g in gems:
                recommendations.append({
                    'type': 'gem',
                    'title': g.name,
                    'subtitle': f'{g.get_gem_type_display()} • {g.district}',
                    'url': f'/gem/{g.slug}/',
                    'image': g.hero_image.url if g.hero_image else None,
                    'reason': 'Nearby hidden gem'
                })
        except Destination.DoesNotExist:
            pass

    elif content_type == 'gem':
        try:
            gem = HiddenGem.objects.get(id=content_id, is_active=True)
            # Same district gems
            related = HiddenGem.objects.filter(is_active=True, district=gem.district).exclude(id=gem.id)[:limit]
            for r in related:
                recommendations.append({
                    'type': 'gem',
                    'title': r.name,
                    'subtitle': f'{r.get_gem_type_display()} • {r.district}',
                    'url': f'/gem/{r.slug}/',
                    'image': r.hero_image.url if r.hero_image else None,
                    'reason': 'Same district'
                })

            # Related festivals
            festivals = Festival.objects.filter(is_active=True, districts__icontains=gem.district)[:limit]
            for f in festivals:
                recommendations.append({
                    'type': 'festival',
                    'title': f.name,
                    'subtitle': f'{f.start_day} {f.start_month:02d} • {f.location}',
                    'url': f'/festival/{f.slug}/',
                    'image': f.image.url if f.image else None,
                    'reason': 'Festival in same region'
                })

            # Related itineraries
            itineraries = Itinerary.objects.filter(is_active=True, region__icontains=gem.district.lower())[:limit]
            for i in itineraries:
                recommendations.append({
                    'type': 'itinerary',
                    'title': i.title,
                    'subtitle': f'{i.duration_days} days • {i.get_region_display()}',
                    'url': f'/itinerary/{i.slug}/',
                    'image': i.hero_image.url if i.hero_image else None,
                    'reason': 'Itinerary covering this area'
                })
        except HiddenGem.DoesNotExist:
            pass

    elif content_type == 'itinerary':
        try:
            itinerary = Itinerary.objects.get(id=content_id, is_active=True)
            # Same region itineraries
            related = Itinerary.objects.filter(is_active=True, region=itinerary.region).exclude(id=itinerary.id)[:limit]
            for r in related:
                recommendations.append({
                    'type': 'itinerary',
                    'title': r.title,
                    'subtitle': f'{r.duration_days} days • {r.get_difficulty_display()}',
                    'url': f'/itinerary/{r.slug}/',
                    'image': r.hero_image.url if r.hero_image else None,
                    'reason': 'Same region'
                })

            # Related gems
            gems = HiddenGem.objects.filter(is_active=True, district__icontains=itinerary.get_region_display())[:limit]
            for g in gems:
                recommendations.append({
                    'type': 'gem',
                    'title': g.name,
                    'subtitle': f'{g.get_gem_type_display()} • {g.district}',
                    'url': f'/gem/{g.slug}/',
                    'image': g.hero_image.url if g.hero_image else None,
                    'reason': 'Gem on this route'
                })
        except Itinerary.DoesNotExist:
            pass

    elif content_type == 'blog':
        try:
            blog = Blog.objects.get(id=content_id, is_active=True)
            # Same category blogs
            related = Blog.objects.filter(is_active=True, category=blog.category).exclude(id=blog.id)[:limit]
            for r in related:
                recommendations.append({
                    'type': 'blog',
                    'title': r.title,
                    'subtitle': r.category.name if r.category else 'Blog',
                    'url': f'/blog/{r.slug}/',
                    'image': r.featured_image.url if r.featured_image else None,
                    'reason': 'Same category'
                })

            # Related destinations
            if blog.category and 'destination' in blog.category.name.lower():
                dests = Destination.objects.filter(is_active=True, is_featured=True)[:limit]
                for d in dests:
                    recommendations.append({
                        'type': 'destination',
                        'title': d.title,
                        'subtitle': d.location,
                        'url': f'/destination/{d.slug}/',
                        'image': d.hero_image.url if d.hero_image else None,
                        'reason': 'Related destination'
                    })
        except Blog.DoesNotExist:
            pass

    return JsonResponse({'recommendations': recommendations[:limit]})