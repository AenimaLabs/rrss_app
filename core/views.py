from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login
from django.db.models import Q
from .models import User, Post, Comment, Follow, Like, Message
from .forms import RegisterForm, PostForm, CommentForm, ProfileForm


def register(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('feed')
    else:
        form = RegisterForm()
    return render(request, 'core/register.html', {'form': form})


def feed(request):
    if request.user.is_authenticated:
        following = request.user.following.values_list('followed', flat=True)
        posts = Post.objects.filter(
            Q(author__in=following) | Q(author=request.user),
            is_anonymous=False
        )
    else:
        posts = Post.objects.filter(is_anonymous=False)
    return render(request, 'core/feed.html', {'posts': posts})


def explore(request):
    posts = Post.objects.filter(is_anonymous=False)
    return render(request, 'core/explore.html', {'posts': posts})


@login_required
def post_create(request):
    if request.method == 'POST':
        form = PostForm(request.POST, request.FILES)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.save()
            return redirect('feed')
    else:
        form = PostForm()
    return render(request, 'core/post_form.html', {'form': form})


def post_detail(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    comments = post.comments.all()
    if request.method == 'POST' and request.user.is_authenticated:
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.post = post
            comment.author = request.user
            comment.save()
            return redirect('post_detail', post_id=post.id)
    else:
        form = CommentForm()
    return render(request, 'core/post_detail.html', {
        'post': post,
        'comments': comments,
        'form': form,
    })


@login_required
def like_toggle(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    like = Like.objects.filter(user=request.user, post=post)
    if like.exists():
        like.delete()
    else:
        Like.objects.create(user=request.user, post=post)
    return redirect(request.META.get('HTTP_REFERER', 'feed'))


def profile(request, username):
    user = get_object_or_404(User, username=username)
    posts = Post.objects.filter(author=user, is_anonymous=False)
    is_following = False
    if request.user.is_authenticated:
        is_following = Follow.objects.filter(
            follower=request.user, followed=user
        ).exists()
    return render(request, 'core/profile.html', {
        'profile_user': user,
        'posts': posts,
        'is_following': is_following,
    })


@login_required
def profile_edit(request):
    if request.method == 'POST':
        form = ProfileForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            return redirect('profile', username=request.user.username)
    else:
        form = ProfileForm(instance=request.user)
    return render(request, 'core/profile_edit.html', {'form': form})


@login_required
def follow_toggle(request, username):
    target = get_object_or_404(User, username=username)
    if target != request.user:
        follow = Follow.objects.filter(follower=request.user, followed=target)
        if follow.exists():
            follow.delete()
        else:
            Follow.objects.create(follower=request.user, followed=target)
    return redirect('profile', username=username)


def anonymous_feed(request):
    posts = Post.objects.filter(is_anonymous=True)
    if request.method == 'POST' and request.user.is_authenticated:
        form = PostForm(request.POST, request.FILES)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.is_anonymous = True
            post.save()
            return redirect('anonymous_feed')
    else:
        form = PostForm() if request.user.is_authenticated else None
    return render(request, 'core/anonymous_feed.html', {
        'posts': posts,
        'form': form,
    })


@login_required
def chat_global(request):
    messages = Message.objects.filter(room='global')
    if request.method == 'POST':
        content = request.POST.get('content', '').strip()
        if content:
            Message.objects.create(
                sender=request.user, room='global', content=content
            )
        return redirect('chat_global')
    return render(request, 'core/chat.html', {
        'messages': messages,
        'room': 'global',
    })


@login_required
def chat_cohort(request, cohort):
    room = f'cohort-{cohort}'
    messages = Message.objects.filter(room=room)
    if request.method == 'POST':
        content = request.POST.get('content', '').strip()
        if content:
            Message.objects.create(
                sender=request.user, room=room, content=content
            )
        return redirect('chat_cohort', cohort=cohort)
    return render(request, 'core/chat.html', {
        'messages': messages,
        'room': room,
    })
