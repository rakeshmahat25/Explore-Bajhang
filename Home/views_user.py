"""
Views for User Account & Personalization - Explore Bajhang
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.views import (
    LoginView, LogoutView, PasswordResetView, PasswordResetDoneView,
    PasswordResetConfirmView, PasswordResetCompleteView
)
from django.contrib.auth.forms import AuthenticationForm, PasswordResetForm, SetPasswordForm
from django.contrib import messages
from django.http import JsonResponse, HttpResponseForbidden, Http404
from django.views.decorators.http import require_POST, require_GET
from django.views.generic import (
    TemplateView, ListView, DetailView, CreateView, UpdateView, DeleteView
)
from django.urls import reverse_lazy, reverse
from django.db.models import Q, Count, Avg
from django.core.paginator import Paginator
from django.utils import timezone
from django.conf import settings

from .models_user import (
    User, UserAddress, TravelPreference, UserBookmark, UserVisit,
    UserWishlist, UserNotification, UserFollow, UserReview, ReviewHelpfulness
)
from .forms_user import (
    CustomUserCreationForm, CustomUserChangeForm, UserProfileForm,
    UserAddressForm, TravelPreferenceForm, UserBookmarkForm,
    UserVisitForm, UserWishlistForm, UserNotificationPreferenceForm,
    UserReviewForm
)
from .models import Destination, HiddenGem, Festival, CasteCommunity, Itinerary, Blog


# ═══════════════════════════════════════════════════════════════════════════════
# Authentication Views
# ═══════════════════════════════════════════════════════════════════════════════

class CustomLoginView(LoginView):
    template_name = 'accounts/login.html'
    authentication_form = AuthenticationForm
    redirect_authenticated_user = True

    def get_success_url(self):
        next_url = self.request.GET.get('next')
        return next_url or reverse('accounts:profile')


class CustomLogoutView(LogoutView):
    next_page = reverse_lazy('Home:home')


class CustomPasswordResetView(PasswordResetView):
    template_name = 'accounts/password_reset.html'
    email_template_name = 'emails/password_reset_email.html'
    subject_template_name = 'emails/password_reset_subject.txt'
    form_class = PasswordResetForm
    success_url = reverse_lazy('accounts:password_reset_done')


class CustomPasswordResetDoneView(PasswordResetDoneView):
    template_name = 'accounts/password_reset_done.html'


class CustomPasswordResetConfirmView(PasswordResetConfirmView):
    template_name = 'accounts/password_reset_confirm.html'
    form_class = SetPasswordForm
    success_url = reverse_lazy('accounts:password_reset_complete')


class CustomPasswordResetCompleteView(PasswordResetCompleteView):
    template_name = 'accounts/password_reset_complete.html'


# View instances for URL routing
login_view = CustomLoginView.as_view()
logout_view = CustomLogoutView.as_view()
password_reset = CustomPasswordResetView.as_view()
password_reset_done = CustomPasswordResetDoneView.as_view()
password_reset_confirm = CustomPasswordResetConfirmView.as_view()
password_reset_complete = CustomPasswordResetCompleteView.as_view()


def register(request):
    """User registration view"""
    if request.user.is_authenticated:
        return redirect('Home:home')

    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Welcome to Explore Bajhang! Your account has been created.')
            return redirect('accounts:profile')
    else:
        form = CustomUserCreationForm()

    return render(request, 'accounts/register.html', {'form': form})


# ═══════════════════════════════════════════════════════════════════════════════
# Profile Management
# ═══════════════════════════════════════════════════════════════════════════════

@login_required
def profile(request):
    """User profile dashboard"""
    user = request.user

    stats = {
        'bookmarks_count': user.bookmarks.count(),
        'visits_count': user.visits.count(),
        'wishlist_count': user.wishlist.count(),
        'reviews_count': user.reviews.count(),
        'followers_count': user.followers.count(),
        'following_count': user.following.count(),
        'notifications_unread': user.notifications.filter(is_read=False).count(),
    }

    recent_bookmarks = user.bookmarks.select_related('content_type')[:5]
    recent_visits = user.visits[:5]
    recent_wishlist = user.wishlist[:3]
    recent_reviews = user.reviews[:3]
    unread_notifications = user.notifications.filter(is_read=False)[:5]

    context = {
        'user_profile': user,
        'stats': stats,
        'recent_bookmarks': recent_bookmarks,
        'recent_visits': recent_visits,
        'recent_wishlist': recent_wishlist,
        'recent_reviews': recent_reviews,
        'unread_notifications': unread_notifications,
    }
    return render(request, 'accounts/profile.html', context)


@login_required
def profile_edit(request):
    """Edit user profile"""
    if request.method == 'POST':
        form = UserProfileForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Your profile has been updated!')
            return redirect('accounts:profile')
    else:
        form = UserProfileForm(instance=request.user)

    travel_pref, _ = TravelPreference.objects.get_or_create(user=request.user)

    context = {
        'form': form,
        'travel_pref': travel_pref,
    }
    return render(request, 'accounts/profile_edit.html', context)


@login_required
def password_change(request):
    """Change password"""
    if request.method == 'POST':
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)
            messages.success(request, 'Your password has been changed!')
            return redirect('accounts:profile')
    else:
        form = PasswordChangeForm(request.user)

    return render(request, 'accounts/password_change.html', {'form': form})


# ═══════════════════════════════════════════════════════════════════════════════
# Address Management
# ═══════════════════════════════════════════════════════════════════════════════

@login_required
def address_list(request):
    addresses = request.user.addresses.all()
    return render(request, 'accounts/address_list.html', {'addresses': addresses})


@login_required
def address_create(request):
    if request.method == 'POST':
        form = UserAddressForm(request.POST)
        if form.is_valid():
            address = form.save(commit=False)
            address.user = request.user
            if form.cleaned_data['is_default'] or not request.user.addresses.exists():
                request.user.addresses.update(is_default=False)
                address.is_default = True
            address.save()
            messages.success(request, 'Address added successfully!')
            return redirect('accounts:address_list')
    else:
        form = UserAddressForm()
    return render(request, 'accounts/address_form.html', {'form': form, 'action': 'Add'})


@login_required
def address_edit(request, pk):
    address = get_object_or_404(UserAddress, pk=pk, user=request.user)
    if request.method == 'POST':
        form = UserAddressForm(request.POST, instance=address)
        if form.is_valid():
            address = form.save(commit=False)
            if form.cleaned_data['is_default']:
                request.user.addresses.update(is_default=False)
                address.is_default = True
            address.save()
            messages.success(request, 'Address updated successfully!')
            return redirect('accounts:address_list')
    else:
        form = UserAddressForm(instance=address)
    return render(request, 'accounts/address_form.html', {'form': form, 'action': 'Edit', 'address': address})


@login_required
@require_POST
def address_delete(request, pk):
    address = get_object_or_404(UserAddress, pk=pk, user=request.user)
    address.delete()
    messages.success(request, 'Address deleted successfully!')
    return redirect('accounts:address_list')


@login_required
@require_POST
def address_set_default(request, pk):
    address = get_object_or_404(UserAddress, pk=pk, user=request.user)
    request.user.addresses.update(is_default=False)
    address.is_default = True
    address.save()
    messages.success(request, 'Default address updated!')
    return redirect('accounts:address_list')


# ═══════════════════════════════════════════════════════════════════════════════
# Travel Preferences
# ═══════════════════════════════════════════════════════════════════════════════

@login_required
def travel_preferences(request):
    travel_pref, created = TravelPreference.objects.get_or_create(user=request.user)

    if request.method == 'POST':
        form = TravelPreferenceForm(request.POST, instance=travel_pref)
        if form.is_valid():
            form.save()
            messages.success(request, 'Travel preferences updated!')
            return redirect('accounts:travel_preferences')
    else:
        form = TravelPreferenceForm(instance=travel_pref)

    return render(request, 'accounts/travel_preferences.html', {'form': form, 'travel_pref': travel_pref})


# ═══════════════════════════════════════════════════════════════════════════════
# Bookmarks
# ═══════════════════════════════════════════════════════════════════════════════

@login_required
def bookmark_list(request):
    content_type = request.GET.get('type', '')
    bookmarks = request.user.bookmarks.all()

    if content_type:
        bookmarks = bookmarks.filter(content_type=content_type)

    paginator = Paginator(bookmarks, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'content_type': content_type,
        'content_types': UserBookmark.CONTENT_TYPES,
    }
    return render(request, 'accounts/bookmark_list.html', context)


@login_required
@require_POST
def bookmark_add(request):
    content_type = request.POST.get('content_type')
    object_id = request.POST.get('object_id')
    note = request.POST.get('note', '')
    tags = request.POST.get('tags', '')

    if not content_type or not object_id:
        return JsonResponse({'success': False, 'error': 'Missing content_type or object_id'})

    valid_types = dict(UserBookmark.CONTENT_TYPES)
    if content_type not in valid_types:
        return JsonResponse({'success': False, 'error': 'Invalid content type'})

    tag_list = [tag.strip() for tag in tags.split(',') if tag.strip()] if tags else []

    bookmark, created = UserBookmark.objects.get_or_create(
        user=request.user,
        content_type=content_type,
        object_id=object_id,
        defaults={'note': note, 'tags': tag_list}
    )

    if not created:
        bookmark.note = note
        bookmark.tags = tag_list
        bookmark.save()
        message = 'Bookmark updated!'
    else:
        message = 'Bookmark added!'

    return JsonResponse({'success': True, 'message': message, 'created': created})


@login_required
@require_POST
def bookmark_remove(request):
    content_type = request.POST.get('content_type')
    object_id = request.POST.get('object_id')

    if not content_type or not object_id:
        return JsonResponse({'success': False, 'error': 'Missing content_type or object_id'})

    deleted, _ = UserBookmark.objects.filter(
        user=request.user,
        content_type=content_type,
        object_id=object_id
    ).delete()

    if deleted:
        return JsonResponse({'success': True, 'message': 'Bookmark removed!'})
    else:
        return JsonResponse({'success': False, 'error': 'Bookmark not found'})


@login_required
@require_POST
def bookmark_toggle(request):
    content_type = request.POST.get('content_type')
    object_id = request.POST.get('object_id')

    if not content_type or not object_id:
        return JsonResponse({'success': False, 'error': 'Missing content_type or object_id'})

    bookmark, created = UserBookmark.objects.get_or_create(
        user=request.user,
        content_type=content_type,
        object_id=object_id
    )

    if not created:
        bookmark.delete()
        return JsonResponse({'success': True, 'bookmarked': False, 'message': 'Bookmark removed'})
    else:
        return JsonResponse({'success': True, 'bookmarked': True, 'message': 'Bookmark added'})


# ═══════════════════════════════════════════════════════════════════════════════
# Visits (Travel History)
# ═══════════════════════════════════════════════════════════════════════════════

@login_required
def visit_list(request):
    content_type = request.GET.get('type', '')
    visits = request.user.visits.all()

    if content_type:
        visits = visits.filter(content_type=content_type)

    paginator = Paginator(visits, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'content_type': content_type,
        'content_types': UserVisit.CONTENT_TYPES,
    }
    return render(request, 'accounts/visit_list.html', context)


@login_required
def visit_create(request):
    if request.method == 'POST':
        form = UserVisitForm(request.POST)
        if form.is_valid():
            visit = form.save(commit=False)
            visit.user = request.user
            visit.save()
            messages.success(request, 'Visit logged successfully!')
            return redirect('accounts:visit_list')
    else:
        initial = {}
        content_type = request.GET.get('type')
        object_id = request.GET.get('id')
        if content_type and object_id:
            initial['content_type'] = content_type
            initial['object_id'] = object_id
        form = UserVisitForm(initial=initial)

    return render(request, 'accounts/visit_form.html', {'form': form, 'action': 'Log Visit'})


@login_required
def visit_edit(request, pk):
    visit = get_object_or_404(UserVisit, pk=pk, user=request.user)
    if request.method == 'POST':
        form = UserVisitForm(request.POST, instance=visit)
        if form.is_valid():
            form.save()
            messages.success(request, 'Visit updated!')
            return redirect('accounts:visit_list')
    else:
        form = UserVisitForm(instance=visit)

    return render(request, 'accounts/visit_form.html', {'form': form, 'action': 'Edit Visit', 'visit': visit})


@login_required
@require_POST
def visit_delete(request, pk):
    visit = get_object_or_404(UserVisit, pk=pk, user=request.user)
    visit.delete()
    messages.success(request, 'Visit deleted!')
    return redirect('accounts:visit_list')


# ═══════════════════════════════════════════════════════════════════════════════
# Wishlist
# ═══════════════════════════════════════════════════════════════════════════════

@login_required
def wishlist_list(request):
    status = request.GET.get('status', '')
    wishlist = request.user.wishlist.all()

    if status:
        wishlist = wishlist.filter(status=status)

    paginator = Paginator(wishlist, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'status': status,
        'status_choices': UserWishlist.STATUS_CHOICES,
    }
    return render(request, 'accounts/wishlist_list.html', context)


@login_required
def wishlist_create(request):
    if request.method == 'POST':
        form = UserWishlistForm(request.POST)
        if form.is_valid():
            wishlist = form.save(commit=False)
            wishlist.user = request.user
            destinations_text = form.cleaned_data.get('destinations', '')
            destinations = []
            for line in destinations_text.split('\n'):
                line = line.strip()
                if line:
                    destinations.append({'name': line})
            wishlist.destinations = destinations
            wishlist.save()
            messages.success(request, 'Wishlist item added!')
            return redirect('accounts:wishlist_list')
    else:
        form = UserWishlistForm()

    return render(request, 'accounts/wishlist_form.html', {'form': form, 'action': 'Add to Wishlist'})


@login_required
def wishlist_edit(request, pk):
    wishlist = get_object_or_404(UserWishlist, pk=pk, user=request.user)
    if request.method == 'POST':
        form = UserWishlistForm(request.POST, instance=wishlist)
        if form.is_valid():
            wishlist = form.save(commit=False)
            destinations_text = form.cleaned_data.get('destinations', '')
            destinations = []
            for line in destinations_text.split('\n'):
                line = line.strip()
                if line:
                    destinations.append({'name': line})
            wishlist.destinations = destinations
            wishlist.save()
            messages.success(request, 'Wishlist updated!')
            return redirect('accounts:wishlist_list')
    else:
        initial = {'destinations': '\n'.join([d.get('name', '') for d in wishlist.destinations])}
        form = UserWishlistForm(instance=wishlist, initial=initial)

    return render(request, 'accounts/wishlist_form.html', {'form': form, 'action': 'Edit Wishlist', 'wishlist': wishlist})


@login_required
@require_POST
def wishlist_delete(request, pk):
    wishlist = get_object_or_404(UserWishlist, pk=pk, user=request.user)
    wishlist.delete()
    messages.success(request, 'Wishlist item deleted!')
    return redirect('accounts:wishlist_list')


@login_required
def wishlist_share(request, pk):
    wishlist = get_object_or_404(UserWishlist, pk=pk, user=request.user)
    share_url = request.build_absolute_uri(
        reverse('accounts:wishlist_public', kwargs={'token': wishlist.share_token})
    )
    return render(request, 'accounts/wishlist_share.html', {
        'wishlist': wishlist,
        'share_url': share_url
    })


def wishlist_public(request, token):
    wishlist = get_object_or_404(UserWishlist, share_token=token)
    return render(request, 'accounts/wishlist_public.html', {'wishlist': wishlist})


# ═══════════════════════════════════════════════════════════════════════════════
# Notifications
# ═══════════════════════════════════════════════════════════════════════════════

@login_required
def notification_list(request):
    filter_type = request.GET.get('filter', 'all')
    notifications = request.user.notifications.all()

    if filter_type == 'unread':
        notifications = notifications.filter(is_read=False)
    elif filter_type == 'archived':
        notifications = notifications.filter(is_archived=True)

    paginator = Paginator(notifications, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'filter_type': filter_type,
    }
    return render(request, 'accounts/notification_list.html', context)


@login_required
@require_POST
def notification_mark_read(request, pk):
    notification = get_object_or_404(UserNotification, pk=pk, user=request.user)
    notification.is_read = True
    notification.read_at = timezone.now()
    notification.save()
    return JsonResponse({'success': True})


@login_required
@require_POST
def notification_mark_all_read(request):
    request.user.notifications.filter(is_read=False).update(
        is_read=True, read_at=timezone.now()
    )
    return JsonResponse({'success': True})


@login_required
@require_POST
def notification_archive(request, pk):
    notification = get_object_or_404(UserNotification, pk=pk, user=request.user)
    notification.is_archived = True
    notification.save()
    return JsonResponse({'success': True})


@login_required
@require_POST
def notification_delete(request, pk):
    notification = get_object_or_404(UserNotification, pk=pk, user=request.user)
    notification.delete()
    return JsonResponse({'success': True})


# ═══════════════════════════════════════════════════════════════════════════════
# Social Features
# ═══════════════════════════════════════════════════════════════════════════════

@login_required
def follow_toggle(request, user_id):
    target_user = get_object_or_404(User, id=user_id)

    if target_user == request.user:
        return JsonResponse({'success': False, 'error': 'Cannot follow yourself'})

    follow, created = UserFollow.objects.get_or_create(
        follower=request.user,
        followed=target_user
    )

    if not created:
        follow.delete()
        return JsonResponse({'success': True, 'following': False, 'message': 'Unfollowed'})
    else:
        return JsonResponse({'success': True, 'following': True, 'message': 'Now following'})


@login_required
def following_list(request):
    follows = request.user.following.select_related('followed').all()
    return render(request, 'accounts/follow_list.html', {
        'follows': follows,
        'title': 'Following'
    })


@login_required
def followers_list(request):
    follows = request.user.followers.select_related('follower').all()
    return render(request, 'accounts/follow_list.html', {
        'follows': follows,
        'title': 'Followers'
    })


# ═══════════════════════════════════════════════════════════════════════════════
# Reviews
# ═══════════════════════════════════════════════════════════════════════════════

@login_required
def review_list(request):
    reviews = request.user.reviews.all()
    paginator = Paginator(reviews, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'accounts/review_list.html', {'page_obj': page_obj})


@login_required
def review_create(request):
    if request.method == 'POST':
        form = UserReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.user = request.user
            review.save()
            messages.success(request, 'Review submitted! It will be published after moderation.')
            return redirect('accounts:review_list')
    else:
        initial = {}
        content_type = request.GET.get('type')
        object_id = request.GET.get('id')
        if content_type and object_id:
            initial['review_type'] = content_type
            initial['object_id'] = object_id
        form = UserReviewForm(initial=initial)

    return render(request, 'accounts/review_form.html', {'form': form, 'action': 'Write Review'})


@login_required
def review_edit(request, pk):
    review = get_object_or_404(UserReview, pk=pk, user=request.user)
    if request.method == 'POST':
        form = UserReviewForm(request.POST, instance=review)
        if form.is_valid():
            form.save()
            messages.success(request, 'Review updated!')
            return redirect('accounts:review_list')
    else:
        form = UserReviewForm(instance=review)

    return render(request, 'accounts/review_form.html', {'form': form, 'action': 'Edit Review', 'review': review})


@login_required
@require_POST
def review_delete(request, pk):
    review = get_object_or_404(UserReview, pk=pk, user=request.user)
    review.delete()
    messages.success(request, 'Review deleted!')
    return redirect('accounts:review_list')


@login_required
@require_POST
def review_vote(request, pk):
    review = get_object_or_404(UserReview, pk=pk)
    vote = request.POST.get('vote')

    if vote not in ['helpful', 'not_helpful']:
        return JsonResponse({'success': False, 'error': 'Invalid vote'})

    vote_obj, created = ReviewHelpfulness.objects.get_or_create(
        review=pk,
        user=request.user,
        defaults={'vote': vote}
    )

    if not created:
        if vote_obj.vote == vote:
            vote_obj.delete()
            return JsonResponse({'success': True, 'voted': False, 'message': 'Vote removed'})
        else:
            vote_obj.vote = vote
            vote_obj.save()
            return JsonResponse({'success': True, 'voted': True, 'message': 'Vote updated'})

    return JsonResponse({'success': True, 'voted': True, 'message': 'Vote recorded'})


# ═══════════════════════════════════════════════════════════════════════════════
# Notification Preferences
# ═══════════════════════════════════════════════════════════════════════════════

@login_required
def notification_preferences(request):
    if request.method == 'POST':
        form = UserNotificationPreferenceForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Notification preferences updated!')
            return redirect('accounts:notification_preferences')
    else:
        form = UserNotificationPreferenceForm(instance=request.user)

    return render(request, 'accounts/notification_preferences.html', {'form': form})


# ═══════════════════════════════════════════════════════════════════════════════
# AJAX Endpoints
# ═══════════════════════════════════════════════════════════════════════════════

@require_GET
def check_bookmark(request):
    if not request.user.is_authenticated:
        return JsonResponse({'bookmarked': False})

    bookmarked = UserBookmark.objects.filter(
        user=request.user,
        content_type=request.GET.get('content_type'),
        object_id=request.GET.get('object_id')
    ).exists()

    return JsonResponse({'bookmarked': True})


@require_GET
def get_notifications_count(request):
    if not request.user.is_authenticated:
        return JsonResponse({'count': 0})

    count = request.user.notifications.filter(is_read=False).count()
    return JsonResponse({'count': count})


@require_POST
def follow_toggle_ajax(request):
    user_id = request.POST.get('user_id')
    if not user_id:
        return JsonResponse({'success': False, 'error': 'Missing user_id'})

    target_user = get_object_or_404(User, id=user_id)

    if target_user == request.user:
        return JsonResponse({'success': False, 'error': 'Cannot follow yourself'})

    follow, created = UserFollow.objects.get_or_create(
        follower=request.user,
        followed=target_user
    )

    if not created:
        follow.delete()
        return JsonResponse({'success': True, 'following': False, 'message': 'Unfollowed'})
    else:
        return JsonResponse({'success': True, 'following': True, 'message': 'Now following'})