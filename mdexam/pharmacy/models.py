from django.db import models


from django.contrib.auth.models import AbstractBaseUser, BaseUserManager

from django.contrib.auth.models import PermissionsMixin


class UserManager(BaseUserManager):
    def create_user(self, username, first_name, last_name, email, pharmacyId, accessLevel, password=None, *args, **kwargs):

        if not username:
            raise ValueError('Username is Required')
        if not first_name:
            raise ValueError('First Name is Required')
        if not last_name:
            raise ValueError('Last Name is Required')
        if not email:
            raise ValueError('Email is Required')
        if not pharmacyId:
            raise ValueError('Pharmacy Id is Required')
        if not accessLevel:
            raise ValueError('Access Level is Required')
       
        user = self.model(first_name=first_name, last_name=last_name, email=self.normalize_email(email),
                          username=username, pharmacyId=pharmacyId, accessLevel=accessLevel)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, username, first_name, last_name, email,pharmacyId, accessLevel,password, *args, **kwargs):

        user = self.creat_user(first_name=first_name, last_name=last_name, email=self.normalize_email(email),
                               username=username, pharmacyId=pharmacyId,
                               accessLevel=accessLevel, password=password)
        user.is_staff = True
        user.is_admin = True
        user.is_superuser = True
        user.save(using=self._db)
        return user


class Account(AbstractBaseUser, PermissionsMixin):
    first_name = models.CharField(max_length=155)
    last_name = models.CharField(max_length=155)
    username = models.CharField(max_length=155,unique=True)
    email = models.EmailField(max_length=155)
    pharmacyId = models.IntegerField()
    accessLevel = models.CharField(max_length=155)

    createdAt = models.DateTimeField(auto_now_add=True)
    last_login = models.DateTimeField(auto_now=True)

    is_active = models.BooleanField(default=True)
    is_admin = models.BooleanField(default=False)
    is_superuser = models.BooleanField(default=False)
    is_staff = models.BooleanField(default=False)

    USERNAME_FIELD = 'username'
    REQUIRED_FIELDS = ['first_name', 'last_name', 'email', 'pharmacyId','accessLevel',]
    objects = UserManager()

    def __unicode__(self):
        return self.username
