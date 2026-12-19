"""
User Account & Personalization Models for Explore Bajhang
Extends Django's User model with travel-specific features
"""
from django.db import models
from django.contrib.auth.models import AbstractUser, UserManager
from django.utils import timezone
from django.utils.text import slugify
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from phonenumber_field.modelfields import PhoneNumberField
import uuid


class User(AbstractUser):
    """
    Extended User model with travel-specific fields
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email = models.EmailField(unique=True)
    
    # Override groups and user_permissions to avoid clashes with auth.User
    groups = models.ManyToManyField(
        "auth.Group",
        verbose_name="groups",
        blank=True,
        help_text="The groups this user belongs to.",
        related_name="custom_user_set",
        related_query_name="custom_user",
    )
    user_permissions = models.ManyToManyField(
        "auth.Permission",
        verbose_name="user permissions",
        blank=True,
        help_text="Specific permissions for this user.",
        related_name="custom_user_set",
        related_query_name="custom_user",
    )
    
    # Profile
    avatar = models.ImageField(upload_to='users/avatars/', blank=True, null=True)
    bio = models.TextField(blank=True, max_length=500)
    date_of_birth = models.DateField(blank=True, null=True)
    gender = models.CharField(
        max_length=20,
        choices=[
            ('male', 'Male'),
            ('female', 'Female'),
            ('other', 'Other'),
            ('prefer_not_to_say', 'Prefer not to say'),
        ],
        blank=True
    )
    nationality = models.CharField(max_length=100, blank=True)
    languages = models.JSONField(default=list, blank=True)  # ['en', 'ne']
    
    # Contact
    phone = PhoneNumberField(blank=True, null=True)
    whatsapp = PhoneNumberField(blank=True, null=True)
    website = models.URLField(blank=True)
    
    # Travel Preferences
    TRAVEL_STYLES = [
        ('budget', 'Budget/Backpacker'),
        ('comfort', 'Comfort/Mid-range'),
        ('luxury', 'Luxury'),
        ('adventure', 'Adventure/Trekking'),
        ('cultural', 'Cultural/Heritage'),
        ('spiritual', 'Spiritual/Pilgrimage'),
        ('wildlife', 'Wildlife/Nature'),
        ('photography', 'Photography'),
        ('family', 'Family'),
        ('solo', 'Solo'),
    ]
    travel_styles = models.JSONField(default=list, blank=True)
    preferred_regions = models.JSONField(default=list, blank=True)  # ['bajhang', 'saipal', 'api', 'khaptad']
    max_altitude = models.IntegerField(blank=True, null=True, help_text="Maximum comfortable altitude in meters")
    fitness_level = models.CharField(
        max_length=20,
        choices=[
            ('beginner', 'Beginner - Easy walks'),
            ('moderate', 'Moderate - Day hikes'),
            ('fit', 'Fit - Multi-day treks'),
            ('expert', 'Expert - High altitude expeditions'),
        ],
        blank=True
    )
    dietary_restrictions = models.TextField(blank=True)
    medical_conditions = models.TextField(blank=True)
    
    # Budget & Planning
    typical_budget_range = models.CharField(
        max_length=50,
        choices=[
            ('under_500', 'Under $50/day'),
            ('500_1000', '$50-100/day'),
            ('1000_2000', '$100-200/day'),
            ('2000_5000', '$200-500/day'),
            ('5000_plus', '$500+/day'),
        ],
        blank=True
    )
    preferred_accommodation = models.JSONField(default=list, blank=True)  # ['homestay', 'hotel', 'camping', 'guesthouse']
    
    # Notification Preferences
    email_notifications = models.BooleanField(default=True)
    push_notifications = models.BooleanField(default=True)
    newsletter_subscribed = models.BooleanField(default=False)
    newsletter_frequency = models.CharField(
        max_length=20,
        choices=[
            ('weekly', 'Weekly (Hidden Gem Friday)'),
            ('monthly', 'Monthly Explorer'),
            ('both', 'Both'),
        ],
        default='weekly'
    )
    booking_updates = models.BooleanField(default=True)
    price_alerts = models.BooleanField(default=True)
    festival_reminders = models.BooleanField(default=True)
    community_updates = models.BooleanField(default=True)
    
    # Privacy
    profile_visibility = models.CharField(
        max_length=20,
        choices=[
            ('public', 'Public'),
            ('friends', 'Friends Only'),
            ('private', 'Private'),
        ],
        default='public'
    )
    show_email = models.BooleanField(default=False)
    show_phone = models.BooleanField(default=False)
    show_travel_history = models.BooleanField(default=True)
    show_wishlist = models.BooleanField(default=True)
    
    # Verification & Trust
    email_verified = models.BooleanField(default=False)
    phone_verified = models.BooleanField(default=False)
    identity_verified = models.BooleanField(default=False)
    is_travel_expert = models.BooleanField(default=False)
    expert_since = models.DateTimeField(blank=True, null=True)
    trust_score = models.IntegerField(default=0, validators=[MinValueValidator(0), MaxValueValidator(100)])
    
    # Timestamps
    last_login_ip = models.GenericIPAddressField(blank=True, null=True)
    last_activity = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    objects = UserManager()
    
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']
    
    class Meta:
        db_table = 'users'
        indexes = [
            models.Index(fields=['email']),
            models.Index(fields=['username']),
            models.Index(fields=['is_travel_expert']),
            models.Index(fields=['last_activity']),
        ]
    
    def __str__(self):
        return self.get_full_name() or self.username or self.email
    
    def get_display_name(self):
        return self.get_full_name() or self.username
    
    def get_short_name(self):
        return self.first_name or self.username.split('@')[0]
    
    @property
    def is_profile_complete(self):
        """Check if user has completed their profile"""
        required = [self.first_name, self.last_name, self.bio, self.avatar]
        return all(required)
    
    @property
    def profile_completion_percentage(self):
        """Calculate profile completion percentage"""
        fields = [
            self.first_name, self.last_name, self.bio, self.avatar,
            self.date_of_birth, self.nationality, self.phone,
            self.travel_styles, self.preferred_regions, self.fitness_level,
        ]
        filled = sum(1 for f in fields if f)
        return int((filled / len(fields)) * 100)
    
    def get_absolute_url(self):
        from django.urls import reverse
        return reverse('accounts:profile', kwargs={'username': self.username})


class UserAddress(models.Model):
    """User's saved addresses"""
    ADDRESS_TYPES = [
        ('home', 'Home'),
        ('work', 'Work'),
        ('billing', 'Billing'),
        ('shipping', 'Shipping'),
        ('emergency', 'Emergency Contact'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='addresses')
    address_type = models.CharField(max_length=20, choices=ADDRESS_TYPES)
    is_default = models.BooleanField(default=False)
    
    # Address fields
    full_name = models.CharField(max_length=200)
    phone = PhoneNumberField()
    address_line_1 = models.CharField(max_length=200)
    address_line_2 = models.CharField(max_length=200, blank=True)
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    postal_code = models.CharField(max_length=20)
    country = models.CharField(max_length=100, default='Nepal')
    
    # Coordinates for map
    latitude = models.DecimalField(max_digits=9, decimal_places=6, blank=True, null=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, blank=True, null=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'user_addresses'
        ordering = ['-is_default', '-created_at']
    
    def __str__(self):
        return f"{self.get_address_type_display()} - {self.city}, {self.country}"


class TravelPreference(models.Model):
    """Detailed travel preferences for personalized recommendations"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='travel_preference')
    
    # Activity Preferences (0-100 scores)
    trekking_score = models.IntegerField(default=50, validators=[MinValueValidator(0), MaxValueValidator(100)])
    cultural_score = models.IntegerField(default=50, validators=[MinValueValidator(0), MaxValueValidator(100)])
    wildlife_score = models.IntegerField(default=50, validators=[MinValueValidator(0), MaxValueValidator(100)])
    adventure_score = models.IntegerField(default=50, validators=[MinValueValidator(0), MaxValueValidator(100)])
    relaxation_score = models.IntegerField(default=50, validators=[MinValueValidator(0), MaxValueValidator(100)])
    photography_score = models.IntegerField(default=50, validators=[MinValueValidator(0), MaxValueValidator(100)])
    spiritual_score = models.IntegerField(default=50, validators=[MinValueValidator(0), MaxValueValidator(100)])
    food_score = models.IntegerField(default=50, validators=[MinValueValidator(0), MaxValueValidator(100)])
    
    # Travel Timing
    preferred_months = models.JSONField(default=list)  # [3, 4, 5, 10, 11]
    trip_duration_preference = models.CharField(
        max_length=20,
        choices=[
            ('weekend', 'Weekend (2-3 days)'),
            ('short', 'Short (4-7 days)'),
            ('medium', 'Medium (1-2 weeks)'),
            ('long', 'Long (2-4 weeks)'),
            ('extended', 'Extended (1+ months)'),
        ],
        default='medium'
    )
    
    # Group Preferences
    travel_companions = models.JSONField(default=list)  # ['solo', 'partner', 'family', 'friends', 'group']
    
    # Special Interests
    interests = models.JSONField(default=list)  # ['birdwatching', 'meditation', 'volunteering', 'homestays', 'festivals']
    
    # Accessibility
    mobility_limitations = models.TextField(blank=True)
    requires_accessibility = models.BooleanField(default=False)
    
    # ML Features (for recommendation engine)
    embedding_vector = models.JSONField(default=list, blank=True)  # For vector similarity search
    last_updated = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'travel_preferences'
    
    def __str__(self):
        return f"Travel preferences for {self.user}"


class UserBookmark(models.Model):
    """User's saved/bookmarked content"""
    CONTENT_TYPES = [
        ('destination', 'Destination'),
        ('hidden_gem', 'Hidden Gem'),
        ('festival', 'Festival'),
        ('community', 'Community'),
        ('itinerary', 'Itinerary'),
        ('blog', 'Blog Post'),
        ('adventure', 'Adventure'),
        ('business', 'Business'),
        ('package', 'Travel Package'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='bookmarks')
    content_type = models.CharField(max_length=20, choices=CONTENT_TYPES)
    object_id = models.UUIDField()
    
    # Optional note
    note = models.TextField(blank=True, max_length=500)
    tags = models.JSONField(default=list, blank=True)  # ['want-to-visit', 'planned', 'favorite']
    
    # Reminder
    remind_at = models.DateTimeField(blank=True, null=True)
    reminder_sent = models.BooleanField(default=False)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'user_bookmarks'
        unique_together = ['user', 'content_type', 'object_id']
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'content_type']),
            models.Index(fields=['user', 'created_at']),
        ]
    
    def __str__(self):
        return f"{self.user} bookmarked {self.content_type} {self.object_id}"


class UserVisit(models.Model):
    """Track user's visited places (travel history)"""
    VISIT_TYPES = [
        ('day_trip', 'Day Trip'),
        ('overnight', 'Overnight Stay'),
        ('multi_day', 'Multi-day Trek'),
        ('expedition', 'Expedition'),
        ('pilgrimage', 'Pilgrimage'),
        ('festival', 'Festival Visit'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='visits')
    content_type = models.CharField(max_length=20, choices=UserBookmark.CONTENT_TYPES)
    object_id = models.UUIDField()
    
    visit_type = models.CharField(max_length=20, choices=VISIT_TYPES, default='day_trip')
    visited_at = models.DateField()
    duration_days = models.PositiveIntegerField(default=1)
    
    # Experience
    rating = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        blank=True, null=True
    )
    review = models.TextField(blank=True, max_length=2000)
    photos = models.JSONField(default=list, blank=True)  # [{'url': '', 'caption': ''}]
    
    # Companions
    companions = models.JSONField(default=list, blank=True)  # [{'name': '', 'relation': ''}]
    
    # Highlights
    highlights = models.JSONField(default=list, blank=True)  # ['sunrise', 'local_food', 'meet_locals']
    challenges = models.JSONField(default=list, blank=True)  # ['altitude', 'weather', 'transport']
    
    # Tips for others
    tips = models.TextField(blank=True, max_length=1000)
    would_recommend = models.BooleanField(default=True)
    
    # Privacy
    is_public = models.BooleanField(default=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'user_visits'
        unique_together = ['user', 'content_type', 'object_id', 'visited_at']
        ordering = ['-visited_at', '-created_at']
        indexes = [
            models.Index(fields=['user', '-visited_at']),
            models.Index(fields=['user', 'content_type']),
        ]
    
    def __str__(self):
        return f"{self.user} visited {self.content_type} on {self.visited_at}"


class UserWishlist(models.Model):
    """User's planned/wishlist trips"""
    STATUS_CHOICES = [
        ('dreaming', 'Dreaming'),
        ('planning', 'Planning'),
        ('booked', 'Booked'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='wishlist')
    
    # Can be a specific itinerary or custom
    itinerary = models.ForeignKey('Itinerary', on_delete=models.SET_NULL, blank=True, null=True, related_name='wishlisted_by')
    
    # Custom trip details
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    
    # Target destinations
    destinations = models.JSONField(default=list)  # [{'content_type': '', 'object_id': '', 'name': ''}]
    
    # Dates
    target_start_date = models.DateField(blank=True, null=True)
    target_end_date = models.DateField(blank=True, null=True)
    flexible_dates = models.BooleanField(default=True)
    
    # Budget
    estimated_budget = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    currency = models.CharField(max_length=3, default='NPR')
    
    # Status
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='dreaming')
    priority = models.IntegerField(default=3, validators=[MinValueValidator(1), MaxValueValidator(5)])
    
    # Planning details
    accommodation_preference = models.JSONField(default=list, blank=True)
    transport_preference = models.JSONField(default=list, blank=True)
    required_permits = models.JSONField(default=list, blank=True)
    notes = models.TextField(blank=True, max_length=2000)
    
    # Sharing
    is_public = models.BooleanField(default=False)
    share_token = models.UUIDField(default=uuid.uuid4, editable=False)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'user_wishlists'
        ordering = ['-priority', '-created_at']
    
    def __str__(self):
        return f"{self.user}'s wishlist: {self.title}"


class UserNotification(models.Model):
    """In-app notifications for users"""
    NOTIFICATION_TYPES = [
        ('booking_confirmed', 'Booking Confirmed'),
        ('booking_updated', 'Booking Updated'),
        ('booking_cancelled', 'Booking Cancelled'),
        ('payment_received', 'Payment Received'),
        ('payment_failed', 'Payment Failed'),
        ('price_drop', 'Price Drop Alert'),
        ('festival_reminder', 'Festival Reminder'),
        ('new_content', 'New Content Published'),
        ('review_request', 'Review Request'),
        ('wishlist_reminder', 'Wishlist Reminder'),
        ('booking_reminder', 'Upcoming Trip Reminder'),
        ('permit_required', 'Permit Required'),
        ('weather_alert', 'Weather Alert'),
        ('community_reply', 'Community Reply'),
        ('mention', 'Mention'),
        ('follow', 'New Follower'),
        ('expert_answer', 'Expert Answer'),
        ('system', 'System Notification'),
    ]
    
    PRIORITY_LEVELS = [
        ('low', 'Low'),
        ('normal', 'Normal'),
        ('high', 'High'),
        ('urgent', 'Urgent'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    
    notification_type = models.CharField(max_length=30, choices=NOTIFICATION_TYPES)
    priority = models.CharField(max_length=10, choices=PRIORITY_LEVELS, default='normal')
    
    title = models.CharField(max_length=200)
    message = models.TextField()
    
    # Action
    action_url = models.CharField(max_length=500, blank=True)
    action_text = models.CharField(max_length=50, blank=True)
    
    # Related object
    related_content_type = models.CharField(max_length=30, blank=True)
    related_object_id = models.UUIDField(blank=True, null=True)
    
    # Status
    is_read = models.BooleanField(default=False)
    read_at = models.DateTimeField(blank=True, null=True)
    is_archived = models.BooleanField(default=False)
    
    # Email/Push sent flags
    email_sent = models.BooleanField(default=False)
    push_sent = models.BooleanField(default=False)
    
    # Scheduling
    send_at = models.DateTimeField(default=timezone.now)
    expires_at = models.DateTimeField(blank=True, null=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'user_notifications'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'is_read', '-created_at']),
            models.Index(fields=['user', 'notification_type']),
            models.Index(fields=['send_at']),
        ]
    
    def __str__(self):
        return f"{self.user} - {self.get_notification_type_display()}"


class UserFollow(models.Model):
    """User following/follower relationships"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    follower = models.ForeignKey(User, on_delete=models.CASCADE, related_name='following')
    followed = models.ForeignKey(User, on_delete=models.CASCADE, related_name='followers')
    
    # Notification preferences
    notify_on_new_content = models.BooleanField(default=True)
    notify_on_trips = models.BooleanField(default=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'user_follows'
        unique_together = ['follower', 'followed']
        indexes = [
            models.Index(fields=['follower', 'created_at']),
            models.Index(fields=['followed', 'created_at']),
        ]
    
    def __str__(self):
        return f"{self.follower} follows {self.followed}"


class UserReview(models.Model):
    """User reviews for content"""
    REVIEW_TYPES = [
        ('destination', 'Destination'),
        ('hidden_gem', 'Hidden Gem'),
        ('itinerary', 'Itinerary'),
        ('package', 'Travel Package'),
        ('business', 'Business'),
        ('guide', 'Guide'),
        ('accommodation', 'Accommodation'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reviews')
    review_type = models.CharField(max_length=20, choices=REVIEW_TYPES)
    object_id = models.UUIDField()
    
    # Rating breakdown
    overall_rating = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    value_rating = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)], blank=True, null=True)
    experience_rating = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)], blank=True, null=True)
    service_rating = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)], blank=True, null=True)
    location_rating = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)], blank=True, null=True)
    
    # Content
    title = models.CharField(max_length=200)
    pros = models.TextField(blank=True, max_length=1000)
    cons = models.TextField(blank=True, max_length=1000)
    detailed_review = models.TextField(blank=True, max_length=5000)
    
    # Visit context
    visited_at = models.DateField(blank=True, null=True)
    duration_days = models.PositiveIntegerField(blank=True, null=True)
    travel_style = models.CharField(max_length=50, blank=True)
    
    # Media
    photos = models.JSONField(default=list, blank=True)
    videos = models.JSONField(default=list, blank=True)
    
    # Verification
    is_verified_visit = models.BooleanField(default=False)
    verification_doc = models.FileField(upload_to='reviews/verification/', blank=True, null=True)
    
    # Helpfulness
    helpful_count = models.IntegerField(default=0)
    not_helpful_count = models.IntegerField(default=0)
    
    # Status
    is_published = models.BooleanField(default=True)
    is_featured = models.BooleanField(default=False)
    moderation_status = models.CharField(
        max_length=20,
        choices=[
            ('pending', 'Pending'),
            ('approved', 'Approved'),
            ('rejected', 'Rejected'),
            ('flagged', 'Flagged'),
        ],
        default='pending'
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'user_reviews'
        unique_together = ['user', 'review_type', 'object_id']
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['review_type', 'object_id']),
            models.Index(fields=['user', '-created_at']),
            models.Index(fields=['moderation_status']),
        ]
    
    def __str__(self):
        return f"{self.user}'s review of {self.review_type} {self.object_id}"


class ReviewHelpfulness(models.Model):
    """Track review helpfulness votes"""
    VOTE_CHOICES = [
        ('helpful', 'Helpful'),
        ('not_helpful', 'Not Helpful'),
    ]
    
    review = models.ForeignKey(UserReview, on_delete=models.CASCADE, related_name='helpfulness_votes')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='review_votes')
    vote = models.CharField(max_length=20, choices=VOTE_CHOICES)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'review_helpfulness'
        unique_together = ['review', 'user']
    
    def __str__(self):
        return f"{self.user} voted {self.vote} on review {self.review.id}"


# ─── Signals for automatic profile creation ───
from django.db.models.signals import post_save
from django.dispatch import receiver

@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        TravelPreference.objects.create(user=instance)
        # Send welcome email
        from Home.tasks import send_welcome_email
        send_welcome_email.delay(str(instance.id))