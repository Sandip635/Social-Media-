from django.db import models
from accounts.models import CustomUser

# Create your models here.
class Post(models.Model):
    author=models.ForeignKey(CustomUser,on_delete=models.CASCADE,related_name="posts")
    content=models.TextField(max_length=250)
    image=models.ImageField(upload_to="pics/",blank=True)
    created_at=models.DateTimeField(auto_now_add=True)
    updated_at=models.DateTimeField(auto_now=True)
    is_edited=models.BooleanField(default=False)

    def __str__(self):
     return f"Username {self.author.username}"

class Like(models.Model):
    user=models.ForeignKey(CustomUser,on_delete=models.CASCADE,related_name="user_likes")  
    post=models.ForeignKey(Post,on_delete=models.CASCADE,related_name="likes")  
    created_at=models.DateTimeField(auto_now_add=True)

    def __str__(self):
     return f"{self.user.username} likes {self.post.id}" 

class Comment(models.Model):
    author=models.ForeignKey(CustomUser,on_delete=models.CASCADE,related_name="user_comments")  
    post=models.ForeignKey(Post,on_delete=models.CASCADE,related_name="comments")
    content=models.TextField(max_length=250)  
    created_at=models.DateTimeField(auto_now_add=True)
    updated_at=models.DateTimeField(auto_now=True)

    def __str__(self):
     f"{self.author.username} commented on {self.post.id}"      

class Notification(models.Model):
    NOTIFICATION_TYPES=(
        ('like','Like'),
        ('comment','Comment'),
        ('follow','Follow')
    )
    recipient=models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='notification')
    sender=models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='sent_notification')
    notification_type=models.CharField(max_length=255, choices=NOTIFICATION_TYPES)
    post=models.ForeignKey(Post, on_delete=models.CASCADE, blank=True, null=True)
    comment=models.ForeignKey(Comment, on_delete=models.CASCADE, blank=True, null=True)
    is_read=models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)    

    def __str__(self):
        return f"{self.notification_type}"

   
#signals 
from django.db.models.signals import post_save
from django.dispatch import receiver
from accounts.models import Follow

@receiver(post_save,sender=Follow)
def create_follow_notification(sender,instance,created,**kwargs):
  if created:
    Notification.objects.create(recipient=instance.following,sender=instance.follower,notification_type='follow')




    



          

