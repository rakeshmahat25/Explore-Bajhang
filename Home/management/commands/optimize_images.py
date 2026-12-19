"""
Management command to optimize images - generate WebP/AVIF variants
Usage: python manage.py optimize_images
"""
from django.core.management.base import BaseCommand
from django.conf import settings
from PIL import Image
import os
from pathlib import Path


class Command(BaseCommand):
    help = 'Optimize images - generate WebP and AVIF variants for all uploaded images'

    def add_arguments(self, parser):
        parser.add_argument(
            '--quality',
            type=int,
            default=80,
            help='WebP quality (1-100)',
        )
        parser.add_argument(
            '--avif-quality',
            type=int,
            default=50,
            help='AVIF quality (1-100)',
        )
        parser.add_argument(
            '--max-width',
            type=int,
            default=1920,
            help='Maximum width for resized images',
        )
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Show what would be done without making changes',
        )

    def handle(self, *args, **options):
        quality = options['quality']
        avif_quality = options['avif_quality']
        max_width = options['max_width']
        dry_run = options['dry_run']

        media_root = Path(settings.MEDIA_ROOT)
        image_extensions = {'.jpg', '.jpeg', '.png', '.webp'}

        # Find all image files
        image_files = []
        for ext in image_extensions:
            image_files.extend(media_root.rglob(f'*{ext}'))
            image_files.extend(media_root.rglob(f'*{ext.upper()}'))

        self.stdout.write(f'Found {len(image_files)} images to process')

        processed = 0
        skipped = 0
        errors = 0

        for img_path in image_files:
            try:
                rel_path = img_path.relative_to(media_root)
                
                # Check if WebP already exists
                webp_path = img_path.with_suffix('.webp')
                avif_path = img_path.with_suffix('.avif')
                
                webp_exists = webp_path.exists()
                avif_exists = avif_path.exists()

                if webp_exists and avif_exists:
                    skipped += 1
                    continue

                if dry_run:
                    self.stdout.write(f'[DRY RUN] Would process: {rel_path}')
                    processed += 1
                    continue

                # Open and optimize
                with Image.open(img_path) as img:
                    # Convert RGBA to RGB if needed for JPEG/WebP
                    if img.mode in ('RGBA', 'LA', 'P'):
                        background = Image.new('RGB', img.size, (255, 255, 255))
                        if img.mode == 'P':
                            img = img.convert('RGBA')
                        background.paste(img, mask=img.split()[-1] if img.mode in ('RGBA', 'LA') else None)
                        img = background

                    # Resize if too large
                    if img.width > max_width:
                        ratio = max_width / img.width
                        new_height = int(img.height * ratio)
                        img = img.resize((max_width, new_height), Image.Resampling.LANCZOS)

                    # Save WebP
                    if not webp_exists:
                        img.save(webp_path, 'WEBP', quality=quality, method=6)
                        self.stdout.write(f'  Created WebP: {webp_path.relative_to(media_root)}')

                    # Save AVIF (if pillow supports it)
                    if not avif_exists:
                        try:
                            img.save(avif_path, 'AVIF', quality=avif_quality)
                            self.stdout.write(f'  Created AVIF: {avif_path.relative_to(media_root)}')
                        except Exception as e:
                            self.stdout.write(f'  AVIF not supported: {e}')

                processed += 1

            except Exception as e:
                errors += 1
                self.stdout.write(f'Error processing {img_path}: {e}')

        self.stdout.write(self.style.SUCCESS(
            f'Done! Processed: {processed}, Skipped: {skipped}, Errors: {errors}'
        ))