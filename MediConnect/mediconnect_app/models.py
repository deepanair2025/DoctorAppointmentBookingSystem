from django.db import models
from django.contrib.auth.models import User

# Create your models here.

class UserProfile(models.Model):
    ROLE_CHOICES = (
                ('patient','patient'),
                ('doctor','doctor'),
                ('reception','reception')
    )
    user = models.OneToOneField(User, on_delete = models.CASCADE)
    role = models.CharField(max_length = 100, choices = ROLE_CHOICES, null = True, blank= True)

    def __str__(self):
        return  self.user.username


class Department(models.Model):
    name = models.CharField(max_length = 100)

    def __str__(self):
        return self.name

class Designation(models.Model):
    name = models.CharField(max_length = 100)

    def __str__(self):
        return self.name

class Specialization(models.Model):
    name = models.CharField(max_length = 100)

    def __str__(self):
        return self.name


class Doctor(models.Model):
    user = models.OneToOneField( User,on_delete = models.CASCADE )
    image = models.ImageField(upload_to = 'doctors/')
    designation = models.ForeignKey(Designation, on_delete = models.CASCADE)
    department = models.ForeignKey(Department, on_delete = models.CASCADE)
    specialization = models.ForeignKey(Specialization, on_delete = models.CASCADE )
    overview = models.TextField()
    qualification = models.CharField(max_length = 100)
    experience = models.IntegerField(null = True, blank = True)
    consultation_fee = models.IntegerField(default = 200)
    available_days = models.CharField(max_length = 100, default = 'monday to friday')


    def __str__(self):
        return self.user.first_name

class Slot(models.Model):

    doctor  = models.ForeignKey(Doctor, on_delete = models.CASCADE)
    date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()
    slot_duration = models.IntegerField(default = 10 )
    is_booked = models.BooleanField(default = False)

    def __str__(self):
        return self.doctor.user.first_name


class Patient(models.Model):
    user = models.OneToOneField(User,on_delete = models.CASCADE )
    mr_no = models.CharField(max_length = 10,unique =True, null = True, blank = True)
    age = models.IntegerField(null = True, blank = True)
    phone = models.CharField(max_length = 15)
    gender = models.TextField(null = True, blank = True)
    address = models.TextField(null = True, blank = True)
    created_at = models.DateTimeField(auto_now_add =True)

    def __str__(self):
        return f"{self.phone} - {self.user.first_name}"


class Appointment(models.Model):
    patient = models.ForeignKey(Patient,on_delete = models.CASCADE)
    doctor = models.ForeignKey(Doctor,on_delete = models.CASCADE)
    date  = models.DateField()
    slot = models.ForeignKey(Slot, on_delete = models.CASCADE)
    STATUS_CHOICES =[ ('pending','pending'),
                        ('confirmed','confirmed'),
                        ('cancelled','cancelled'),
                        ('rescheduled','rescheduled')]
    status = models.CharField(max_length = 20, choices = STATUS_CHOICES, default = "pending")

    def __str__(self):
        return f"{self.patient.mr_no} - {self.date}"







