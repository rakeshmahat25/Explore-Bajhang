# Home/management/commands/download_free_images.py

- Command · class · L26-L433 — class Command(BaseCommand)
- __init__ · method · L29-L34 — def __init__(self, *args, **kwargs)
- add_arguments · method · L36-L63 — def add_arguments(self, parser)
- handle · method · L65-L125 — def handle(self, *args, **options)
- _get_available_ids · method · L127-L137 — def _get_available_ids(self)
- _get_image_definitions · method · L139-L249 — def _get_image_definitions(self, available_ids)
- _download_from_picsum · method · L251-L305 — def _download_from_picsum(self, picsum_id, filepath, size='1200x800')
- _generate_filename · method · L307-L310 — def _generate_filename(self, item_name)
- _create_media_dirs · method · L312-L320 — def _create_media_dirs(self, image_definitions)
- _print_summary · method · L322-L341 — def _print_summary(self, results, preview)
- _update_model_records · method · L343-L356 — def _update_model_records(self, model, items, field_name, updated, name_key='title')
- _update_database · method · L358-L433 — def _update_database(self, results)
