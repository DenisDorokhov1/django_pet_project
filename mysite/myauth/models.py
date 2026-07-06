from django.db import models
from django.contrib.auth.models import User


def user_avatar_directroy_path(instance: "Profile", filename: str) -> str:
    return f"users/user_{instance.user.pk}/images/{filename}"


class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    bio = models.TextField(max_length=500, blank=True)
    agreement_accepted = models.BooleanField(default=False)
    avatar = models.ImageField(
        null=True, blank=True, upload_to=user_avatar_directroy_path
    )
