from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models
from django.utils.timezone import now

# Custom User Manager for BaseUser
class BaseUserManager(BaseUserManager):
    def create_user(self, email, name, password=None, **extra_fields):
        if not email:
            raise ValueError("The Email field must be set")
        email = self.normalize_email(email)
        user = self.model(email=email, name=name, **extra_fields)
        
        if password is None:
            password = self.generate_default_password(user)  # Generate default password if none provided
        
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, name, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        return self.create_user(email, name, password, **extra_fields)

    def generate_default_password(self, user):
        """Generate a default password using mobile_number and dob"""
        return str(user.mobile_number) + user.dob.strftime('%Y%m%d')

# Base User Model
class BaseUser(AbstractBaseUser, PermissionsMixin):
    email = models.EmailField(unique=True)
    name = models.CharField(max_length=100)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)  # Controls Django admin access

    groups = models.ManyToManyField(
        'auth.Group', related_name='baseuser_set', blank=True, 
        help_text='The groups this user belongs to.',
        verbose_name='groups'
    )
    user_permissions = models.ManyToManyField(
        'auth.Permission', related_name='baseuser_permissions', blank=True,
        help_text='Specific permissions for this user.',
        verbose_name='user permissions'
    )
    objects = BaseUserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['name']

    def __str__(self):
        return self.name

# Staff Model
class Staff(BaseUser):
    staff_id = models.CharField(unique=True, max_length=100)
    position = models.CharField(max_length=100, null=True, blank=True)
    department = models.CharField(max_length=100, null=True, blank=True)
    mobile_number = models.CharField(max_length=15, null=True, blank=True)
    dob = models.DateField(null=True, blank=True)
    objects = BaseUserManager()

    class Meta:
        verbose_name = "Staff"
        verbose_name_plural = "Staff Members"

# Student Model
class Student(BaseUser):
    reg_id = models.CharField(unique=True, max_length=100)
    dob = models.DateField()
    mobile_number = models.CharField(max_length=15)
    attendance = models.IntegerField(default=0)
    department = models.CharField(default='MCA',max_length=100)

    # Staff ForeignKey, this is correct in Student model
    asigned_staff = models.ForeignKey(Staff, on_delete=models.CASCADE, related_name='students')

    objects = BaseUserManager()

    class Meta:
        verbose_name = "Student"
        verbose_name_plural = "Students"
        
# ODLeaveForm Model (On-Duty Leave Request)
class ODLeaveForm(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    staff = models.ForeignKey(Staff, on_delete=models.SET_NULL, null=True, blank=True)
    subject = models.CharField(max_length=200,null=True, blank=True)
    reason = models.TextField()
    start_date = models.DateField()
    end_date = models.DateField()
    submited_date = models.DateTimeField(default=now)
    approval_status = models.CharField(
        max_length=10,
        default='Pending'
    )

    def save(self, *args, **kwargs):
        if not self.staff:  # Auto-assign staff if not manually set
            self.staff = self.student.asigned_staff  
        super().save(*args, **kwargs)

    def approve(self):
        self.approval_status = 'Approved'
        self.save()

    def reject(self):
        self.approval_status = 'Rejected'
        self.save()

    class Meta:
        verbose_name = "OD Leave Form"
        verbose_name_plural = "OD Leave Forms"

# LeaveForm Model (Leave Request)
class LeaveForm(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    staff = models.ForeignKey(Staff, on_delete=models.SET_NULL, null=True, blank=True)  # Auto-assigned
    subject = models.CharField(max_length=200,null=True, blank=True)
    reason = models.TextField()
    start_date = models.DateField()
    end_date = models.DateField()
    submited_date = models.DateTimeField(default=now)
    approval_status = models.CharField(
        max_length=10,
        default='Pending'
    )

    def save(self, *args, **kwargs):
        if not self.staff:
            self.staff = self.student.asigned_staff
        super().save(*args, **kwargs)

    def approve(self):
        self.approval_status = 'Approved'
        self.save()

    def reject(self):
        self.approval_status = 'Rejected'
        self.save()

    class Meta:
        verbose_name = "Leave Form"
        verbose_name_plural = "Leave Forms"

# PermissionForm Model (Permission Request Form)
class PermissionForm(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    staff = models.ForeignKey(Staff, on_delete=models.SET_NULL, null=True, blank=True)  # Auto-assigned
    subject = models.CharField(max_length=200,null=True, blank=True)
    reason = models.TextField()
    start_date = models.DateField()
    end_date = models.DateField()
    submited_date = models.DateTimeField(default=now)
    approval_status = models.CharField(
        max_length=10,
        default='Pending'
    )

    def save(self, *args, **kwargs):
        if not self.staff:
            self.staff = self.student.asigned_staff
        super().save(*args, **kwargs)

    def approve(self):
        self.approval_status = 'Approved'
        self.save()

    def reject(self):
        self.approval_status = 'Rejected'
        self.save()

    class Meta:
        verbose_name = "Permission Form"
        verbose_name_plural = "Permission Forms"