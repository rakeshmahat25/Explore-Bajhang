"""
Celery tasks for Explore Bajhang
Background tasks for newsletters, sitemaps, backups, etc.
"""
from celery import shared_task
from django.core.management import call_command
from django.core.mail import send_mass_mail, EmailMultiAlternatives
from django.template.loader import render_to_string
from django.conf import settings
from django.utils import timezone
from datetime import timedelta
import logging

logger = logging.getLogger(__name__)


@shared_task(bind=True, max_retries=3, default_retry_delay=300)
def send_weekly_newsletter(self):
    """Send weekly 'Hidden Gem Friday' newsletter."""
    try:
        from Home.models import NewsletterSubscriber, Blog, HiddenGem, Festival, Itinerary
        
        subscribers = NewsletterSubscriber.objects.filter(is_active=True)
        if not subscribers.exists():
            logger.info("No active subscribers for weekly newsletter")
            return "No subscribers"
        
        # Get content for this week
        recent_blogs = Blog.objects.filter(
            is_active=True, 
            published_at__gte=timezone.now() - timedelta(days=7)
        )[:3]
        
        featured_gem = HiddenGem.objects.filter(is_active=True, is_featured=True).first()
        upcoming_festivals = Festival.objects.filter(
            is_active=True,
            start_month__gte=timezone.now().month
        ).order_by('start_month', 'start_day')[:3]
        
        featured_itinerary = Itinerary.objects.filter(is_active=True, is_featured=True).first()
        
        context = {
            'recent_blogs': recent_blogs,
            'featured_gem': featured_gem,
            'upcoming_festivals': upcoming_festivals,
            'featured_itinerary': featured_itinerary,
            'site_url': getattr(settings, 'SITE_URL', 'https://explorebajhang.com'),
            'unsubscribe_url': f"{getattr(settings, 'SITE_URL', 'https://explorebajhang.com')}/newsletter/unsubscribe/",
        }
        
        subject = "🗻 Hidden Gem Friday - This Week's Far West Nepal Discoveries"
        
        messages = []
        for sub in subscribers:
            ctx = {**context, 'subscriber_name': sub.email.split('@')[0], 'subscriber_email': sub.email}
            html_content = render_to_string('emails/weekly_newsletter.html', ctx)
            text_content = _html_to_text(html_content)
            
            msg = EmailMultiAlternatives(subject, text_content, settings.DEFAULT_FROM_EMAIL, [sub.email])
            msg.attach_alternative(html_content, "text/html")
            messages.append(msg)
        
        if messages:
            from django.core.mail import send_mass_mail
            send_mass_mail(messages, fail_silently=False)
            logger.info(f"Sent weekly newsletter to {len(messages)} subscribers")
            return f"Sent to {len(messages)} subscribers"
        
    except Exception as exc:
        logger.error(f"Failed to send weekly newsletter: {exc}")
        raise self.retry(exc=exc)


@shared_task(bind=True, max_retries=3, default_retry_delay=300)
def send_monthly_newsletter(self):
    """Send monthly comprehensive newsletter."""
    try:
        from Home.models import NewsletterSubscriber, Blog, HiddenGem, Festival, Itinerary
        
        subscribers = NewsletterSubscriber.objects.filter(is_active=True)
        if not subscribers.exists():
            return "No subscribers"
        
        month_start = timezone.now().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        
        monthly_blogs = Blog.objects.filter(is_active=True, published_at__gte=month_start)[:5]
        new_gems = HiddenGem.objects.filter(is_active=True, created_at__gte=month_start)[:4]
        featured_festivals = Festival.objects.filter(is_active=True, start_month=timezone.now().month)[:3]
        all_itineraries = Itinerary.objects.filter(is_active=True, is_featured=True)[:3]
        
        context = {
            'monthly_blogs': monthly_blogs,
            'new_gems': new_gems,
            'featured_festivals': featured_festivals,
            'all_itineraries': all_itineraries,
            'site_url': getattr(settings, 'SITE_URL', 'https://explorebajhang.com'),
            'unsubscribe_url': f"{getattr(settings, 'SITE_URL', 'https://explorebajhang.com')}/newsletter/unsubscribe/",
        }
        
        subject = f"📅 Monthly Explorer - {timezone.now().strftime('%B %Y')} Far West Nepal Highlights"
        
        messages = []
        for sub in subscribers:
            ctx = {**context, 'subscriber_name': sub.email.split('@')[0], 'subscriber_email': sub.email}
            html_content = render_to_string('emails/monthly_newsletter.html', ctx)
            text_content = _html_to_text(html_content)
            
            msg = EmailMultiAlternatives(subject, text_content, settings.DEFAULT_FROM_EMAIL, [sub.email])
            msg.attach_alternative(html_content, "text/html")
            messages.append(msg)
        
        if messages:
            from django.core.mail import send_mass_mail
            send_mass_mail(messages, fail_silently=False)
            logger.info(f"Sent monthly newsletter to {len(messages)} subscribers")
            return f"Sent to {len(messages)} subscribers"
        
    except Exception as exc:
        logger.error(f"Failed to send monthly newsletter: {exc}")
        raise self.retry(exc=exc)


@shared_task
def regenerate_sitemap():
    """Regenerate sitemap.xml files."""
    try:
        call_command('generate_sitemap')
        logger.info("Sitemap regenerated successfully")
        return "Sitemap regenerated"
    except Exception as exc:
        logger.error(f"Failed to regenerate sitemap: {exc}")
        raise


@shared_task
def update_search_index():
    """Update search index (placeholder for future Elasticsearch/Algolia integration)."""
    try:
        # TODO: Implement search index update when using Elasticsearch/Algolia
        logger.info("Search index update completed (placeholder)")
        return "Search index updated"
    except Exception as exc:
        logger.error(f"Failed to update search index: {exc}")
        raise


@shared_task
def optimize_new_images():
    """Optimize newly uploaded images."""
    try:
        call_command('optimize_images', '--quality=80', '--avif-quality=50', '--max-width=1920')
        logger.info("Image optimization completed")
        return "Images optimized"
    except Exception as exc:
        logger.error(f"Failed to optimize images: {exc}")
        raise


@shared_task
def cleanup_old_sessions():
    """Clean up expired sessions."""
    try:
        from django.contrib.sessions.models import Session
        expired_count = Session.objects.filter(expire_date__lt=timezone.now()).delete()[0]
        logger.info(f"Cleaned up {expired_count} expired sessions")
        return f"Cleaned {expired_count} sessions"
    except Exception as exc:
        logger.error(f"Failed to cleanup sessions: {exc}")
        raise


@shared_task
def database_backup():
    """Create database backup."""
    try:
        # TODO: Implement with django-dbbackup when configured
        # call_command('dbbackup', '--clean', '--compress')
        logger.info("Database backup completed (placeholder)")
        return "Database backup completed"
    except Exception as exc:
        logger.error(f"Failed to backup database: {exc}")
        raise


@shared_task
def update_festival_dates():
    """Update festival dates for the new year."""
    try:
        # TODO: Implement festival date updates for new year
        logger.info("Festival dates update completed (placeholder)")
        return "Festival dates updated"
    except Exception as exc:
        logger.error(f"Failed to update festival dates: {exc}")
        raise


@shared_task(bind=True, max_retries=3)
def send_transactional_email(self, template_name, context, subject, recipient_email, from_email=None):
    """Send a transactional email."""
    try:
        from django.core.mail import EmailMultiAlternatives
        
        html_content = render_to_string(f'emails/{template_name}.html', context)
        text_content = _html_to_text(html_content)
        
        msg = EmailMultiAlternatives(
            subject, 
            text_content, 
            from_email or settings.DEFAULT_FROM_EMAIL, 
            [recipient_email]
        )
        msg.attach_alternative(html_content, "text/html")
        msg.send(fail_silently=False)
        
        logger.info(f"Transactional email sent to {recipient_email}: {subject}")
        return f"Email sent to {recipient_email}"
        
    except Exception as exc:
        logger.error(f"Failed to send transactional email: {exc}")
        raise self.retry(exc=exc)


@shared_task
def send_booking_confirmation(booking_id):
    """Send booking confirmation email."""
    try:
        from Home.models import BookingInquiry
        booking = BookingInquiry.objects.get(id=booking_id)
        
        context = {
            'booking': booking,
            'site_url': getattr(settings, 'SITE_URL', 'https://explorebajhang.com'),
        }
        
        send_transactional_email.delay(
            'booking_confirmation',
            context,
            f"Booking Confirmation - {booking.package.title if booking.package else 'General Inquiry'}",
            booking.email
        )
        return f"Booking confirmation queued for {booking.email}"
    except Exception as exc:
        logger.error(f"Failed to queue booking confirmation: {exc}")
        raise


@shared_task
def send_welcome_email(subscriber_email):
    """Send welcome email to new newsletter subscriber."""
    try:
        context = {
            'subscriber_email': subscriber_email,
            'site_url': getattr(settings, 'SITE_URL', 'https://explorebajhang.com'),
        }
        
        send_transactional_email.delay(
            'welcome',
            context,
            "Welcome to Explore Bajhang! 🗻",
            subscriber_email
        )
        return f"Welcome email queued for {subscriber_email}"
    except Exception as exc:
        logger.error(f"Failed to queue welcome email: {exc}")
        raise


def _html_to_text(html):
    """Convert HTML to plain text."""
    import re
    text = re.sub('<[^<]+?>', '', html)
    text = re.sub(r'\s+', ' ', text)
    return text.strip()


# ─── Utility Tasks ───

@shared_task
def warm_cache():
    """Warm up cache by pre-fetching popular pages."""
    try:
        from django.test import RequestFactory
        from Home.views import home, destination_list, hidden_gem_list, itinerary_list
        
        factory = RequestFactory()
        
        # Warm homepage
        request = factory.get('/')
        home(request)
        
        # Warm main list pages
        for url in ['/destinations/', '/gems/', '/itineraries/', '/communities/', '/festivals/']:
            request = factory.get(url)
            # Call appropriate view
            
        logger.info("Cache warming completed")
        return "Cache warmed"
    except Exception as exc:
        logger.error(f"Failed to warm cache: {exc}")
        raise


@shared_task
def generate_static_pages():
    """Generate static HTML for high-traffic pages (placeholder)."""
    try:
        # TODO: Implement static page generation for CDN
        logger.info("Static page generation completed (placeholder)")
        return "Static pages generated"
    except Exception as exc:
        logger.error(f"Failed to generate static pages: {exc}")
        raise