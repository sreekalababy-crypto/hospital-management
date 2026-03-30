from django.urls import path
from . import views


urlpatterns = [

# Home

path('', views.home, name="home"),
path('aboutus/', views.aboutus, name="about_us"),
path('contact/', views.contactus, name="contact_us"),

# Authentication

path('/register/?role=doctor', views.register, name="register"),
path('login/', views.user_login, name="login"),
path('logout/', views.user_logout, name="logout"),

# Dashboards

path('admin-dashboard/', views.admin_dashboard, name="admin_dashboard"),
path('doctor-dashboard/', views.doctor_dashboard, name="doctor_dashboard"),
path('patient-dashboard/', views.patient_dashboard, name="patient_dashboard"),


# Appointment

path('admin-book/', views.admin_book_appointment, name='admin_book'),
path('appointment/book_appointment/', views.book_appointment, name="book_appointment"),
path('appointment/list/', views.appointment_list, name="appointment_list"),
path('appointments/<int:id>/',views.appointment_detail,name="appointment_detail"),
path('appointments/<int:id>/cancel/',views.cancel_appointment,name="appointment_cancel"),
path('patient/appointments/', views.patient_appointments, name='patient_appointments'),

# Appointment actions

path('approve/<int:id>/', views.approve_appointment, name='approve_appointment'),
path('doctor/reject/<int:id>/', views.reject_appointment, name='reject_appointment'),
path('doctor/delete/<int:id>/', views.doctor_delete_appointment, name='doctor_delete_appointment'),
path('consult/<int:id>/', views.consult_patient, name='consult_patient'),
path('consult/<int:id>/', views.mark_consulted, name='mark_consulted'),
path('reject/<int:id>/', views.reject_appointment, name='reject_appointment'),

# Reports 

path('upload-report/<int:appointment_id>/', views.upload_medical_report, name='upload_report'),
path('my-reports/', views.view_medical_reports, name='view_reports'),
path('doctor-reports/', views.doctor_reports, name='doctor_reports'),

# Prescription

path('prescription/<int:id>/', views.add_prescription, name='add_prescription'),
path('prescription/<int:id>/', views.view_prescription, name='view_prescription'),
path('history/<int:patient_id>/', views.patient_history, name='patient_history'),
path('download/<int:id>/', views.download_prescription, name='download_prescription'),
path('ajax/update-status/', views.update_status_ajax, name='update_status_ajax'),
path('prescription/create/<int:id>/', views.create_prescription, name="create_prescription"),

# Blood Bank

path('blood/', views.blood_bank, name="blood_bank"),
path('blood/donate/', views.blood_donation, name="blood_donation"),
path('blood/request/', views.blood_request, name="blood_request"),
path('blood-donation/', views.blood_donation, name='blood_donation'),
path('approve-blood-request/<int:id>/', views.approve_blood_request, name='approve_blood_request'),
path('reject-blood-request/<int:id>/', views.reject_blood_request, name='reject_blood_request'),

# # Medicine
# path('medicine/', views.medicine_inventory, name="medicine_inventory"),
# path('medicine/add/', views.add_medicine, name="add_medicine"),


# path('admin/pending-doctors/',views.pending_doctors,name="pending_doctors"),
# path('admin/approve-doctor/<int:id>/',views.approve_doctor,name="approve_doctor"),

]
