"""
URL configuration for MediConnect project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from mediconnect_app.views import *
from django.conf import settings

from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', homefn),
    path('patient_home/',patienthomefn),
    path('find_dr/',finddrfn),
    path('patient_view_doctor/<int:id>',patient_view_doctorfn),
    path('view_slots/<int:dr_id>/',view_slotfn),
    path('mobile_validation/<int:dr_id>/',mobile_validationfn),
    path('add_patient/<int:mobile>/<int:dr_id>/<int:slot_id>/',add_patientfn),
    path('doctorslist/',doctorslistfn),
    path('confirm_booking/<int:patient_id>/<int:doctor_id>/<int:slot_id>/',confirm_booking),
    path('viewappointment/',viewappointmentfn),
    path('doctor_home/', doctorhomefn),
    path('contact_us/', contactusfn),

    path('reception_home/', receptionhomefn),
    path('doctor_mgmnt/',doctor_mgmntfn),
    path('add_doctor/',add_doctorfn),
    path('view_doctor/',view_doctorfn),
    path('edit_doctor/<int:id>',edit_doctorfn),
    path('delete_doctor/<int:id>',delete_doctorfn),
    path('add_slot/',addslotfn),

    path('appointment_mgmnt/',appointment_mgmntfn),
    path('book_appointment/',bookappointmentfn),

    

    path('doctor_home/', doctorhomefn),
    path('doctor_appointment_view/', DoctorAppointmentViewfn),   
   

    path('patientlogin/', patientloginfn),
    path('patientregister/', patientregisterationfn),
    path('login/', loginfn),
    path('logout/', logoutfn),


    path('about/', aboutfn),


]+static (settings.MEDIA_URL,document_root=settings.MEDIA_ROOT)
