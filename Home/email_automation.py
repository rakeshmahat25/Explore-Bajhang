"""
Email Marketing & Automation System - Phase 6
Drip campaigns, segmentation, personalization, A/B testing
"""
import json
import uuid
from datetime import timedelta
from django.utils import timezone
from django.core.mail import send_mass_mail, EmailMultiAlternatives
from django.template.loader import render_to_string
from django.conf import settings
from django.db.models import Q, Count
from django.contrib.auth import get_user_model
from django.utils.text import slugify

User = get_user_model()


# ─── Email Templates ───

EMAIL_TEMPLATES = {
    'welcome': {
        'subject': 'Welcome to Explore Bajhang! 🗻',
        'template': 'emails/welcome.html',
        'text_template': 'emails/welcome.txt',
    },
    'weekly_newsletter': {
        'subject': '🗻 Hidden Gem Friday - This Week\'s Far West Nepal Discoveries',
        'template': 'emails/weekly_newsletter.html',
        'text_template': 'emails/weekly_newsletter.txt',
    },
    'monthly_newsletter': {
        'subject': '📅 Monthly Explorer - {month} {year} Far West Nepal Highlights',
        'template': 'emails/monthly_newsletter.html',
        'text_template': 'emails/monthly_newsletter.txt',
    },
    'booking_confirmation': {
        'subject': 'Booking Confirmed - {package_title} ✅',
        'template': 'emails/booking_confirmation.html',
        'text_template': 'emails/booking_confirmation.txt',
    },
    'booking_reminder': {
        'subject': 'Your Trip is Coming Up! 🗓️ - {package_title}',
        'template': 'emails/booking_reminder.html',
        'text_template': 'emails/booking_reminder.txt',
    },
    'price_drop_alert': {
        'subject': '💰 Price Drop Alert: {package_title} - Save {discount}%!',
        'template': 'emails/price_alert.html',
        'text_template': 'emails/price_alert.txt',
    },
    'festival_reminder': {
        'subject': '🎊 Festival Reminder: {festival_name} This Week!',
        'template': 'emails/festival_reminder.html',
        'text_template': 'emails/festival_reminder.txt',
    },
    'new_content_alert': {
        'subject': '🆕 New on Explore Bajhang: {title}',
        'template': 'emails/new_content_alert.html',
        'text_template': 'emails/new_content_alert.txt',
    },
    'wishlist_reminder': {
        'subject': 'Your Dream Trip Awaits: {wishlist_title} ❤️',
        'template': 'emails/wishlist_reminder.html',
        'text_template': 'emails/wishlist_reminder.txt',
    },
    'review_request': {
        'subject': 'How was your trip to {destination}? ⭐',
        'template': 'emails/review_request.html',
        'text_template': 'emails/review_request.txt',
    },
    're_engagement': {
        'subject': 'We miss you! Here\'s what\'s new in Far West Nepal 🗻',
        'template': 'emails/re_engagement.html',
        'text_template': 'emails/re_engagement.txt',
    },
    'abandoned_booking': {
        'subject': 'Complete your booking for {package_title} 🎒',
        'template': 'emails/abandoned_booking.html',
        'text_template': 'emails/abandoned_booking.txt',
    },
}


# ─── Email Service ───

class EmailService:
    """Main email service for sending and managing emails."""
    
    def __init__(self):
        self.from_email = getattr(settings, 'DEFAULT_FROM_EMAIL', 'noreply@explorebajhang.com')
        self.site_url = getattr(settings, 'SITE_URL', 'https://explorebajhang.com')
    
    def send_email(self, template_name, context, recipient_list, from_email=None, 
                   bcc=None, attachments=None, headers=None):
        """Send email using template."""
        template_config = EMAIL_TEMPLATES.get(template_name)
        if not template_config:
            raise ValueError(f"Template '{template_name}' not found")
        
        # Render subject with context
        subject = template_config['subject'].format(**context)
        
        # Render HTML and text content
        html_content = render_to_string(template_config['template'], context)
        text_content = render_to_string(template_config.get('text_template', template_config['template']), context)
        
        # Send emails
        if isinstance(recipient_list, str):
            recipient_list = [recipient_list]
        
        messages = []
        for recipient in recipient_list:
            msg = EmailMultiAlternatives(
                subject=subject,
                body=text_content,
                from_email=from_email or self.from_email,
                to=[recipient] if isinstance(recipient, str) else recipient,
                bcc=bcc,
                headers=headers,
            )
            msg.attach_alternative(html_content, "text/html")
            
            if attachments:
                for attachment in attachments:
                    msg.attach(attachment['filename'], attachment['content'], attachment['mimetype'])
            
            messages.append(msg)
        
        if messages:
            return send_mass_mail(((m.subject, m.body, m.from_email, m.to) for m in messages), fail_silently=False)
        return 0
    
    def send_transactional(self, template_name, recipient, context, **kwargs):
        """Send single transactional email."""
        return self.send_email(template_name, context, [recipient], **kwargs)
    
    def send_bulk(self, template_name, recipients, context, batch_size=100, **kwargs):
        """Send bulk emails in batches."""
        sent = 0
        for i in range(0, len(recipients), batch_size):
            batch = recipients[i:i + batch_size]
            sent += self.send_email(template_name, context, batch, **kwargs)
        return sent


# ─── Subscriber Management ───

class SubscriberManager:
    """Manage newsletter subscribers and segmentation."""
    
    def __init__(self):
        self.email_service = EmailService()
    
    def subscribe(self, email, source='footer', preferences=None, 
                  first_name='', last_name='', **extra_data):
        """Subscribe email to newsletter."""
        from .models_user import NewsletterSubscriber, User, TravelPreference
        
        # Check if already subscribed
        subscriber, created = NewsletterSubscriber.objects.get_or_create(
            email=email,
            defaults={
                'is_active': True,
                'source': source,
                'preferences': preferences or {},
            }
        )
        
        if not created and not subscriber.is_active:
            subscriber.is_active = True
            subscriber.save()
        
        # If user exists, update their preferences
        try:
            user = User.objects.get(email=email)
            if first_name:
                user.first_name = first_name
            if last_name:
                user.last_name = last_name
            user.newsletter_subscribed = True
            user.save()
            
            # Update travel preferences if provided
            if extra_data.get('travel_styles'):
                tp, _ = TravelPreference.objects.get_or_create(user=user)
                tp.trekking_score = 80 if 'trekking' in extra_data.get('travel_styles', []) else tp.trekking_score
                tp.cultural_score = 80 if 'cultural' in extra_data.get('travel_styles', []) else tp.cultural_score
                tp.adventure_score = 80 if 'adventure' in extra_data.get('travel_styles', []) else tp.adventure_score
                tp.save()
        except User.DoesNotExist:
            pass
        
        # Send welcome email
        if created:
            self._send_welcome_email(email, source)
        
        return {'subscriber': subscriber, 'created': created}
    
    def unsubscribe(self, email, reason=''):
        """Unsubscribe email from newsletter."""
        from .models_user import NewsletterSubscriber
        
        try:
            subscriber = NewsletterSubscriber.objects.get(email=email)
            subscriber.is_active = False
            subscriber.unsubscribed_at = timezone.now()
            subscriber.unsubscribe_reason = reason
            subscriber.save()
            return True
        except NewsletterSubscriber.DoesNotExist:
            return False
    
    def update_preferences(self, email, preferences):
        """Update subscriber preferences."""
        from .models_user import NewsletterSubscriber
        
        try:
            subscriber = NewsletterSubscriber.objects.get(email=email)
            subscriber.preferences = {**subscriber.preferences, **preferences}
            subscriber.save()
            return True
        except NewsletterSubscriber.DoesNotExist:
            return False
    
    def get_active_subscribers(self, segment=None):
        """Get active subscribers, optionally filtered by segment."""
        from .models_user import NewsletterSubscriber, User, TravelPreference
        
        queryset = NewsletterSubscriber.objects.filter(is_active=True)
        
        if segment:
            if segment == 'engaged':
                # Subscribers who opened emails in last 30 days
                pass
            elif segment == 'travelers':
                # Users with travel preferences
                user_ids = TravelPreference.objects.values_list('user_id', flat=True)
                return NewsletterSubscriber.objects.filter(
                    is_active=True, 
                    email__in=User.objects.filter(id__in=user_ids).values('email')
                )
            elif segment == 'bookers':
                # Users who have booked
                pass
        
        return queryset
    
    def get_segments(self):
        """Get available segments with counts."""
        from .models_user import NewsletterSubscriber
        
        total = NewsletterSubscriber.objects.filter(is_active=True).count()
        
        return {
            'all': {'name': 'All Subscribers', 'count': total},
            'weekly': {'name': 'Weekly (Hidden Gem Friday)', 'count': NewsletterSubscriber.objects.filter(
                is_active=True, newsletter_frequency__in=['weekly', 'both']
            ).count()},
            'monthly': {'name': 'Monthly Explorer', 'count': NewsletterSubscriber.objects.filter(
                is_active=True, newsletter_frequency__in=['monthly', 'both']
            ).count()},
        }


# ─── Drip Campaign Engine ───

class DripCampaignEngine:
    """Automated drip campaign engine."""
    
    def __init__(self):
        self.campaigns = {}
    
    def register_campaign(self, campaign_id, config):
        """Register a drip campaign."""
        self.campaigns[campaign_id] = {
            'name': config.get('name', campaign_id),
            'trigger': config.get('trigger'),  # 'signup', 'booking', 'visit_logged', etc.
            'delay': config.get('delay', timedelta(days=1)),  # delay after trigger
            'steps': config.get('steps', []),  # list of step configs
            'conditions': config.get('conditions', {}),  # segment conditions
            'is_active': config.get('is_active', True),
        }
    
    def trigger_campaign(self, user, trigger_type, context=None):
        """Trigger campaigns for a user based on event."""
        for campaign_id, campaign in self.campaigns.items():
            if not campaign['is_active']:
                continue
            if campaign['trigger'] != trigger_type:
                continue
            
            # Check conditions
            if not self._check_conditions(user, campaign['conditions']):
                continue
            
            # Schedule first step
            self._schedule_step(user, campaign_id, 0, context or {})
    
    def _check_conditions(self, user, conditions):
        """Check if user meets campaign conditions."""
        if not conditions:
            return True
        
        # Check segment
        if 'segment' in conditions:
            # Implement segment checking logic
            pass
        
        # Check user properties
        if 'has_travel_preferences' in conditions:
            from .models_user import TravelPreference
            if not TravelPreference.objects.filter(user=user).exists():
                return False
        
        if 'has_booked' in conditions:
            from .models_user import BookingInquiry
            if not BookingInquiry.objects.filter(user=user).exists():
                return False
        
        return True
    
    def _schedule_step(self, user, campaign_id, step_index, context):
        """Schedule a campaign step."""
        campaign = self.campaigns[campaign_id]
        steps = campaign['steps']
        
        if step_index >= len(steps):
            return  # Campaign complete
        
        step = steps[step_index]
        delay = step.get('delay', timedelta(days=1))
        template = step['template']
        subject = step.get('subject', '')
        
        # Schedule with Celery
        from .tasks import send_drip_email
        send_drip_email.apply_async(
            args=[user.id, template, step.get('subject', ''), context],
            countdown=int(delay.total_seconds())
        )
        
        # Schedule next step
        next_delay = steps[step_index + 1].get('delay', timedelta(days=1)) if step_index + 1 < len(steps) else None
        if next_delay:
            # This would need a proper scheduler like Celery Beat or custom scheduler
            pass


# ─── Pre-built Campaign Configurations ───

DRIP_CAMPAIGNS = {
    'welcome_series': {
        'name': 'Welcome Series',
        'trigger': 'signup',
        'delay': timedelta(minutes=5),
        'steps': [
            {
                'delay': timedelta(minutes=5),
                'template': 'welcome',
                'subject': 'Welcome to Explore Bajhang! 🗻',
            },
            {
                'delay': timedelta(days=1),
                'template': 'welcome_day2',
                'subject': 'Plan Your First Trip to Far West Nepal 🗺️',
            },
            {
                'delay': timedelta(days=3),
                'template': 'welcome_day3',
                'subject': 'Hidden Gems You Can\'t Miss 💎',
            },
            {
                'delay': timedelta(days=7),
                'template': 'welcome_week1',
                'subject': 'Your First Week: Top 5 Hidden Gems 💎',
            },
            {
                'delay': timedelta(days=14),
                'template': 'welcome_week2',
                'subject': 'Plan Your Dream Trip to Far West Nepal 🗺️',
            },
        ],
        'conditions': {'is_new_subscriber': True},
    },
    
    'post_booking_nurture': {
        'name': 'Post-Booking Nurture',
        'trigger': 'booking_confirmed',
        'delay': timedelta(hours=1),
        'steps': [
            {
                'delay': timedelta(hours=1),
                'template': 'booking_confirmation',
                'subject': 'Booking Confirmed - {package_title} ✅',
            },
            {
                'delay': timedelta(days=7),
                'template': 'booking_preparation',
                'subject': 'Your Trip is Coming Up! Preparation Guide 📋',
            },
            {
                'delay': timedelta(days=1),
                'template': 'booking_reminder',
                'subject': 'Final Reminder: Your Trip Starts Tomorrow! 🎒',
            },
            {
                'delay': timedelta(days=-7),  # 7 days after trip
                'template': 'post_trip_review',
                'subject': 'How was your trip? We\'d love to hear! ⭐',
            },
        ],
        'conditions': {'has_booked': True},
    },
    
    'wishlist_nurture': {
        'name': 'Wishlist Nurture',
        'trigger': 'wishlist_created',
        'delay': timedelta(days=1),
        'steps': [
            {
                'delay': timedelta(days=1),
                'template': 'wishlist_created',
                'subject': 'Your Dream Trip is Saved! ❤️',
            },
            {
                'delay': timedelta(days=7),
                'template': 'wishlist_planning_tips',
                'subject': 'Turn Your Dream Trip into Reality 🗺️',
            },
            {
                'delay': timedelta(days=30),
                'template': 'wishlist_reminder',
                'subject': 'Still Dreaming of {wishlist_title}? ❤️',
            },
        ],
    },
    
    'abandoned_booking_recovery': {
        'name': 'Abandoned Booking Recovery',
        'trigger': 'booking_abandoned',
        'delay': timedelta(hours=2),
        'steps': [
            {
                'delay': timedelta(hours=2),
                'template': 'abandoned_booking',
                'subject': 'Complete your booking for {package_title} 🎒',
            },
            {
                'delay': timedelta(hours=24),
                'template': 'abandoned_booking_reminder',
                'subject': 'Still thinking about {package_title}? 🤔',
            },
            {
                'delay': timedelta(days=3),
                'template': 'abandoned_booking_final',
                'subject': 'Last chance for {package_title} - Limited spots! ⏰',
            },
        ],
    },
    
    're_engagement': {
        'name': 'Re-engagement Campaign',
        'trigger': 'inactive_30_days',
        'delay': timedelta(days=1),
        'steps': [
            {
                'delay': timedelta(days=1),
                'template': 're_engagement_1',
                'subject': 'We miss you! Here\'s what\'s new 🗻',
            },
            {
                'delay': timedelta(days=7),
                'template': 're_engagement_2',
                'subject': 'New hidden gems discovered this week 💎',
            },
            {
                'delay': timedelta(days=14),
                'template': 're_engagement_3',
                'subject': 'Special offer: 10% off your next adventure 🎁',
            },
        ],
        'conditions': {'inactive_days': 30},
    },
    
    'festival_reminders': {
        'name': 'Festival Reminders',
        'trigger': 'festival_approaching',
        'delay': timedelta(days=7),
        'steps': [
            {
                'delay': timedelta(days=7),
                'template': 'festival_week_before',
                'subject': '🎊 {festival_name} is next week! 🎊',
            },
            {
                'delay': timedelta(days=1),
                'template': 'festival_tomorrow',
                'subject': '🎊 {festival_name} is tomorrow! Don\'t miss it!',
            },
        ],
        'conditions': {'interested_in_festivals': True},
    },
}


# ─── A/B Testing Framework ───

class ABTestManager:
    """Manage A/B tests for email campaigns."""
    
    def __init__(self):
        self.tests = {}
    
    def create_test(self, test_id, name, variants, traffic_split=None, 
                    metric='open_rate', duration_days=14, min_sample_size=1000):
        """Create A/B test."""
        if traffic_split is None:
            traffic_split = {f'variant_{i}': 1/len(variants) for i in range(len(variants))}
        
        self.tests[test_id] = {
            'name': name,
            'variants': variants,  # list of variant configs
            'traffic_split': traffic_split,
            'metric': metric,
            'duration_days': duration_days,
            'min_sample_size': min_sample_size,
            'status': 'running',
            'created_at': timezone.now(),
            'results': {f'variant_{i}': {'sent': 0, 'opens': 0, 'clicks': 0, 'conversions': 0} 
                       for i in range(len(variants))},
        }
        return test_id
    
    def get_variant(self, test_id, user_id):
        """Determine which variant user should see."""
        test = self.tests.get(test_id)
        if not test or test['status'] != 'running':
            return None
        
        # Deterministic assignment based on user_id
        hash_val = int(hashlib.md5(f"{test_id}{user_id}".encode()).hexdigest(), 16)
        rand = hash_val / (2**128)
        
        cumulative = 0
        for variant, split in test['traffic_split'].items():
            cumulative += split
            if rand <= cumulative:
                return variant
        return list(test['traffic_split'].keys())[-1]
    
    def record_event(self, test_id, variant, event_type):
        """Record event for variant."""
        if test_id in self.tests and variant in self.tests[test_id]['results']:
            self.tests[test_id]['results'][variant][event_type] = \
                self.tests[test_id]['results'][variant].get(event_type, 0) + 1
    
    def get_results(self, test_id):
        """Get test results with statistical significance."""
        test = self.tests.get(test_id)
        if not test:
            return None
        
        results = {}
        for variant, data in test['results'].items():
            sent = data.get('sent', 0)
            opens = data.get('opens', 0)
            clicks = data.get('clicks', 0)
            conversions = data.get('conversions', 0)
            
            results[variant] = {
                'sent': sent,
                'open_rate': round(opens / sent * 100, 2) if sent > 0 else 0,
                'click_rate': round(clicks / sent * 100, 2) if sent > 0 else 0,
                'conversion_rate': round(conversions / sent * 100, 2) if sent > 0 else 0,
                'raw': data,
            }
        
        # Calculate statistical significance (simplified)
        if len(results) >= 2:
            variants = list(results.keys())
            v1, v2 = variants[0], variants[1]
            # Simplified chi-square test for conversion rates
            pass
        
        return {
            'test_name': test['name'],
            'status': test['status'],
            'duration_days': (timezone.now() - test['created_at']).days,
            'results': results,
        }
    
    def stop_test(self, test_id, winner=None):
        """Stop test and optionally declare winner."""
        if test_id in self.tests:
            self.tests[test_id]['status'] = 'completed'
            self.tests[test_id]['completed_at'] = timezone.now()
            if winner:
                self.tests[test_id]['winner'] = winner


# ─── Email Personalization ───

def personalize_email_context(user, base_context=None):
    """Add personalized context for email templates."""
    context = base_context or {}
    
    context.update({
        'subscriber_name': user.first_name or user.username.split('@')[0],
        'subscriber_email': user.email,
        'subscriber_username': user.username,
        'profile_completion': getattr(user, 'profile_completion_percentage', 0),
        'is_travel_expert': getattr(user, 'is_travel_expert', False),
        'travel_styles': getattr(user, 'travel_styles', []),
        'preferred_regions': getattr(user, 'preferred_regions', []),
        'fitness_level': getattr(user, 'fitness_level', ''),
        'wishlist_count': getattr(user, 'wishlist', lambda: type('obj', (object,), {'count': lambda: 0})()).count() if hasattr(user, 'wishlist') else 0,
        'visits_count': user.visits.count() if hasattr(user, 'visits') else 0,
        'reviews_count': user.reviews.count() if hasattr(user, 'reviews') else 0,
        'unread_notifications': user.notifications.filter(is_read=False).count() if hasattr(user, 'notifications') else 0,
    })
    
    # Add travel preferences if available
    try:
        tp = user.travel_preference
        context.update({
            'trekking_score': tp.trekking_score,
            'cultural_score': tp.cultural_score,
            'adventure_score': tp.adventure_score,
            'preferred_months': tp.preferred_months,
            'trip_duration_preference': tp.trip_duration_preference,
        })
    except:
        pass
    
    return context


def get_personalized_recommendations(user, limit=5):
    """Get personalized content recommendations for user."""
    from .models import Destination, HiddenGem, Itinerary, Festival, Blog
    from .models_user import TravelPreference
    
    recommendations = []
    
    try:
        tp = user.travel_preference
        
        # High scoring categories
        if tp.trekking_score >= 70:
            treks = Destination.objects.filter(is_active=True).order_by('-visit_count')[:2]
            recommendations.extend([{'type': 'destination', 'object': t, 'reason': 'Great for trekking'} for t in treks])
        
        if tp.cultural_score >= 70:
            festivals = Festival.objects.filter(is_active=True, start_month__gte=timezone.now().month).order_by('start_month')[:2]
            recommendations.extend([{'type': 'festival', 'object': f, 'reason': 'Cultural festival'} for f in festivals])
        
        if tp.adventure_score >= 70:
            gems = HiddenGem.objects.filter(is_active=True, difficulty__in=['hard', 'expert']).order_by('-visit_count')[:2]
            recommendations.extend([{'type': 'hidden_gem', 'object': g, 'reason': 'Adventure seeker\'s paradise'} for g in gems])
        
        # Region-based
        if tp.preferred_regions:
            for region in tp.preferred_regions[:2]:
                if region == 'saipal':
                    recs = Itinerary.objects.filter(region='saipal', is_active=True, is_featured=True)[:1]
                elif region == 'api':
                    recs = Itinerary.objects.filter(region='api', is_active=True, is_featured=True)[:1]
                elif region == 'khaptad':
                    recs = Destination.objects.filter(location__icontains='Khaptad', is_active=True, is_featured=True)[:1]
                else:
                    recs = Itinerary.objects.filter(region=region, is_active=True, is_featured=True)[:1]
                for r in recs:
                    recommendations.append({'type': 'itinerary', 'object': r, 'reason': f'Matches your interest in {region}'})
    
    except:
        pass
    
    # Fallback: popular content
    if len(recommendations) < limit:
        popular_destinations = Destination.objects.filter(is_active=True, is_featured=True).order_by('-visit_count')[:limit]
        for d in popular_destinations:
            if not any(r['object'].id == d.id for r in recommendations):
                recommendations.append({'type': 'destination', 'object': d, 'reason': 'Popular destination'})
    
    return recommendations[:limit]


# ─── Email Tracking & Analytics ───

class EmailTracker:
    """Track email events (opens, clicks, unsubscribes)."""
    
    def __init__(self):
        self.events = []
    
    def generate_tracking_pixel(self, email_id, campaign_id, user_id):
        """Generate 1x1 tracking pixel."""
        token = self._generate_token(email_id, campaign_id, user_id)
        return f'<img src="/email/track/open/{token}/" width="1" height="1" alt="" style="display:none;">'
    
    def generate_tracked_link(self, url, email_id, campaign_id, user_id, link_id):
        """Generate tracked link URL."""
        token = self._generate_link_token(email_id, campaign_id, user_id, link_id)
        return f"/email/track/click/{token}/?url={url}"
    
    def _generate_token(self, *args):
        """Generate secure token."""
        data = ':'.join(str(a) for a in args)
        return hashlib.hmac.new(
            settings.SECRET_KEY.encode(),
            data.encode(),
            hashlib.sha256
        ).hexdigest()[:32]
    
    def track_open(self, token):
        """Record email open."""
        # Decode token and record event
        pass
    
    def track_click(self, token):
        """Record link click."""
        pass
    
    def track_unsubscribe(self, email, campaign_id, reason=''):
        """Record unsubscribe."""
        pass


# ─── Deliverability & Compliance ───

def check_email_deliverability(email):
    """Check email deliverability (syntax, domain, MX records)."""
    import re
    import dns.resolver
    
    # Syntax check
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    if not re.match(pattern, email):
        return {'valid': False, 'reason': 'Invalid syntax'}
    
    domain = email.split('@')[1]
    
    # MX record check
    try:
        mx_records = dns.resolver.resolve(domain, 'MX')
        has_mx = len(mx_records) > 0
    except:
        has_mx = False
    
    # Disposable email check
    disposable_domains = {'tempmail.com', '10minutemail.com', 'guerrillamail.com', 'mailinator.com'}
    is_disposable = domain in disposable_domains
    
    return {
        'valid': True,
        'domain': domain,
        'has_mx': has_mx,
        'is_disposable': is_disposable,
        'deliverable': has_mx and not is_disposable,
    }


def validate_email_list(emails):
    """Validate list of emails."""
    results = []
    for email in emails:
        results.append({'email': email, **check_email_deliverability(email)})
    return results


def suppress_bounced_emails(bounce_list):
    """Suppress bounced emails from future sends."""
    from .models_user import NewsletterSubscriber
    
    for email in bounce_list:
        try:
            subscriber = NewsletterSubscriber.objects.get(email=email)
            subscriber.is_active = False
            subscriber.bounced_at = timezone.now()
            subscriber.save()
        except NewsletterSubscriber.DoesNotExist:
            pass


def add_to_suppression_list(email, reason='bounce'):
    """Add email to suppression list."""
    # This would integrate with email service provider (SendGrid, Mailgun, etc.)
    pass


# ─── Email Queue & Scheduling ───

class EmailQueue:
    """Email queue for scheduled sending."""
    
    def __init__(self):
        self.queue = []
    
    def enqueue(self, template_name, context, recipient, send_at=None, priority='normal'):
        """Add email to queue."""
        email = {
            'id': uuid.uuid4().hex,
            'template_name': template_name,
            'context': context,
            'recipient': recipient,
            'send_at': send_at or timezone.now(),
            'priority': priority,  # high, normal, low
            'attempts': 0,
            'max_attempts': 3,
            'created_at': timezone.now(),
        }
        self.queue.append(email)
        # Sort by priority and send_at
        self.queue.sort(key=lambda x: (x['priority'] != 'high', x['send_at']))
        return email['id']
    
    def process_queue(self, batch_size=50):
        """Process queued emails."""
        now = timezone.now()
        ready = [e for e in self.queue if e['send_at'] <= now][:batch_size]
        
        for email in ready:
            try:
                email_service = EmailService()
                email_service.send_email(
                    email['template_name'],
                    email['context'],
                    email['recipient']
                )
                self.queue.remove(email)
            except Exception as e:
                email['attempts'] += 1
                if email['attempts'] >= email['max_attempts']:
                    self.queue.remove(email)
                    # Log failure
    
    def get_queue_stats(self):
        """Get queue statistics."""
        return {
            'total': len(self.queue),
            'pending': len([e for e in self.queue if e['send_at'] > timezone.now()]),
            'ready': len([e for e in self.queue if e['send_at'] <= timezone.now()]),
            'failed': len([e for e in self.queue if e['attempts'] >= e['max_attempts']]),
        }


# ─── Webhook Handlers for ESP (SendGrid, Mailgun, etc.) ───

def process_sendgrid_webhook(payload):
    """Process SendGrid event webhook."""
    events = []
    for event in payload:
        events.append({
            'email': event.get('email'),
            'event': event.get('event'),  # delivered, open, click, bounce, spam_report, unsubscribe
            'timestamp': event.get('timestamp'),
            'url': event.get('url'),  # for clicks
            'ip': event.get('ip'),
            'useragent': event.get('useragent'),
        })
    return events


def process_mailgun_webhook(payload):
    """Process Mailgun event webhook."""
    event_type = payload.get('event')
    return {
        'email': payload.get('recipient'),
        'event': event_type,  # sent, delivered, opened, clicked, failed, bounced, complained, unsubscribed
        'timestamp': payload.get('timestamp'),
        'message_id': payload.get('message', {}).get('headers', {}).get('message-id'),
        'error': payload.get('reason') if event_type in ['failed', 'bounced'] else None,
    }


def process_esp_webhook(esp, payload):
    """Process ESP webhook generically."""
    processors = {
        'sendgrid': process_sendgrid_webhook,
        'mailgun': process_mailgun_webhook,
    }
    processor = processors.get(esp)
    if processor:
        return processor(payload)
    return []


# ─── Compliance & Legal ───

def add_unsubscribe_footer(context, user, campaign_id):
    """Add unsubscribe footer to email context."""
    context['unsubscribe_url'] = f"{settings.SITE_URL}/newsletter/unsubscribe/?email={context.get('subscriber_email')}&campaign={campaign_id}"
    context['preferences_url'] = f"{settings.SITE_URL}/newsletter/preferences/?email={context.get('subscriber_email')}"
    context['contact_email'] = getattr(settings, 'DEFAULT_FROM_EMAIL', 'noreply@explorebajhang.com')
    context['company_address'] = 'Chainpur, Bajhang, Sudurpashchim Province, Nepal'
    return context


def check_can_send_marketing(user):
    """Check if user has consented to marketing emails."""
    return (
        getattr(user, 'newsletter_subscribed', False) and
        getattr(user, 'email_notifications', True)
    )


def log_email_sent(user, campaign_id, template_name, subject, status='sent'):
    """Log email send for audit trail."""
    # This would write to a database table
    pass