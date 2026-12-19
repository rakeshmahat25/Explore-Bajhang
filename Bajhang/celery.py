"""
Celery configuration for Explore Bajhang
"""
import os
from celery import Celery
from celery.schedules import crontab

# Set the default Django settings module
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Bajhang.settings')

app = Celery('explore_bajhang')

# Using a string here means the worker doesn't have to serialize
# the configuration object to child processes.
app.config_from_object('django.conf:settings', namespace='CELERY')

# Load task modules from all registered Django apps.
app.autodiscover_tasks()

# Celery Beat Schedule
app.conf.beat_schedule = {
    # Weekly newsletter - Every Friday at 9:00 AM
    'send-weekly-newsletter': {
        'task': 'Home.tasks.send_weekly_newsletter',
        'schedule': crontab(hour=9, minute=0, day_of_week=4),  # Friday
    },
    
    # Monthly newsletter - 1st of every month at 9:00 AM
    'send-monthly-newsletter': {
        'task': 'Home.tasks.send_monthly_newsletter',
        'schedule': crontab(hour=9, minute=0, day_of_month=1),
    },
    
    # Daily sitemap regeneration - 3:00 AM
    'regenerate-sitemap': {
        'task': 'Home.tasks.regenerate_sitemap',
        'schedule': crontab(hour=3, minute=0),
    },
    
    # Daily search index update - 4:00 AM
    'update-search-index': {
        'task': 'Home.tasks.update_search_index',
        'schedule': crontab(hour=4, minute=0),
    },
    
    # Weekly image optimization - Sunday 2:00 AM
    'optimize-images': {
        'task': 'Home.tasks.optimize_new_images',
        'schedule': crontab(hour=2, minute=0, day_of_week=0),
    },
    
    # Cleanup old sessions - Daily 5:00 AM
    'cleanup-sessions': {
        'task': 'Home.tasks.cleanup_old_sessions',
        'schedule': crontab(hour=5, minute=0),
    },
    
    # Database backup - Daily 1:00 AM
    'database-backup': {
        'task': 'Home.tasks.database_backup',
        'schedule': crontab(hour=1, minute=0),
    },
    
    # Update festival dates for next year - Jan 1st
    'update-festival-dates': {
        'task': 'Home.tasks.update_festival_dates',
        'schedule': crontab(month_of_year=1, day_of_month=1, hour=6, minute=0),
    },
}

# Timezone
app.conf.timezone = 'Asia/Kathmandu'

# Worker settings
app.conf.worker_prefetch_multiplier = 1
app.conf.worker_max_tasks_per_child = 100
app.conf.task_acks_late = True
app.conf.task_reject_on_worker_lost = True

# Result backend
app.conf.result_expires = 3600  # 1 hour

# Serialization
app.conf.accept_content = ['json']
app.conf.task_serializer = 'json'
app.conf.result_serializer = 'json'

# Monitoring
app.conf.worker_send_task_events = True
app.conf.task_send_sent_event = True


@app.task(bind=True, ignore_result=True)
def debug_task(self):
    print(f'Request: {self.request!r}')