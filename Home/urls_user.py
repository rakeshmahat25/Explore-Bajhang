"""
URL patterns for User Account & Personalization
"""
from django.urls import path
from . import views_user

app_name = 'accounts'

urlpatterns = [
    # Authentication
    path('register/', views_user.register, name='register'),
    path('login/', views_user.login_view, name='login'),
    path('logout/', views_user.logout_view, name='logout'),
    path('password/change/', views_user.password_change, name='password_change'),
    path('password/reset/', views_user.password_reset, name='password_reset'),
    path('password/reset/done/', views_user.password_reset_done, name='password_reset_done'),
    path('password/reset/<uidb64>/<token>/', views_user.password_reset_confirm, name='password_reset_confirm'),
    path('password/reset/complete/', views_user.password_reset_complete, name='password_reset_complete'),
    
    # Profile
    path('profile/', views_user.profile, name='profile'),
    path('profile/edit/', views_user.profile_edit, name='profile_edit'),
    path('password/change/', views_user.password_change, name='password_change'),
    
    # Address Management
    path('addresses/', views_user.address_list, name='address_list'),
    path('addresses/add/', views_user.address_create, name='address_create'),
    path('addresses/<uuid:pk>/edit/', views_user.address_edit, name='address_edit'),
    path('addresses/<uuid:pk>/delete/', views_user.address_delete, name='address_delete'),
    path('addresses/<uuid:pk>/default/', views_user.address_set_default, name='address_set_default'),
    
    # Travel Preferences
    path('preferences/travel/', views_user.travel_preferences, name='travel_preferences'),
    
    # Bookmarks
    path('bookmarks/', views_user.bookmark_list, name='bookmark_list'),
    path('bookmarks/add/', views_user.bookmark_add, name='bookmark_add'),
    path('bookmarks/remove/', views_user.bookmark_remove, name='bookmark_remove'),
    path('bookmarks/toggle/', views_user.bookmark_toggle, name='bookmark_toggle'),
    
    # Visits (Travel History)
    path('visits/', views_user.visit_list, name='visit_list'),
    path('visits/add/', views_user.visit_create, name='visit_create'),
    path('visits/<uuid:pk>/edit/', views_user.visit_edit, name='visit_edit'),
    path('visits/<uuid:pk>/delete/', views_user.visit_delete, name='visit_delete'),
    
    # Wishlist
    path('wishlist/', views_user.wishlist_list, name='wishlist_list'),
    path('wishlist/add/', views_user.wishlist_create, name='wishlist_create'),
    path('wishlist/<uuid:pk>/edit/', views_user.wishlist_edit, name='wishlist_edit'),
    path('wishlist/<uuid:pk>/delete/', views_user.wishlist_delete, name='wishlist_delete'),
    path('wishlist/<uuid:pk>/share/', views_user.wishlist_share, name='wishlist_share'),
    path('wishlist/share/<uuid:token>/', views_user.wishlist_public, name='wishlist_public'),
    
    # Notifications
    path('notifications/', views_user.notification_list, name='notification_list'),
    path('notifications/<uuid:pk>/read/', views_user.notification_mark_read, name='notification_mark_read'),
    path('notifications/read-all/', views_user.notification_mark_all_read, name='notification_mark_all_read'),
    path('notifications/<uuid:pk>/archive/', views_user.notification_archive, name='notification_archive'),
    path('notifications/<uuid:pk>/delete/', views_user.notification_delete, name='notification_delete'),
    
    # Social
    path('follow/<uuid:user_id>/', views_user.follow_toggle, name='follow_toggle'),
    path('following/', views_user.following_list, name='following_list'),
    path('followers/', views_user.followers_list, name='followers_list'),
    
    # Reviews
    path('reviews/', views_user.review_list, name='review_list'),
    path('reviews/write/', views_user.review_create, name='review_create'),
    path('reviews/<uuid:pk>/edit/', views_user.review_edit, name='review_edit'),
    path('reviews/<uuid:pk>/delete/', views_user.review_delete, name='review_delete'),
    path('reviews/<uuid:pk>/vote/', views_user.review_vote, name='review_vote'),
    
    # Notification Preferences
    path('preferences/notifications/', views_user.notification_preferences, name='notification_preferences'),
    
    # AJAX Endpoints
    path('ajax/check-bookmark/', views_user.check_bookmark, name='check_bookmark'),
    path('ajax/notifications-count/', views_user.get_notifications_count, name='get_notifications_count'),
    path('ajax/follow-toggle/', views_user.follow_toggle_ajax, name='follow_toggle_ajax'),
    path('ajax/follow/<uuid:user_id>/', views_user.follow_toggle, name='follow_toggle'),
]