from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import User, UserProfile


@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    """وقتی کاربر جدید ساخته شد پروفایلش هم ساخته بشه"""
    if created:
        UserProfile.objects.create(user=instance)


@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    """وقتی کاربر ذخیره شد پروفایل هم ذخیره بشه"""
    if hasattr(instance, "profile"):
        instance.profile.save()
