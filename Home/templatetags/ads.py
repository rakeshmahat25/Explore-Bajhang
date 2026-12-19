from django import template
from django.utils.safestring import mark_safe
from ..models import AdSpace, AffiliatePartner

register = template.Library()


@register.simple_tag(takes_context=True)
def render_ad(context, position):
    """Render an ad for the given position."""
    try:
        ad = AdSpace.objects.filter(
            position=position,
            is_active=True
        ).first()
        if ad:
            html = f'''
            <div class="ad-container ad-{position}" data-ad-position="{position}">
                <a href="{ad.url}" target="_blank" rel="noopener noreferrer sponsored">
                    <img src="{ad.image.url}" alt="{ad.title}" class="img-fluid ad-image" loading="lazy">
                </a>
            </div>
            '''
            return mark_safe(html)
    except Exception:
        pass
    return mark_safe('')


@register.simple_tag
def adsense_auto_ads():
    """Render Google AdSense auto-ads code."""
    # Replace with your actual AdSense client ID
    return mark_safe('''
    <script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-XXXXXXXXXXXXXXXX"
         crossorigin="anonymous"></script>
    ''')


@register.simple_tag
def adsense_ad_slot(slot_id, format='auto', layout='in-article'):
    """Render a specific AdSense ad slot."""
    return mark_safe(f'''
    <ins class="adsbygoogle"
         style="display:block"
         data-ad-client="ca-pub-XXXXXXXXXXXXXXXX"
         data-ad-slot="{slot_id}"
         data-ad-format="{format}"
         data-ad-layout="{layout}"
         data-ad-layout-key="-gw-3+1f-3d+2z"></ins>
    <script>
         (adsbygoogle = window.adsbygoogle || []).push({{}});
    </script>
    ''')


@register.inclusion_tag('partials/affiliate_widget.html', takes_context=True)
def affiliate_widget(context, partner_type=None, limit=3):
    """Render affiliate partner widget."""
    partners = AffiliatePartner.objects.filter(is_active=True)
    if partner_type:
        partners = partners.filter(partner_type=partner_type)
    partners = partners.order_by('-is_featured', 'sort_order')[:limit]
    return {'partners': partners, 'request': context['request']}


@register.simple_tag
def affiliate_link(partner_slug, link_text=None, css_class='btn btn-outline-primary affiliate-link'):
    """Render an affiliate link button."""
    try:
        partner = AffiliatePartner.objects.get(slug=partner_slug, is_active=True)
        text = link_text or f"Book via {partner.name}"
        return mark_safe(f'''
        <a href="{partner.affiliate_url}" target="_blank" rel="noopener noreferrer sponsored" class="{css_class}">
            {text}
        </a>
        ''')
    except AffiliatePartner.DoesNotExist:
        return mark_safe('')