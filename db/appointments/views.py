# -*- coding: utf-8 -*-

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from datetime import datetime, date, timedelta
from .models import Doctor, Patient, Appointment, MedicalRecord
from .forms import CustomUserCreationForm, MedicalRecordForm, PatientProfileForm, DoctorProfileForm, AppointmentForm














def home(request):
    """Page d'accueil du système de rendez-vous médical"""
    doctors_count = Doctor.objects.count()
    appointments_today = Appointment.objects.filter(date=date.today()).count()
    
    context = {
        'doctors_count': doctors_count,
        'appointments_today': appointments_today,
    }
    return render(request, 'home.html', context)


def login_view(request):
    """Vue de connexion"""
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        # Ajouter les classes CSS en cas d'erreur pour garder le style
        for field in form.fields.values():
            field.widget.attrs.update({'class': 'form-control'})
        
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                
                # Déterminer le rôle de l'utilisateur pour la redirection
                if hasattr(user, 'patient_profile'):
                    messages.success(request, f'Bienvenue {user.first_name}!')
                    return redirect('dashboard')
                elif hasattr(user, 'doctor_profile'):
                    messages.success(request, f'Bienvenue Dr {user.first_name}!')
                    return redirect('doctor_dashboard')
                elif user.is_superuser:
                    messages.success(request, f'Bienvenue administrateur {user.username}!')
                    return redirect('/admin/')
                else:
                    messages.success(request, f'Bienvenue {user.username}!')
                    return redirect('dashboard')
            else:
                messages.error(request, 'Identifiant ou mot de passe incorrect.')
        else:
            messages.error(request, 'Identifiant ou mot de passe incorrect.')
    else:
        form = AuthenticationForm()
        # Ajouter les classes CSS pour le style Bootstrap
        for field in form.fields.values():
            field.widget.attrs.update({'class': 'form-control'})
    
    return render(request, 'login.html', {'form': form})


def register_view(request):
    """Vue d'inscription"""
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            
            # Récupérer le rôle pour le message de bienvenue
            role = form.cleaned_data['role']
            if role == 'doctor':
                messages.success(request, f'Bienvenue Dr {user.first_name} {user.last_name}! Votre compte médecin a été créé avec succès!')
            else:
                messages.success(request, f'Bienvenue {user.first_name} {user.last_name}! Votre compte patient a été créé avec succès!')
            
            # Redirection selon le rôle
            if role == 'doctor':
                return redirect('doctor_dashboard')
            else:
                return redirect('dashboard')
    else:
        form = CustomUserCreationForm()
    
    return render(request, 'register.html', {'form': form})


def logout_view(request):
    """Vue de déconnexion"""
    logout(request)
    messages.info(request, 'Vous avez été déconnecté.')
    return redirect('home')


@login_required
def dashboard(request):
    """Tableau de bord utilisateur"""
    # Rediriger si c'est un médecin vers son tableau de bord spécifique
    if hasattr(request.user, 'doctor_profile'):
        return redirect('doctor_dashboard')

    patient = request.user.patient_profile
    user_appointments = Appointment.objects.filter(patient=patient).order_by('date', 'time')

    upcoming_appointments = user_appointments.filter(date__gte=date.today()).exclude(status='cancelled')
    past_appointments = user_appointments.filter(Q(date__lt=date.today()) | Q(status='completed'))
    
    context = {
        'upcoming_appointments': upcoming_appointments,
        'past_appointments': past_appointments,
        'today': date.today(),
    }
    return render(request, 'dashboard.html', context)


@login_required
def doctor_dashboard(request):
    """Tableau de bord médecin amélioré"""
    if not hasattr(request.user, 'doctor_profile'):
        messages.error(request, "Vous n'êtes pas autorisé à accéder à cette page.")
        return redirect('home')
    doctor = request.user.doctor_profile
    
    # Rendez-vous du médecin
    doctor_appointments = Appointment.objects.filter(doctor=doctor).order_by('date', 'time')
    today_appointments_list = doctor_appointments.filter(date=date.today())
    pending_appointments = doctor_appointments.filter(date__gte=date.today(), status='scheduled')
    
    # Statistiques
    stats = {
        'total': doctor_appointments.count(),
        'confirmed': doctor_appointments.filter(status='confirmed').count(),
        'pending': doctor_appointments.filter(status='scheduled').count(),
        'completed': doctor_appointments.filter(status='completed').count(),
        'today': today_appointments_list.count(),
        'patients': doctor_appointments.values('patient').distinct().count(),
    }
    
    # Patients récents
    recent_patients = Patient.objects.filter(
        appointment__doctor=doctor
    ).distinct().order_by('-created_at')[:5]
    
    context = {
        'doctor': doctor,
        'stats': stats,
        'today_appointments_list': today_appointments_list,
        'pending_appointments': pending_appointments,
        'doctor_appointments': doctor_appointments,
        'recent_patients': recent_patients,
    }
    return render(request, 'doctor_dashboard.html', context)


@login_required
def confirm_appointment(request, appointment_id):
    """Confirmer un rendez-vous"""
    if not hasattr(request.user, 'doctor_profile'):
        messages.error(request, "Accès refusé.")
        return redirect('home')
        
    doctor = request.user.doctor_profile
    appointment = get_object_or_404(Appointment, id=appointment_id, doctor=doctor)
    
    if appointment.status in ['scheduled', 'rescheduled']:
        appointment.status = 'confirmed'
        appointment.save()
        messages.success(request, 'Rendez-vous confirmé.')
    else:
        messages.warning(request, 'Ce rendez-vous ne peut plus être confirmé.')
    
    return redirect('doctor_dashboard')


@login_required
def reject_appointment(request, appointment_id):
    """Refuser un rendez-vous"""
    if not hasattr(request.user, 'doctor_profile'):
        messages.error(request, "Accès refusé.")
        return redirect('home')
        
    doctor = request.user.doctor_profile
    appointment = get_object_or_404(Appointment, id=appointment_id, doctor=doctor)
    
    if appointment.status in ['scheduled', 'rescheduled']:
        appointment.status = 'rejected'
        appointment.save()
        messages.success(request, 'Rendez-vous refusé.')
    else:
        messages.warning(request, 'Ce rendez-vous ne peut plus être refusé.')
    
    return redirect('doctor_dashboard')


@login_required
def reschedule_appointment(request, appointment_id):
    """Reporter un rendez-vous"""
    if not hasattr(request.user, 'doctor_profile'):
        messages.error(request, "Accès refusé.")
        return redirect('home')
        
    doctor = request.user.doctor_profile
    appointment = get_object_or_404(Appointment, id=appointment_id, doctor=doctor)
    
    if request.method == 'POST':
        new_date = request.POST.get('date')
        new_time = request.POST.get('time')
        comment = request.POST.get('comment', '')
        
        if new_date and new_time:
            appointment.date = new_date
            appointment.time = new_time
            if comment:
                old_notes = appointment.notes or ""
                appointment.notes = f"{old_notes}\n[Raison du report]: {comment}".strip()
            appointment.status = 'rescheduled'
            appointment.save()
            messages.success(request, 'Rendez-vous reporté.')
        else:
            messages.error(request, 'La date et l\'heure sont obligatoires.')
            
    return redirect('doctor_dashboard')


@login_required
def cancel_appointment(request, appointment_id):
    """Annuler un rendez-vous (pour médecin ou patient)"""
    if hasattr(request.user, 'doctor_profile'):
        doctor = request.user.doctor_profile
        appointment = get_object_or_404(Appointment, id=appointment_id, doctor=doctor)
        redirect_to = 'doctor_dashboard'
    elif hasattr(request.user, 'patient_profile'):
        patient = request.user.patient_profile
        appointment = get_object_or_404(Appointment, id=appointment_id, patient=patient)
        redirect_to = 'my_appointments'
    else:
        return redirect('home')
        
    if appointment.status in ['scheduled', 'confirmed']:
        appointment.status = 'cancelled'
        appointment.save()
        messages.success(request, 'Le rendez-vous a été annulé.')
    else:
        messages.warning(request, 'Ce rendez-vous ne peut plus être annulé.')
    
    return redirect(redirect_to)


@login_required
def complete_appointment(request, appointment_id):
    """Terminer un rendez-vous"""
    if not hasattr(request.user, 'doctor_profile'):
        messages.error(request, "Accès refusé.")
        return redirect('home')
        
    doctor = request.user.doctor_profile
    appointment = get_object_or_404(Appointment, id=appointment_id, doctor=doctor)
    
    if appointment.status == 'confirmed':
        appointment.status = 'completed'
        appointment.save()
        messages.success(request, f'Le rendez-vous avec {appointment.patient.first_name} {appointment.patient.last_name} a été terminé.')
    else:
        messages.warning(request, 'Ce rendez-vous ne peut pas être terminé.')
    
    return redirect('doctor_dashboard')


@login_required
def create_medical_record(request, appointment_id):
    """Vue pour créer un dossier médical"""
    if not hasattr(request.user, 'doctor_profile'):
        messages.error(request, "Accès réservé aux médecins.")
        return redirect('home')
        
    doctor = request.user.doctor_profile
    appointment = get_object_or_404(Appointment, id=appointment_id, doctor=doctor)
    
    if appointment.status != 'completed':
        messages.warning(request, "Le rendez-vous doit être marqué comme 'Terminé' pour créer un dossier médical.")
        return redirect('doctor_dashboard')
        
    # Vérifier si un dossier existe déjà
    if MedicalRecord.objects.filter(appointment=appointment).exists():
        messages.info(request, "Un dossier médical existe déjà pour ce rendez-vous.")
        return redirect('doctor_dashboard')

    if request.method == 'POST':
        form = MedicalRecordForm(request.POST)
        if form.is_valid():
            record = form.save(commit=False)
            record.appointment = appointment
            record.patient = appointment.patient
            record.doctor = doctor
            record.save()
            messages.success(request, f"Dossier médical créé pour {appointment.patient}")
            return redirect('doctor_dashboard')
    else:
        form = MedicalRecordForm()
        
    return render(request, 'create_medical_record.html', {
        'form': form,
        'appointment': appointment
    })


@login_required
def medical_history(request):
    """Historique médical pour le patient"""
    if not hasattr(request.user, 'patient_profile'):
        messages.error(request, "Accès réservé aux patients.")
        return redirect('home')
        
    patient = request.user.patient_profile
    records = MedicalRecord.objects.filter(patient=patient).order_by('-created_at')
    return render(request, 'medical_history.html', {'records': records})


@login_required
def profile_view(request):
    """Gestion du profil"""
    if hasattr(request.user, 'doctor_profile'):
        instance = request.user.doctor_profile
        form_class = DoctorProfileForm
        is_doctor = True
    elif hasattr(request.user, 'patient_profile'):
        instance = request.user.patient_profile
        form_class = PatientProfileForm
        is_doctor = False
    else:
        messages.error(request, "Profil non trouvé.")
        return redirect('home')
        
    if request.method == 'POST':
        form = form_class(request.POST, instance=instance)
        if form.is_valid():
            form.save()
            messages.success(request, "Profil mis à jour avec succès.")
            return redirect('profile')
    else:
        form = form_class(instance=instance)
        
    return render(request, 'profile.html', {'form': form, 'is_doctor': is_doctor})


def doctors_list(request):
    """Liste des médecins"""
    doctors = Doctor.objects.all()
    
    # Recherche
    search_query = request.GET.get('search', '')
    if search_query:
        doctors = doctors.filter(
            Q(first_name__icontains=search_query) |
            Q(last_name__icontains=search_query) |
            Q(specialization__icontains=search_query)
        )
    
    return render(request, 'doctors_list.html', {'doctors': doctors, 'search_query': search_query})


@login_required
def book_appointment(request):
    """Prise de rendez-vous améliorée"""
    if request.method == 'POST':
        doctor_id = request.POST.get('doctor')
        appointment_date = request.POST.get('date')
        appointment_time = request.POST.get('time')
        notes = request.POST.get('notes', '')
        
        try:
            doctor = Doctor.objects.get(id=doctor_id)
            patient = request.user.patient_profile
            
            # Vérifier si le créneau est déjà pris pour ce médecin
            is_taken = Appointment.objects.filter(
                doctor=doctor,
                date=appointment_date,
                time=appointment_time
            ).exclude(status='cancelled').exists()
            
            if is_taken:
                messages.error(request, 'Ce créneau est déjà réservé.')
            else:
                Appointment.objects.create(
                    patient=patient,
                    doctor=doctor,
                    date=appointment_date,
                    time=appointment_time,
                    notes=notes
                )
                messages.success(request, 'Votre rendez-vous a été pris avec succès!')
                return redirect('my_appointments')
                
        except Exception as e:
            messages.error(request, f'Une erreur est survenue.')
    
    doctors = Doctor.objects.all()
    context = {
        'doctors': doctors,
        'today': date.today(),
    }
    return render(request, 'book_appointment.html', context)


@login_required
def my_appointments(request):
    """Liste des rendez-vous de l'utilisateur"""
    if not hasattr(request.user, 'patient_profile'):
        return redirect('home')
    patient = request.user.patient_profile
    appointments = Appointment.objects.filter(patient=patient).order_by('date', 'time')
        
    return render(request, 'my_appointments.html', {'appointments': appointments})


