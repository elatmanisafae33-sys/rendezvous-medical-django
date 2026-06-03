# -*- coding: utf-8 -*-
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Patient, Doctor, Appointment, MedicalRecord


class AppointmentForm(forms.ModelForm):
    class Meta:
        model = Appointment
        fields = ['doctor', 'date', 'time', 'notes']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'time': forms.TimeInput(attrs={'type': 'time', 'class': 'form-control'}),
            'doctor': forms.Select(attrs={'class': 'form-select'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }


class MedicalRecordForm(forms.ModelForm):
    class Meta:
        model = MedicalRecord
        fields = ['diagnosis', 'treatment', 'prescription', 'notes']
        widgets = {
            'diagnosis': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'treatment': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'prescription': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }


class PatientProfileForm(forms.ModelForm):
    class Meta:
        model = Patient
        fields = ['first_name', 'last_name', 'date_of_birth', 'email', 'phone', 'address', 'social_security_number']
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'date_of_birth': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'social_security_number': forms.TextInput(attrs={'class': 'form-control'}),
        }


class DoctorProfileForm(forms.ModelForm):
    class Meta:
        model = Doctor
        fields = ['first_name', 'last_name', 'specialization', 'email', 'phone', 'address']
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'specialization': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }


class CustomUserCreationForm(UserCreationForm):
    ROLE_CHOICES = [
        ('patient', 'Patient'),
        ('doctor', 'Médecin'),
    ]
    
    role = forms.ChoiceField(
        choices=ROLE_CHOICES,
        required=True,
        label="Je suis un",
        widget=forms.Select()
    )
    
    email = forms.EmailField(required=True, label="Email")
    first_name = forms.CharField(max_length=100, required=True, label="Prénom")
    last_name = forms.CharField(max_length=100, required=True, label="Nom")
    date_of_birth = forms.DateField(
        required=False, 
        label="Date de naissance",
        widget=forms.DateInput(attrs={'type': 'date'}),
        help_text="Format: JJ/MM/AAAA"
    )
    phone = forms.CharField(max_length=20, required=True, label="Téléphone")
    address = forms.CharField(widget=forms.Textarea, required=True, label="Adresse")
    social_security_number = forms.CharField(
        max_length=15, 
        required=False, 
        label="Numéro de sécurité sociale (optionnel)",
        help_text="Pour les patients"
    )
    
    # Champs spécifiques aux médecins
    specialization = forms.CharField(
        max_length=200, 
        required=False, 
        label="Spécialité médicale",
        help_text="Ex: Cardiologue, Pédiatre, etc."
    )
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            if field_name == 'role':
                field.widget.attrs.update({'class': 'form-select'})
            else:
                field.widget.attrs.update({'class': 'form-control'})

    class Meta:
        model = User
        fields = ("username", "first_name", "last_name", "email")
    
    def clean(self):
        cleaned_data = super().clean()
        role = cleaned_data.get('role')
        specialization = cleaned_data.get('specialization')
        date_of_birth = cleaned_data.get('date_of_birth')
        
        if role == 'doctor' and not specialization:
            raise forms.ValidationError("La spécialité est obligatoire pour les médecins.")
        
        if role == 'patient' and not date_of_birth:
            raise forms.ValidationError("La date de naissance est obligatoire pour les patients.")
        
        return cleaned_data
    
    def clean_date_of_birth(self):
        """Valider la date de naissance de manière sécurisée"""
        date_of_birth = self.cleaned_data.get('date_of_birth')
        if date_of_birth:
            # Vérifier que la date n'est pas dans le futur
            from datetime import date
            if date_of_birth > date.today():
                raise forms.ValidationError("La date de naissance ne peut pas être dans le futur.")
            # Vérifier que la personne n'est pas trop âgée (raisonnable)
            if date_of_birth.year < 1900:
                raise forms.ValidationError("La date de naissance semble invalide.")
        return date_of_birth
    
    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']
        
        if commit:
            user.save()
            role = self.cleaned_data['role']
            
            if role == 'patient':
                # Créer l'objet Patient associé
                patient_data = {
                    'user': user,
                    'first_name': self.cleaned_data['first_name'],
                    'last_name': self.cleaned_data['last_name'],
                    'email': self.cleaned_data['email'],
                    'phone': self.cleaned_data['phone'],
                    'address': self.cleaned_data['address'],
                    'date_of_birth': self.cleaned_data['date_of_birth'],
                    'social_security_number': self.cleaned_data.get('social_security_number')
                }
                Patient.objects.create(**patient_data)
                
            elif role == 'doctor':
                # Créer l'objet Doctor associé
                doctor_data = {
                    'user': user,
                    'first_name': self.cleaned_data['first_name'],
                    'last_name': self.cleaned_data['last_name'],
                    'email': self.cleaned_data['email'],
                    'phone': self.cleaned_data['phone'],
                    'address': self.cleaned_data['address'],
                    'specialization': self.cleaned_data['specialization']
                }
                Doctor.objects.create(**doctor_data)
                
        return user
