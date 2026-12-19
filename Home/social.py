"""
Social Sharing & Content Distribution Utilities - Phase 6
Auto-sharing, social meta tags, content templates, scheduling
"""
import json
from django.utils.html import strip_tags
from django.utils.text import Truncator
from django.conf import settings
from django.urls import reverse
from django.utils.safestring import mark_safe
from django.template.loader import render_to_string
import hashlib
import hmac


def get_base_url(request=None):
    """Get base URL for absolute URLs."""
    if request:
        return request.build_absolute_uri('/')[:-1]
    return getattr(settings, 'SITE_URL', 'https://explorebajhang.com')


# ─── Social Share URL Generators ───

def generate_share_urls(obj, request=None, custom_text=None):
    """Generate share URLs for all platforms."""
    base_url = get_base_url(request)
    
    # Get canonical URL
    if hasattr(obj, 'get_absolute_url'):
        url = f"{base_url}{obj.get_absolute_url()}"
    elif hasattr(obj, 'slug'):
        if hasattr(obj, '_meta'):
            model_name = obj._meta.model_name
            if model_name == 'destination':
                url = f"{base_url}/destination/{obj.slug}/"
            elif model_name == 'hiddengem':
                url = f"{base_url}/gem/{obj.slug}/"
            elif model_name == 'festival':
                url = f"{base_url}/festival/{obj.slug}/"
            elif model_name == 'itinerary':
                url = f"{base_url}/itinerary/{obj.slug}/"
            elif model_name == 'blog':
                url = f"{base_url}/blog/{obj.slug}/"
            elif model_name == 'castecommunity':
                url = f"{base_url}/community/{obj.slug}/"
            else:
                url = f"{base_url}{request.path if request else ''}"
        else:
            url = f"{base_url}{request.path if request else ''}"
    else:
        url = f"{base_url}{request.path if request else ''}"
    
    # Get title
    title = obj.title if hasattr(obj, 'title') else (obj.name if hasattr(obj, 'name') else 'Explore Bajhang')
    
    # Get description
    description = custom_text or Truncator(strip_tags(obj.short_description if hasattr(obj, 'short_description') else obj.description if hasattr(obj, 'description') else '')).chars(200)
    
    # Get image
    image = ''
    if hasattr(obj, 'hero_image') and obj.hero_image:
        image = f"{base_url}{obj.hero_image.url}"
    elif hasattr(obj, 'featured_image') and obj.featured_image:
        image = f"{base_url}{obj.featured_image.url}"
    elif hasattr(obj, 'image') and obj.image:
        image = f"{base_url}{obj.image.url}"
    else:
        image = f"{base_url}/static/images/logo.png"
    
    # Encode for URLs
    from urllib.parse import quote
    encoded_url = quote(url, safe='')
    encoded_title = quote(title, safe='')
    encoded_desc = quote(description, safe='')
    encoded_image = quote(image, safe='')
    
    return {
        'facebook': f'https://www.facebook.com/sharer/sharer.php?u={encoded_url}&quote={encoded_desc}',
        'twitter': f'https://twitter.com/intent/tweet?url={encoded_url}&text={encoded_title}&hashtags=ExploreBajhang,FarWestNepal,NepalTravel',
        'linkedin': f'https://www.linkedin.com/sharing/share-offsite/?url={encoded_url}',
        'whatsapp': f'https://wa.me/?text={encoded_title}%20{encoded_url}',
        'telegram': f'https://t.me/share/url?url={encoded_url}&text={encoded_desc}',
        'pinterest': f'https://pinterest.com/pin/create/button/?url={encoded_url}&media={encoded_image}&description={encoded_desc}',
        'reddit': f'https://reddit.com/submit?url={encoded_url}&title={encoded_title}',
        'email': f'mailto:?subject={encoded_title}&body={encoded_desc}%0A%0A{url}',
        'copy_link': url,
        'native_share': {
            'title': title,
            'text': description,
            'url': url,
        }
    }


def render_share_buttons(obj, request=None, style='inline', show_counts=False):
    """Render social share buttons."""
    urls = generate_share_urls(obj, request)
    
    buttons = []
    
    # Facebook
    buttons.append(f'''
        <a href="{urls['facebook']}" target="_blank" rel="noopener noreferrer" 
           class="btn btn-outline-primary btn-sm share-btn" data-platform="facebook"
           aria-label="Share on Facebook">
            <i class="fab fa-facebook-f"></i>
            {% if show_counts %}<span class="share-count" data-platform="facebook">0</span>{% endif %}
        </a>
    ''')
    
    # Twitter/X
    buttons.append(f'''
        <a href="{urls['twitter']}" target="_blank" rel="noopener noreferrer" 
           class="btn btn-outline-info btn-sm share-btn" data-platform="twitter"
           aria-label="Share on Twitter">
            <i class="fab fa-twitter"></i>
            {% if show_counts %}<span class="share-count" data-platform="twitter">0</span>{% endif %}
        </a>
    ''')
    
    # WhatsApp
    buttons.append(f'''
        <a href="{urls['whatsapp']}" target="_blank" rel="noopener noreferrer" 
           class="btn btn-outline-success btn-sm share-btn" data-platform="whatsapp"
           aria-label="Share on WhatsApp">
            <i class="fab fa-whatsapp"></i>
        </a>
    ''')
    
    # LinkedIn
    buttons.append(f'''
        <a href="{urls['linkedin']}" target="_blank" rel="noopener noreferrer" 
           class="btn btn-outline-primary btn-sm share-btn" data-platform="linkedin"
           aria-label="Share on LinkedIn">
            <i class="fab fa-linkedin-in"></i>
        </a>
    ''')
    
    # Telegram
    buttons.append(f'''
        <a href="{urls['telegram']}" target="_blank" rel="noopener noreferrer" 
           class="btn btn-outline-info btn-sm share-btn" data-platform="telegram"
           aria-label="Share on Telegram">
            <i class="fab fa-telegram"></i>
        </a>
    ''')
    
    # Copy Link
    buttons.append(f'''
        <button type="button" class="btn btn-outline-secondary btn-sm share-btn" 
                data-platform="copy" data-url="{urls['copy_link']}"
                aria-label="Copy link">
            <i class="fas fa-link"></i>
        </button>
    ''')
    
    # Native Share (mobile)
    buttons.append(f'''
        <button type="button" class="btn btn-outline-dark btn-sm share-btn d-md-none" 
                data-platform="native" data-native-share='{json.dumps(urls['native_share'])}'
                aria-label="Share via native menu">
            <i class="fas fa-share-alt"></i>
        </button>
    ''')
    
    if style == 'inline':
        html = f'''
        <div class="share-buttons d-flex flex-wrap gap-2" role="group" aria-label="Share this content">
            {''.join(buttons)}
        </div>
        '''
    elif style == 'vertical':
        html = f'''
        <div class="share-buttons d-flex flex-column gap-2" role="group" aria-label="Share this content">
            {''.join(buttons)}
        </div>
        '''
    else:  # dropdown
        html = f'''
        <div class="dropdown">
            <button class="btn btn-outline-primary dropdown-toggle" type="button" 
                    data-bs-toggle="dropdown" aria-expanded="false">
                <i class="fas fa-share-alt me-1"></i> Share
            </button>
            <ul class="dropdown-menu dropdown-menu-end">
                {''.join([f'<li><a class="dropdown-item" href="{urls[k]}" target="_blank" rel="noopener">{k.title()}</a></li>' for k in ['facebook', 'twitter', 'linkedin', 'whatsapp', 'telegram', 'email', 'copy_link'] if k in urls])}
                <li><hr class="dropdown-divider"></li>
                <li><button class="dropdown-item" data-platform="native">Native Share Menu</button></li>
            </ul>
        </div>
        '''
    
    # Add JavaScript for copy link and native share
    js = '''
    <script>
    document.addEventListener('DOMContentLoaded', function() {
        // Copy link functionality
        document.querySelectorAll('[data-platform="copy"]').forEach(btn => {
            btn.addEventListener('click', function() {
                const url = this.dataset.url;
                navigator.clipboard.writeText(url).then(() => {
                    const original = this.innerHTML;
                    this.innerHTML = '<i class="fas fa-check"></i> Copied!';
                    this.classList.add('btn-success');
                    this.classList.remove('btn-outline-secondary');
                    setTimeout(() => {
                        this.innerHTML = original;
                        this.classList.remove('btn-success');
                        this.classList.add('btn-outline-secondary');
                    }, 2000);
                });
            });
        });
        
        // Native share API
        document.querySelectorAll('[data-platform="native"]').forEach(btn => {
            btn.addEventListener('click', function() {
                const shareData = JSON.parse(this.dataset.nativeShare);
                if (navigator.share) {
                    navigator.share(shareData).catch(console.error);
                } else {
                    // Fallback
                    const url = shareData.url;
                    navigator.clipboard.writeText(url);
                }
            });
        });
    </script>
    '''
    
    from django.utils.safestring import mark_safe
    return mark_safe(html + js)


# ─── Content Templates for Auto-Posting ───

CONTENT_TEMPLATES = {
    'destination_announcement': {
        'facebook': """🗻 NEW DESTINATION ALERT! 

Discover {title} in {location} - a hidden gem in Far West Nepal! 

{short_description}

🏔️ Best time to visit: {best_season}
📍 Location: {location}

Read the full guide: {url}

#ExploreBajhang #FarWestNepal #NepalTravel #HiddenGems #DestinationDiscovery""",
        
        'twitter': """🗻 NEW: {title} in {location}! 

{short_description}

🏔️ Best: {best_season}
📍 {location}

Read more: {url}

#ExploreBajhang #NepalTravel #HiddenGems""",
        
        'instagram': """🗻 NEW DESTINATION: {title} 🏔️

{short_description}

📍 {location}
🗓️ Best: {best_season}

Full guide in bio link! 🔗

#ExploreBajhang #FarWestNepal #NepalTravel #HiddenGems #TravelGram #Wanderlust #Mountains #AdventureTravel #TravelNepal #InstaTravel""",
        
        'linkedin': """🗻 Exciting news! We've just published a comprehensive guide to {title} in {location}, Far West Nepal.

{short_description}

🏔️ Best season to visit: {best_season}
📍 Location: {location}

Discover this hidden gem and plan your visit: {url}

#ExploreBajhang #FarWestNepal #NepalTourism #TravelIndustry #DestinationMarketing""",
    },
    
    'festival_announcement': {
        'facebook': """🎊 FESTIVAL ALERT! 

{name} is coming up on {date}! 🎉

{short_description}

📍 Location: {location}
🎭 Type: {festival_type}
📅 Date: {start_date} - {end_date}

Learn more about this vibrant celebration: {url}

#ExploreBajhang #Festival #Culture #NepalCulture #TravelCulture""",
        
        'twitter': """🎊 FESTIVAL: {name} on {date}!

{short_description}

📍 {location} | 🎭 {festival_type}

Details: {url}

#ExploreBajhang #Festival #NepalCulture""",
        
        'instagram': """🎊 FESTIVAL TIME! {name} 🎊

{short_description}

📍 {location}
📅 {date}
🎭 {festival_type}

Full details in bio! 🔗

#ExploreBajhang #Festival #NepalCulture #CultureTravel #FestivalVibes #InstaCulture""",
    },
    
    'itinerary_announcement': {
        'facebook': """🗺️ NEW ITINERARY: {title} ({duration} Days) 🗺️

{overview}

🎒 Difficulty: {difficulty}
🗺️ Region: {region}
💰 Est. Cost: {price_estimate}
🗓️ Best Season: {best_season}

Perfect for your next Far West Nepal adventure! 🏔️

View full itinerary: {url}

#ExploreBajhang #Itinerary #TravelPlanning #NepalTrekking #AdventureTravel""",
        
        'twitter': """🗺️ NEW: {title} - {duration} day itinerary!

{overview}

🎒 {difficulty} | 🗺️ {region} | 💰 {price_estimate}

Full plan: {url}

#ExploreBajhang #TravelPlanning #NepalTrekking""",
        
        'instagram': """🗺️ NEW ITINERARY: {title} 🗺️

{overview}

🎒 {difficulty} • {duration} Days
🗺️ {region}
💰 {price_estimate}
🗓️ Best: {best_season}

Full itinerary in bio! 🔗

#ExploreBajhang #Itinerary #TravelPlanning #NepalTrekking #AdventureTravel #Wanderlust""",
    },
    
    'blog_post_announcement': {
        'facebook': """📖 NEW BLOG POST: {title}

{short_description}

✍️ By: {author}
📅 Published: {date}
🏷️ Category: {category}
⏱️ Read time: {reading_time} min

Read the full story: {url}

#ExploreBajhang #TravelBlog #NepalTravel #TravelStories""",
        
        'twitter': """📖 NEW POST: {title}

{short_description}

By {author} | {category} | {reading_time} min read

Read: {url}

#ExploreBajhang #TravelBlog #NepalTravel""",
        
        'linkedin': """📖 New blog post published: {title}

{short_description}

✍️ Author: {author}
📅 {date} | 🏷️ {category} | ⏱️ {reading_time} min read

Read the full article: {url}

#ExploreBajhang #TravelContent #NepalTourism #ContentMarketing""",
    },
    
    'hidden_gem_announcement': {
        'facebook': """💎 HIDDEN GEM DISCOVERED: {name} 💎

{short_description}

📍 {district}, {municipality}
🏔️ Type: {gem_type}
🎒 Difficulty: {difficulty}
📏 Altitude: {altitude}m
🗓️ Best time: {best_time}

This off-the-beaten-path treasure is waiting for you! 🗝️

Discover more: {url}

#ExploreBajhang #HiddenGems #OffTheBeatenPath #FarWestNepal #NepalTravel""",
        
        'twitter': """💎 HIDDEN GEM: {name} in {district}!

{short_description}

🏔️ {gem_type} | 🎒 {difficulty} | 📏 {altitude}m

Discover: {url}

#ExploreBajhang #HiddenGems #FarWestNepal""",
        
        'instagram': """💎 HIDDEN GEM: {name} 💎

{short_description}

📍 {district}, Far West Nepal
🏔️ {gem_type} | 🎒 {difficulty}
📏 {altitude}m altitude
🗓️ Best: {best_time}

Full guide in bio! 🔗

#ExploreBajhang #HiddenGems #OffTheBeatenPath #FarWestNepal #NepalTravel #Wanderlust #SecretPlaces""",
    },
}


def render_content_template(template_name, context):
    """Render a content template with context."""
    template = CONTENT_TEMPLATES.get(template_name, {})
    if not template:
        return {}
    
    rendered = {}
    for platform, template_str in template.items():
        try:
            rendered[platform] = template_str.format(**context)
        except KeyError as e:
            rendered[platform] = f"Missing context variable: {e}"
    return rendered


# ─── Social Media Scheduling ───

class SocialPostScheduler:
    """Schedule and manage social media posts."""
    
    def __init__(self):
        self.scheduled_posts = []
    
    def schedule_post(self, platform, content, publish_at, media_urls=None, tags=None):
        """Schedule a post for later publishing."""
        post = {
            'id': hashlib.md5(f"{platform}{content}{publish_at}".encode()).hexdigest()[:8],
            'platform': platform,
            'content': content,
            'publish_at': publish_at,
            'media_urls': media_urls or [],
            'tags': tags or [],
            'status': 'scheduled',
            'created_at': timezone.now(),
        }
        self.scheduled_posts.append(post)
        return post
    
    def get_pending_posts(self, before=None):
        """Get posts ready to publish."""
        now = timezone.now()
        if before:
            before = min(now, before)
        else:
            before = now
        return [p for p in self.scheduled_posts if p['status'] == 'scheduled' and p['publish_at'] <= before]
    
    def mark_published(self, post_id):
        """Mark a post as published."""
        for post in self.scheduled_posts:
            if post['id'] == post_id:
                post['status'] = 'published'
                post['published_at'] = timezone.now()
                return True
        return False


# ─── Content Repurposing ───

def repurpose_content(source_content, target_platforms):
    """Repurpose content for multiple platforms."""
    repurposed = {}
    
    for platform in target_platforms:
        if platform == 'twitter':
            repurposed[platform] = _adapt_for_twitter(source_content)
        elif platform == 'instagram':
            repurposed[platform] = _adapt_for_instagram(source_content)
        elif platform == 'linkedin':
            repurposed[platform] = _adapt_for_linkedin(source_content)
        elif platform == 'facebook':
            repurposed[platform] = _adapt_for_facebook(source_content)
        elif platform == 'instagram_story':
            repurposed[platform] = _adapt_for_instagram_story(source_content)
        elif platform == 'youtube_short':
            repurposed[platform] = _adapt_for_youtube_short(source_content)
        elif platform == 'tiktok':
            repurposed[platform] = _adapt_for_tiktok(source_content)
    
    return repurposed


def _adapt_for_twitter(content):
    """Adapt content for Twitter/X (280 chars)."""
    text = content.get('text', '')
    hashtags = content.get('hashtags', [])
    url = content.get('url', '')
    
    # Build tweet
    parts = []
    if text:
        parts.append(text[:200])  # Leave room for hashtags and URL
    if url:
        parts.append(url)
    if hashtags:
        tag_str = ' '.join([f'#{h}' for h in hashtags[:3]])
        parts.append(tag_str)
    
    tweet = ' '.join(parts)
    if len(tweet) > 280:
        tweet = tweet[:277] + '...'
    
    return {'text': tweet, 'media': content.get('media', [])}


def _adapt_for_instagram(content):
    """Adapt content for Instagram (visual-first)."""
    return {
        'caption': content.get('text', '')[:2200],
        'hashtags': content.get('hashtags', [])[:30],
        'media': content.get('media', []),
        'location': content.get('location', ''),
    }


def _adapt_for_linkedin(content):
    """Adapt content for LinkedIn (professional tone)."""
    text = content.get('text', '')
    return {
        'text': f"{text}\n\n#ExploreBajhang #FarWestNepal #TravelIndustry #Tourism",
        'media': content.get('media', []),
    }


def _adapt_for_facebook(content):
    """Adapt content for Facebook."""
    text = content.get('text', '')
    return {
        'text': text,
        'media': content.get('media', []),
        'link': content.get('url', ''),
    }


def _adapt_for_instagram_story(content):
    """Adapt for Instagram Story format."""
    return {
        'background_media': content.get('media', [{}])[0] if content.get('media') else None,
        'text_overlay': content.get('text', '')[:100],
        'cta': 'Swipe up for more!',
        'link': content.get('url', ''),
    }


def _adapt_for_youtube_short(content):
    """Adapt for YouTube Shorts."""
    return {
        'title': content.get('title', '')[:100],
        'description': content.get('text', '')[:5000],
        'tags': content.get('hashtags', []),
        'video_idea': f"Quick guide to {content.get('title', 'Far West Nepal')}",
    }


def _adapt_for_tiktok(content):
    """Adapt for TikTok."""
    return {
        'caption': content.get('text', '')[:150],
        'hashtags': content.get('hashtags', [])[:10],
        'video_concept': f"POV: Discovering {content.get('title', 'Hidden Nepal')}",
        'music_suggestion': 'Traditional Nepali folk / Cinematic ambient',
    }


# ─── UGC (User Generated Content) Curation ───

class UGCCurator:
    """Curate and manage user-generated content."""
    
    def __init__(self):
        self.submissions = []
        self.approved = []
    
    def submit_content(self, user, content_type, media_url, caption, location=None, tags=None):
        """Submit UGC for review."""
        submission = {
            'id': hashlib.md5(f"{user.id}{timezone.now()}".encode()).hexdigest()[:8],
            'user_id': user.id,
            'content_type': content_type,  # photo, video, story, review
            'media_url': media_url,
            'caption': caption,
            'location': location,
            'tags': tags or [],
            'status': 'pending',
            'submitted_at': timezone.now(),
        }
        self.submissions.append(submission)
        return submission
    
    def approve_submission(self, submission_id, moderator_notes=None):
        """Approve UGC for publishing."""
        for sub in self.submissions:
            if sub['id'] == submission_id:
                sub['status'] = 'approved'
                sub['approved_at'] = timezone.now()
                sub['moderator_notes'] = moderator_notes
                self.approved.append(sub)
                return True
        return False
    
    def get_approved_for_platform(self, platform, limit=10):
        """Get approved UGC formatted for platform."""
        results = []
        for sub in self.approved[-limit:]:
            adapted = self._adapt_for_platform(sub, platform)
            results.append(adapted)
        return results
    
    def _adapt_for_platform(self, submission, platform):
        if platform == 'instagram':
            return {
                'media_url': submission['media_url'],
                'caption': f"📸 By @{submission['user_id']}: {submission['caption']}\n\n#ExploreBajhang #UGC #FarWestNepal",
                'tags': ['explorebajhang', 'ugc', 'farwestnepal'] + submission['tags'],
            }
        return submission


# ─── Influencer/Partner Collaboration ───

class InfluencerManager:
    """Manage influencer and partner collaborations."""
    
    def __init__(self):
        self.campaigns = []
        self.influencers = []
    
    def add_influencer(self, name, handle, platform, followers, engagement_rate, niche, contact_email, rate_card=None):
        """Add influencer to database."""
        influencer = {
            'id': hashlib.md5(f"{handle}{platform}".encode()).hexdigest()[:8],
            'name': name,
            'handle': handle,
            'platform': platform,
            'followers': followers,
            'engagement_rate': engagement_rate,
            'niche': niche,
            'contact_email': contact_email,
            'rate_card': rate_card or {},
            'status': 'active',
            'added_at': timezone.now(),
        }
        self.influencers.append(influencer)
        return influencer
    
    def create_campaign(self, name, objective, target_platforms, budget, start_date, end_date, deliverables, hashtags):
        """Create influencer campaign."""
        campaign = {
            'id': hashlib.md5(f"{name}{timezone.now()}".encode()).hexdigest()[:8],
            'name': name,
            'objective': objective,
            'target_platforms': target_platforms,
            'budget': budget,
            'start_date': start_date,
            'end_date': end_date,
            'deliverables': deliverables,
            'hashtags': hashtags,
            'status': 'planning',
            'created_at': timezone.now(),
        }
        self.campaigns.append(campaign)
        return campaign
    
    def assign_influencer(self, campaign_id, influencer_id, agreed_rate, deliverables):
        """Assign influencer to campaign."""
        for campaign in self.campaigns:
            if campaign['id'] == campaign_id:
                if 'influencers' not in campaign:
                    campaign['influencers'] = []
                campaign['influencers'].append({
                    'influencer_id': influencer_id,
                    'agreed_rate': agreed_rate,
                    'deliverables': deliverables,
                    'status': 'contracted',
                    'contracted_at': timezone.now(),
                })
                return True
        return False
    
    def track_deliverable(self, campaign_id, influencer_id, deliverable_type, url, metrics=None):
        """Track influencer deliverable."""
        for campaign in self.campaigns:
            if campaign['id'] == campaign_id:
                for inf in campaign.get('influencers', []):
                    if inf['influencer_id'] == influencer_id:
                        if 'deliverables_completed' not in inf:
                            inf['deliverables_completed'] = []
                        inf['deliverables_completed'].append({
                            'type': deliverable_type,
                            'url': url,
                            'metrics': metrics or {},
                            'submitted_at': timezone.now(),
                        })
                        return True
        return False


# ─── Hashtag Strategy ───

HASHTAG_SETS = {
    'brand': ['#ExploreBajhang', '#ExploreFarWestNepal', '#VisitNepal'],
    'destination': ['#HiddenGems', '#OffTheBeatenPath', '#SecretPlaces', '#UndiscoveredNepal'],
    'trekking': ['#NepalTrekking', '#HimalayaTrekking', '#TrekkingNepal', '#MountainTrekking'],
    'culture': ['#NepalCulture', '#FarWestCulture', '#TharuCulture', '#BajhangCulture', '#FestivalsOfNepal'],
    'adventure': ['#AdventureTravel', '#AdventureNepal', '#ExtremeTravel', '#WildNepal'],
    'photography': ['#NepalPhotography', '#HimalayaPhotography', '#TravelPhotography', '#NaturePhotography'],
    'sustainable': ['#SustainableTravel', '#ResponsibleTourism', '#EcoTourism', '#CommunityTourism'],
    'seasonal': {
        'spring': ['#SpringInNepal', '#RhododendronBloom', '#MarchAprilTravel'],
        'autumn': ['#AutumnInNepal', '#ClearSkies', '#OctoberNovemberTravel'],
        'winter': ['#WinterInNepal', '#SnowyMountains', '#WinterTrekking'],
        'monsoon': ['#MonsoonMagic', '#GreenNepal', '#RainsInHimalaya'],
    },
    'regional': {
        'bajhang': ['#Bajhang', '#BajhangDistrict', '#Chainpur'],
        'saipal': ['#Saipal', '#SaipalHimal', '#SaipalTrek'],
        'api': ['#ApiHimal', '#ApiBaseCamp', '#ApiTrek'],
        'khaptad': ['#Khaptad', '#KhaptadNationalPark', '#KhaptadTrek'],
        'ramaroshan': ['#Ramaroshan', '#RamaroshanLakes', '#12Lakes'],
        'badimalika': ['#Badimalika', '#BadimalikaTemple'],
        'tharu': ['#TharuCulture', '#TharuVillage', '#TharuHomestay'],
    },
}


def get_hashtags_for_content(content_type, region=None, season=None, count=15):
    """Get optimized hashtag set for content."""
    tags = []
    
    # Always include brand tags
    tags.extend(HASHTAG_SETS['brand'])
    
    # Add type-specific tags
    if content_type in HASHTAG_SETS:
        tags.extend(HASHTAG_SETS[content_type])
    
    # Add regional tags
    if region and region in HASHTAG_SETS['regional']:
        tags.extend(HASHTAG_SETS['regional'][region])
    
    # Add seasonal tags
    if season and season in HASHTAG_SETS['seasonal']:
        tags.extend(HASHTAG_SETS['seasonal'][season])
    
    # Remove duplicates and limit
    unique_tags = list(dict.fromkeys(tags))
    return unique_tags[:count]


def generate_hashtag_string(tags, separator=' '):
    """Convert hashtag list to string."""
    return separator.join([f'#{tag.lstrip("#")}' for tag in tags])


# ─── Social Media Analytics ───

def calculate_engagement_rate(likes, comments, shares, saves, impressions):
    """Calculate engagement rate."""
    if impressions == 0:
        return 0
    total_engagements = likes + comments + shares + saves
    return round((total_engagements / impressions) * 100, 2)


def calculate_virality_score(shares, views, time_hours):
    """Calculate virality score."""
    if views == 0 or time_hours == 0:
        return 0
    return round((shares / views) * (1000 / time_hours), 4)


def calculate_best_posting_time(analytics_data):
    """Analyze best posting times from analytics."""
    # This would analyze historical data
    # Returning general best times for Nepal/Travel niche
    return {
        'best_days': ['Tuesday', 'Wednesday', 'Thursday', 'Saturday'],
        'best_times_utc': ['02:00', '06:00', '10:00', '14:00'],  # Morning/evening in Nepal
        'timezone': 'Asia/Kathmandu',
    }


# ─── Social Webhook Handlers ───

def verify_facebook_signature(payload, signature, app_secret):
    """Verify Facebook webhook signature."""
    expected = hmac.new(
        app_secret.encode(),
        payload.encode(),
        hashlib.sha256
    ).hexdigest()
    return hmac.compare_digest(signature, expected)


def verify_twitter_signature(payload, signature, consumer_secret):
    """Verify Twitter webhook signature."""
    expected = hmac.new(
        consumer_secret.encode(),
        payload.encode(),
        hashlib.sha256
    ).hexdigest()
    return hmac.compare_digest(signature, expected)


def process_facebook_webhook(payload):
    """Process Facebook webhook events."""
    events = []
    for entry in payload.get('entry', []):
        for change in entry.get('changes', []):
            if change.get('field') == 'feed':
                value = change.get('value', {})
                events.append({
                    'type': 'post_published' if value.get('post_id') else 'unknown',
                    'post_id': value.get('post_id'),
                    'message': value.get('message'),
                    'created_time': value.get('created_time'),
                })
    return events


# ─── Social Share Widget for Templates ───

def render_social_share_widget(obj, request=None, style='inline', size='sm'):
    """Render complete social share widget."""
    urls = generate_share_urls(obj, request)
    
    widget_html = f'''
    <div class="social-share-widget social-share-{style}" data-url="{urls['copy_link']}">
        <div class="share-header">
            <span class="share-label">Share this:</span>
        </div>
        <div class="share-buttons d-flex flex-wrap gap-2">
            <a href="{urls['facebook']}" target="_blank" rel="noopener" class="btn btn-{size} btn-outline-primary" aria-label="Facebook"><i class="fab fa-facebook-f"></i></a>
            <a href="{urls['twitter']}" target="_blank" rel="noopener" class="btn btn-{size} btn-outline-info" aria-label="Twitter"><i class="fab fa-twitter"></i></a>
            <a href="{urls['whatsapp']}" target="_blank" rel="noopener" class="btn btn-success btn-{size}" aria-label="WhatsApp"><i class="fab fa-whatsapp"></i></a>
            <a href="{urls['linkedin']}" target="_blank" rel="noopener" class="btn btn-primary btn-{size}" aria-label="LinkedIn"><i class="fab fa-linkedin-in"></i></a>
            <a href="{urls['telegram']}" target="_blank" rel="noopener" class="btn btn-info btn-{size}" aria-label="Telegram"><i class="fab fa-telegram"></i></a>
            <button class="btn btn-outline-secondary" onclick="copyToClipboard('{urls['copy_link']}')" aria-label="Copy link"><i class="fas fa-link"></i></a>
            <button class="btn btn-dark d-md-none" onclick="nativeShare()" aria-label="Native share"><i class="fas fa-share-alt"></i></button>
        </div>
        <script>
        function copyToClipboard(text) {{
            navigator.clipboard.writeText(text).then(() => alert('Link copied!'));
        }}
        function nativeShare() {{
            if (navigator.share) {{
                navigator.share({{
                    title: '{obj.title if hasattr(obj, 'title') else obj.name if hasattr(obj, 'name') else 'Explore Bajhang'}',
                    text: '{Truncator(strip_tags(obj.short_description if hasattr(obj, 'short_description') else obj.description)).chars(100)}',
                    url: window.location.href
                }});
            }}
        }}
        </script>
    """
    
    from django.utils.safestring import mark_safe
    return mark_safe(f'''
    <div class="social-share-widget">
        <div class="d-flex flex-wrap gap-2">
            <a href="{urls['facebook']}" target="_blank" class="btn btn-{size} btn-outline-primary" title="Facebook"><i class="fab fa-facebook-f"></i></a>
            <a href="{urls['twitter']}" target="_blank" class="btn btn-{size} btn-outline-info" title="Twitter"><i class="fab fa-twitter"></i></a>
            <a href="{urls['whatsapp']}" target="_blank" class="btn btn-success btn-{size}" title="WhatsApp"><i class="fab fa-whatsapp"></i></a>
            <a href="{urls['linkedin']}" target="_blank" class="btn btn-primary btn-{size}" title="LinkedIn"><i class="fab fa-linkedin-in"></i></a>
            <a href="{urls['telegram']}" target="_blank" class="btn btn-info btn-{size}" title="Telegram"><i class="fab fa-telegram"></i></a>
            <button class="btn btn-outline-secondary" onclick="copyToClipboard('{urls['copy_link']}')"><i class="fas fa-link"></i></a>
            <button class="btn btn-dark d-md-none" onclick="if(navigator.share)navigator.share({{title:'{obj.title if hasattr(obj, 'title') else ''}',text:'{Truncator(strip_tags(obj.short_description if hasattr(obj, 'short_description') else obj.description)).chars(100)}',url:location.href}})"><i class="fas fa-share-alt"></i></button>
        </div>
    ''')