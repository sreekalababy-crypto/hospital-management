from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import *
from django.contrib.auth.models import User

@receiver(post_save, sender=CustomUser)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        if instance.role == "doctor":
            Doctor.objects.get_or_create(user=instance)

        elif instance.role == "patient":
            Patient.objects.get_or_create(
                user=instance,
                defaults={
                    "age": 0,
                    "blood_group": "Unknown",
                    "address": "",
                    "emergency_contact": ""
                }
            )