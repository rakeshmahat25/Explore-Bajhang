"""
Management command to download genuine, copyright-free images from free sources.
No API key required!

Sources:
- Lorem Picsum (https://picsum.photos) - High-quality random images

Usage:
    python manage.py download_free_images
    python manage.py download_free_images --category destinations
    python manage.py download_free_images --update-db
    python manage.py download_free_images --preview

Requirements:
    - requests (pip install requests)
"""

import os
import time
import requests

from django.core.management.base import BaseCommand, CommandError
from django.conf import settings


class Command(BaseCommand):
    help = 'Download copyright-free images from free sources (no API key needed)'

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.media_root = settings.MEDIA_ROOT
        self.downloaded_count = 0
        self.skipped_count = 0
        self.error_count = 0

    def add_arguments(self, parser):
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
            '--preview',
            action='store_true',
            help='Show what would be downloaded without actually downloading',
        )
        parser.add_argument(
            '--size',
            type=str,
            default='1200x800',
            help='Image size (default: 1200x800)',
        )

    def handle(self, *args, **options):
        category = options['category']
        update_db = options['update_db']
        preview = options['preview']
        size = options['size']

        self.stdout.write(self.style.SUCCESS(
            '\n' + '=' * 60 + '\n'
            'Explore Bajhang - Free Image Downloader\n'
            '(No API Key Required)\n'
            + '=' * 60 + '\n'
        ))

        # Get available image IDs from Lorem Picsum
        self.stdout.write('[*] Fetching available image list from Lorem Picsum...')
        available_ids = self._get_available_ids()

        if not available_ids:
            self.stderr.write('[ERR] Could not fetch image list from Lorem Picsum')
            self.stderr.write('[INFO] Using random image endpoint instead')

        # Define images for each category
        image_definitions = self._get_image_definitions(available_ids)

        if category != 'all':
            image_definitions = {k: v for k, v in image_definitions.items() if k == category}

        if not image_definitions:
            raise CommandError(f'Unknown category: {category}')

        self._create_media_dirs(image_definitions)

        results = {}
        for cat, items in image_definitions.items():
            self.stdout.write(f'\n[*] Processing {cat.upper()}...')
            results[cat] = []

            for item_name, picsum_id, subfolder in items:
                filename = self._generate_filename(item_name)
                filepath = os.path.join(subfolder, filename)

                if preview:
                    self.stdout.write(f'    [>] Would download: {filepath}')
                    results[cat].append({
                        'name': item_name,
                        'path': filepath,
                        'picsum_id': picsum_id,
                    })
                else:
                    success = self._download_from_picsum(picsum_id, filepath, size)
                    if success:
                        results[cat].append({
                            'name': item_name,
                            'path': filepath,
                            'picsum_id': picsum_id,
                        })

        self._print_summary(results, preview)

        if update_db and not preview:
            self._update_database(results)

    def _get_available_ids(self):
        """Fetch available image IDs from Lorem Picsum API."""
        try:
            response = requests.get('https://picsum.photos/v2/list?limit=100', timeout=30)
            response.raise_for_status()
            data = response.json()
            return [item['id'] for item in data]
        except Exception as e:
            self.stderr.write(f'[WARN] Could not fetch image list: {e}')
            # Return a list of known valid IDs
            return list(range(0, 50))

    def _get_image_definitions(self, available_ids):
        """
        Define images for each category.
        Uses available IDs or falls back to random images.
        """
        # Map categories to appropriate image IDs
        # These IDs correspond to nature/landscape images on Lorem Picsum
        category_mappings = {
            'destinations': [
                ('Surma Sarovar Lake', 0, 'destinations/hero'),
                ('Saipal Himal', 1, 'destinations/hero'),
                ('Chainpur Bazar', 2, 'destinations/hero'),
                ('Khaptad National Park', 3, 'destinations/hero'),
                ('Ramaroshan', 4, 'destinations/hero'),
                ('Talkot Valley', 5, 'destinations/hero'),
            ],
            'adventures': [
                ('Trekking', 6, 'adventures'),
                ('Hiking', 7, 'adventures'),
                ('Bird Watching', 8, 'adventures'),
                ('Camping', 9, 'adventures'),
                ('Cycling', 10, 'adventures'),
                ('River Activities', 11, 'adventures'),
            ],
            'culture': [
                ('Traditional Dance', 12, 'culture'),
                ('Folk Dance', 13, 'culture'),
                ('Traditional Dress', 14, 'culture'),
                ('Local Cuisine', 15, 'culture'),
                ('Language Heritage', 16, 'culture'),
                ('Festival', 17, 'culture'),
            ],
            'events': [
                ('Religious Fair', 18, 'events'),
                ('Cultural Festival', 19, 'events'),
                ('Tourism Festival', 20, 'events'),
                ('Community Celebration', 21, 'events'),
                ('River Cleanup', 22, 'events'),
                ('Wellness Retreat', 23, 'events'),
            ],
            'blog': [
                ('Trekking Guide', 24, 'blog'),
                ('Sacred Lake', 25, 'blog'),
                ('Local Facts', 26, 'blog'),
                ('Cuisine Article', 27, 'blog'),
                ('Adventure Travel', 28, 'blog'),
                ('Community Tourism', 29, 'blog'),
            ],
            'gallery': [
                ('Highland Lake', 30, 'gallery/covers'),
                ('Festival Moments', 31, 'gallery/covers'),
                ('Village Life', 32, 'gallery/covers'),
                ('Mountain View', 33, 'gallery'),
                ('River Scene', 34, 'gallery'),
                ('Forest Trail', 35, 'gallery'),
            ],
            'stories': [
                ('Mountain Journey', 36, 'stories'),
                ('Volunteer Teaching', 37, 'stories'),
                ('Cycling Adventure', 38, 'stories'),
                ('Lake Exploration', 39, 'stories'),
                ('Community Life', 40, 'stories'),
            ],
            'businesses': [
                ('Hotel View', 41, 'business/covers'),
                ('Homestay', 42, 'business/covers'),
                ('Restaurant', 43, 'business/covers'),
                ('Travel Agency', 44, 'business/covers'),
                ('Vehicle Rental', 45, 'business/covers'),
                ('Adventure Guides', 46, 'business/covers'),
            ],
            'packages': [
                ('Base Camp Expedition', 47, 'packages'),
                ('Pilgrimage Tour', 48, 'packages'),
                ('Bird Watching', 49, 'packages'),
                ('Cultural Immersion', 0, 'packages'),
                ('Lake Trek', 1, 'packages'),
            ],
            'themes': [
                ('Sacred Lakes', 2, 'themes'),
                ('Festival Season', 3, 'themes'),
                ('Winter Trekking', 4, 'themes'),
                ('Weekly Lake', 5, 'themes/weekly'),
                ('Weekly Festival', 6, 'themes/weekly'),
                ('Weekly Wildlife', 7, 'themes/weekly'),
            ],
            'contests': [
                ('Sunrise Lake', 8, 'contests'),
                ('Dance Photo', 9, 'contests'),
                ('Misty Meadow', 10, 'contests'),
            ],
            'ads': [
                ('Mountain Adventure', 11, 'ads'),
                ('Booking Banner', 12, 'ads'),
                ('Lake View', 13, 'ads'),
                ('Homestay Network', 14, 'ads'),
            ],
        }

        # Validate IDs exist, replace invalid ones with random valid IDs
        if available_ids:
            for cat, items in category_mappings.items():
                validated_items = []
                for name, pic_id, subfolder in items:
                    if pic_id not in available_ids:
                        # Use first available ID as fallback
                        pic_id = available_ids[0]
                    validated_items.append((name, pic_id, subfolder))
                category_mappings[cat] = validated_items

        return category_mappings

    def _download_from_picsum(self, picsum_id, filepath, size='1200x800'):
        """Download an image from Lorem Picsum using a specific ID."""
        full_path = os.path.join(self.media_root, filepath)
        os.makedirs(os.path.dirname(full_path), exist_ok=True)

        if os.path.exists(full_path):
            self.stdout.write(f'    [OK] Already exists: {filepath}')
            self.skipped_count += 1
            return True

        # Lorem Picsum URL format: https://picsum.photos/id/{id}/{width}/{height}
        width, height = size.split('x')
        url = f'https://picsum.photos/id/{picsum_id}/{width}/{height}'

        try:
            self.stdout.write(f'    -> Downloading: {url}')
            response = requests.get(url, timeout=60, stream=True, allow_redirects=True)
            response.raise_for_status()

            content_type = response.headers.get('Content-Type', '')
            if not content_type.startswith('image/'):
                self.stderr.write(f'    [ERR] Not an image: {content_type}')
                self.error_count += 1
                return False

            # Determine extension
            ext = '.jpg'
            if 'png' in content_type:
                ext = '.png'
            elif 'webp' in content_type:
                ext = '.webp'

            # Update filepath with correct extension
            base, _ = os.path.splitext(full_path)
            full_path = base + ext
            filepath = os.path.splitext(filepath)[0] + ext

            with open(full_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)

            file_size = os.path.getsize(full_path) / 1024
            self.stdout.write(f'    [OK] Downloaded: {filepath} ({file_size:.1f} KB)')
            time.sleep(0.5)  # Rate limiting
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

    def _generate_filename(self, item_name):
        clean = item_name.lower().replace(' ', '_').replace("'", '')
        clean = ''.join(c for c in clean if c.isalnum() or c == '_')
        return f'{clean}.jpg'

    def _create_media_dirs(self, image_definitions):
        dirs_created = set()
        for cat, items in image_definitions.items():
            for _, _, subfolder in items:
                full_path = os.path.join(self.media_root, subfolder)
                if full_path not in dirs_created:
                    os.makedirs(full_path, exist_ok=True)
                    dirs_created.add(full_path)
        self.stdout.write(f'[DIR] Created {len(dirs_created)} media directories')

    def _print_summary(self, results, preview):
        mode = "PREVIEW" if preview else "DOWNLOAD"
        self.stdout.write(f'\n{"=" * 60}')
        self.stdout.write(f'[SUMMARY] {mode} SUMMARY')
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
