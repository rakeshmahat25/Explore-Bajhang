from django import template
from django.utils.safestring import mark_safe
from ..seo_utils import (
    generate_organization_schema,
    generate_breadcrumb_schema,
    generate_tourist_attraction_schema,
    generate_festival_schema,
    generate_itinerary_schema,
    generate_article_schema,
    generate_webpage_schema,
    render_json_ld,
)

register = template.Library()


@register.simple_tag(takes_context=True)
def organization_schema(context):
    """Render Organization schema."""
    return render_json_ld(generate_organization_schema())


@register.simple_tag(takes_context=True)
def breadcrumb_schema(context, breadcrumbs):
    """Render BreadcrumbList schema.
    
    breadcrumbs: list of dicts with 'name' and 'url' keys
    Example: [{'name': 'Home', 'url': '/'}, {'name': 'Destinations', 'url': '/destinations/'}]
    """
    return render_json_ld(generate_breadcrumb_schema(breadcrumbs))


@register.simple_tag(takes_context=True)
def tourist_attraction_schema(context, obj):
    """Render TouristAttraction schema for destination, hidden gem, etc."""
    return render_json_ld(generate_tourist_attraction_schema(obj, context['request']))


@register.simple_tag(takes_context=True)
def festival_schema(context, festival):
    """Render Festival schema."""
    return render_json_ld(generate_festival_schema(festival, context['request']))


@register.simple_tag(takes_context=True)
def itinerary_schema(context, itinerary):
    """Render TouristTrip schema for itineraries."""
    return render_json_ld(generate_itinerary_schema(itinerary, context['request']))


@register.simple_tag(takes_context=True)
def article_schema(context, blog):
    """Render Article schema for blog posts."""
    return render_json_ld(generate_article_schema(blog, context['request']))


@register.simple_tag(takes_context=True)
def webpage_schema(context, title, description, url):
    """Render generic WebPage schema."""
    return render_json_ld(generate_webpage_schema(title, description, url, context['request']))