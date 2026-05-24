from django.shortcuts import render,redirect
from django.contrib.auth.models import User,auth
from .models import *
from .forms import *
import ollama
from django.shortcuts import get_object_or_404
from datetime import date
from datetime import datetime, timedelta
from django.contrib.auth.decorators import login_required
import uuid



# Create your views here.
def homefn(request):
    return render(request, 'home.html')

def patienthomefn(request):

    return render(request, 'patienthome.html')

def patientloginfn(request):

    return render(request,'patienthome.html')
def doctorhomefn(request):

    return render(request, 'doctorlogin.html')

def receptionhomefn(request):
    
    return render(request, 'receptionhome.html')

def doctor_mgmntfn(request):

    return render(request,'doctor_mgmnt.html')

def finddrfn(request):
    doctors = Doctor.objects.all()
    departments = Department.objects.all()
  
    
    if request.method == "POST":

        symptoms = request.POST.get("symptoms")
        selected_department = request.POST.get("department")
        if selected_department:

            department = selected_department

            doctors = Doctor.objects.filter(department__name__icontains = department)

        elif symptoms and symptoms.strip() != "":
            if ollama:
                response = ollama.generate(
                    model="llama3.2",
                    prompt=f"""
                    Patient symptoms: {symptoms}
                    Suggest only the medical department name (one or two words only).
                    Example: Neurology, Cardiology, Dermatology, etc
                    """
                )

                department = response["response"].strip().split("\n")[0]
                department = department.replace(".", "").strip()
                print("department",department)
                doctors = Doctor.objects.filter(department__name__icontains=department)
            else:
                print("Ollama not available")

    return render(request, 'patientview.html',{'doctors':doctors,'departments':departments})


def patient_view_doctorfn(request,id):
    doctor = Doctor.objects.get(id = id)
    return render(request, 'patient_view_doctor.html',{'doctor':doctor})

def view_slotfn(request,dr_id):
    doctor = get_object_or_404(Doctor, id = dr_id )
    today = date.today().strftime("%Y-%m-%d")

    selected_date = request.GET.get("date") or today

    slots = Slot.objects.filter(doctor=doctor,date=selected_date,is_booked=False).order_by('start_time')

    if request.method == "POST":
        slot_id = request.POST.get("slot_id")

        # Check reschedule
        reschedule_appointment_id = request.session.get('reschedule_appointment_id')


        if reschedule_appointment_id:
            appointment = Appointment.objects.get(id=reschedule_appointment_id)
            del request.session['reschedule_appointment_id']

            # Redirect directly to confirm page
            return redirect(f'/confirm_booking/'f'{appointment.patient.id}/'f'{doctor.id}/'f'{slot_id}/')

        else:
            return redirect(f'/mobile_validation/{doctor.id}/?slot_id={slot_id}' )


    return render(request, 'view_slot.html',{'doctor':doctor, 'slots':slots,'selected_date':selected_date,'today': date.today()})

def mobile_validationfn(request,dr_id):
    doctor = get_object_or_404(Doctor, id = dr_id)
    patients = None
    mobile = None
    slot_id = request.GET.get("slot_id")
    if slot_id:
        slot = get_object_or_404(Slot, id=slot_id)
    
    if request.method == "POST":
        mobile = request.POST.get("mobile")

        if mobile and len(mobile) == 10:
            patients = Patient.objects.filter(phone=mobile)

    return render(request, 'mobile_validation.html', {'doctor': doctor,'patients': patients,'mobile': mobile,'slot': slot})


def contactusfn(request):
    return render(request,'contactus.html')
def add_doctorfn(request):

    if request.method == 'POST':
        dl = DoctorLoginForm(request.POST)
        dp = DoctorProfessionalForm(request.POST, request.FILES)
        if dl.is_valid() and dp.is_valid():
            user = dl.save(commit = False)
            user.set_password = user.password
            user.save()

            UserProfile.objects.create(user = user,role = 'doctor')

            doctor = dp.save(commit = False)
            doctor.user = user
            doctor.save()
            return redirect('/doctor_mgmnt/')
    else:
        dl = DoctorLoginForm()
        dp = DoctorProfessionalForm()
    
    return render(request,'doctorform.html',{'dl':dl,'dp':dp})

def add_patientfn(request, mobile, dr_id, slot_id):

    if request.method == "POST":
        first_name = request.POST.get("first_name")
        last_name = request.POST.get("last_name")
        age = request.POST.get("age")
        gender = request.POST.get("gender")
        address = request.POST.get("address")


        username = f"patient_{uuid.uuid4().hex[:8]}"

        # Create User object
        user = User.objects.create(
            username=username,
            first_name=first_name,
            last_name=last_name
        )

        # Create UserProfile
        UserProfile.objects.create(
            user=user,
            role='patient'
        )

        patient = Patient.objects.create(user=user,phone=mobile,age=age,gender=gender,address=address)

        return redirect(f'/confirm_booking/{patient.id}/{dr_id}/{slot_id}/')

    return render(request, 'addpatient.html', {'mobile': mobile})


def confirm_booking(request, patient_id, doctor_id, slot_id):
    slot = get_object_or_404(Slot, id=slot_id, is_booked=False)
    patient = get_object_or_404(Patient, id=patient_id)
    doctor = get_object_or_404(Doctor, id=doctor_id)



    if request.method == 'POST':
        Appointment.objects.create(patient_id=patient_id,doctor_id=doctor_id,date=slot.date,slot = slot,status='confirmed')

        slot.is_booked = True
        slot.save()
        return render(request,'success_page.html',{'hide_back_button': True})

    return render(request, 'confirm.html', {'patient': patient,'doctor': doctor,'slot': slot,})



def patient_mgmntfn(request):
    
    return render(request,'patient_mgmnt.html')

def view_doctorfn(request):
    doctor = Doctor.objects.all()
    return render(request, "doctorslist.html",{'dr':doctor})
    

def edit_doctorfn(request,id):
    d = Doctor.objects.get(id = id)
    u = d.user
    if request.POST:

        dl = DoctorLoginForm(request.POST, instance = u)
        dp = DoctorProfessionalForm(request.POST,request.FILES, instance = d)
        if dl.is_valid() and dp.is_valid():
            user = dl.save(commit = False)
            user.set_password(user.password)
            user.save()

            doctor = dp.save(commit = False)
            doctor.user = user
            doctor.save()
            return redirect('/doctor_mgmnt/')
    else:
        dl = DoctorLoginForm(instance = u)
        dp = DoctorProfessionalForm(instance = d)
        return render(request,'doctorform.html', {'dl':dl,'dp':dp, 'd':d})

def delete_doctorfn(request, id):

    doctor = Doctor.objects.get(id = id)
    user = doctor.user
    doctor.delete()
    user.delete()
    return redirect('/doctor_mgmnt/')


def appointment_mgmntfn(request):
    
    return render(request,'appointment_mgmnt.html')


def bookappointmentfn(request):
    
    if request.method =='POST':
        form = AppointmentForm( request.POST )
        if form.is_valid():
            appointment = form.save(commit = False)
            appointment.status = 'pending'
            appointment.save()
            slot = appointment.slot
            slot.is_booked = True
            slot.save()
            return redirect('/appointment_mgmnt/')
    else:
        form = AppointmentForm()
        return render(request, 'bookappointment.html',{'fm':form})

def viewappointmentfn(request):
    dr = Doctor.objects.all()
    appointment = None
    appointments = None
    doctor_id = None
    date = None
    if request.method == 'POST':

        appointment_id = request.POST.get('appointment_id')
        action = request.POST.get('action')

        if appointment_id and action:
            appointment = Appointment.objects.get(id = appointment_id)


            if action == "confirm" :
                appointment.status = "confirmed"
                appointment.save()

            elif action == "cancel":
                appointment.status = "cancelled"
                appointment.slot.is_booked = False
                appointment.slot.save()
                appointment.save()

            elif action == "reschedule":
                appointment.status = "rescheduled"
                appointment.slot.is_booked = False
                appointment.slot.save()
                appointment.save()
                request.session['reschedule_appointment_id'] = appointment.id
                return redirect(f'/view_slots/{appointment.doctor.id}/')

        doctor_id = request.POST.get('doctor')
        date = request.POST.get('date')

        if doctor_id and date:
            appointments = Appointment.objects.filter(doctor_id = doctor_id, date = date).order_by("slot__start_time")
            request.session['viewappointment_doctor_id'] = doctor_id
            request.session['viewappointment_date'] = date


        if appointments is None:
            doctor_id = request.session.get('viewappointment_doctor_id')
            date = request.session.get('viewappointment_date')

        if doctor_id and date:
            appointments = Appointment.objects.filter(
                doctor_id=doctor_id,
                date=date
            ).order_by('slot__start_time')
    else:
        doctor_id = request.session.get('viewappointment_doctor_id')
        date = request.session.get('viewappointment_date')

        if doctor_id and date:

            appointments = Appointment.objects.filter(
                doctor_id=doctor_id,
                date=date
            ).order_by("slot__start_time")
 

    return render(request,'viewappointment.html', {'doctors':dr, 'appointments': appointments, 'doctor_id':doctor_id, 'date':date })


def addslotfn(request):
    doctors = Doctor.objects.all()
    if request.method == 'POST':
        form = SlotForm(request.POST)
        if form.is_valid():
            doctor = form.cleaned_data['doctor']
            date = form.cleaned_data['date']
            start_time = form.cleaned_data['start_time']
            end_time = form.cleaned_data['end_time']
            duration = form.cleaned_data['slot_duration']

            start = datetime.combine(date, start_time)
            end = datetime.combine(date, end_time)

            while start < end:

                slot_end = start + timedelta(minutes=duration)

                Slot.objects.create( doctor=doctor,date=date,start_time=start.time(),end_time=slot_end.time() )

                start = slot_end
               
        return redirect('/doctor_mgmnt/')
    else:

        form = SlotForm()

        return render(request,'addslot.html', {'doctors':doctors, 'sf':form})


def patientregisterationfn(request):
    if request.method == 'POST':
        f = request.POST.get('fname')
        l = request.POST.get('lname' )  
        d = request.POST.get('dob')
        mr = request.POST.get('mr_no')
        m = request.POST.get('mobile')
        a = request.POST.get('address')
        em = request.POST.get('em')
        g = request.POST.get('gender')

        count = User.objects.count()+1
        usename = f'P000{count}'
        password = username

        user = User.objects.create_user(username = username,first_name = f, last_name = l, email = em, password = password )
        UserProfile.objects.create(user = user,role = 'patient')
        Patient.objects.create(user = user, dob=d, mr_no = mr if mr else None, phone = m, gender = g, address = a )


    else:
        return render(request,"patientregister.html")

def loginfn(request):
    if request.method =='POST':
        u = request.POST['uname']
        p = request.POST['ps']
        user = auth.authenticate(username = u, password = p)
        
        if user:
            auth.login(request,user)
            role = user.userprofile.role
            if role == 'patient':
                return redirect('/patient_home/')
            elif role == 'doctor':
                return redirect('/doctor_home/')
            else:
                return redirect('/reception_home/')
        else:
            return render(request, 'login.html',{'er':'invalid username  and password'})
    else:

        return render(request, "login.html")

def doctorslistfn(request):

    
    return render(request,"doctorslist.html")

def aboutfn(request):
    return render(request, 'about.html')

@login_required
def doctorhomefn(request):
  
    return render(request, 'doctorhome.html')

@login_required
def DoctorAppointmentViewfn(request):

    doctor = get_object_or_404(Doctor, user = request.user)
    selected_date = request.GET.get('date')

    appointment = Appointment.objects.filter(doctor = doctor, status = 'confirmed').select_related('patient', 'slot').order_by('date','slot__start_time')
    if selected_date:
        appointment = appointment.filter(date = selected_date)

    return render(request, 'DoctorAppointmentView.html', {'doctor':doctor,'appointment':appointment,'selected_date': selected_date})


def logoutfn(request):
    auth.logout(request)
    return redirect('/')