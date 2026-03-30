from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import *


# ===============================
# User Registration
# ===============================


class CustomUserForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput)
    password2 = forms.CharField(widget=forms.PasswordInput)

    ROLE_CHOICES = (
        ('doctor', 'Doctor'),
        ('patient', 'Patient'),
    )

    role = forms.ChoiceField(choices=ROLE_CHOICES)   # ✅ NEW

    class Meta:
        model = CustomUser
        fields = ['username', 'email', 'role']  # ✅ include role

    def clean(self):
        cleaned_data = super().clean()
        p1 = cleaned_data.get("password")
        p2 = cleaned_data.get("password2")

        if p1 != p2:
            raise forms.ValidationError("Passwords do not match")

        return cleaned_data


# ===============================
# Doctor Profile
# ===============================


class DoctorForm(forms.ModelForm):

    class Meta:
        model = Doctor
        fields = [
            'department',
            'qualification',
            'experience',
            'consultation_fee'
        ]

# ===============================
# Patient Profile
# ===============================


class PatientForm(forms.ModelForm):

    class Meta:
        model = Patient
        fields = [
            'age',
            'blood_group',
            'address',
            'emergency_contact'
        ]


# ===============================
# Appointment Form
# ===============================


class AppointmentForm(forms.ModelForm):

    class Meta:
        model = Appointment
        fields = [
            'doctor',
            'date',
            'time',
            'notes'
        ]


# ===============================
# Prescription Form
# ===============================


class PrescriptionForm(forms.ModelForm):
    class Meta:
        model = Prescription
        fields = ['symptoms', 'medicine', 'advice']


class MedicalReportForm(forms.ModelForm):
    class Meta:
        model = MedicalReport
        fields = ['patient', 'report_file', 'description']


# ===============================
# Blood Donation
# ===============================


class BloodDonorForm(forms.ModelForm):
    last_donated = forms.DateField(
        widget=forms.DateInput(attrs={'type': 'date'})
    )

    class Meta:
        model = BloodDonor
        fields = '__all__'


# ===============================
# Blood Request
# ===============================


class BloodRequestForm(forms.ModelForm):
    class Meta:
        model = BloodRequest
        exclude = ['patient','status']   


# ===============================
# Medicine Form
# ===============================


class MedicineForm(forms.ModelForm):

    class Meta:
        model = Medicine
        fields = [
            'name',
            'quantity',
            'manufacturer',
            'expiry_date',
            'price'
        ]


# ===============================
# Contact Form
# ===============================


class ContactForm(forms.Form):
    name = forms.CharField()
    email = forms.EmailField()
    message = forms.CharField(widget=forms.Textarea)

   