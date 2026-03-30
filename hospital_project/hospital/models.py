from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone
from django.conf import settings


# ===============================
# Custom User
# ===============================

class CustomUser(AbstractUser):

    ROLE_CHOICES = (
        ('admin', 'Admin'),
        ('doctor', 'Doctor'),
        ('patient', 'Patient'),
    )

    role = models.CharField(max_length=10, choices=ROLE_CHOICES)
    phone = models.CharField(max_length=15,default="")

    

    def __str__(self):
        return self.username


# ===============================
# Doctor Model
# ===============================


class Doctor(models.Model):

    user = models.OneToOneField(CustomUser,on_delete=models.CASCADE,
        related_name="doctor_profile"
    )

    department = models.CharField(max_length=100,default="")
    phone = models.CharField(max_length=15)
    qualification = models.CharField(max_length=200,default="")
    experience = models.IntegerField(default=0)
    consultation_fee = models.DecimalField(max_digits=8, decimal_places=2,default=0)
    approved = models.BooleanField(default=False)

    def __str__(self):
        return self.user.username
    

# ===============================
# Doctor Schedule
# ===============================

class DoctorSchedule(models.Model):

    doctor = models.ForeignKey("Doctor",on_delete=models.CASCADE)
    day_of_week = models.IntegerField()
    start_time = models.TimeField()
    end_time = models.TimeField()


# ===============================
# Patient Model
# ===============================


class Patient(models.Model):

    user = models.OneToOneField(
        CustomUser,
        on_delete=models.CASCADE,
        related_name="patient_profile"
    )

    age = models.IntegerField(null=True,blank=True)
    phone = models.CharField(max_length=15)
    blood_group = models.CharField(max_length=5)
    address = models.TextField()
    emergency_contact = models.CharField(max_length=15)

    def __str__(self):
        return self.user.username


# ===============================
# Appointment Model
# ===============================


class Appointment(models.Model):


    patient = models.ForeignKey(Patient, on_delete=models.CASCADE,related_name="appointments")
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE)

    date = models.DateField()
    time = models.TimeField()

    notes = models.TextField(blank=True, null=True)

    status = models.CharField(
        max_length=20,
        choices=[('Pending','Pending'),('Approved','Approved'),('Consulted','Consulted'),('Cancelled','Cancelled'),('Rejected','Rejected')],default="Pending"
    )

    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ('doctor','date','time')
        ordering = ['-date', '-time']

    def __str__(self):
        return f"{self.patient} - {self.date}"


# ===============================
# Prescription Model
# ===============================


class Prescription(models.Model):
    appointment = models.OneToOneField('Appointment', on_delete=models.CASCADE,related_name='prescription')
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE, null=True)
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, null=True)
    symptoms = models.TextField()
    medicine = models.TextField()
    advice = models.TextField()

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Prescription {self.id}"


# ===============================
# Medical Report
# ===============================


class MedicalReport(models.Model):
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE)
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE)

    appointment = models.ForeignKey(
        Appointment,
        on_delete=models.CASCADE,
        related_name='reports',null=True,blank=True   # ✅ VERY IMPORTANT
    )

    report_file = models.FileField(upload_to='reports/')
    description = models.TextField(blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Report - {self.patient}"


# ===============================
# Blood Donor
# ===============================


class BloodDonor(models.Model):
    name = models.CharField(max_length=100)
    age = models.IntegerField(null=True, blank=True)   # ✅ FIXED
    blood_group = models.CharField(max_length=5)
    phone = models.CharField(max_length=15)
    address = models.TextField(null=True, blank=True)  # ✅ FIXED
    last_donated = models.DateField(null=True, blank=True)

    def __str__(self):
        return f"{self.name} ({self.blood_group})"


# ===============================
# Blood Inventory
# ===============================

    
class BloodInventory(models.Model):
    blood_group = models.CharField(max_length=5)
    units_available = models.IntegerField(default=0)  # ✅ IMPORTANT

    def __str__(self):
        return f"{self.blood_group} - {self.units_available} units"


# ===============================
# Blood Request
# ===============================


class BloodRequest(models.Model):

    patient = models.ForeignKey(
        Patient,
        on_delete=models.CASCADE,
        related_name="blood_requests"
    )

    blood_group = models.CharField(max_length=5)
    units_needed = models.IntegerField()
    hospital = models.CharField(max_length=200)

    status = models.CharField(
        max_length=20,
        default="Pending"
    )

    def __str__(self):
        return f"{self.patient} - {self.blood_group}"


# ===============================
# Medicine Model
# ===============================

class Medicine(models.Model):

    name = models.CharField(max_length=100,default="")
    quantity = models.IntegerField(default=0)
    manufacturer = models.CharField(max_length=200,default="")
    expiry_date = models.DateField(default="")
    price = models.DecimalField(max_digits=8, decimal_places=2,default=0)

    def __str__(self):
        return self.name


# ===============================
# Contact Message
# ===============================

class ContactMessage(models.Model):

    name = models.CharField(max_length=100)
    email = models.EmailField()
    message = models.TextField()

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

