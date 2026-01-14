from django.shortcuts import render,redirect
from django.contrib.auth import authenticate,login,logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .models import CustomUser,Follow
from posts.models import Notification,Post,Like,Comment
from posts.serializers import NotificationSerializer
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
# Create your views here.

def signup_view(request):
    if request.user.is_authenticated:
        return redirect("home")
    if request.method=="POST":
        username=request.POST.get('username')
        email=request.POST.get('email')
        password=request.POST.get('password')
        password2=request.POST.get('password2')
        if password!=password2:
            messages.error(request,"Password doesnot match")
            return redirect("signup")
        if CustomUser.objects.filter(email=email).exists():
            messages.error(request,"email already exists")
            return redirect("signup")
        if CustomUser.objects.filter(username=username).exists():
            messages.error(request,"username already existed")
            return redirect("signup")
        
        user=CustomUser.objects.create_user(username=username,email=email,password=password)
        login(request,user)
        messages.success(request,"logged in successfully")
        return redirect("home")
    return render(request,'pages/signup.html')

def login_view(request):
    if request.user.is_authenticated:
        return redirect("home")
    if request.method=="POST":
        username=request.POST.get('username')
        password=request.POST.get('password')
        user=authenticate(request,username=username,password=password)

        if user is not None:
            login(request,user)
            messages.success(request,f"Welcome back ,{user.username}")
            return redirect("home")
        else:
            messages.error(request,"invalid username and password")
            return redirect("login")
    return render(request,"pages/login.html")

def logout_view(request):
    logout(request)
    messages.info(request,"logout successfully")
    return redirect("login")

def profile_view(request,username):
    profile_user=CustomUser.objects.get(username=username)
    posts=profile_user.posts.all()
    is_following=False
    if Follow.objects.filter(follower=request.user,following=profile_user).exists():
         is_following=True
    context={
        'profile_user':profile_user,
        'posts':posts,
        'is_following':is_following,
        'following_count':profile_user.get_following_count(),
        'followers_count':profile_user.get_followers_count(),
    }    
    return render(request,'pages/profile.html',context)

@login_required
def edit_profile_view(request):
    if request.method=="POST":
        user=request.user
        bio=request.POST.get('bio')
        location=request.POST.get('location')
        profile_picture=request.FILES.get('profile_picture')
        user.bio=bio
        user.location=location
        user.profile_picture=profile_picture
        user.save()
        messages.success(request,"updated successfully")
        return redirect("profile",username=user.username)
    return render(request,"pages/edit_profile_view.html")

@login_required
def my_profile_view(request):
    user=request.user
    myprofile=CustomUser.objects.get(username=user)
    posts=myprofile.posts.all()
    context={
        'profile_user':myprofile,
        'posts':posts,
        'following_count':myprofile.get_following_count(),
        'followers_count':myprofile.get_followers_count(),
    }    
    return render(request,'pages/myprofile.html',context)

@login_required
def follow_toggle(request,username):
    if request.method=="POST":
        user_to_follow=CustomUser.objects.get(username=username)
        if request.user==user_to_follow:
            messages.error(request,"You cannot follow yourself")
            return redirect("profile",username=username)
        follow_instance = Follow.objects.filter(follower=request.user,following=user_to_follow).first()
        if follow_instance:
            follow_instance.delete()
        else:
            Follow.objects.create(follower=request.user,following=user_to_follow)
            messages.success(request,f"you follow {username}")
            Notification.objects.create(
                recipient=user_to_follow,
                sender=request.user,
                notification_type='follow'
            )
        return redirect('profile',username=username)
    return redirect('home')

@login_required
def home_view(request):
    posts=Post.objects.all().order_by("-created_at")
    like_obj=Like.objects.filter(user=request.user)
    users_like=like_obj.values_list('post_id',flat=True)
    context={
        "posts":posts,
        "users_likes":users_like,
    }
    return render(request,'pages/home.html',context)

@login_required
def create_post(request):
    if request.method=="POST":
        content=request.POST.get('content')
        image=request.FILES.get('image_url')
        if content:
            Post.objects.create(content=content,image=image,author=request.user)
            messages.success(request,"Post created successfully")
        else:
            messages.error(request,"content cannot be empty")
            return redirect("home")
    return redirect("home")

@login_required
def edit_post(request,post_id):
    post=Post.objects.get(id=post_id)
    if request.method=="POST":
        content=request.POST.get('content')
        image=request.FILES.get('image')
        if post.image:
            post.image=image
        post.content=content
        post.is_edited=True
        post.save()
        messages.success(request,"Post edited successfully")
        return redirect("home")
    return render(request,"pages/edit_post.html",{'post':post})
# image rakhnu paryo

@login_required
def delete_post(request,post_id):
    post=Post.objects.get(id=post_id)
    post.delete()
    messages.success(request,"Post deleted successfully")
    return redirect("home")

@login_required
def like_post(request,post_id):
    if request.method=="POST":
        post=Post.objects.get(id=post_id)
        like_instance=Like.objects.filter(user=request.user,post=post)
        if like_instance:
            like_instance.delete()
        else:
            Like.objects.create(user=request.user,post=post)
            if post.author!=request.user:
                Notification.objects.create(recipient=post.author,sender=request.user,notification_type='like',post=post)
        return redirect('home')
    return redirect('home')

@login_required
def comment_post(request,post_id):
    if request.method=="POST":
        post=Post.objects.get(id=post_id)
        content=request.POST.get('content')
        comment=Comment.objects.create(post=post,content=content)
        if post.author!=request.user:
            Notification.objects.create(recipient=post.author,sender=request.user,notification_type='comments',post=post,comment=comment)
            messages.success(request,"Comment added successfully")
        return redirect('home')
    return redirect('home')

@login_required
def delete_comment(request,comment_id):
        comment=Comment.objects.get(id=comment_id)
        comment.delete()
        messages.success(request,"comment deleted successfully")
        return redirect('home')


class NotificationListAPIView(APIView):
    permission_classes=[IsAuthenticated]
    
    def get(self,request):
        notification = Notification.objects.filter(recipient=request.user)
        serializer=NotificationSerializer(notification,many=True)
        unread_count=notification.filter(is_read=False).count()
        return Response({'notifications':serializer.data,'unread_count':unread_count})

   
class MarkNotificationReadAPIView(APIView):
    permission_classes=[IsAuthenticated]
    
    def post(self,request,notification_id):
        notification = Notification.objects.get(id=notification_id)
        notification.is_read=True
        notification.save()
        return Response({'status': "Success"})

   
class MarkAllNotificationReadAPIView(APIView):  
    permission_classes=[IsAuthenticated]
    
    def post(self,request):
        notification = Notification.objects.filter(recipient=request.user,is_read=False).update(is_read=True)
        return Response({'status': "Success"})
    
from django.core.mail import send_mail
from django.conf import settings
def sendemail(email):
    send_mail(
        subject="Hello Nidhi",
        message="hii i am nidhi singh",
        from_email=settings.EMAIL_HOST,
        recipient_list=[email],
        fail_silently=False
        ) 
    return True
   
    # python manage.py shell
    # from accounts.views import sendemail
    # sendemail("nidhisingh111e@gmail.com") 

from django.core.mail import send_mail
from django.conf import settings
import random    

def forgot_password(request):
    if request.method=="POST":
        email=request.POST.get('email')
        if CustomUser.objects.filter(email=email).exists():
            otp=random.randint(100000,999999)
            send_mail(
            subject="Your otp code",
            message=f"Your otp is {otp}",
            from_email=settings.EMAIL_HOST,
            recipient_list=[email],
            fail_silently=False
            )
            response = redirect('verify_otp')
            response.set_cookie('reset_email',email,max_age=300)
            response.set_cookie('reset_otp',otp) 
            messages.success(request,"congratulations OTP sent to your email")
            return response
        else:
            messages.error(request,"Email not found")

    return render(request,"pages/forgets.html")

def verify_otp(request):
    if request.method=="POST":
         otp=request.POST.get('otp')
         saved_otp=request.COOKIES.get('reset_otp')
         if otp==saved_otp:
             messages.success(request,"OTP verified successfully")
             return redirect("set_password")
         else:
             messages.error(request,"Invalid OTP")
             return redirect("verify_otp")

    return render(request,"pages/verify_otp.html")

from django.contrib.auth.hashers import make_password
def set_password(request):
    email=request.COOKIES.get('reset_email')
    if not email:
         messages.errror(request,"COOKIE expired")
         return redirect("forget_password")
    if request.method=="POST":
        password=request.POST.get('password')
        confirm_password=request.POST.get('confirm_password')
        if password==confirm_password:
            user=CustomUser.objects.get(email=email )
            user.password=make_password(password)
            user.save()
            messages.success(request,"NEW PASSOWRD SAVED SUCCESSFULLY!!!")
            response=redirect('login')
            response.delete_cookie('reset_email')
            response.delete_cookie('reset_otp')
            return response 
     
    return render(request,"pages/set_password.html")
# make_password and set_password , cookie and session difference , oop knowledge
# signals=automation post_save(after) ,pre_save(before),post_delete(after/delete)(when pre_save and post_save created),pre_delete(before/delete)

