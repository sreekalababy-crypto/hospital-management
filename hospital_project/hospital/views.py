from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from .models import *
from .forms import *
from .utils import generate_slots
from django.contrib import messages
from django.http import JsonResponse
from datetime import date,datetime


# ==================================
# HOME
# ==================================


def home(request):

    return render(request, "home/index.html")


# ==================================
# REGISTER
# ==================================


def register(request):
    form = CustomUserForm()

    if request.method == "POST":
        form = CustomUserForm(request.POST)

        if form.is_valid():
            user = form.save(commit=False)

            # ✅ ADD THESE LINES
            user.first_name = request.POST.get('first_name')
            user.last_name = request.POST.get('last_name')

            user.role = request.POST.get('role')
            user.set_password(form.cleaned_data['password'])

            user.save()

            return redirect("login")

    return render(request, "authentication/register.html", {"form": form})


# ==================================
# LOGIN
# ==================================


def user_login(request):

    if request.method == "POST":

        username = request.POST.get("username")
        password = request.POST.get("password")
 
        user = authenticate(
            request,
            username=username,
            password=password
        )
        print(user)

        if user is not None:

            login(request, user)
            print(user.role)
            role = user.role.lower()

            if role == "admin":
                return redirect("admin_dashboard")

            elif role == "doctor":
                return redirect("doctor_dashboard")

            elif role == "patient":
                return redirect("patient_dashboard")
        else:
            return render(request, "authentication/login.html",{"error":"Invalid login"})
    return render(request,"authentication/login.html")


# ==================================
# LOGOUT
# ==================================


def user_logout(request):

    logout(request)

    return redirect("home")


# ==================================
# ADMIN DASHBOARD
# ==================================


from datetime import timedelta
from django.utils import timezone
from django.contrib.auth.decorators import login_required
from django.db.models import Sum


@login_required
def admin_dashboard(request):
    filter_type = request.GET.get('filter', '3days')

    today = timezone.now().date()

    if filter_type == 'all':
        start_date = today - timedelta(days=30)
    else:
        start_date = today - timedelta(days=3)

    # ✅ Appointments
    appointments = Appointment.objects.filter(
        date__gte=start_date
    ).select_related('patient__user', 'doctor__user').order_by('-date', '-time')

    # ✅ Blood Units (TOTAL)
    blood_units = BloodInventory.objects.aggregate(
        total=Sum('units_available')
    )['total'] or 0

    # ✅ Blood Group Data
    blood_group_data = BloodInventory.objects.all()

    blood_requests = BloodRequest.objects.filter(
    status="Pending"
).select_related('patient__user')
    context = {
        'doctor_count': Doctor.objects.count(),
        'patient_count': Patient.objects.count(),
        'appointment_count': Appointment.objects.count(),

        'blood_units': blood_units,
        'blood_group_data': blood_group_data,

        'blood_requests': blood_requests,

        'doctors': Doctor.objects.select_related('user'),
        'patients': Patient.objects.select_related('user'),
        'appointments': appointments,

        'filter_type': filter_type,
    }

    return render(request, 'admin/dashboard.html', context)


# ==================================
# DOCTOR DASHBOARD
# ==================================


@login_required
def doctor_dashboard(request):
    doctor = Doctor.objects.filter(user=request.user).first()

    status_filter = request.GET.get('status')

    appointments = Appointment.objects.filter(
        doctor=doctor
    ).select_related('patient__user') .prefetch_related('reports') .order_by('-date')

    if status_filter:
        appointments = appointments.filter(status=status_filter)

    # counts
    total = Appointment.objects.filter(doctor=doctor).count()
    pending = Appointment.objects.filter(doctor=doctor, status='Pending').count()
    approved = Appointment.objects.filter(doctor=doctor, status='Approved').count()
    consulted = Appointment.objects.filter(doctor=doctor, status='Consulted').count()

    return render(request, 'doctor/dashboard.html', {
        'appointments': appointments,
        'total': total,
        'pending': pending,
        'approved': approved,
        'consulted': consulted,
    })


# ==================================
# PATIENT DASHBOARD
# ==================================


@login_required
def patient_dashboard(request):
    patient = Patient.objects.filter(user=request.user).first()
    status = request.GET.get('status')

    appointments = Appointment.objects.filter(patient=patient)
    blood_requests = BloodRequest.objects.filter(patient=patient)

    if status:
        appointments = appointments.filter(status=status)

   
    appointments = appointments.select_related('doctor').prefetch_related('reports')

    total = Appointment.objects.filter(patient=patient).count()
    pending = Appointment.objects.filter(patient=patient, status='Pending').count()
    approved = Appointment.objects.filter(patient=patient, status='Approved').count()
    consulted = Appointment.objects.filter(patient=patient, status='Consulted').count()

    return render(request, 'patient/dashboard.html', {
        'appointments': appointments,
        'blood_requests': blood_requests,   

        'total': total,
        'pending': pending,
        'approved': approved,
        'consulted': consulted,
    })


# ==================================
# ADMIN BOOK APPOINTMENT
# ==================================


from .utils import generate_slots       

@login_required
def admin_book_appointment(request):
    context, redirect_response = handle_booking_admin(request)

    if redirect_response:
        return redirect('home')

    return render(request, "appointment/admin_book.html", context)


def handle_booking_admin(request):
    doctors = Doctor.objects.all()
    patients = Patient.objects.all()

    selected_doctor = None
    selected_doctor_id = None
    selected_patient_id = None
    selected_date = None

    slots = []
    booked_slots = []
    disabled_slots = []

    if request.method == "POST":
        doctor_id = request.POST.get("doctor")
        patient_id = request.POST.get("patient")
        date_str = request.POST.get("date")
        selected_slot = request.POST.get("slot")

        # Store raw IDs for template reuse
        selected_doctor_id = doctor_id
        selected_patient_id = patient_id

        
        try:
            doctor_id = int(doctor_id) if doctor_id else None
            patient_id = int(patient_id) if patient_id else None
        except (ValueError, TypeError):
            messages.error(request, "Invalid doctor or patient selection")
            return None, redirect(request.path)

        # ✅ Date handling
        if date_str:
            try:
                selected_date = date.fromisoformat(date_str)

                if selected_date < date.today():
                    messages.error(request, "Past date not allowed")
                    return None, redirect(request.path)

            except ValueError:
                messages.error(request, "Invalid date format")
                return None, redirect(request.path)

        # ✅ Fetch doctor safely
        if doctor_id:
            try:
                selected_doctor = Doctor.objects.get(id=doctor_id)
            except Doctor.DoesNotExist:
                messages.error(request, "Doctor not found")
                return None, redirect(request.path)

        # ✅ Generate slots
        if selected_doctor and selected_date:
            slots = generate_slots()

            booked_slots = list(
                Appointment.objects.filter(
                    doctor=selected_doctor,
                    date=selected_date
                ).values_list('time', flat=True)
            )

            # Disable past time
            if selected_date == date.today():
                now = datetime.now().time()

                for s in slots:
                    try:
                        slot_time = datetime.strptime(s, "%H:%M").time()
                        if slot_time <= now:
                            disabled_slots.append(s)
                    except ValueError:
                        continue  # skip invalid slot format

        # ✅ Booking logic
        if selected_slot and selected_doctor and selected_date and patient_id:

            if selected_slot in booked_slots:
                messages.error(request, "Slot already booked")

            elif selected_slot in disabled_slots:
                messages.error(request, "Cannot book past time")

            else:
                try:
                    patient = Patient.objects.get(id=patient_id)
                except Patient.DoesNotExist:
                    messages.error(request, "Patient not found")
                    return None, redirect(request.path)
                time_obj = datetime.strptime(selected_slot, "%H:%M").time()

                Appointment.objects.create(
                    doctor=selected_doctor,
                    patient=patient,
                    date=selected_date,
                    time=time_obj
                )

                messages.success(request, "Appointment booked successfully")
                return None, redirect(request.path)

    
    context = {
        'doctors': doctors,
        'patients': patients,
        'selected_doctor_id': selected_doctor_id,
        'selected_patient_id': selected_patient_id,
        'selected_date': selected_date,
        'slots': slots,
        'booked_slots': booked_slots,
        'disabled_slots': disabled_slots,
        'today': date.today().isoformat()
    }

    return context, None

    
# ==================================
# PATIENT BOOK APPOINTMENT
# ==================================


@login_required
def book_appointment(request):

    doctors = Doctor.objects.all()
    selected_doctor = None
    selected_date = None
    slots = []
    booked_slots = []
    disabled_slots = []

    if request.method == "POST":
        doctor_id = request.POST.get("doctor")
        date_str = request.POST.get("date")
        selected_slot = request.POST.get("slot")

        # Convert date
        if date_str:
            try:
                selected_date = date.fromisoformat(date_str)

                # ❌ Prevent past date
                if selected_date < date.today():
                    messages.error(request, "Past date not allowed")
                    return redirect('book_appointment')

            except:
                messages.error(request, "Invalid date")
                return redirect('book_appointment')

        # Get doctor
        if doctor_id:
            selected_doctor = Doctor.objects.filter(id=doctor_id).first()

        # Generate slots
        if selected_doctor and selected_date:
            slots = generate_slots()

            # Booked slots
            booked_slots = [
                    t.strftime("%H:%M") for t in
                    Appointment.objects.filter(
                        doctor=selected_doctor,
                        date=selected_date
                    ).values_list('time', flat=True)
                ]

            # Disable past time slots (today only)
            if selected_date == date.today():
                now = datetime.now().time()

                for s in slots:
                    slot_time = datetime.strptime(s, "%H:%M").time()
                    if slot_time <= now:
                        disabled_slots.append(s)

        # Booking logic
        if selected_slot and selected_doctor and selected_date:

            if selected_slot in booked_slots:
                messages.error(request, "Slot already booked")

            elif selected_slot in disabled_slots:
                messages.error(request, "Cannot book past time")

            else:
                patient, created = Patient.objects.get_or_create(user=request.user)
                Appointment.objects.create(
                    doctor=selected_doctor,
                    patient=patient,
                    date=selected_date,
                    time=selected_slot
                )
                messages.success(request, "Appointment booked")
                return redirect('patient_dashboard')

    return render(request, 'appointment/book_appointment.html', {
        'doctors': doctors,
        'selected_doctor': selected_doctor,
        'selected_date': selected_date,
        'slots': slots,
        'booked_slots': booked_slots,
        'disabled_slots': disabled_slots,
        'today': date.today().isoformat()
    })


# ==================================
# PATIENT APPOINTMENTS
# ==================================


@login_required
def patient_appointments(request):
    patient = Patient.objects.filter(user=request.user).first() 

    appointments = Appointment.objects.filter(
        patient=patient
    ).select_related('doctor').order_by('-date','-time')

    return render(request, 'appointment/appointment_list.html', {
        'appointments': appointments,
        'role': 'patient'
    })

@login_required
def admin_appointments(request):
    appointments = Appointment.objects.all().select_related(
        'patient', 'doctor', 'doctor__department'
    ).order_by('-date')

    return render(request, 'appointments/appointment_list.html', {
        'appointments': appointments,
        'role': 'admin'
    })

@login_required
def doctor_appointments(request):
    doctor = Doctor.objects.filter(user=request.user).first()

    appointments = Appointment.objects.filter(
        doctor=doctor
    ).select_related('patient').order_by('-date')

    return render(request, 'appointments/appointment_list.html', {
        'appointments': appointments,
        'role': 'doctor'
    })


# ==================================
# APPROVE APPOINTMENT
# ==================================


@login_required
def approve_appointment(request, id):
    appointment = get_object_or_404(Appointment, id=id)

    appointment.status = "Approved"
    appointment.save()

    # Send email to patient
    send_mail(
        subject="Appointment Approved",
        message=f"""
Hello {appointment.patient.user.username},

Your appointment has been APPROVED.

Doctor: {appointment.doctor.user.username}
Date: {appointment.date}
Time: {appointment.time}

Please arrive 10 minutes early.

Thank you.
        """,
        from_email=settings.EMAIL_HOST_USER,
        recipient_list=[appointment.patient.user.email],
    )

    messages.success(request, "Appointment approved and email sent.")
    return redirect('doctor_dashboard')


# ==================================
# REJECT APPOINTMENT
# ==================================


@login_required
def reject_appointment(request, id):
    appointment = get_object_or_404(Appointment, id=id)

    appointment.status = "Rejected"
    appointment.save()

    # Send rejection email
    send_mail(
        subject="Appointment Rejected",
        message=f"""
Hello {appointment.patient.user.username},

We regret to inform you that your appointment has been REJECTED.

Doctor: {appointment.doctor.user.username}
Date: {appointment.date}

Please book another slot.

Thank you.
        """,
        from_email=settings.EMAIL_HOST_USER,
        recipient_list=[appointment.patient.user.email],
    )

    messages.error(request, "Appointment rejected and email sent.")
    return redirect('doctor_dashboard')


@login_required
def mark_consulted(request, id):
    appt = get_object_or_404(Appointment, id=id)
    appt.status = 'Consulted'
    appt.save()
    return redirect('doctor_dashboard')


# ==================================
# ADD PRESCRIPTION
# ==================================


@login_required
def add_prescription(request, id):

    appointment = get_object_or_404(Appointment, id=id)
    doctor = Doctor.objects.filter(user=request.user).first()
    print("Appointment ID:", id)
    try:
        prescription = Prescription.objects.get(appointment=appointment)
    except Prescription.DoesNotExist:
        prescription = None

    if request.method == 'POST':
        form = PrescriptionForm(request.POST, instance=prescription)
        if form.is_valid():
            obj = form.save(commit=False)
            obj.appointment = appointment
            obj.doctor = doctor
            obj.patient = appointment.patient
            obj.save()
            return redirect('doctor_dashboard')
    else:
        form = PrescriptionForm(instance=prescription)

    return render(request, 'doctor/add_prescription.html', {
        'form': form,
        'appointment': appointment
    })


# ==================================
# VIEW PRESCRIPTION
# ==================================


@login_required
def view_prescription(request, id):
    prescription = get_object_or_404(Prescription, appointment_id=id)

    return render(request, 'prescription/view_prescription.html', {
        'prescription': prescription
    })

@login_required
def patient_history(request, patient_id):
    appointments = Appointment.objects.filter(
        patient_id=patient_id,
        status='Consulted'
    ).select_related('doctor')

    return render(request, 'doctor/patient_history.html', {
        'appointments': appointments
    })


# ==================================
# DOWNLOAD PRESCRIPTION
# ==================================


from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from django.http import HttpResponse

@login_required
def download_prescription(request, id):
    prescription = get_object_or_404(Prescription, id=id)

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="prescription_{id}.pdf"'

    doc = SimpleDocTemplate(response)
    styles = getSampleStyleSheet()

    elements = []

    elements.append(Paragraph("Prescription", styles['Title']))
    elements.append(Spacer(1, 12))

    elements.append(Paragraph(f"Patient: {prescription.appointment.patient.user.username}", styles['Normal']))
    elements.append(Paragraph(f"Doctor: {prescription.appointment.doctor.user.username}", styles['Normal']))
    elements.append(Spacer(1, 12))

    elements.append(Paragraph(f"Symptoms: {prescription.symptoms}", styles['Normal']))
    elements.append(Spacer(1, 10))

    elements.append(Paragraph(f"Medicine: {prescription.medicine}", styles['Normal']))
    elements.append(Spacer(1, 10))

    elements.append(Paragraph(f"Advice: {prescription.advice}", styles['Normal']))

    doc.build(elements)
    return response


from django.http import JsonResponse


# ==================================
# AUPDATE STATUS
# ==================================


@login_required
def update_status_ajax(request):
    if request.method == "POST":
        id = request.POST.get('id')
        status = request.POST.get('status')

        appointment = get_object_or_404(Appointment,id=id)
        appointment.status = status
        appointment.save()

        return JsonResponse({'success': True})

    return JsonResponse({'success': False})


# ==================================
# APPOINTMENT LIST
# ==================================

@login_required
def appointment_list(request):

    patient = Patient.objects.filter(user=request.user).first()
    appointments = Appointment.objects.filter(patient=patient)

    return render(request,"appointment/appointment_list.html",{"appointments": appointments})

# View detail
@login_required
def appointment_detail(request, id):
    appointment = get_object_or_404(Appointment, id=id)
    return render(request, 'appointment/appointment_details.html', {
        'appointment': appointment
    })
# 🔹 Delete appointment

@login_required
def doctor_delete_appointment(request, id):
    doctor = Doctor.objects.get(user=request.user)

    appointment = get_object_or_404(
        Appointment,
        id=id,
        doctor=doctor   
    )

    if appointment.status != "Approved" and  appointment.status != "Consulted":
        appointment.delete()
        messages.success(request, "Appointment deleted successfully")

    else:
        messages.error(request, "Only pending appointments can be deleted")

    return redirect('doctor_dashboard')


# ==================================
# CANCEL APPOINTMENT
# ==================================


@login_required
def cancel_appointment(request, id):
    patient = Patient.objects.filter(user=request.user).first()  

    appointment = get_object_or_404(
        Appointment,
        id=id,
        patient=patient   
    )

    if appointment.status.lower() == "pending":
        appointment.status = "Cancelled"
        appointment.save()
        messages.success(request, "Cancelled successfully")
    else:
        messages.error(request, "Only pending can be cancelled")

    return redirect('patient_dashboard')


# ==================================
# CONSULT PATIENT
# ==================================


@login_required
def consult_patient(request, id):
    appt = get_object_or_404(Appointment, id=id)

    if request.method == 'POST':
        prescription = request.POST.get('prescription')

        appt.prescription = prescription
        appt.status = 'Consulted'   
        appt.save()

        return redirect('doctor_dashboard')

    return render(request, 'doctor/consult.html', {'appt': appt})


# ==================================
# CREATE PRESCRIPTION
# ==================================


@login_required
def create_prescription(request, id):

    appointment = get_object_or_404(Appointment, id=id)

    form = PrescriptionForm()

    if request.method == "POST":

        form = PrescriptionForm(request.POST)

        if form.is_valid():

            prescription = form.save(commit=False)

            prescription.appointment = appointment
            prescription.doctor = appointment.doctor
            prescription.patient = appointment.patient

            prescription.save()

            return redirect("doctor_dashboard")

    return render(
        request,
        "doctor/prescription_create.html",
        {"form": form}
    )


# ==================================
# UPLOAD MEDICAL REPORT
# ==================================


@login_required
def upload_medical_report(request, appointment_id):
    appointment = get_object_or_404(Appointment, id=appointment_id)
    doctor = Doctor.objects.filter(user=request.user).first()

    if appointment.doctor != doctor:
        messages.error(request, "Unauthorized")
        return redirect('doctor_dashboard')

    if request.method == "POST":
        form = MedicalReportForm(request.POST, request.FILES)

        if form.is_valid():
            report = form.save(commit=False)
            report.appointment = appointment   
            report.patient = appointment.patient
            report.doctor = doctor
            report.save()

            messages.success(request, "Report uploaded")
            return redirect('doctor_dashboard')
    else:
        form = MedicalReportForm()

    return render(request, 'doctor/upload_report.html', {
        'form': form
    })


# ==================================
# VIEW MEDICAL REPORT
# ==================================


@login_required
def view_medical_reports(request):
    patient = Patient.objects.filter(user=request.user).first()

    reports = MedicalReport.objects.filter(
        patient=patient
    ).select_related('doctor').order_by('-created_at')

    return render(request, 'patient/medical_reports.html', {
        'reports': reports
    })


@login_required
def doctor_reports(request):
    doctor = Doctor.objects.filter(user=request.user).first()

    reports = MedicalReport.objects.filter(
        doctor=doctor
    ).select_related('patient').order_by('-created_at')

    return render(request, 'doctor/medical_reports.html', {
        'reports': reports
    })


# ==================================
# BLOOD BANK
# ==================================


@login_required
def blood_bank(request):

    donors = BloodDonor.objects.all()

    group = request.GET.get('group')
    if group:
        donors = donors.filter(blood_group=group)

    return render(
        request,
        "bloodbank/blood_bank.html",
        {
            "donors": donors   
        }
    )


# ==================================
# BLOOD DONATION
# ==================================


from .models import BloodInventory

@login_required
def blood_donation(request):
    if request.method == "POST":
        form = BloodDonorForm(request.POST)

        if form.is_valid():
            donor = form.save()

            blood, created = BloodInventory.objects.get_or_create(
                blood_group=donor.blood_group,
                defaults={'units_available': 0}
            )

            blood.units_available += 1
            blood.save()

            messages.success(request, "Thank you for donating blood ❤️")
            return redirect("patient_dashboard")

        else:
            print("FORM ERRORS:", form.errors) 

    else:
        form = BloodDonorForm()

    return render(request, "bloodbank/blood_donation.html", {"form": form})


# ==================================
# BLOOD REQUEST
# ==================================


from django.contrib import messages
from .models import BloodInventory
@login_required
def blood_request(request):

    if request.method == "POST":
        form = BloodRequestForm(request.POST)

        if form.is_valid():
            req = form.save(commit=False)
            req.patient = Patient.objects.get(user=request.user)
            req.save()

            messages.success(request, "Blood request submitted successfully")
            return redirect("patient_dashboard")

        else:
            print("FORM ERRORS:", form.errors)

    else:
        form = BloodRequestForm()

    return render(request, "bloodbank/blood_request.html", {"form": form})


# ==================================
# APPROVE BLOOD REQUEST
# ==================================


@login_required
def approve_blood_request(request, id):
    req = get_object_or_404(BloodRequest, id=id)

    if req.status != "Pending":
        messages.error(request, "Already processed")
        return redirect('admin_dashboard')

    # ✅ Always ensure inventory exists
    blood, created = BloodInventory.objects.get_or_create(
        blood_group=req.blood_group,
        defaults={'units_available': 0}
    )

    if blood.units_available < req.units_needed:
        messages.error(request, f"Only {blood.units_available} units available")
        return redirect('admin_dashboard')

    blood.units_available -= req.units_needed
    blood.save()

    req.status = "Approved"
    req.save()

    messages.success(request, "Blood request approved successfully")
    return redirect('admin_dashboard')


# ==================================
# REJECT BLOOD REQUEST
# ==================================


@login_required
def reject_blood_request(request, id):
    req = get_object_or_404(BloodRequest, id=id)

    # 🚨 prevent re-reject
    if req.status != "Pending":
        messages.error(request, "Already processed")
        return redirect('admin_dashboard')

    req.status = "Rejected"
    req.save()

    messages.error(request, "Blood request rejected")
    return redirect('admin_dashboard')

from datetime import date, timedelta

def clean_last_donated(self):
    last = self.cleaned_data.get('last_donated')
    if last and (date.today() - last).days < 90:
        raise forms.ValidationError("You can donate only after 90 days")
    return last


# ==================================
# MEDICINE INVENTORY
# ==================================


@login_required
def medicine_inventory(request):

    medicines = Medicine.objects.all()

    return render(
        request,
        "medicine/inventory.html",
        {"medicines": medicines}
    )


@login_required
def add_medicine(request):

    form = MedicineForm()

    if request.method == "POST":

        form = MedicineForm(request.POST)

        if form.is_valid():

            form.save()

            return redirect("medicine_inventory")

    return render(
        request,
        "medicine/add_medicine.html",
        {"form": form}
    )

@login_required
def pending_doctors(request):

    doctors = Doctor.objects.filter(approved=False)

    return render(
        request,
        "admin/pending_doctors.html",
        {"doctors": doctors}
    )


@login_required
def approve_doctor(request, id):

    doctor = Doctor.objects.get(id=id)

    doctor.approved = True

    doctor.save()

    return redirect("pending_doctors")





def aboutus(request):
    return render(request,'home/about.html')



from django.core.mail import send_mail
from django.contrib import messages
from .forms import ContactForm
from django.conf import settings

def contactus(request):
    if request.method == "POST":
        form = ContactForm(request.POST)

        if form.is_valid():
            name = form.cleaned_data['name']
            email = form.cleaned_data['email']
            message = form.cleaned_data['message']

            subject = f"Contact Message from {name}"

            full_message = f"""
Name: {name}
Email: {email}

Message:
{message}
"""

            send_mail(
                subject,
                full_message,
                settings.EMAIL_HOST_USER,   
                [settings.EMAIL_HOST_USER], 
                fail_silently=False         
            )

            messages.success(request, "Message sent successfully!")
            return redirect('contact_us')

    else:
        form = ContactForm()

    return render(request, 'home/contact.html', {'form': form})
