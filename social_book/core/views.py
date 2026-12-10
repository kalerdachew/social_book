
from email.mime import image
from django.shortcuts import render, redirect, get_object_or_404  # type: ignore[reportMissingModuleSource]
from django.contrib.auth.models import User  # type: ignore[reportMissingModuleSource]
from django.contrib import messages  # type: ignore[reportMissingModuleSource]
from django.http import HttpResponse  # type: ignore[reportMissingModuleSource]
from .models import Profile,Post,LikePost, follow,Notification,Message
from django.contrib import auth  # type: ignore[reportMissingModuleSource]
from django.contrib.auth.decorators import login_required  # type: ignore[reportMissingModuleSource]
from django.core.exceptions import ObjectDoesNotExist  # type: ignore[reportMissingModuleSource]
from django.http import JsonResponse  # type: ignore[reportMissingModuleSource]
from django.views.decorators.http import require_POST  # type: ignore[reportMissingModuleSource]
from django.utils.http import url_has_allowed_host_and_scheme  # type: ignore[reportMissingModuleSource]
from django.db.models import Q  # type: ignore[reportMissingModuleSource]
from django.views.decorators.cache import never_cache  # type: ignore[reportMissingModuleSource]


@never_cache
@login_required(login_url='/signin')
def index(request):
    user_profile = Profile.objects.get(user=request.user)

    # Get newest posts first
    posts = Post.objects.select_related('user').all().order_by('-created_at')

    # Attach each post author's profile
    for post in posts:
        setattr(post, 'author_profile', Profile.objects.filter(
            user=post.user
        ).first())

    # Suggested users, excluding the logged-in user
    suggested_users = Profile.objects.exclude(
        user=request.user
    )

    # Users the current user is following
    following_ids = follow.objects.filter(
        follower=request.user
    ).values_list('followed_id', flat=True)

    unread_notifications_count = Notification.objects.filter(
                recipient=request.user,
                is_read=False
        ).count()

    inbox_count = Message.objects.filter(
        receiver=request.user,
    is_read=False
         ).values('sender').distinct().count()

    return render(request, 'index.html', {
        'user_profile': user_profile,
        'posts': posts,
        'suggested_users': suggested_users,
        'following_ids': following_ids,
        'unread_notifications_count': unread_notifications_count,
        'inbox_count': inbox_count,
    })


def signup(request):
    if request.method=='POST':
      username=request.POST['username']
      email=request.POST['email']
      password=request.POST['password']
      password2=request.POST['password2']
      
      if password==password2:
         if User.objects.filter(email=email).exists():
            messages.info(request,"Email already taken")
            return redirect('signup')
         elif User.objects.filter(username=username).exists():
            messages.info(request,"username already taken")
            return redirect('signup')
         else:
            user=User.objects.create_user(username=username,email=email,password=password)
            user.save()
            #login user and redirect it into settings page
            user_login=auth.authenticate(username=username,password=password)
            auth.login(request,user_login)
             #create profile object for a user
            user_model=User.objects.get(username=username)
            new_profile=Profile.objects.create(user=user_model,id_user=user_model.id)    # type: ignore
            new_profile.save()
            return redirect('setting')
      else:
         messages.info(request,"Password is not Macthing")
         return redirect('signup')
    else:
      return render(request,'signup.html')

from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.db.models import Count

@never_cache
@login_required(login_url='/signin')
def profile(request):

    user_profile = Profile.objects.get(user=request.user)

    # Get posts belonging to the logged-in user
    user_posted = Post.objects.filter(
        user=request.user
    ).order_by('-created_at')

    # Get follower and following counts
    followers_count = follow.objects.filter(
        followed=request.user
    ).count()

    following_count = follow.objects.filter(
        follower=request.user
    ).count()

    context = {
        'user_profile': user_profile,
        'user_posted': user_posted,
        'followers_count': followers_count,
        'following_count': following_count,
        'posts_count': user_posted.count(),
    }

    return render(request, 'profile.html', context)



def signin(request):
    if request.method == 'POST':
       username=request.POST['username']
       password=request.POST['password']

       user=auth.authenticate(username=username,password=password)

       if user is not None:
          auth.login(request,user)
          return redirect('/')
       else:
          messages.info(request,'invalid credentials')
          return redirect('/signin')
    return render(request,'signin.html')

#logging out
@never_cache
@login_required(login_url='signin')
def logout(request):
   auth.logout(request)
   return redirect('signin')


@never_cache
@login_required(login_url='signin')

def setting(request):
    user_profile = Profile.objects.get(user=request.user)

    if request.method == 'POST':
        if request.FILES.get('image'):
            user_profile.profileimg = request.FILES.get('image')

        user_profile.bio = request.POST.get('bio', '')
        user_profile.location = request.POST.get('location', '')

        user_profile.save()

        return redirect('profile')

    return render(
        request,
        'setting.html',
        {'user_profile': user_profile}
    )



@login_required(login_url='signin')
def upload(request):
   
   if request.method=='POST':
      user=request.user
      image=request.FILES.get('image_upload')
      caption=request.POST['caption']
      
      Post.objects.create(user=user,image=image,caption=caption)
      return redirect('/')
   else:
      return redirect('/')
  

from django.http import JsonResponse  # type: ignore[reportMissingModuleSource]
from django.shortcuts import get_object_or_404
from django.views.decorators.http import require_POST
from django.contrib.auth.decorators import login_required

@login_required(login_url='signin')
@require_POST
def like_post(request, post_id):

    post = get_object_or_404(Post, pk=post_id)

    post_owner = get_object_or_404(
        User,
        username=post.user
    )

    if post.likes.filter(pk=request.user.pk).exists():

        post.likes.remove(request.user)
        liked = False

        # Remove the corresponding like notification
        Notification.objects.filter(
            recipient=post_owner,
            sender=request.user,
            notification_type='like',
            post=post
        ).delete()

    else:

        post.likes.add(request.user)
        liked = True

        # Don't notify users when they like their own posts
        if request.user != post_owner:
            Notification.objects.get_or_create(
                recipient=post_owner,
                sender=request.user,
                notification_type='like',
                post=post
            )

    return JsonResponse({
        'liked': liked,
        'like_count': post.likes.count()
    })


@login_required(login_url='/signin')
def dislike_post(request,post_id):
  post = Post.objects.get(pk=post_id)

  if request.user in post.dislikes.all():
        post.dislikes.remove(request.user)
  else:
        post.dislikes.add(request.user)

  return redirect('/')

@login_required(login_url='/signin')
@require_POST
def delete_post(request, post_id):

    post = get_object_or_404(Post, pk=post_id)

    # Check that the logged-in user owns this post
    if post.user != request.user:
        return redirect('index')

    # Check Django's Delete Post permission
    permission = f"{post._meta.app_label}.delete_post"

    if not request.user.has_perm(permission):
        return redirect('index')

    # Delete the uploaded image and database record
    if post.image:
        post.image.delete(save=False)

    post.delete()

    # Return to the page where deletion happened
    next_url = request.META.get('HTTP_REFERER', '')

    if url_has_allowed_host_and_scheme(
        next_url,
        allowed_hosts={request.get_host()}
    ):
        return redirect(next_url)

    return redirect('index')

@login_required(login_url='signin')
def follow_user(request, username):
    user_to_follow = get_object_or_404(User, username=username)

    if request.user != user_to_follow:
        _, created = follow.objects.get_or_create(
            follower=request.user,
            followed=user_to_follow
        )
        if created:
            Notification.objects.create(
                recipient=user_to_follow,
                sender=request.user,
                notification_type='follow'
            )

    return redirect(request.META.get('HTTP_REFERER', '/'))


@login_required(login_url='signin')
def unfollow_user(request, username):
    user_to_unfollow = get_object_or_404(User, username=username)

    if request.user != user_to_unfollow:
        follow.objects.filter(
            follower=request.user,
            followed=user_to_unfollow
        ).delete()

    return redirect(request.META.get('HTTP_REFERER', '/'))


@never_cache
@login_required(login_url='signin')
def search(request):
    query = request.GET.get('username', '').strip()

    users = Profile.objects.exclude(user=request.user)

    if query:
        users = users.filter(
            Q(user__username__icontains=query)
        )

    following_ids = follow.objects.filter(
        follower=request.user
    ).values_list('followed_id', flat=True)

    return render(request, 'search.html', {
        'users': users,
        'query': query,
        'following_ids': following_ids,
    })

@never_cache
@login_required(login_url='signin')
def notifications(request):

    user_notifications = Notification.objects.filter(
        recipient=request.user
    ).select_related('sender', 'post').order_by('-created_at')

    # Attach the sender's profile information
    for notification in user_notifications:
        setattr(
            notification,
            'sender_profile',
            Profile.objects.filter(user=notification.sender).first(),
        )

            # Mark unread notifications as read
    Notification.objects.filter(
        recipient=request.user,
        is_read=False
    ).update(is_read=True)
    context = {
        'notifications': user_notifications,
    }

    return render(request, 'notifications.html', context)

#messaging(inbox) functionality



@login_required(login_url='signin')
def inbox(request):
    users = Profile.objects.exclude(
        user=request.user
    ).select_related('user').order_by('user__username')

    for person in users:

        # Count messages this person has sent you
        setattr(person, 'message_count', Message.objects.filter(
            sender=person.user,
            receiver=request.user,
            is_read=False
        ).count())

        last_message = Message.objects.filter(
            Q(sender=request.user, receiver=person.user) |
            Q(sender=person.user, receiver=request.user)
        ).order_by('-created_at').first()

        setattr(person, 'last_message', last_message)

        if last_message:
            if last_message.sender == person.user:
                setattr(person, 'message_preview', "Sent you a message")
            else:
                setattr(person, 'message_preview', "You sent a message")
        else:
            setattr(person, 'message_preview', "Start a conversation")

    return render(request, 'inbox.html', {
        'users': users
    })

@login_required(login_url='signin')
def chat(request, username):

    other_user = get_object_or_404(User, username=username)

    if request.user == other_user:
        return redirect('inbox')

    other_profile = Profile.objects.filter(user=other_user).first()

    if request.method == 'POST':
        body = request.POST.get('body', '').strip()

        if body:
            Message.objects.create(
                sender=request.user,
                receiver=other_user,
                body=body
            )

        return redirect('chat', username=username)

    chat_messages = Message.objects.filter(
        Q(sender=request.user, receiver=other_user) |
        Q(sender=other_user, receiver=request.user)
    ).order_by('created_at')

    # Mark received messages as read
    Message.objects.filter(
        sender=other_user,
        receiver=request.user,
        is_read=False
    ).update(is_read=True)

    return render(request, 'chat.html', {
        'other_user': other_user,
        'other_profile': other_profile,
        'chat_messages': chat_messages
    })



# Create your views here.
