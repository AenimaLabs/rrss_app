from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.feed, name='feed'),
    path('register/', views.register, name='register'),
    path('login/', auth_views.LoginView.as_view(
        template_name='core/login.html',
    ), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('explore/', views.explore, name='explore'),
    path('post/new/', views.post_create, name='post_create'),
    path('post/<int:post_id>/', views.post_detail, name='post_detail'),
    path('post/<int:post_id>/like/', views.like_toggle, name='like_toggle'),
    path('profile/edit/', views.profile_edit, name='profile_edit'),
    path('profile/<str:username>/', views.profile, name='profile'),
    path('follow/<str:username>/', views.follow_toggle, name='follow_toggle'),
    path('anonymous/', views.anonymous_feed, name='anonymous_feed'),
    path('chat/', views.chat_global, name='chat_global'),
    path('chat/<str:cohort>/', views.chat_cohort, name='chat_cohort'),
]
