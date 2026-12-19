"""
Management command to send newsletter emails
Usage: python manage.py send_newsletter --type=weekly
"""
from django.core.management.base import BaseCommand
from django.core.mail import send_mass_mail, EmailMultiAlternatives
from django.template.loader import render_to_string
from django.conf import settings
from django.utils import timezone
from datetime import timedelta
from ..models import NewsletterSubscriber, Blog, Destination, HiddenGem, Festival, Itinerary


class Command(BaseCommand):
    help = 'Send newsletter emails to subscribers'

    def add_arguments(self, parser):
        parser.add_argument(
            '--type',
            type=str,
            choices=['weekly', 'monthly', 'welcome', 'drip'],
            default='weekly',
            help='Type of newsletter to send',
        )
        parser.add_argument(
            '--test-email',
            type=str,
            help='Send test email to specific address',
        )
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Show what would be sent without sending',
        )

    def handle(self, *args, **options):
        newsletter_type = options['type']
        test_email = options['test_email']
        dry_run = options['dry_run']

        if newsletter_type == 'weekly':
            self.send_weekly_newsletter(test_email, dry_run)
        elif newsletter_type == 'monthly':
            self.send_monthly_newsletter(test_email, dry_run)
        elif newsletter_type == 'welcome':
            self.send_welcome_email(test_email, dry_run)
        elif newsletter_type == 'drip':
            self.send_drip_campaign(test_email, dry_run)

    def get_subscribers(self):
        """Get active newsletter subscribers."""
        return NewsletterSubscriber.objects.filter(is_active=True)

    def send_weekly_newsletter(self, test_email, dry_run):
        """Send weekly 'Hidden Gem Friday' newsletter."""
        subscribers = self.get_subscribers()
        
        if test_email:
            subscribers = [{'email': test_email, 'name': 'Test User'}]
        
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
            'site_url': getattr(settings, 'SITE_URL', 'https://letsexplorebajhang.onrender.com'),
            'unsubscribe_url': f"{getattr(settings, 'SITE_URL', 'https://letsexplorebajhang.onrender.com')}/newsletter/unsubscribe/",
        }
        
        subject = "🗻 Hidden Gem Friday - This Week's Far West Nepal Discoveries"
        
        self.send_newsletter_batch(subscribers, subject, 'emails/weekly_newsletter.html', context, dry_run)

    def send_monthly_newsletter(self, test_email, dry_run):
        """Send monthly comprehensive newsletter."""
        subscribers = self.get_subscribers()
        
        if test_email:
            subscribers = [{'email': test_email, 'name': 'Test User'}]
        
        # Get content for this month
        month_start = timezone.now().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        
        monthly_blogs = Blog.objects.filter(
            is_active=True, 
            published_at__gte=month_start
        )[:5]
        
        new_gems = HiddenGem.objects.filter(
            is_active=True,
            created_at__gte=month_start
        )[:4]
        
        featured_festivals = Festival.objects.filter(
            is_active=True,
            start_month=timezone.now().month
        )[:3]
        
        all_itineraries = Itinerary.objects.filter(is_active=True, is_featured=True)[:3]
        
        context = {
            'monthly_blogs': monthly_blogs,
            'new_gems': new_gems,
            'featured_festivals': featured_festivals,
            'all_itineraries': all_itineraries,
            'site_url': getattr(settings, 'SITE_URL', 'https://letsexplorebajhang.onrender.com'),
            'unsubscribe_url': f"{getattr(settings, 'SITE_URL', 'https://letsexplorebajhang.onrender.com')}/newsletter/unsubscribe/",
        }
        
        subject = f"📅 Monthly Explorer - {timezone.now().strftime('%B %Y')} Far West Nepal Highlights"
        
        self.send_newsletter_batch(subscribers, subject, 'emails/monthly_newsletter.html', context, dry_run)

    def send_welcome_email(self, test_email, dry_run):
        """Send welcome email to new subscribers."""
        # This would typically be triggered by a signal on new subscriber
        pass

    def send_drip_campaign(self, test_email, dry_run):
        """Send automated drip campaign emails."""
        # Drip campaign logic based on subscriber signup date
        pass

    def send_newsletter_batch(self, subscribers, subject, template_name, context, dry_run):
        """Send newsletter to batch of subscribers."""
        from_email = getattr(settings, 'DEFAULT_FROM_EMAIL', 'noreply@letsexplorebajhang.onrender.com')
        
        messages = []
        for sub in subscribers:
            email = sub.email if hasattr(sub, 'email') else sub['email']
            name = getattr(sub, 'name', None) or sub.get('name', 'Explorer')
            
            ctx = {**context, 'subscriber_name': name, 'subscriber_email': email}
            
            html_content = render_to_string(template_name, ctx)
            text_content = self.html_to_text(html_content)
            
            if dry_run:
                self.stdout.write(f"[DRY RUN] Would send to: {email} - Subject: {subject}")
                continue
            
            msg = EmailMultiAlternatives(subject, text_content, from_email, [email])
            msg.attach_alternative(html_content, "text/html")
            messages.append(msg)
        
        if not dry_run and messages:
            send_mass_mail(messages, fail_silently=False)
            self.stdout.write(self.style.SUCCESS(f'Sent {len(messages)} newsletter emails'))

    def html_to_text(self, html):
        """Convert HTML to plain text."""
        import re
        text = re.sub('<[^<]+?>', '', html)
        text = re.sub(r'\s+', ' ', text)
        return text.strip()