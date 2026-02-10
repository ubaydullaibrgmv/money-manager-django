from django.db import models
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin

from .managers import UserManager
from .validators import phone_number_validator


class User(AbstractBaseUser, PermissionsMixin):
    CURRENCY_CHOICES = (
        ('UZS', "O'zbek so'mi"),
        ('USD', "AQSH dollari"),
        ('EUR', "Yevro"),
    )

    phone_number = models.CharField(max_length=20, unique=True, validators=[phone_number_validator])
    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50, blank=True)

    preferred_currency = models.CharField(
        max_length=3,
        choices=CURRENCY_CHOICES,
        default='UZS',
        verbose_name="Asosiy valyuta"
    )

    is_staff = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    date_joined = models.DateTimeField(auto_now_add=True)

    USERNAME_FIELD = "phone_number"
    REQUIRED_FIELDS = []

    objects = UserManager()

    def __str__(self):
        full_name = f"{self.first_name} {self.last_name}".strip()
        return full_name if full_name else self.phone_number