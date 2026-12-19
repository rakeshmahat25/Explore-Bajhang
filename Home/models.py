from django.db import models
from django.utils.text import slugify
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone
from django.contrib.auth.models import User


class BaseModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)
    sort_order = models.IntegerField(default=0)

    class Meta:
        abstract = True


class Category(BaseModel):
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True, blank=True)
    description = models.TextField(blank=True)
    icon = models.CharField(max_length=50, blank=True, help_text="Font Awesome icon class")

    class Meta:
        verbose_name_plural = "Categories"
        ordering = ['sort_order', 'name']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Tag(BaseModel):
    name = models.CharField(max_length=50)
    slug = models.SlugField(unique=True, blank=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Destination(BaseModel):
    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True, blank=True)
    short_description = models.TextField(max_length=300)
    description = models.TextField()
    history = models.TextField(blank=True)
    culture = models.TextField(blank=True)
    hero_image = models.ImageField(upload_to='destinations/hero/')
    thumbnail_image = models.ImageField(upload_to='destinations/thumbnails/', blank=True)
    location = models.CharField(max_length=200, blank=True)
    best_season = models.CharField(max_length=100, blank=True)
    travel_tips = models.TextField(blank=True)
    things_to_do = models.TextField(blank=True)
    nearby_attractions = models.TextField(blank=True)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    weather_info = models.TextField(blank=True, help_text="Weather placeholder")
    is_featured = models.BooleanField(default=False)
    is_weekly_featured = models.BooleanField(default=False)
    meta_title = models.CharField(max_length=60, blank=True)
    meta_description = models.CharField(max_length=160, blank=True)
    visit_count = models.IntegerField(default=0)

    class Meta:
        ordering = ['-is_featured', 'sort_order', 'title']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        if not self.thumbnail_image and self.hero_image:
            self.thumbnail_image = self.hero_image
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title


class DestinationImage(models.Model):
    destination = models.ForeignKey(Destination, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='destinations/gallery/')
    alt_text = models.CharField(max_length=200, blank=True)
    caption = models.CharField(max_length=300, blank=True)
    sort_order = models.IntegerField(default=0)

    class Meta:
        ordering = ['sort_order']

    def __str__(self):
        return f"{self.destination.title} - Image {self.id}"


class DestinationFaq(models.Model):
    destination = models.ForeignKey(Destination, on_delete=models.CASCADE, related_name='faqs')
    question = models.CharField(max_length=300)
    answer = models.TextField()
    sort_order = models.IntegerField(default=0)

    class Meta:
        ordering = ['sort_order']
        verbose_name = "Destination FAQ"

    def __str__(self):
        return self.question


class Adventure(BaseModel):
    ACTIVITY_TYPES = [
        ('trekking', 'Trekking'),
        ('camping', 'Camping'),
        ('cycling', 'Cycling'),
        ('hiking', 'Hiking'),
        ('photography', 'Photography'),
        ('bird_watching', 'Bird Watching'),
        ('river_activities', 'River Activities'),
        ('other', 'Other'),
    ]

    DIFFICULTY_LEVELS = [
        ('easy', 'Easy'),
        ('moderate', 'Moderate'),
        ('hard', 'Hard'),
        ('expert', 'Expert'),
    ]

    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True, blank=True)
    activity_type = models.CharField(max_length=50, choices=ACTIVITY_TYPES)
    difficulty = models.CharField(max_length=20, choices=DIFFICULTY_LEVELS)
    duration = models.CharField(max_length=100, help_text="e.g., 3-5 days")
    equipment = models.TextField(blank=True)
    safety_info = models.TextField(blank=True)
    location = models.CharField(max_length=200)
    description = models.TextField()
    hero_image = models.ImageField(upload_to='adventures/')
    price_range = models.CharField(max_length=100, blank=True)
    best_season = models.CharField(max_length=100, blank=True)
    guide_available = models.BooleanField(default=False)
    guide_info = models.TextField(blank=True)
    is_featured = models.BooleanField(default=False)

    class Meta:
        ordering = ['-is_featured', 'sort_order', 'title']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title


class AdventureImage(models.Model):
    adventure = models.ForeignKey(Adventure, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='adventures/gallery/')
    alt_text = models.CharField(max_length=200, blank=True)
    sort_order = models.IntegerField(default=0)

    class Meta:
        ordering = ['sort_order']


class Culture(BaseModel):
    CULTURE_TYPES = [
        ('traditional_dress', 'Traditional Dress'),
        ('festival', 'Festival'),
        ('food', 'Food'),
        ('music', 'Music'),
        ('dance', 'Dance'),
        ('language', 'Language'),
        ('history', 'History'),
        ('religion', 'Religion'),
        ('tradition', 'Local Tradition'),
        ('handicraft', 'Handicraft'),
    ]

    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True, blank=True)
    culture_type = models.CharField(max_length=50, choices=CULTURE_TYPES)
    description = models.TextField()
    short_description = models.CharField(max_length=300)
    image = models.ImageField(upload_to='culture/')
    is_featured = models.BooleanField(default=False)

    class Meta:
        ordering = ['-is_featured', 'sort_order', 'title']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title


class Event(BaseModel):
    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True, blank=True)
    description = models.TextField()
    short_description = models.CharField(max_length=300, blank=True)
    image = models.ImageField(upload_to='events/')
    start_date = models.DateTimeField()
    end_date = models.DateTimeField(null=True, blank=True)
    location = models.CharField(max_length=200)
    registration_url = models.URLField(blank=True, help_text="Registration placeholder URL")
    is_upcoming = models.BooleanField(default=True)
    is_featured = models.BooleanField(default=False)

    class Meta:
        ordering = ['start_date']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title


class BlogCategory(BaseModel):
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True, blank=True)
    description = models.TextField(blank=True)

    class Meta:
        verbose_name_plural = "Blog Categories"
        ordering = ['name']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Blog(BaseModel):
    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True, blank=True)
    category = models.ForeignKey(BlogCategory, on_delete=models.SET_NULL, null=True, related_name='blogs')
    tags = models.ManyToManyField(Tag, blank=True, related_name='blogs')
    author = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    featured_image = models.ImageField(upload_to='blog/')
    thumbnail_image = models.ImageField(upload_to='blog/thumbnails/', blank=True)
    short_description = models.TextField(max_length=300)
    content = models.TextField()
    reading_time = models.IntegerField(help_text="Reading time in minutes", default=5)
    is_featured = models.BooleanField(default=False)
    allow_comments = models.BooleanField(default=True)
    meta_title = models.CharField(max_length=60, blank=True)
    meta_description = models.CharField(max_length=160, blank=True)
    published_at = models.DateTimeField(default=timezone.now)
    visit_count = models.IntegerField(default=0)

    class Meta:
        ordering = ['-published_at']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        if not self.thumbnail_image and self.featured_image:
            self.thumbnail_image = self.featured_image
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title


class Gallery(BaseModel):
    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True, blank=True)
    description = models.TextField(blank=True)
    cover_image = models.ImageField(upload_to='gallery/covers/')

    class Meta:
        verbose_name_plural = "Galleries"
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title


class GalleryImage(models.Model):
    gallery = models.ForeignKey(Gallery, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='gallery/')
    thumbnail = models.ImageField(upload_to='gallery/thumbnails/', blank=True)
    alt_text = models.CharField(max_length=200, blank=True)
    caption = models.TextField(blank=True)
    sort_order = models.IntegerField(default=0)
    is_video = models.BooleanField(default=False)
    video_url = models.URLField(blank=True, help_text="YouTube/Vimeo URL for video items")

    class Meta:
        ordering = ['sort_order']


class VideoHighlight(BaseModel):
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    video_url = models.URLField(help_text="YouTube/Vimeo URL")
    thumbnail = models.ImageField(upload_to='videos/thumbnails/', blank=True)
    is_featured = models.BooleanField(default=False)
    duration = models.CharField(max_length=20, blank=True, help_text="e.g., 3:45")

    class Meta:
        ordering = ['-is_featured', '-created_at']

    def __str__(self):
        return self.title


class Testimonial(BaseModel):
    name = models.CharField(max_length=100)
    title = models.CharField(max_length=200, blank=True, help_text="e.g., Traveler from Kathmandu")
    avatar = models.ImageField(upload_to='testimonials/', blank=True)
    content = models.TextField()
    rating = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)], default=5)
    is_featured = models.BooleanField(default=False)

    class Meta:
        ordering = ['-is_featured', '-created_at']

    def __str__(self):
        return self.name


class ContactMessage(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    subject = models.CharField(max_length=200, blank=True)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} - {self.subject or 'No Subject'}"


class CommunityStory(BaseModel):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]

    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True, blank=True)
    author_name = models.CharField(max_length=100)
    author_email = models.EmailField()
    content = models.TextField()
    short_description = models.CharField(max_length=300, blank=True)
    cover_image = models.ImageField(upload_to='stories/')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    is_featured = models.BooleanField(default=False)

    class Meta:
        verbose_name_plural = "Community Stories"
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)[:50]
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title


class StoryImage(models.Model):
    story = models.ForeignKey(CommunityStory, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='stories/gallery/')
    caption = models.CharField(max_length=300, blank=True)


class BusinessCategory(BaseModel):
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True, blank=True)
    icon = models.CharField(max_length=50, blank=True, help_text="Font Awesome icon")
    description = models.TextField(blank=True)

    class Meta:
        verbose_name_plural = "Business Categories"
        ordering = ['name']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Business(BaseModel):
    LISTING_TYPES = [
        ('hotel', 'Hotel'),
        ('homestay', 'Homestay'),
        ('restaurant', 'Restaurant'),
        ('travel_agency', 'Travel Agency'),
        ('vehicle_rental', 'Vehicle Rental'),
        ('guide', 'Guide'),
        ('adventure_operator', 'Adventure Operator'),
        ('other', 'Other'),
    ]

    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True, blank=True)
    listing_type = models.CharField(max_length=50, choices=LISTING_TYPES)
    category = models.ForeignKey(BusinessCategory, on_delete=models.SET_NULL, null=True, related_name='businesses')
    description = models.TextField()
    short_description = models.CharField(max_length=300, blank=True)
    logo = models.ImageField(upload_to='business/logos/', blank=True)
    cover_image = models.ImageField(upload_to='business/covers/')
    phone = models.CharField(max_length=50, blank=True)
    email = models.EmailField(blank=True)
    website = models.URLField(blank=True)
    address = models.CharField(max_length=300, blank=True)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    is_featured = models.BooleanField(default=False)
    is_sponsored = models.BooleanField(default=False)
    is_premium = models.BooleanField(default=False)
    average_rating = models.DecimalField(max_digits=3, decimal_places=2, default=0)
    review_count = models.IntegerField(default=0)

    class Meta:
        verbose_name_plural = "Businesses"
        ordering = ['-is_featured', '-is_premium', 'title']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title


class BusinessImage(models.Model):
    business = models.ForeignKey(Business, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='business/gallery/')
    alt_text = models.CharField(max_length=200, blank=True)
    sort_order = models.IntegerField(default=0)

    class Meta:
        ordering = ['sort_order']


class BusinessReview(BaseModel):
    business = models.ForeignKey(Business, on_delete=models.CASCADE, related_name='reviews')
    author_name = models.CharField(max_length=100)
    author_email = models.EmailField()
    rating = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    comment = models.TextField()
    is_approved = models.BooleanField(default=False)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.author_name} - {self.business.title}"


class TravelPackage(BaseModel):
    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True, blank=True)
    destination = models.ForeignKey(Destination, on_delete=models.SET_NULL, null=True, related_name='packages')
    description = models.TextField()
    short_description = models.CharField(max_length=300, blank=True)
    image = models.ImageField(upload_to='packages/')
    duration = models.CharField(max_length=100)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    discounted_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    includes = models.TextField(blank=True, help_text="Comma-separated list of inclusions")
    itinerary = models.TextField(blank=True)
    max_people = models.IntegerField(default=10)
    is_featured = models.BooleanField(default=False)

    class Meta:
        ordering = ['-is_featured', 'sort_order']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title


class BookingInquiry(models.Model):
    package = models.ForeignKey(TravelPackage, on_delete=models.SET_NULL, null=True, blank=True)
    name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=50)
    check_in = models.DateField(null=True, blank=True)
    check_out = models.DateField(null=True, blank=True)
    guests = models.IntegerField(default=1)
    message = models.TextField(blank=True)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = "Booking inquiries"

    def __str__(self):
        return f"{self.name} - {self.package or 'General Inquiry'}"


class NewsletterSubscriber(models.Model):
    email = models.EmailField(unique=True)
    is_active = models.BooleanField(default=True)
    subscribed_at = models.DateTimeField(auto_now_add=True)
    unsubscribe_token = models.CharField(max_length=100, blank=True)

    class Meta:
        ordering = ['-subscribed_at']

    def __str__(self):
        return self.email


class MonthlyTheme(BaseModel):
    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True, blank=True)
    month = models.CharField(max_length=20, help_text="Month name e.g., January")
    year = models.IntegerField()
    description = models.TextField()
    image = models.ImageField(upload_to='themes/', blank=True)
    is_active = models.BooleanField(default=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.title} - {self.month} {self.year}"


class WeeklyTheme(BaseModel):
    monthly_theme = models.ForeignKey(MonthlyTheme, on_delete=models.CASCADE, related_name='weekly_themes')
    title = models.CharField(max_length=200)
    week_number = models.IntegerField(help_text="1-4 for week of month")
    description = models.TextField()
    image = models.ImageField(upload_to='themes/weekly/', blank=True)

    class Meta:
        ordering = ['week_number']

    def __str__(self):
        return f"Week {self.week_number}: {self.title}"


class SocialMediaPost(BaseModel):
    PLATFORM_CHOICES = [
        ('facebook', 'Facebook'),
        ('instagram', 'Instagram'),
        ('tiktok', 'TikTok'),
        ('youtube', 'YouTube'),
    ]

    POST_TYPES = [
        ('image', 'Image'),
        ('video', 'Video'),
        ('carousel', 'Carousel'),
        ('story', 'Story'),
        ('text', 'Text Post'),
        ('reel', 'Reel'),
        ('short', 'Short'),
    ]

    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('scheduled', 'Scheduled'),
        ('published', 'Published'),
    ]

    title = models.CharField(max_length=200)
    platform = models.CharField(max_length=20, choices=PLATFORM_CHOICES)
    post_type = models.CharField(max_length=20, choices=POST_TYPES)
    topic = models.CharField(max_length=200, blank=True)
    caption = models.TextField(blank=True)
    hashtags = models.CharField(max_length=500, blank=True)
    media_file = models.FileField(upload_to='social/', blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    scheduled_date = models.DateTimeField(null=True, blank=True)
    published_date = models.DateTimeField(null=True, blank=True)
    repurposed_from = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True, related_name='repurposed_posts')

    class Meta:
        ordering = ['-scheduled_date', '-created_at']

    def __str__(self):
        return f"{self.get_platform_display()} - {self.title}"


class Poll(BaseModel):
    question = models.CharField(max_length=300)
    is_active = models.BooleanField(default=True)
    ends_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.question


class PollOption(models.Model):
    poll = models.ForeignKey(Poll, on_delete=models.CASCADE, related_name='options')
    text = models.CharField(max_length=200)
    vote_count = models.IntegerField(default=0)

    def __str__(self):
        return self.text


class Quiz(BaseModel):
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name_plural = "Quizzes"
        ordering = ['-created_at']

    def __str__(self):
        return self.title


class QuizQuestion(models.Model):
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name='questions')
    question = models.TextField()
    option_a = models.CharField(max_length=200)
    option_b = models.CharField(max_length=200)
    option_c = models.CharField(max_length=200)
    option_d = models.CharField(max_length=200)
    correct_answer = models.CharField(max_length=1, choices=[('A', 'A'), ('B', 'B'), ('C', 'C'), ('D', 'D')])
    sort_order = models.IntegerField(default=0)

    class Meta:
        ordering = ['sort_order']


class PhotoContest(BaseModel):
    title = models.CharField(max_length=200)
    description = models.TextField()
    image = models.ImageField(upload_to='contests/')
    author_name = models.CharField(max_length=100)
    author_email = models.EmailField()
    is_winner = models.BooleanField(default=False)
    is_approved = models.BooleanField(default=False)
    vote_count = models.IntegerField(default=0)

    class Meta:
        ordering = ['-vote_count', '-created_at']

    def __str__(self):
        return self.title


class AdSpace(BaseModel):
    POSITION_CHOICES = [
        ('header', 'Header'),
        ('sidebar', 'Sidebar'),
        ('footer', 'Footer'),
        ('between_content', 'Between Content'),
    ]

    title = models.CharField(max_length=200)
    image = models.ImageField(upload_to='ads/')
    url = models.URLField()
    position = models.CharField(max_length=50, choices=POSITION_CHOICES)
    is_active = models.BooleanField(default=True)
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)

    class Meta:
        ordering = ['sort_order']

    def __str__(self):
        return self.title


class SiteSetting(models.Model):
    key = models.CharField(max_length=100, unique=True)
    value = models.TextField()
    description = models.TextField(blank=True)

    class Meta:
        ordering = ['key']

    def __str__(self):
        return self.key

    @classmethod
    def get_setting(cls, key, default=''):
        try:
            return cls.objects.get(key=key).value
        except cls.DoesNotExist:
            return default


class BlogComment(models.Model):
    blog = models.ForeignKey(Blog, on_delete=models.CASCADE, related_name='comments')
    name = models.CharField(max_length=100)
    email = models.EmailField()
    content = models.TextField()
    is_approved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f"{self.name} on {self.blog.title}"


class Rating(models.Model):
    content_type = models.CharField(max_length=50, help_text="e.g., destination, adventure")
    content_id = models.IntegerField()
    user_name = models.CharField(max_length=100)
    rating = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.content_type} #{self.content_id} - {self.rating}/5"


# ─── PHASE 1: NEW CONTENT MODELS FOR SEO CLUSTERS ───

class CasteCommunity(BaseModel):
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True, blank=True)
    description = models.TextField()
    history = models.TextField(blank=True, help_text="Historical background and origins")
    traditions = models.TextField(blank=True, help_text="Customs, rituals, and traditions")
    population_estimate = models.CharField(max_length=100, blank=True, help_text="e.g., ~50,000 in Far West")
    main_occupations = models.TextField(blank=True, help_text="Traditional and modern occupations")
    festivals = models.TextField(blank=True, help_text="Major festivals celebrated")
    notable_people = models.TextField(blank=True, help_text="Famous people from this community")
    region = models.CharField(max_length=200, blank=True, help_text="Districts/areas: Bajhang, Doti, Achham, etc.")
    hero_image = models.ImageField(upload_to='caste/hero/', blank=True)
    thumbnail_image = models.ImageField(upload_to='caste/thumbnails/', blank=True)
    is_featured = models.BooleanField(default=False)
    meta_title = models.CharField(max_length=60, blank=True)
    meta_description = models.CharField(max_length=160, blank=True)
    visit_count = models.IntegerField(default=0)

    class Meta:
        verbose_name_plural = "Caste Communities"
        ordering = ['-is_featured', 'sort_order', 'name']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        if not self.thumbnail_image and self.hero_image:
            self.thumbnail_image = self.hero_image
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class CasteCommunityImage(models.Model):
    community = models.ForeignKey(CasteCommunity, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='caste/gallery/')
    alt_text = models.CharField(max_length=200, blank=True)
    caption = models.CharField(max_length=300, blank=True)
    sort_order = models.IntegerField(default=0)

    class Meta:
        ordering = ['sort_order']

    def __str__(self):
        return f"{self.community.name} - Image {self.id}"


class Festival(BaseModel):
    FESTIVAL_TYPES = [
        ('religious', 'Religious'),
        ('cultural', 'Cultural'),
        ('agricultural', 'Agricultural'),
        ('national', 'National/Historical'),
    ]

    name = models.CharField(max_length=200)
    slug = models.SlugField(unique=True, blank=True)
    festival_type = models.CharField(max_length=20, choices=FESTIVAL_TYPES)
    description = models.TextField()
    short_description = models.CharField(max_length=300)
    significance = models.TextField(blank=True, help_text="Why this festival matters")
    rituals = models.TextField(blank=True, help_text="Key rituals and practices")
    start_month = models.IntegerField(help_text="Month (1-12)", validators=[MinValueValidator(1), MaxValueValidator(12)])
    start_day = models.IntegerField(help_text="Day of month", validators=[MinValueValidator(1), MaxValueValidator(31)])
    end_month = models.IntegerField(null=True, blank=True, help_text="End month (if multi-day)", validators=[MinValueValidator(1), MaxValueValidator(12)])
    end_day = models.IntegerField(null=True, blank=True, help_text="End day (if multi-day)", validators=[MinValueValidator(1), MaxValueValidator(31)])
    location = models.CharField(max_length=200, help_text="Specific temple, village, or region")
    districts = models.CharField(max_length=300, blank=True, help_text="Comma-separated: Bajhang, Doti, Achham, etc.")
    image = models.ImageField(upload_to='festivals/')
    is_recurring = models.BooleanField(default=True, help_text="Annual recurring festival")
    is_featured = models.BooleanField(default=False)
    meta_title = models.CharField(max_length=60, blank=True)
    meta_description = models.CharField(max_length=160, blank=True)

    class Meta:
        ordering = ['start_month', 'start_day', 'name']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.name} ({self.get_festival_type_display()})"


class FestivalImage(models.Model):
    festival = models.ForeignKey(Festival, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='festivals/gallery/')
    alt_text = models.CharField(max_length=200, blank=True)
    caption = models.CharField(max_length=300, blank=True)
    sort_order = models.IntegerField(default=0)

    class Meta:
        ordering = ['sort_order']

    def __str__(self):
        return f"{self.festival.name} - Image {self.id}"


class HiddenGem(BaseModel):
    GEM_TYPES = [
        ('lake', 'Lake / Sarovar'),
        ('viewpoint', 'Viewpoint / Peak'),
        ('village', 'Hidden Village'),
        ('temple', 'Temple / Shrine'),
        ('cave', 'Cave / Cavern'),
        ('waterfall', 'Waterfall'),
        ('meadow', 'Meadow / Pasture'),
        ('pass', 'Mountain Pass'),
        ('hot_spring', 'Hot Spring'),
        ('river', 'River Section'),
    ]

    DIFFICULTY_LEVELS = [
        ('easy', 'Easy - Road Access'),
        ('moderate', 'Moderate - Short Hike'),
        ('hard', 'Hard - Day Trek'),
        ('expert', 'Expert - Multi-day Trek'),
    ]

    name = models.CharField(max_length=200)
    slug = models.SlugField(unique=True, blank=True)
    gem_type = models.CharField(max_length=20, choices=GEM_TYPES)
    district = models.CharField(max_length=100, help_text="District: Bajhang, Doti, Achham, Baitadi, Dadeldhura, Darchula, Bajura, Kailali, Kanchanpur")
    municipality = models.CharField(max_length=100, blank=True, help_text="Rural Municipality or Municipality")
    ward = models.CharField(max_length=50, blank=True, help_text="Ward number")
    short_description = models.CharField(max_length=300)
    description = models.TextField()
    history_significance = models.TextField(blank=True, help_text="Historical or cultural significance")
    how_to_reach = models.TextField(help_text="Detailed directions from nearest town/roadhead")
    best_time = models.CharField(max_length=100, help_text="e.g., March-May, Sep-Nov")
    difficulty = models.CharField(max_length=20, choices=DIFFICULTY_LEVELS)
    altitude = models.IntegerField(null=True, blank=True, help_text="Altitude in meters")
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    hero_image = models.ImageField(upload_to='gems/hero/')
    thumbnail_image = models.ImageField(upload_to='gems/thumbnails/', blank=True)
    nearest_town = models.CharField(max_length=100, blank=True, help_text="Nearest town with facilities")
    accommodation_info = models.TextField(blank=True, help_text="Homestays, camping, nearby hotels")
    permits_required = models.TextField(blank=True, help_text="Any permits needed")
    is_featured = models.BooleanField(default=False)
    is_hidden = models.BooleanField(default=True, help_text="Truly off-the-beaten-path")
    meta_title = models.CharField(max_length=60, blank=True)
    meta_description = models.CharField(max_length=160, blank=True)
    visit_count = models.IntegerField(default=0)

    class Meta:
        ordering = ['-is_featured', 'sort_order', 'district', 'name']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        if not self.thumbnail_image and self.hero_image:
            self.thumbnail_image = self.hero_image
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.name} ({self.district})"


class HiddenGemImage(models.Model):
    gem = models.ForeignKey(HiddenGem, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='gems/gallery/')
    alt_text = models.CharField(max_length=200, blank=True)
    caption = models.CharField(max_length=300, blank=True)
    sort_order = models.IntegerField(default=0)

    class Meta:
        ordering = ['sort_order']

    def __str__(self):
        return f"{self.gem.name} - Image {self.id}"


class Itinerary(BaseModel):
    DIFFICULTY_LEVELS = [
        ('easy', 'Easy - Suitable for All'),
        ('moderate', 'Moderate - Some Fitness Required'),
        ('hard', 'Hard - Good Fitness Required'),
        ('expert', 'Expert - High Fitness & Experience'),
    ]

    REGIONS = [
        ('bajhang', 'Bajhang District'),
        ('saipal', 'Saipal Region'),
        ('api', 'Api Region'),
        ('khaptad', 'Khaptad Region'),
        ('ramaroshan', 'Ramaroshan Region'),
        ('farwest', 'Far West Nepal (Multi-district)'),
        ('sudurpashchim', 'Sudurpashchim Province'),
    ]

    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True, blank=True)
    duration_days = models.IntegerField(help_text="Number of days")
    region = models.CharField(max_length=20, choices=REGIONS)
    difficulty = models.CharField(max_length=20, choices=DIFFICULTY_LEVELS)
    best_season = models.CharField(max_length=100, help_text="e.g., March-May, Sep-Nov")
    overview = models.TextField(help_text="Brief summary of the itinerary")
    day_by_day = models.JSONField(help_text="Array of day objects: [{day: 1, title: '...', description: '...', distance_km: 10, altitude_gain: 500, overnight: '...'}]")
    includes = models.TextField(blank=True, help_text="Comma-separated: accommodation, meals, guide, permits, transport")
    excludes = models.TextField(blank=True, help_text="Comma-separated: personal expenses, insurance, tips, etc.")
    price_estimate = models.CharField(max_length=100, blank=True, help_text="e.g., NPR 25,000-35,000 per person")
    hero_image = models.ImageField(upload_to='itineraries/hero/')
    thumbnail_image = models.ImageField(upload_to='itineraries/thumbnails/', blank=True)
    is_featured = models.BooleanField(default=False)
    meta_title = models.CharField(max_length=60, blank=True)
    meta_description = models.CharField(max_length=160, blank=True)

    class Meta:
        ordering = ['-is_featured', 'sort_order', 'duration_days', 'title']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        if not self.thumbnail_image and self.hero_image:
            self.thumbnail_image = self.hero_image
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.title} ({self.duration_days} days)"


class ItineraryImage(models.Model):
    itinerary = models.ForeignKey(Itinerary, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='itineraries/gallery/')
    alt_text = models.CharField(max_length=200, blank=True)
    caption = models.CharField(max_length=300, blank=True)
    day_number = models.IntegerField(null=True, blank=True, help_text="Which day this image represents")
    sort_order = models.IntegerField(default=0)

    class Meta:
        ordering = ['sort_order']

    def __str__(self):
        return f"{self.itinerary.title} - Image {self.id}"


class AffiliatePartner(BaseModel):
    PARTNER_TYPES = [
        ('booking', 'Booking Platform (Hotels/Flights)'),
        ('gear', 'Outdoor Gear & Equipment'),
        ('insurance', 'Travel Insurance'),
        ('guide', 'Guide & Porter Service'),
        ('homestay', 'Homestay Network'),
        ('transport', 'Transport Service'),
        ('permit', 'Permit Agency'),
        ('other', 'Other'),
    ]

    name = models.CharField(max_length=200)
    slug = models.SlugField(unique=True, blank=True)
    partner_type = models.CharField(max_length=20, choices=PARTNER_TYPES)
    affiliate_url = models.URLField(help_text="Full affiliate tracking URL")
    logo = models.ImageField(upload_to='partners/logos/', blank=True)
    description = models.TextField(blank=True)
    commission_rate = models.CharField(max_length=50, blank=True, help_text="e.g., 5% per booking, $10 per signup")
    cookie_duration = models.CharField(max_length=50, blank=True, help_text="e.g., 30 days")
    is_active = models.BooleanField(default=True)
    is_featured = models.BooleanField(default=False)
    sort_order = models.IntegerField(default=0)
    meta_title = models.CharField(max_length=60, blank=True)
    meta_description = models.CharField(max_length=160, blank=True)

    class Meta:
        ordering = ['-is_featured', 'sort_order', 'name']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.name} ({self.get_partner_type_display()})"

    @property
    def partner_type_icon(self):
        """Return Font Awesome icon class for partner type."""
        icons = {
            'booking': 'hotel',
            'gear': 'hiking',
            'insurance': 'shield-alt',
            'guide': 'user-tie',
            'homestay': 'home',
            'transport': 'bus',
            'permit': 'file-alt',
            'other': 'link',
        }
        return icons.get(self.partner_type, 'link')


# ─── USER ACCOUNT MODELS (Phase 5) ───
from .models_user import (
    User, UserAddress, TravelPreference, UserBookmark, UserVisit,
    UserWishlist, UserNotification, UserFollow, UserReview, ReviewHelpfulness
)
