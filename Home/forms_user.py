"""
Forms for User Account & Personalization
"""
from django import forms
from django.contrib.auth.forms import UserCreationForm, UserChangeForm, PasswordChangeForm
from django.contrib.auth import get_user_model
from .models_user import (
    User as CustomUser, UserAddress, TravelPreference, UserBookmark, UserVisit,
    UserWishlist, UserNotification, UserFollow, UserReview
)

User = get_user_model()


class CustomUserCreationForm(UserCreationForm):
    """Custom user registration form with travel preferences"""
    
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your email address'
        })
    )
    username = forms.CharField(
        max_length=150,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Choose a username'
        })
    )
    first_name = forms.CharField(
        max_length=150,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'First name'
        })
    )
    last_name = forms.CharField(
        max_length=150,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Last name'
        })
    )
    password1 = forms.CharField(
        label="Password",
        strip=False,
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Create a password'
        }),
    )
    password2 = forms.CharField(
        label="Confirm Password",
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Confirm your password'
        }),
        strip=False,
    )
    
    # Optional travel preferences during signup
    travel_styles = forms.MultipleChoiceField(
        choices=CustomUser.TRAVEL_STYLES,
        required=False,
        widget=forms.CheckboxSelectMultiple(attrs={'class': 'travel-style-checkbox'}),
        label="What type of traveler are you?"
    )
    preferred_regions = forms.MultipleChoiceField(
        choices=[
            ('bajhang', 'Bajhang District'),
            ('saipal', 'Saipal Region'),
            ('api', 'Api Region'),
            ('khaptad', 'Khaptad Region'),
            ('ramaroshan', 'Ramaroshan Region'),
            ('farwest', 'Far West Nepal (Multi-district)'),
            ('sudurpashchim', 'Sudurpashchim Province'),
        ],
        required=False,
        widget=forms.CheckboxSelectMultiple(attrs={'class': 'region-checkbox'}),
        label="Which regions interest you?"
    )
    fitness_level = forms.ChoiceField(
        choices=[
            ('', 'Select fitness level'),
            ('beginner', 'Beginner - Easy walks'),
            ('moderate', 'Moderate - Day hikes'),
            ('fit', 'Fit - Multi-day treks'),
            ('expert', 'Expert - High altitude expeditions'),
        ],
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'}),
        label="Your fitness level for trekking"
    )
    
    class Meta:
        model = CustomUser
        fields = ('email', 'username', 'first_name', 'last_name', 'password1', 'password2')
    
    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']
        if commit:
            user.save()
            # Save travel preferences
            from .models_user import TravelPreference
            TravelPreference.objects.create(
                user=user,
                trekking_score=80 if 'trekking' in self.cleaned_data.get('travel_styles', []) else 30,
                cultural_score=80 if 'cultural' in self.cleaned_data.get('travel_styles', []) else 30,
                adventure_score=80 if 'adventure' in self.cleaned_data.get('travel_styles', []) else 30,
            )
        return user


class CustomUserChangeForm(UserChangeForm):
    """Custom user profile update form"""
    
    class Meta:
        model = CustomUser
        fields = (
            'email', 'username', 'first_name', 'last_name',
            'bio', 'avatar', 'date_of_birth', 'gender', 'nationality', 'languages',
            'phone', 'whatsapp', 'website',
            'travel_styles', 'preferred_regions', 'max_altitude', 'fitness_level',
            'dietary_restrictions', 'medical_conditions',
            'typical_budget_range', 'preferred_accommodation',
            'email_notifications', 'push_notifications', 'newsletter_subscribed',
            'newsletter_frequency', 'booking_updates', 'price_alerts',
            'festival_reminders', 'community_updates',
            'profile_visibility', 'show_email', 'show_phone',
            'show_travel_history', 'show_wishlist',
        )
        widgets = {
            'bio': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'date_of_birth': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'languages': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., en, ne, hi'}),
            'travel_styles': forms.CheckboxSelectMultiple(),
            'preferred_regions': forms.CheckboxSelectMultiple(),
            'preferred_accommodation': forms.CheckboxSelectMultiple(),
            'dietary_restrictions': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'medical_conditions': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
        }


class UserProfileForm(forms.ModelForm):
    """Simplified profile form for frontend"""
    
    class Meta:
        model = CustomUser
        fields = (
            'first_name', 'last_name', 'bio', 'avatar', 'date_of_birth',
            'gender', 'nationality', 'languages',
            'phone', 'whatsapp', 'website',
            'travel_styles', 'preferred_regions', 'max_altitude', 'fitness_level',
            'dietary_restrictions', 'medical_conditions',
            'typical_budget_range', 'preferred_accommodation',
            'email_notifications', 'push_notifications', 'newsletter_subscribed',
            'newsletter_frequency', 'booking_updates', 'price_alerts',
            'festival_reminders', 'community_updates',
            'profile_visibility', 'show_email', 'show_phone',
            'show_travel_history', 'show_wishlist',
        )
        widgets = {
            'bio': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Tell us about yourself...'}),
            'date_of_birth': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'languages': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., en, ne, hi'}),
            'travel_styles': forms.CheckboxSelectMultiple(attrs={'class': 'travel-style-checkbox'}),
            'preferred_regions': forms.CheckboxSelectMultiple(attrs={'class': 'region-checkbox'}),
            'preferred_accommodation': forms.CheckboxSelectMultiple(attrs={'class': 'accommodation-checkbox'}),
            'dietary_restrictions': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Any dietary restrictions?'}),
            'medical_conditions': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Any medical conditions we should know about for treks?'}),
            'max_altitude': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Maximum altitude in meters', 'min': '0', 'max': '9000'}),
            'fitness_level': forms.Select(attrs={'class': 'form-select'}),
            'typical_budget_range': forms.Select(attrs={'class': 'form-select'}),
            'newsletter_frequency': forms.Select(attrs={'class': 'form-select'}),
        }


class UserAddressForm(forms.ModelForm):
    """Form for user addresses"""
    
    class Meta:
        model = UserAddress
        fields = (
            'address_type', 'is_default', 'full_name', 'phone',
            'address_line_1', 'address_line_2', 'city', 'state',
            'postal_code', 'country'
        )
        widgets = {
            'address_type': forms.Select(attrs={'class': 'form-select'}),
            'full_name': forms.TextInput(attrs={'class': 'form-control'}),
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
            'address_line_1': forms.TextInput(attrs={'class': 'form-control'}),
            'address_line_2': forms.TextInput(attrs={'class': 'form-control'}),
            'city': forms.TextInput(attrs={'class': 'form-control'}),
            'state': forms.TextInput(attrs={'class': 'form-control'}),
            'postal_code': forms.TextInput(attrs={'class': 'form-control'}),
            'country': forms.TextInput(attrs={'class': 'form-control'}),
        }


class TravelPreferenceForm(forms.ModelForm):
    """Form for travel preferences"""
    
    class Meta:
        model = TravelPreference
        fields = (
            'trekking_score', 'cultural_score', 'wildlife_score', 'adventure_score',
            'relaxation_score', 'photography_score', 'spiritual_score', 'food_score',
            'preferred_months', 'trip_duration_preference', 'travel_companions',
            'interests', 'mobility_limitations', 'requires_accessibility',
        )
        widgets = {
            'trekking_score': forms.NumberInput(attrs={'class': 'form-control', 'type': 'range', 'min': '0', 'max': '100'}),
            'cultural_score': forms.NumberInput(attrs={'class': 'form-control', 'type': 'range', 'min': '0', 'max': '100'}),
            'wildlife_score': forms.NumberInput(attrs={'class': 'form-control', 'type': 'range', 'min': '0', 'max': '100'}),
            'adventure_score': forms.NumberInput(attrs={'class': 'form-control', 'type': 'range', 'min': '0', 'max': '100'}),
            'relaxation_score': forms.NumberInput(attrs={'class': 'form-control', 'type': 'range', 'min': '0', 'max': '100'}),
            'photography_score': forms.NumberInput(attrs={'class': 'form-control', 'type': 'range', 'min': '0', 'max': '100'}),
            'spiritual_score': forms.NumberInput(attrs={'class': 'form-control', 'type': 'range', 'min': '0', 'max': '100'}),
            'food_score': forms.NumberInput(attrs={'class': 'form-control', 'type': 'range', 'min': '0', 'max': '100'}),
            'preferred_months': forms.CheckboxSelectMultiple(choices=[
                (1, 'January'), (2, 'February'), (3, 'March'), (4, 'April'),
                (5, 'May'), (6, 'June'), (7, 'July'), (8, 'August'),
                (9, 'September'), (10, 'October'), (11, 'November'), (12, 'December'),
            ]),
            'trip_duration_preference': forms.Select(attrs={'class': 'form-select'}),
            'travel_companions': forms.CheckboxSelectMultiple(choices=[
                ('solo', 'Solo'), ('partner', 'Partner'), ('family', 'Family'),
                ('friends', 'Friends'), ('group', 'Organized Group'),
            ]),
            'interests': forms.CheckboxSelectMultiple(choices=[
                ('birdwatching', 'Birdwatching'), ('meditation', 'Meditation/Yoga'),
                ('volunteering', 'Volunteering'), ('homestays', 'Homestays'),
                ('festivals', 'Festivals'), ('photography', 'Photography'),
                ('local_food', 'Local Food'), ('history', 'History/Culture'),
                ('adrenaline', 'Adrenaline Sports'), ('spiritual', 'Spiritual Retreats'),
            ]),
            'mobility_limitations': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
        }


class UserBookmarkForm(forms.ModelForm):
    """Form for bookmarking content"""
    
    class Meta:
        model = UserBookmark
        fields = ('note', 'tags')
        widgets = {
            'note': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Add a personal note...'}),
            'tags': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Comma-separated tags (e.g., want-to-visit, planned, favorite)'}),
        }
    
    def clean_tags(self):
        tags = self.cleaned_data.get('tags', '')
        if tags:
            return [tag.strip() for tag in tags.split(',') if tag.strip()]
        return []


class UserVisitForm(forms.ModelForm):
    """Form for logging visits"""
    
    class Meta:
        model = UserVisit
        fields = (
            'visit_type', 'visited_at', 'duration_days',
            'rating', 'review', 'photos', 'companions',
            'highlights', 'challenges', 'tips', 'would_recommend', 'is_public'
        )
        widgets = {
            'visit_type': forms.Select(attrs={'class': 'form-select'}),
            'visited_at': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'duration_days': forms.NumberInput(attrs={'class': 'form-control', 'min': '1'}),
            'rating': forms.Select(choices=[(i, f'{i} Star{"s" if i > 1 else ""}') for i in range(1, 6)], attrs={'class': 'form-select'}),
            'review': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Share your experience...'}),
            'photos': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Photo URLs (one per line)'}),
            'companions': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Who did you travel with?'}),
            'highlights': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Comma-separated highlights'}),
            'challenges': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Comma-separated challenges'}),
            'tips': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Tips for other travelers...'}),
        }
    
    def clean_photos(self):
        photos = self.cleaned_data.get('photos', '')
        if photos:
            urls = [url.strip() for url in photos.split('\n') if url.strip()]
            return [{'url': url, 'caption': ''} for url in urls]
        return []


class UserWishlistForm(forms.ModelForm):
    """Form for wishlist trips"""
    
    class Meta:
        model = UserWishlist
        fields = (
            'title', 'description', 'itinerary', 'destinations',
            'target_start_date', 'target_end_date', 'flexible_dates',
            'estimated_budget', 'currency', 'status', 'priority',
            'accommodation_preference', 'transport_preference',
            'required_permits', 'notes', 'is_public'
        )
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'My Dream Trip to...'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'destinations': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Enter destination names, one per line'}),
            'target_start_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'target_end_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'estimated_budget': forms.NumberInput(attrs={'class': 'form-control', 'step': '1000'}),
            'currency': forms.Select(attrs={'class': 'form-select'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
            'priority': forms.Select(choices=[(i, f'Priority {i}') for i in range(1, 6)], attrs={'class': 'form-select'}),
            'accommodation_preference': forms.CheckboxSelectMultiple(choices=[
                ('hotel', 'Hotel'), ('homestay', 'Homestay'), ('camping', 'Camping'),
                ('guesthouse', 'Guesthouse'), ('lodge', 'Lodge/Teahouse'),
            ]),
            'transport_preference': forms.CheckboxSelectMultiple(choices=[
                ('flight', 'Flight'), ('bus', 'Bus/Coach'), ('jeep', 'Private Jeep'),
                ('train', 'Train'), ('helicopter', 'Helicopter'), ('trekking', 'Trekking'),
            ]),
            'required_permits': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'List required permits (e.g., TIMS, Restricted Area Permit)'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Additional notes...'}),
        }


class UserNotificationPreferenceForm(forms.ModelForm):
    """Form for notification preferences"""
    
    class Meta:
        model = CustomUser
        fields = (
            'email_notifications', 'push_notifications', 'newsletter_subscribed',
            'newsletter_frequency', 'booking_updates', 'price_alerts',
            'festival_reminders', 'community_updates',
        )
        widgets = {
            'newsletter_frequency': forms.Select(attrs={'class': 'form-select'}),
        }


class UserReviewForm(forms.ModelForm):
    """Form for submitting reviews"""
    
    class Meta:
        model = UserReview
        fields = (
            'review_type', 'object_id', 'overall_rating', 'value_rating',
            'experience_rating', 'service_rating', 'location_rating',
            'title', 'pros', 'cons', 'detailed_review',
            'visited_at', 'duration_days', 'travel_style',
            'photos', 'videos', 'is_verified_visit', 'verification_doc'
        )
        widgets = {
            'review_type': forms.Select(attrs={'class': 'form-select'}),
            'object_id': forms.HiddenInput(),
            'overall_rating': forms.Select(choices=[(i, f'{i} Star{"s" if i > 1 else ""}') for i in range(1, 6)], attrs={'class': 'form-select'}),
            'value_rating': forms.Select(choices=[(i, f'{i} Star{"s" if i > 1 else ""}') for i in range(1, 6)], attrs={'class': 'form-select'}),
            'experience_rating': forms.Select(choices=[(i, f'{i} Star{"s" if i > 1 else ""}') for i in range(1, 6)], attrs={'class': 'form-select'}),
            'service_rating': forms.Select(choices=[(i, f'{i} Star{"s" if i > 1 else ""}') for i in range(1, 6)], attrs={'class': 'form-select'}),
            'location_rating': forms.Select(choices=[(i, f'{i} Star{"s" if i > 1 else ""}') for i in range(1, 6)], attrs={'class': 'form-select'}),
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Summarize your experience'}),
            'pros': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'What did you like?'}),
            'cons': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'What could be improved?'}),
            'detailed_review': forms.Textarea(attrs={'class': 'form-control', 'rows': 6, 'placeholder': 'Share your detailed experience...'}),
            'visited_at': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'duration_days': forms.NumberInput(attrs={'class': 'form-control', 'min': '1'}),
            'travel_style': forms.Select(attrs={'class': 'form-select'}),
            'photos': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Photo URLs (one per line)'}),
        }
    
    def clean_photos(self):
        photos = self.cleaned_data.get('photos', '')
        if photos:
            urls = [url.strip() for url in photos.split('\n') if url.strip()]
            return [{'url': url, 'caption': ''} for url in urls]
        return []