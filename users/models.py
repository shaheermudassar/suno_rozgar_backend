from django.contrib.auth.models import AbstractUser
from django.db import models
from django.contrib.auth.base_user import BaseUserManager

class CustomUserManager(BaseUserManager):
    def create_user(self, phone_number, password=None, **extra_fields):
        if not phone_number:
            raise ValueError('The Phone Number must be set')
        user = self.model(phone_number=phone_number, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, phone_number, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        
        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')

        return self.create_user(phone_number, password, **extra_fields)

class User(AbstractUser):
    ROLE_CHOICES = (
        ('SEEKER', 'Nokri Dhondnay Wala'),
        ('PROVIDER', 'Nokri Denay Wala'),
    )
    
    # We remove username field functionality and use phone_number instead
    username = None 
    phone_number = models.CharField(max_length=15, unique=True, verbose_name="فون نمبر")
    full_name_urdu = models.CharField(max_length=255, verbose_name="پورا نام", blank=True)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='SEEKER')

    USERNAME_FIELD = 'phone_number'
    REQUIRED_FIELDS = [] 

    objects = CustomUserManager()

    def __str__(self):
        return self.phone_number
