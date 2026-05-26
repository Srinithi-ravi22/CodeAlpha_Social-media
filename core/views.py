from django.shortcuts import render, get_object_or_404
from django.contrib.auth.forms import UserCreationForm
from django.shortcuts import redirect
from .models import Post, Comment, Follow, Profile
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User

def home(request):
    posts = Post.objects.all().order_by('-created_at')

    return render(request, 'home.html', {'posts': posts})

def signup(request):
    form = UserCreationForm()

    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if  form.is_valid():
            form.save()
            return redirect('login')
        
    return render(request, 'signup.html', {'form': form})

@login_required
def create_post(request):
    if request.method == 'POST':
        content = request.POST['content']
        image = request.FILES.get('image')
        Post.objects.create(
            user = request.user,
            content = content,
            image = image
        )
        return redirect('home')
    
    return render(request, 'create_post.html')

@login_required
def like_post(request, post_id):
    post = Post.objects.get(id = post_id)
    if request.user in post.likes.all():
        post.likes.remove(request.user)
    else:
        post.likes.add(request.user)
        
    return redirect('home')

@login_required
def add_comment(request, post_id):
    post = Post.objects.get(id = post_id)
    if request.method == 'POST':
        text = request.POST['text']

        Comment.objects.create(
            post = post,
            user = request.user,
            content = text
        )
    
    return redirect('home')

@login_required
def follow_user(request, username):
    user_to_follow = User.objects.get(username = username)

    follow, created = Follow.objects.get_or_create(
        follower = request.user,
        following = user_to_follow
    )

    if not created:
        follow.delete()

    return redirect('profile', username = username)

def profile(request, username):
    user_profile = get_object_or_404(User, username=username)
    posts = Post.objects.filter(user=user_profile).order_by('-created_at')
    profile = Profile.objects.get(user=user_profile)
    followers_count = Follow.objects.filter(following=user_profile).count()
    following_count = Follow.objects.filter(follower=user_profile).count()
    is_following = False
    
    if request.user.is_authenticated:
        is_following = Follow.objects.filter(
            follower = request.user,
            following = user_profile
        ).exists()

    context = {
        'user_profile': user_profile,
        'profile': profile,
        'posts': posts,
        'followers_count': followers_count,
        'following_count': following_count,
        'is_following': is_following
    }

    return render(request, 'profile.html', context)

@login_required
def edit_profile(request):
    profile = request.user.profile
    if request.method == 'POST':
        bio = request.POST.get('bio')
        if 'profile_image' in request.FILES:
            profile.Profile_image = request.FILES['profile_image']
        
        profile.bio = bio
        profile.save()
        return redirect('profile', username = request.user.username)
    
    return render(request, 'edit_profile.html', {'profile': profile})

@login_required
def edit_post(request, post_id):
    post = Post.objects.get(id = post_id)

    if post.user != request.user:
        return redirect('home')
    
    if request.method == 'POST':
        post.content = request.POST.get('content')
        if 'image' in request.FILES:
            post.image = request.FILES['image']
        post.save()
        return redirect('profile', username = request.user.username)
    
    return render(request, 'edit_post.html', {'post': post})

@login_required
def delete_post(request, post_id):
    post = Post.objects.get(id = post_id)

    if post.user != request.user:
        return redirect('home')
    post.delete()

    return redirect('profile', username = request.user.username)