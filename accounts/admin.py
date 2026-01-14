from django.contrib import admin
from .models import CustomUser,Follow
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth import get_user_model

CustomUser=get_user_model()



@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
  list_display=['id', 'profile_picture']



admin.site.register(Follow)