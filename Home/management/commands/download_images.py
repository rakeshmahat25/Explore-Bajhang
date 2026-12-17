"""
Management command to download genuine, copyright-free images from Pixabay API
for all Explore Bajhang database models.

Usage:
    python manage.py download_images
    python manage.py download_images --api-key YOUR_KEY
    python manage.py download_images --category destinations
    python manage.py download_images --update-db

Requirements:
    - requests (pip install requests)
    - Pixabay API key (free at https://pixabay.com/api/docs/)
"""

import os
import json
import time
import requests

from django.core.management.base import BaseCommand, CommandError
from django.conf import settings
from decouple import config


class Command(BaseCommand):
    help = 'Download copyright-free images from Pixabay for Explore Bajhang database'

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.api_key = None
        self.base_url = 'https://pixabay.com/api/'
        self.media_root = settings.MEDIA_ROOT
        self.downloaded_count = 0
        self.skipped_count = 0
        self.error_count = 0

    def add_arguments(self, parser):
        parser.add_argument(
            '--api-key',
            type=str,
            help='Pixabay API key (or set PIXABAY_API_KEY in .env)',
        )
        parser.add_argument(
            '--category',
            type=str,
            choices=[
                'destinations', 'adventures', 'culture', 'events',
                'blog', 'gallery', 'stories', 'businesses',
                'packages', 'themes', 'contests', 'ads', 'all'
            ],
            default='all',
            help='Download images for specific category only',
        )
        parser.add_argument(
            '--update-db',
            action='store_true',
            help='Update database records with new image paths',
        )
        parser.add_argument(
            '--limit',
            type=int,
            default=3,
            help='Number of images to download per item (default: 3)',
        )
        parser.add_argument(
            '--clear-existing',
            action='store_true',
            help='Clear existing images before downloading new ones',
        )
        parser.add_argument(
            '--preview',
            action='store_true',
            help='Show what would be downloaded without actually downloading',
        )

    def handle(self, *args, **options):
        self.api_key = options.get('api_key') or config('PIXABAY_API_KEY', default=None)
        if not self.api_key:
            raise CommandError(
                'Pixabay API key required. Either:\n'
                '1. Pass --api-key YOUR_KEY\n'
                '2. Set PIXABAY_API_KEY in .env file\n\n'
                'Get free key at: https://pixabay.com/api/docs/'
            )

        category = options['category']
        update_db = options['update_db']
        limit = options['limit']
        preview = options['preview']

        self.stdout.write(self.style.SUCCESS(
            '\n' + '=' * 60 + '\n'
            'Explore Bajhang - Image Downloader (Pixabay)\n'
            + '=' * 60 + '\n'
        ))

        image_queries = self._get_image_queries()

        if category != 'all':
            image_queries = {k: v for k, v in image_queries.items() if k == category}

        if not image_queries:
            raise CommandError(f'Unknown category: {category}')

        self._create_media_dirs(image_queries)

        results = {}
        for cat, items in image_queries.items():
            self.stdout.write(f'\n[*] Processing {cat.upper()}...')
            results[cat] = []

            for item_name, query, subfolder in items:
                self.stdout.write(f'  -> Searching for: {item_name} ({query})')
                images = self._search_pixabay(query, limit)

                if not images:
                    self.stdout.write(f'    [!] No images found for "{query}"')
                    continue

                for i, img in enumerate(images):
                    filename = self._generate_filename(item_name, i + 1)
                    filepath = os.path.join(subfolder, filename)

                    if preview:
                        self.stdout.write(f'    [>] Would download: {filepath}')
                        results[cat].append({
                            'name': item_name,
                            'path': filepath,
                            'url': img['webformatURL'],
                        })
                    else:
                        success = self._download_image(img['webformatURL'], filepath)
                        if success:
                            results[cat].append({
                                'name': item_name,
                                'path': filepath,
                                'url': img['webformatURL'],
                            })

        self._print_summary(results, preview)

        if update_db and not preview:
            self._update_database(results)

    def _get_image_queries(self):
        return {
            'destinations': [
                ('Surma Sarovar Lake', 'nepal mountain lake sacred', 'destinations/hero'),
                ('Saipal Himal', 'himalaya mountain peak nepal', 'destinations/hero'),
                ('Chainpur Bazar', 'nepal mountain village town', 'destinations/hero'),
                ('Khaptad National Park', 'nepal national park meadow forest', 'destinations/hero'),
                ('Ramaroshan', 'high altitude lake nepal himalaya', 'destinations/hero'),
                ('Talkot Valley', 'nepal valley terraced fields village', 'destinations/hero'),
            ],
            'adventures': [
                ('Trekking', 'nepal trekking himalaya trail', 'adventures'),
                ('Hiking', 'mountain hiking nepal', 'adventures'),
                ('Bird Watching', 'birds nepal himalaya wildlife', 'adventures'),
                ('Camping', 'camping mountain nepal tent', 'adventures'),
                ('Cycling', 'cycling mountain nepal bicycle', 'adventures'),
                ('River Activities', 'river nepal adventure swimming', 'adventures'),
            ],
            'culture': [
                ('Traditional Dance', 'nepal traditional dance festival', 'culture'),
                ('Folk Dance', 'nepal folk dance circle', 'culture'),
                ('Traditional Dress', 'nepal traditional dress woman', 'culture'),
                ('Local Cuisine', 'nepal food dal bhat', 'culture'),
                ('Language Heritage', 'nepal writing culture', 'culture'),
                ('Festival', 'nepal festival celebration', 'culture'),
            ],
            'events': [
                ('Religious Fair', 'nepal religious fair temple', 'events'),
                ('Cultural Festival', 'nepal cultural festival celebration', 'events'),
                ('Tourism Festival', 'nepal tourism travel', 'events'),
                ('Community Celebration', 'nepal community gathering festival', 'events'),
                ('River Cleanup', 'nepal river environment nature', 'events'),
                ('Wellness Retreat', 'yoga meditation mountain nepal', 'events'),
            ],
            'blog': [
                ('Trekking Guide', 'nepal trekking guide himalaya', 'blog'),
                ('Sacred Lake', 'nepal sacred lake mountain', 'blog'),
                ('Local Facts', 'nepal culture people village', 'blog'),
                ('Cuisine Article', 'nepal food traditional cooking', 'blog'),
                ('Adventure Travel', 'nepal adventure travel mountain', 'blog'),
                ('Community Tourism', 'nepal community tourism village', 'blog'),
            ],
            'gallery': [
                ('Highland Lake', 'nepal high altitude lake', 'gallery/covers'),
                ('Festival Moments', 'nepal festival dance celebration', 'gallery/covers'),
                ('Village Life', 'nepal village people daily life', 'gallery/covers'),
                ('Mountain View', 'himalaya mountain view nepal', 'gallery'),
                ('River Scene', 'nepal river mountain valley', 'gallery'),
                ('Forest Trail', 'nepal forest trail hiking', 'gallery'),
            ],
            'stories': [
                ('Mountain Journey', 'nepal mountain trek journey', 'stories'),
                ('Volunteer Teaching', 'nepal school children education', 'stories'),
                ('Cycling Adventure', 'cycling mountain nepal', 'stories'),
                ('Lake Exploration', 'nepal lake mountain exploration', 'stories'),
                ('Community Life', 'nepal community village life', 'stories'),
            ],
            'businesses': [
                ('Hotel View', 'nepal hotel mountain view himalaya', 'business/covers'),
                ('Homestay', 'nepal homestay village house', 'business/covers'),
                ('Restaurant', 'nepal restaurant food traditional', 'business/covers'),
                ('Travel Agency', 'nepal travel adventure trekking', 'business/covers'),
                ('Vehicle Rental', 'jeep nepal mountain road', 'business/covers'),
                ('Adventure Guides', 'nepal guide trekking mountain', 'business/covers'),
            ],
            'packages': [
                ('Base Camp Expedition', 'nepal base camp expedition himalaya', 'packages'),
                ('Pilgrimage Tour', 'nepal pilgrimage temple sacred', 'packages'),
                ('Bird Watching', 'nepal bird watching wildlife', 'packages'),
                ('Cultural Immersion', 'nepal culture traditional village', 'packages'),
                ('Lake Trek', 'nepal lake trek mountain', 'packages'),
            ],
            'themes': [
                ('Sacred Lakes', 'nepal sacred lake himalaya', 'themes'),
                ('Festival Season', 'nepal festival celebration culture', 'themes'),
                ('Winter Trekking', 'nepal winter trekking snow', 'themes'),
                ('Weekly Lake', 'nepal mountain lake blue', 'themes/weekly'),
                ('Weekly Festival', 'nepal festival dance', 'themes/weekly'),
                ('Weekly Wildlife', 'nepal wildlife bird nature', 'themes/weekly'),
            ],
            'contests': [
                ('Sunrise Lake', 'nepal sunrise lake mountain', 'contests'),
                ('Dance Photo', 'nepal traditional dance photo', 'contests'),
                ('Misty Meadow', 'nepal meadow mist morning', 'contests'),
            ],
            'ads': [
                ('Mountain Adventure', 'nepal himalaya mountain adventure', 'ads'),
                ('Booking Banner', 'nepal travel booking adventure', 'ads'),
                ('Lake View', 'nepal lake mountain view', 'ads'),
                ('Homestay Network', 'nepal village homestay community', 'ads'),
            ],
        }

    def _search_pixabay(self, query, limit=3):
        params = {
            'key': self.api_key,
            'q': query,
            'image_type': 'photo',
            'orientation': 'horizontal',
            'min_width': 1200,
            'min_height': 800,
            'safesearch': 'true',
            'per_page': min(limit * 2, 20),
            'lang': 'en',
        }

        try:
            response = requests.get(self.base_url, params=params, timeout=30)
            response.raise_for_status()
            data = response.json()
            return data.get('hits', [])[:limit]
        except requests.exceptions.RequestException as e:
            self.stderr.write(f'    [ERR] API Error: {e}')
            return []
        except json.JSONDecodeError:
            self.stderr.write(f'    [ERR] Invalid JSON response')
            return []

    def _download_image(self, url, filepath):
        full_path = os.path.join(self.media_root, filepath)
        os.makedirs(os.path.dirname(full_path), exist_ok=True)

        if os.path.exists(full_path):
            self.stdout.write(f'    [OK] Already exists: {filepath}')
            self.skipped_count += 1
            return True

        try:
            response = requests.get(url, timeout=60, stream=True)
            response.raise_for_status()

            content_type = response.headers.get('Content-Type', '')
            if not content_type.startswith('image/'):
                self.stderr.write(f'    [ERR] Not an image: {content_type}')
                self.error_count += 1
                return False

            ext = self._get_extension(url, content_type)
            if ext:
                base, _ = os.path.splitext(full_path)
                full_path = base + ext
                filepath = os.path.splitext(filepath)[0] + ext

            with open(full_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)

            file_size = os.path.getsize(full_path) / 1024
            self.stdout.write(f'    [OK] Downloaded: {filepath} ({file_size:.1f} KB)')
            time.sleep(0.6)
            self.downloaded_count += 1
            return True

        except requests.exceptions.RequestException as e:
            self.stderr.write(f'    [ERR] Download failed: {e}')
            self.error_count += 1
            return False
        except IOError as e:
            self.stderr.write(f'    [ERR] File write error: {e}')
            self.error_count += 1
            return False

    def _get_extension(self, url, content_type):
        url_ext = os.path.splitext(url.split('?')[0])[1].lower()
        if url_ext in ['.jpg', '.jpeg', '.png', '.gif', '.webp']:
            return url_ext
        type_map = {
            'image/jpeg': '.jpg',
            'image/png': '.png',
            'image/gif': '.gif',
            'image/webp': '.webp',
        }
        return type_map.get(content_type, '.jpg')

    def _generate_filename(self, item_name, index):
        clean = item_name.lower().replace(' ', '_').replace("'", '')
        clean = ''.join(c for c in clean if c.isalnum() or c == '_')
        clean = clean[:50] or 'image'
        return f'{clean}_{index}.jpg'

    def _create_media_dirs(self, image_queries):
        dirs_created = set()
        for cat, items in image_queries.items():
            for _, _, subfolder in items:
                full_path = os.path.join(self.media_root, subfolder)
                if full_path not in dirs_created:
                    os.makedirs(full_path, exist_ok=True)
                    dirs_created.add(full_path)
        self.stdout.write(f'[DIR] Created {len(dirs_created)} media directories')

    def _print_summary(self, results, preview):
        mode = "PREVIEW" if preview else "DOWNLOAD"
        self.stdout.write(f'\n{"=" * 60}')
        self.stdout.write(f'[{mode}] SUMMARY')
        self.stdout.write(f'{"=" * 60}')

        total_files = 0
        for cat, items in results.items():
            count = len(items)
            total_files += count
            self.stdout.write(f'  {cat.upper()}: {count} images')

        self.stdout.write(f'\n{"=" * 60}')
        if preview:
            self.stdout.write(f'[TOTAL] Files to download: {total_files}')
        else:
            self.stdout.write(f'[OK] Downloaded: {self.downloaded_count}')
            self.stdout.write(f'[SKIP] Skipped (exists): {self.skipped_count}')
            self.stdout.write(f'[ERR] Errors: {self.error_count}')
        self.stdout.write(f'{"=" * 60}\n')

    def _update_model_records(self, model, items, field_name, updated, name_key='title'):
        for item in items:
            name = item['name'].replace('_', ' ').title()
            first_word = name.split()[0]
            try:
                record = model.objects.filter(**{f'{name_key}__icontains': first_word}).first()
                if record:
                    setattr(record, field_name, item['path'])
                    record.save()
                    updated += 1
                    self.stdout.write(f'  [OK] Updated: {record}')
            except Exception as e:
                self.stderr.write(f'  [ERR] Error updating {model.__name__}: {e}')
        return updated

    def _update_database(self, results):
        self.stdout.write('\n[DB] Updating database records...')

        try:
            from Home.models import (
                Destination, Adventure, Culture, Event, Blog,
                Gallery, CommunityStory, Business, TravelPackage,
                MonthlyTheme, PhotoContest, AdSpace,
            )

            updated = 0

            if 'destinations' in results:
                for item in results['destinations']:
                    name = item['name']
                    try:
                        dest = Destination.objects.filter(title__icontains=name.split()[0]).first()
                        if dest:
                            dest.hero_image = item['path']
                            dest.thumbnail_image = item['path']
                            dest.save()
                            updated += 1
                            self.stdout.write(f'  [OK] Updated destination: {dest.title}')
                    except Exception as e:
                        self.stderr.write(f'  [ERR] Error: {e}')

            if 'adventures' in results:
                updated = self._update_model_records(Adventure, results['adventures'], 'hero_image', updated)

            if 'culture' in results:
                updated = self._update_model_records(Culture, results['culture'], 'image', updated)

            if 'events' in results:
                updated = self._update_model_records(Event, results['events'], 'image', updated)

            if 'blog' in results:
                for item in results['blog']:
                    name = item['name']
                    try:
                        blog = Blog.objects.filter(title__icontains=name.split()[0]).first()
                        if blog:
                            blog.featured_image = item['path']
                            blog.thumbnail_image = item['path']
                            blog.save()
                            updated += 1
                            self.stdout.write(f'  [OK] Updated blog: {blog.title}')
                    except Exception as e:
                        self.stderr.write(f'  [ERR] Error: {e}')

            if 'gallery' in results:
                updated = self._update_model_records(Gallery, results['gallery'], 'cover_image', updated)

            if 'stories' in results:
                updated = self._update_model_records(CommunityStory, results['stories'], 'cover_image', updated)

            if 'businesses' in results:
                updated = self._update_model_records(Business, results['businesses'], 'cover_image', updated)

            if 'packages' in results:
                updated = self._update_model_records(TravelPackage, results['packages'], 'image', updated)

            if 'themes' in results:
                updated = self._update_model_records(MonthlyTheme, results['themes'], 'image', updated)

            if 'contests' in results:
                updated = self._update_model_records(PhotoContest, results['contests'], 'image', updated)

            if 'ads' in results:
                updated = self._update_model_records(AdSpace, results['ads'], 'image', updated)

            self.stdout.write(f'\n[TOTAL] Database records updated: {updated}')

        except ImportError as e:
            self.stderr.write(f'[ERR] Could not import models: {e}')
        except Exception as e:
            self.stderr.write(f'[ERR] Database update error: {e}')
