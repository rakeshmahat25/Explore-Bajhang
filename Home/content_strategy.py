"""
Content Strategy & Editorial Calendar - Phase 6
Content planning, SEO keyword mapping, editorial workflow, content repurposing
"""
import json
import csv
from datetime import timedelta
from django.utils import timezone
from django.db import models
from django.conf import settings
from django.urls import reverse
from django.utils.text import slugify
from django.utils.text import Truncator


# ─── Content Pillars & Keyword Clusters ───

CONTENT_PILLARS = {
    'hidden_gems': {
        'name': 'Hidden Gems of Far West Nepal',
        'description': 'Off-the-beaten-path destinations, secret lakes, remote villages, undiscovered treasures',
        'target_keywords': [
            'hidden gems nepal', 'off the beaten path nepal', 'secret places far west nepal',
            'undiscovered places bajhang', 'remote villages nepal', 'secret lakes nepal',
            'hidden treasures nepal', 'unexplored places nepal'
        ],
        'content_types': ['destination_guide', 'photo_essay', 'video', 'itinerary', 'map'],
        'priority': 'high',
        'target_audience': 'adventure travelers, photographers, off-beat explorers',
        'monetization': ['affiliate_guides', 'accommodation_booking', 'permit_services'],
    },
    
    'trekking_adventures': {
        'name': 'Trekking & Adventure in Far West Nepal',
        'description': 'Multi-day treks, peak climbing, high-altitude adventures in Saipal, Api, Khaptad regions',
        'target_keywords': [
            'saipal himal trek', 'api base camp trek', 'khaptad national park trek',
            'ramaroshan lakes trek', 'far west nepal trekking', 'high altitude trek nepal',
            'saipal himal 7031m', 'api himal 7132m', 'badimalika trek', 'khaptad trek'
        ],
        'content_types': ['itinerary', 'trek_guide', 'packing_list', 'acclimatization_guide', 'permit_guide', 'video'],
        'priority': 'high',
        'target_audience': 'trekkers, adventure seekers, mountaineers',
        'monetization': ['guide_booking', 'permit_services', 'gear_affiliate', 'insurance_affiliate'],
    },
    
    'culture_heritage': {
        'name': 'Culture & Heritage of Far West Nepal',
        'description': 'Tharu culture, Thakuri kingdoms, festivals, traditions, temples, local communities',
        'target_keywords': [
            'tharu culture nepal', 'thakuri kingdom history', 'far west nepal festivals',
            'bajhang culture', 'baise rajya kingdoms', 'nepal tribal culture',
            'surma sarovar pilgrimage', 'khaptad baba', 'tharu homestay', 'deuda dance'
        ],
        'content_types': ['culture_guide', 'festival_calendar', 'community_profile', 'photo_essay', 'interview', 'video'],
        'priority': 'high',
        'target_audience': 'cultural travelers, anthropology enthusiasts, pilgrimage tourists',
        'monetization': ['homestay_booking', 'cultural_tour_booking', 'craft_affiliate'],
    },
    
    'practical_travel': {
        'name': 'Practical Travel Guide to Far West Nepal',
        'description': 'How to reach, where to stay, permits, weather, budget, safety, transport',
        'target_keywords': [
            'how to reach bajhang', 'far west nepal travel guide', 'nepal travel permits',
            'bajhang hotels', 'dharchula to bajhang', 'best time visit far west nepal',
            'bajhang weather', 'far west nepal budget travel', 'nepal trekking permits'
        ],
        'content_types': ['travel_guide', 'faq', 'budget_calculator', 'packing_list', 'transport_guide', 'safety_guide'],
        'priority': 'medium',
        'target_audience': 'first-time visitors, budget travelers, solo travelers',
        'monetization': ['hotel_booking', 'transport_booking', 'insurance_affiliate', 'permit_services'],
    },
    
    'wildlife_nature': {
        'name': 'Wildlife & Nature of Far West Nepal',
        'description': 'National parks, wildlife spotting, birdwatching, flora/fauna, conservation',
        'target_keywords': [
            'khaptad national park wildlife', 'birdwatching far west nepal', 'red panda nepal',
            'himalayan monal', 'musk deer nepal', 'khaptad national park animals',
            'far west nepal birds', 'wildlife photography nepal'
        ],
        'content_types': ['wildlife_guide', 'birding_guide', 'park_guide', 'photo_gallery', 'conservation_story'],
        'priority': 'medium',
        'target_audience': 'wildlife enthusiasts, birders, nature photographers, conservationists',
        'monetization': ['guide_booking', 'park_permits', 'photography_tour', 'camera_gear_affiliate'],
    },
    
    'spiritual_pilgrimage': {
        'name': 'Spiritual Journeys & Pilgrimage',
        'description': 'Sacred sites, temples, meditation retreats, spiritual practices in Far West Nepal',
        'target_keywords': [
            'badimalika temple', 'surma sarovar pilgrimage', 'khaptad baba ashram',
            'malika arjun temple', 'nateshwori temple', 'spiritual tourism nepal',
            'pilgrimage sites far west nepal', 'meditation retreat nepal'
        ],
        'content_types': ['pilgrimage_guide', 'temple_guide', 'retreat_guide', 'spiritual_story', 'interview'],
        'priority': 'medium',
        'target_audience': 'pilgrims, spiritual seekers, yoga/meditation practitioners',
        'monetization': ['retreat_booking', 'guide_booking', 'donation_platform'],
    },
}


# ─── Keyword Research & Mapping ───

KEYWORD_DATABASE = {
    # High volume, high competition
    'saipal himal trek': {'volume': 1300, 'difficulty': 45, 'intent': 'informational', 'pillar': 'trekking_adventures'},
    'api base camp trek': {'volume': 900, 'difficulty': 42, 'intent': 'informational', 'pillar': 'trekking_adventures'},
    'khaptad national park': {'volume': 2400, 'difficulty': 38, 'intent': 'informational', 'pillar': 'wildlife_nature'},
    'bajhang district': {'volume': 1600, 'difficulty': 30, 'intent': 'informational', 'pillar': 'practical_travel'},
    'far west nepal': {'volume': 2900, 'difficulty': 35, 'intent': 'informational', 'pillar': 'practical_travel'},
    'hidden gems nepal': {'volume': 800, 'difficulty': 28, 'intent': 'informational', 'pillar': 'hidden_gems'},
    'tharu culture': {'volume': 1200, 'difficulty': 32, 'intent': 'informational', 'pillar': 'culture_heritage'},
    'badimalika temple': {'volume': 900, 'difficulty': 25, 'intent': 'informational', 'pillar': 'spiritual_pilgrimage'},
    'surma sarovar': {'volume': 600, 'difficulty': 22, 'intent': 'informational', 'pillar': 'hidden_gems'},
    'ramaroshan lakes': {'volume': 700, 'difficulty': 24, 'intent': 'informational', 'pillar': 'hidden_gems'},
    'khaptad baba': {'volume': 500, 'difficulty': 20, 'intent': 'informational', 'pillar': 'culture_heritage'},
    'deuda dance': {'volume': 400, 'difficulty': 18, 'intent': 'informational', 'pillar': 'culture_heritage'},
    
    # Long-tail, low competition
    'how to reach saipal base camp': {'volume': 150, 'difficulty': 15, 'intent': 'informational', 'pillar': 'trekking_adventures'},
    'best time to visit khaptad national park': {'volume': 200, 'difficulty': 12, 'intent': 'informational', 'pillar': 'wildlife_nature'},
    'saipal himal trek difficulty': {'volume': 100, 'difficulty': 10, 'intent': 'informational', 'pillar': 'trekking_adventures'},
    'api base camp trek cost': {'volume': 120, 'difficulty': 14, 'intent': 'commercial', 'pillar': 'trekking_adventures'},
    'tharu homestay far west nepal': {'volume': 180, 'difficulty': 16, 'intent': 'commercial', 'pillar': 'culture_heritage'},
    'bajhang to chainpur bus': {'volume': 100, 'difficulty': 10, 'intent': 'informational', 'pillar': 'practical_travel'},
    'far west nepal travel permits': {'volume': 200, 'difficulty': 18, 'intent': 'informational', 'pillar': 'practical_travel'},
    'birdwatching in khaptad national park': {'volume': 150, 'difficulty': 15, 'intent': 'informational', 'pillar': 'wildlife_nature'},
    'saipal himal 7031m trek itinerary': {'volume': 100, 'difficulty': 12, 'intent': 'informational', 'pillar': 'trekking_adventures'},
    'badimalika temple trek guide': {'volume': 120, 'difficulty': 14, 'intent': 'informational', 'pillar': 'spiritual_pilgrimage'},
}


def get_keywords_for_pillar(pillar):
    """Get all keywords for a content pillar."""
    return {k: v for k, v in KEYWORD_DATABASE.items() if v['pillar'] == pillar}


def get_content_gaps(pillar, existing_content):
    """Identify content gaps for a pillar."""
    pillar_keywords = get_keywords_for_pillar(pillar)
    covered_keywords = set()
    
    for content in existing_content:
        # Extract keywords from existing content
        # This would analyze content titles/descriptions
        pass
    
    gaps = []
    for kw, data in pillar_keywords.items():
        if kw not in covered_keywords:
            gaps.append({'keyword': kw, **data})
    
    # Sort by opportunity score (volume / difficulty)
    gaps.sort(key=lambda x: x['volume'] / max(x['difficulty'], 1), reverse=True)
    return gaps


def get_seasonal_keywords(month):
    """Get keywords relevant for a specific month."""
    seasonal_map = {
        1: ['maghi festival', 'tharu new year', 'winter trek nepal'],
        2: ['spring trek nepal', 'rhododendron bloom nepal', 'basanta panchami'],
        3: ['holi nepal', 'spring trekking', 'rhododendron trek'],
        4: ['nepali new year', 'spring trekking peak', 'birdwatching nepal'],
        5: ['pre-monsoon trek', 'wildflower nepal', 'pre-monsoon photography'],
        6: ['monsoon trek nepal', 'green nepal', 'waterfall photography'],
        7: ['monsoon photography', 'green landscapes', 'fewer tourists nepal'],
        8: ['saune sankranti', 'monsoon festivals', 'surma sarovar pilgrimage'],
        9: ['post-monsoon trek', 'clear skies nepal', 'autumn trek nepal'],
        10: ['dashain festival', 'autumn trekking peak', 'best time visit nepal'],
        11: ['tihar festival', 'autumn photography', 'trekking season nepal'],
        12: ['winter trek nepal', 'clear mountain views', 'christmas trek nepal'],
    }
    return seasonal_map.get(month, [])


# ─── Editorial Calendar ───

class EditorialCalendar:
    """Manage editorial calendar and content scheduling."""
    
    def __init__(self):
        self.entries = []
    
    def add_entry(self, entry):
        """Add content entry to calendar."""
        entry['id'] = entry.get('id', uuid.uuid4().hex[:8])
        entry['created_at'] = timezone.now()
        entry['status'] = entry.get('status', 'ideation')
        self.entries.append(entry)
        return entry
    
    def get_entries_for_period(self, start_date, end_date):
        """Get entries for date range."""
        return [e for e in self.entries 
                if start_date <= e.get('publish_date', timezone.now()) <= end_date]
    
    def get_upcoming_deadlines(self, days=7):
        """Get upcoming content deadlines."""
        now = timezone.now()
        cutoff = now + timedelta(days=days)
        return [e for e in self.entries 
                if e.get('deadline') and now <= e['deadline'] <= cutoff 
                and e['status'] != 'published']
    
    def get_content_pipeline(self):
        """Get content pipeline by status."""
        pipeline = {
            'ideation': [],
            'research': [],
            'writing': [],
            'editing': [],
            'scheduled': [],
            'published': [],
        }
        for entry in self.entries:
            pipeline[entry.get('status', 'ideation')].append(entry)
        return pipeline
    
    def export_to_csv(self, filepath):
        """Export calendar to CSV."""
        fieldnames = ['id', 'title', 'pillar', 'content_type', 'keywords', 'author', 
                     'deadline', 'publish_date', 'status', 'word_count', 'notes']
        
        with open(filepath, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for entry in self.entries:
                row = {k: entry.get(k, '') for k in fieldnames}
                writer.writerow(row)
    
    def import_from_csv(self, filepath):
        """Import calendar from CSV."""
        with open(filepath, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                self.add_entry(row)


# ─── Content Templates ───

CONTENT_TEMPLATES = {
    'destination_guide': {
        'title_template': '{destination_name} Complete Travel Guide 2025',
        'meta_title': '{destination_name} Travel Guide | Explore Bajhang',
        'meta_description': 'Discover {destination_name} in {location} - complete travel guide with best time to visit, things to do, how to reach, where to stay, and insider tips.',
        'structure': [
            {'section': 'intro', 'heading': 'Why Visit {destination_name}?', 'min_words': 150},
            {'section': 'quick_facts', 'heading': 'Quick Facts', 'format': 'table'},
            {'section': 'best_time', 'heading': 'Best Time to Visit', 'min_words': 200},
            {'section': 'how_to_reach', 'heading': 'How to Reach {destination_name}', 'min_words': 300},
            {'section': 'things_to_do', 'heading': 'Top Things to Do in {destination_name}', 'min_words': 400, 'items': 5},
            {'section': 'where_to_stay', 'heading': 'Where to Stay', 'min_words': 200},
            {'section': 'where_to_eat', 'heading': 'Local Food & Where to Eat', 'min_words': 200},
            {'section': 'itinerary', 'heading': 'Suggested Itinerary', 'format': 'day_by_day'},
            {'section': 'tips', 'heading': 'Travel Tips & Essentials', 'min_words': 200},
            {'section': 'faq', 'heading': 'FAQs', 'format': 'qa_pairs', 'min_pairs': 5},
        ],
        'schema': 'TouristAttraction',
        'target_word_count': 2500,
        'images_needed': 8,
        'seo_checklist': ['meta_title', 'meta_description', 'h1', 'h2s', 'alt_texts', 'internal_links', 'external_links', 'schema_markup'],
    },
    
    'trek_guide': {
        'title_template': '{trek_name} Trek Complete Guide 2025',
        'meta_title': '{trek_name} Trek Guide | Difficulty, Itinerary, Cost & Tips',
        'meta_description': 'Complete {trek_name} trek guide with day-by-day itinerary, difficulty, cost, best time, packing list, permits, and acclimatization tips.',
        'structure': [
            {'section': 'overview', 'heading': 'Trek Overview', 'min_words': 200},
            {'section': 'quick_facts', 'heading': 'Quick Facts', 'format': 'table'},
            {'section': 'difficulty', 'heading': 'Trek Difficulty & Fitness Required', 'min_words': 200},
            {'section': 'best_time', 'heading': 'Best Time to Trek', 'min_words': 150},
            {'section': 'permits', 'heading': 'Permits & Documentation', 'min_words': 200},
            {'section': 'itinerary', 'heading': 'Day-by-Day Itinerary', 'format': 'day_by_day', 'days': 7},
            {'section': 'acclimatization', 'heading': 'Acclimatization & Altitude Sickness', 'min_words': 300},
            {'section': 'packing', 'heading': 'Essential Packing List', 'format': 'checklist'},
            {'section': 'cost', 'heading': 'Trek Cost Breakdown', 'format': 'cost_table'},
            {'section': 'getting_there', 'heading': 'How to Reach Trailhead', 'min_words': 200},
            {'section': 'accommodation', 'heading': 'Teahouses & Camping', 'min_words': 200},
            {'section': 'food', 'heading': 'Food & Water on the Trek', 'min_words': 150},
            {'section': 'tips', 'heading': 'Pro Tips for Success', 'min_words': 200},
            {'section': 'faq', 'heading': 'Frequently Asked Questions', 'format': 'qa_pairs', 'min_pairs': 8},
        ],
        'schema': 'TouristTrip',
        'target_word_count': 3500,
        'images_needed': 12,
        'seo_checklist': ['meta_title', 'meta_description', 'h1', 'h2s', 'alt_texts', 'internal_links', 'schema_markup', 'table_of_contents'],
    },
    
    'itinerary': {
        'title_template': '{days} Days {region} Itinerary: {title}',
        'meta_title': '{days} Days {region} Itinerary | Explore Bajhang',
        'meta_description': 'Perfect {days}-day {region} itinerary covering {highlights}. Includes day-by-day plan, costs, accommodation, transport, and tips.',
        'structure': [
            {'section': 'overview', 'heading': 'Trip Overview', 'min_words': 150},
            {'section': 'quick_facts', 'heading': 'Trip at a Glance', 'format': 'summary_box'},
            {'section': 'day_by_day', 'heading': 'Day-by-Day Itinerary', 'format': 'detailed_days'},
            {'section': 'cost', 'heading': 'Budget Breakdown', 'format': 'cost_table'},
            {'section': 'accommodation', 'heading': 'Where You\'ll Stay', 'min_words': 150},
            {'section': 'transport', 'heading': 'Getting There & Around', 'min_words': 150},
            {'section': 'packing', 'heading': 'What to Pack', 'format': 'checklist'},
            {'section': 'tips', 'heading': 'Insider Tips', 'min_words': 200},
        ],
        'schema': 'TouristTrip',
        'target_word_count': 2000,
        'images_needed': 8,
    },
    
    'festival_guide': {
        'title_template': '{festival_name} Festival 2025: Complete Guide',
        'meta_title': '{festival_name} Festival {year} | Dates, Location, Rituals & Tips',
        'meta_description': 'Complete guide to {festival_name} festival in {location} - dates, rituals, significance, how to participate, travel tips, and accommodation.',
        'structure': [
            {'section': 'overview', 'heading': 'Festival Overview', 'min_words': 200},
            {'section': 'significance', 'heading': 'Cultural & Religious Significance', 'min_words': 300},
            {'section': 'dates', 'heading': '2025 Dates & Schedule', 'format': 'schedule'},
            {'section': 'rituals', 'heading': 'Key Rituals & Traditions', 'min_words': 300},
            {'section': 'location', 'heading': 'Where It Takes Place', 'min_words': 150},
            {'section': 'participation', 'heading': 'How to Participate', 'min_words': 200},
            {'section': 'travel', 'heading': 'How to Get There', 'min_words': 200},
            {'section': 'accommodation', 'heading': 'Where to Stay', 'min_words': 150},
            {'section': 'tips', 'heading': 'Visitor Tips & Etiquette', 'min_words': 200},
            {'section': 'nearby', 'heading': 'Nearby Attractions', 'min_words': 150},
        ],
        'schema': 'Festival',
        'target_word_count': 2000,
        'images_needed': 8,
    },
    
    'culture_guide': {
        'title_template': '{culture_name} Culture & Traditions: Complete Guide',
        'meta_title': '{culture_name} Culture & Traditions | Far West Nepal',
        'meta_description': 'Deep dive into {culture_name} culture - traditions, festivals, clothing, food, language, and how to experience it authentically in Far West Nepal.',
        'structure': [
            {'section': 'intro', 'heading': 'Introduction to {culture_name}', 'min_words': 200},
            {'section': 'history', 'heading': 'History & Origins', 'min_words': 300},
            {'section': 'traditions', 'heading': 'Key Traditions & Customs', 'min_words': 400},
            {'section': 'festivals', 'heading': 'Major Festivals & Celebrations', 'min_words': 300},
            {'section': 'clothing', 'heading': 'Traditional Clothing & Jewelry', 'min_words': 200},
            {'section': 'food', 'heading': 'Traditional Food & Drinks', 'min_words': 200},
            {'section': 'language', 'heading': 'Language & Common Phrases', 'format': 'phrase_table'},
            {'section': 'arts', 'heading': 'Music, Dance & Arts', 'min_words': 200},
            {'section': 'experience', 'heading': 'How to Experience {culture_name} Culture', 'min_words': 300},
            {'section': 'homestay', 'heading': 'Authentic Homestay Experiences', 'min_words': 200},
            {'section': 'etiquette', 'heading': 'Cultural Etiquette & Respect', 'min_words': 200},
        ],
        'schema': 'Article',
        'target_word_count': 3000,
        'images_needed': 10,
    },
    
    'blog_post': {
        'title_template': '{title}',
        'meta_title': '{title} | Explore Bajhang Blog',
        'meta_description': '{excerpt}',
        'structure': [
            {'section': 'hook', 'heading': '', 'min_words': 100},
            {'section': 'body', 'heading': '', 'min_words': 1500, 'subsections': 3},
            {'section': 'conclusion', 'heading': 'Final Thoughts', 'min_words': 100},
            {'section': 'cta', 'heading': '', 'format': 'call_to_action'},
        ],
        'schema': 'BlogPosting',
        'target_word_count': 1800,
        'images_needed': 5,
    },
    
    'photo_essay': {
        'title_template': '{title}: A Photo Essay',
        'meta_title': '{title} | Photo Essay | Explore Bajhang',
        'meta_description': 'Visual journey through {title} - stunning photography capturing the essence of Far West Nepal.',
        'structure': [
            {'section': 'intro', 'heading': '', 'min_words': 150},
            {'section': 'photos', 'heading': '', 'format': 'photo_grid', 'count': 15},
            {'section': 'conclusion', 'heading': 'Reflections', 'min_words': 100},
        ],
        'schema': 'ImageGallery',
        'target_word_count': 500,
        'images_needed': 15,
    },
    
    'video_script': {
        'title_template': '{title} - Video Script',
        'structure': [
            {'section': 'hook', 'duration': '0-5s', 'content': 'Visual hook + title card'},
            {'section': 'intro', 'duration': '5-15s', 'content': 'Location intro + what viewer will learn'},
            {'section': 'body_1', 'duration': '15-45s', 'content': 'Main content segment 1'},
            {'section': 'body_2', 'duration': '45-75s', 'content': 'Main content segment 2'},
            {'section': 'body_3', 'duration': '75-105s', 'content': 'Main content segment 3'},
            {'section': 'tips', 'duration': '105-120s', 'content': 'Pro tips / insider knowledge'},
            {'section': 'cta', 'duration': '120-130s', 'content': 'Subscribe + link in description + next video tease'},
        ],
        'target_duration': '2-3 minutes',
        'target_word_count': 250,  # spoken words
    },
}


# ─── Content Production Workflow ───

class ContentProductionWorkflow:
    """Manage content production from ideation to publication."""
    
    WORKFLOW_STAGES = [
        ('ideation', 'Ideation', ['keyword_research', 'topic_approval', 'outline_creation']),
        ('research', 'Research', ['keyword_analysis', 'competitor_analysis', 'expert_interviews', 'data_collection']),
        ('writing', 'Writing', ['first_draft', 'self_review', 'fact_checking', 'seo_optimization']),
        ('editing', 'Editing', ['editor_review', 'seo_audit', 'fact_verification', 'style_check', 'legal_review']),
        ('design', 'Design', ['image_selection', 'custom_graphics', 'infographics', 'video_editing', 'thumbnail_creation']),
        ('seo', 'SEO Finalization', ['meta_tags', 'schema_markup', 'internal_linking', 'alt_texts', 'sitemap_update']),
        ('scheduled', 'Scheduled', ['cms_upload', 'social_prep', 'newsletter_prep', 'schedule_publish']),
        ('published', 'Published', ['social_share', 'newsletter_send', 'push_notification', 'analytics_setup']),
        ('promotion', 'Promotion', ['social_media_push', 'email_newsletter', 'partner_share', 'community_share', 'ad_boost']),
        ('analysis', 'Analysis', ['performance_review', 'seo_ranking_check', 'conversion_tracking', 'roi_calculation']),
    ]
    
    def __init__(self):
        self.projects = {}
    
    def create_project(self, content_type, title, pillar, assigned_to, deadline):
        """Create new content project."""
        project = {
            'id': uuid.uuid4().hex[:8],
            'content_type': content_type,
            'title': title,
            'pillar': pillar,
            'assigned_to': assigned_to,
            'deadline': deadline,
            'current_stage': 'ideation',
            'stage_history': [{'stage': 'ideation', 'started_at': timezone.now()}],
            'checklist': self._get_checklist(content_type),
            'word_count': 0,
            'seo_score': 0,
            'created_at': timezone.now(),
            'updated_at': timezone.now(),
        }
        self.projects[project['id']] = project
        return project
    
    def _get_checklist(self, content_type):
        """Get checklist for content type."""
        template = CONTENT_TEMPLATES.get(content_type, {})
        checklist = []
        for section in template.get('structure', []):
            checklist.append({
                'item': f"Write {section['heading'] or section['section']}",
                'section': section['section'],
                'min_words': section.get('min_words', 0),
                'completed': False,
            })
        # Add standard items
        checklist.extend([
            {'item': 'Keyword research completed', 'completed': False},
            {'item': 'Meta title optimized', 'completed': False},
            {'item': 'Meta description optimized', 'completed': False},
            {'item': 'H1 tag optimized', 'completed': False},
            {'item': 'All H2s optimized', 'completed': False},
            {'item': 'Internal links added (3+)', 'completed': False},
            {'item': 'External links added (2+)', 'completed': False,
            {'item': 'Alt texts for all images', 'completed': False},
            {'item': 'Schema markup added', 'completed': False},
            {'item': 'Internal linking strategy applied', 'completed': False},
            {'item': 'Meta description under 160 chars', 'completed': False},
            {'item': 'Title tag under 60 chars', 'completed': False},
            {'item': 'Featured image optimized', 'completed': False},
            {'item': 'Social media preview optimized', 'completed': False},
            {'item': 'Schema markup validated', 'completed': False},
            {'item': 'Internal links use descriptive anchors', 'completed': False},
            {'item': 'Readability score > 60', 'completed': False},
            {'item': 'No keyword stuffing', 'completed': False},
            {'item': 'CTA included', 'completed': False},
        ])
        return checklist
    
    def advance_stage(self, project_id, new_stage):
        """Advance project to next stage."""
        if project_id in self.projects:
            project = self.projects[project_id]
            project['current_stage'] = new_stage
            project['stage_history'].append({
                'stage': new_stage,
                'started_at': timezone.now(),
            })
            project['updated_at'] = timezone.now()
            return True
        return False
    
    def complete_checklist_item(self, project_id, item_index):
        """Mark checklist item as complete."""
        if project_id in self.projects:
            checklist = self.projects[project_id]['checklist']
            if 0 <= item_index < len(checklist):
                checklist[item_index]['completed'] = True
                checklist[item_index]['completed_at'] = timezone.now()
                self._update_progress(project_id)
                return True
        return False
    
    def _update_progress(self, project_id):
        """Update project progress based on checklist."""
        if project_id not in self.projects:
            return
        project = self.projects[project_id]
        checklist = project['checklist']
        total = len(checklist)
        completed = sum(1 for item in checklist if item['completed'])
        project['progress'] = round((completed / total) * 100, 1) if total > 0 else 0
    
    def get_project_status(self, project_id):
        """Get detailed project status."""
        if project_id not in self.projects:
            return None
        project = self.projects[project_id]
        return {
            'id': project['id'],
            'title': project['title'],
            'content_type': project['content_type'],
            'pillar': project['pillar'],
            'stage': project['current_stage'],
            'progress': project.get('progress', 0),
            'deadline': project['deadline'],
            'days_remaining': (project['deadline'] - timezone.now().date()).days if project['deadline'] else None,
            'checklist': project['checklist'],
            'stage_history': project['stage_history'],
        }


# ─── Content Repurposing Engine ───

class ContentRepurposer:
    """Automatically repurpose content for multiple formats and platforms."""
    
    REPURPOSING_MAP = {
        'destination_guide': {
            'blog_post': ['intro', 'things_to_do', 'tips'],
            'social_media': ['intro', 'quick_facts', 'top_3_things'],
            'email_newsletter': ['intro', 'top_3_things', 'cta'],
            'video_script': ['intro', 'things_to_do', 'tips'],
            'infographic': ['quick_facts', 'best_time', 'top_3_things'],
            'social_carousel': ['quick_facts', 'top_5_things', 'hidden_gems'],
            'email_drip': ['intro', 'day_by_day_highlights', 'booking_cta'],
        },
        'trek_guide': {
            'blog_post': ['overview', 'itinerary_highlights', 'cost_breakdown'],
            'social_media': ['quick_facts', 'difficulty', 'best_time'],
            'email_newsletter': ['overview', 'itinerary_highlights', 'booking_cta'],
            'video_script': ['overview', 'itinerary_highlights', 'pro_tips'],
            'infographic': ['quick_facts', 'itinerary_timeline', 'cost_breakdown'],
            'packing_checklist': ['packing_list'],
            'cost_calculator': ['cost_table'],
        },
        'itinerary': {
            'blog_post': ['overview', 'day_1', 'day_2', 'highlights'],
            'social_media': ['overview', 'day_1_highlight', 'day_2_highlight'],
            'email_newsletter': ['overview', 'day_1', 'day_2', 'booking_cta'],
            'video_script': ['overview', 'day_1', 'day_2', 'cta'],
            'pdf_download': ['full_itinerary', 'packing_list', 'budget_sheet'],
        },
        'festival_guide': {
            'blog_post': ['overview', 'significance', 'rituals', 'visitor_tips'],
            'social_media': ['significance', 'dates', 'rituals', 'visitor_tips'],
            'email_newsletter': ['significance', 'dates', 'rituals', 'travel_tips'],
            'video_script': ['significance', 'rituals', 'visitor_experience'],
            'calendar_event': ['dates', 'location', 'highlights'],
        },
        'culture_guide': {
            'blog_post': ['intro', 'traditions', 'festivals', 'food', 'experience'],
            'social_media': ['traditions', 'festivals', 'food', 'clothing', 'language'],
            'email_newsletter': ['traditions', 'festivals', 'experience_tips'],
            'video_script': ['traditions', 'festivals', 'experience'],
            'infographic': ['traditions', 'festivals', 'clothing', 'food'],
        },
        'blog_post': {
            'social_media': ['hook', 'key_points', 'quote', 'cta'],
            'email_newsletter': ['hook', 'summary', 'cta'],
            'video_script': ['hook', 'main_points', 'conclusion', 'cta'],
            'podcast_outline': ['intro', 'main_points', 'conclusion', 'cta'],
            'twitter_thread': ['hook', 'point_1', 'point_2', 'point_3', 'conclusion', 'cta'],
            'linkedin_article': ['intro', 'main_points', 'professional_insight', 'cta'],
        },
    }
    
    @staticmethod
    def repurpose(source_content, source_type, target_formats):
        """Repurpose content into target formats."""
        repurposed = {}
        mapping = ContentRepurposer.REPURPOSING_MAP.get(source_type, {})
        
        for target_format in target_formats:
            if target_format in mapping:
                sections = mapping[target_format]
                repurposed[target_format] = ContentRepurposer._extract_sections(
                    source_content, sections
                )
            else:
                repurposed[target_format] = ContentRepurposer._generic_repurpose(
                    source_content, target_format
                )
        return repurposed
    
    @staticmethod
    def _extract_sections(source_content, sections):
        """Extract specific sections from source content."""
        extracted = {}
        for section in sections:
            if section in source_content:
                extracted[section] = source_content[section]
        return extracted
    
    @staticmethod
    def _generic_repurpose(source_content, target_format):
        """Generic repurposing for unsupported formats."""
        return {
            'format': target_format,
            'source_summary': f"Repurposed from {len(source_content)} sections",
            'recommended_approach': f"Manually adapt key points for {target_format}",
        }


# ─── Content Performance Tracking ───

class ContentPerformanceTracker:
    """Track content performance across channels."""
    
    def __init__(self):
        self.metrics = {}
    
    def record_view(self, content_id, channel='organic', user_id=None):
        """Record a content view."""
        key = f"{content_id}:{channel}"
        if key not in self.metrics:
            self.metrics[key] = {
                'content_id': content_id,
                'channel': channel,
                'views': 0,
                'unique_visitors': set(),
                'avg_time_on_page': 0,
                'bounce_rate': 0,
                'scroll_depth': [],
                'conversions': 0,
            }
        self.metrics[key]['views'] += 1
        if user_id:
            self.metrics[key]['unique_visitors'].add(user_id)
    
    def record_engagement(self, content_id, action, channel='organic', value=None):
        """Record engagement action."""
        key = f"{content_id}:{channel}"
        if key not in self.metrics:
            self.metrics[key] = {'engagements': {}}
        self.metrics[key]['engagements'][action] = \
            self.metrics[key]['engagements'].get(action, 0) + 1
    
    def record_conversion(self, content_id, conversion_type, value=0, channel='organic'):
        """Record conversion from content."""
        key = f"{content_id}:{channel}"
        if key not in self.metrics:
            self.metrics[key] = {'conversions': {}}
        self.metrics[key]['conversions'][conversion_type] = \
            self.metrics[key]['conversions'].get(conversion_type, 0) + 1
        if value:
            self.metrics[key]['revenue'] = \
                self.metrics[key].get('revenue', 0) + value
    
    def get_content_report(self, content_id):
        """Get performance report for content."""
        report = {
            'content_id': content_id,
            'total_views': 0,
            'unique_visitors': 0,
            'by_channel': {},
            'engagements': {},
            'conversions': {},
            'revenue': 0,
        }
        
        for key, data in self.metrics.items():
            if data['content_id'] == content_id:
                channel = data['channel']
                report['total_views'] += data['views']
                report['unique_visitors'] += len(data.get('unique_visitors', set()))
                
                report['by_channel'][channel] = {
                    'views': data['views'],
                    'unique_visitors': len(data.get('unique_visitors', set())),
                    'avg_time': data.get('avg_time_on_page', 0),
                    'bounce_rate': data.get('bounce_rate', 0),
                }
                
                if 'engagements' in data:
                    for action, count in data['engagements'].items():
                        report['engagements'][action] = \
                            report['engagements'].get(action, 0) + count
                
                if 'conversions' in data:
                    for conv_type, count in data['conversions'].items():
                        report['conversions'][conv_type] = \
                            report['conversions'].get(conv_type, 0) + count
                    report['revenue'] += data.get('revenue', 0)
        
        return report


# ─── Content Audit & Quality ───

def audit_content_quality(url, html_content=None):
    """Audit content quality for SEO and UX."""
    from django.test import Client
    client = Client()
    response = client.get(url)
    
    if not html_content:
        html_content = response.content.decode()
    
    audit = {
        'url': url,
        'status_code': response.status_code,
        'checks': {},
        'score': 0,
        'issues': [],
        'recommendations': [],
    }
    
    # Technical checks
    audit['checks']['has_title'] = '<title>' in html_content and '</title>' in html_content
    audit['checks']['title_length'] = _get_title_length(html_content)
    audit['checks']['has_meta_description'] = 'meta name="description"' in html_content
    audit['checks']['meta_desc_length'] = _get_meta_desc_length(html_content)
    audit['checks']['has_h1'] = '<h1' in html_content
    audit['checks']['h1_count'] = html_content.count('<h1')
    audit['checks']['has_h2'] = '<h2' in html_content
    audit['checks']['h2_count'] = html_content.count('<h2')
    audit['checks']['has_canonical'] = 'rel="canonical"' in html_content
    audit['checks']['has_og_tags'] = 'og:title' in html_content
    audit['checks']['has_twitter_cards'] = 'twitter:card' in html_content
    audit['checks']['has_schema'] = 'application/ld+json' in html_content
    audit['checks']['has_viewport'] = 'viewport' in html_content
    audit['checks']['has_alt_texts'] = _check_alt_texts(html_content)
    audit['checks']['word_count'] = _estimate_word_count(html_content)
    audit['checks']['internal_links'] = html_content.count('href="/')
    audit['checks']['external_links'] = html_content.count('href="http')
    audit['checks']['images'] = html_content.count('<img')
    audit['checks']['images_with_alt'] = _count_images_with_alt(html_content)
    audit['checks']['loading_time'] = _estimate_loading_time(html_content)
    
    # Calculate score
    passed = sum(1 for v in audit['checks'].values() if v is True or (isinstance(v, (int, float)) and v > 0))
    total = len(audit['checks'])
    audit['score'] = round((passed / total) * 100)
    
    # Generate issues and recommendations
    if not audit['checks']['has_title']:
        audit['issues'].append('Missing title tag')
        audit['recommendations'].append('Add unique, descriptive title tag (50-60 chars)')
    
    if audit['checks']['title_length'] > 60:
        audit['issues'].append(f'Title too long ({audit["checks"]["title_length"]} chars)')
        audit['recommendations'].append('Shorten title to under 60 characters')
    
    if not audit['checks']['has_meta_description']:
        audit['issues'].append('Missing meta description')
        audit['recommendations'].append('Add compelling meta description (150-160 chars)')
    
    if audit['checks']['meta_desc_length'] > 160:
        audit['issues'].append(f'Meta description too long ({audit["checks"]["meta_desc_length"]} chars)')
        audit['recommendations'].append('Shorten meta description to under 160 characters')
    
    if audit['checks']['h1_count'] != 1:
        audit['issues'].append(f'Incorrect H1 count ({audit["checks"]["h1_count"]})')
        audit['recommendations'].append('Ensure exactly one H1 tag per page')
    
    if not audit['checks']['has_og_tags']:
        audit['issues'].append('Missing Open Graph tags')
        audit['recommendations'].append('Add og:title, og:description, og:image, og:url')
    
    if not audit['checks']['has_schema']:
        audit['issues'].append('Missing Schema.org structured data')
        audit['recommendations'].append('Add appropriate Schema.org markup (Article, TouristAttraction, etc.)')
    
    if audit['checks']['images_with_alt'] < audit['checks']['images']:
        missing = audit['checks']['images'] - audit['checks']['images_with_alt']
        audit['issues'].append(f'{missing} images missing alt text')
        audit['recommendations'].append('Add descriptive alt text to all images')
    
    return audit


def _get_title_length(html):
    import re
    match = re.search(r'<title>(.*?)</title>', html, re.IGNORECASE)
    return len(match.group(1)) if match else 0


def _get_meta_desc_length(html):
    import re
    match = re.search(r'<meta name="description" content="([^"]*)"', html, re.IGNORECASE)
    return len(match.group(1)) if match else 0


def _check_alt_texts(html):
    import re
    images = re.findall(r'<img[^>]*>', html, re.IGNORECASE)
    if not images:
        return True
    for img in images:
        if 'alt=' not in img:
            return False
    return True


def _count_images_with_alt(html):
    import re
    images = re.findall(r'<img[^>]*alt=["\'][^"\']*["\'][^>]*>', html, re.IGNORECASE)
    return len(images)


def _estimate_word_count(html):
    import re
    text = re.sub(r'<[^>]+>', ' ', html)
    text = re.sub(r'\s+', ' ', text)
    return len(text.split())


def _estimate_loading_time(html):
    size_kb = len(html.encode('utf-8')) / 1024
    return round(size_kb / 500, 1)  # Rough estimate: 500KB/s