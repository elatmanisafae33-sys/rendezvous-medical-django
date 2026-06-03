# -*- coding: utf-8 -*-
from django.db import models
from django.contrib.auth.models import User
from datetime import datetime, time, timedelta


class Doctor(models.Model):
    """Modèle pour les médecins"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='doctor_profile', null=True, blank=True, verbose_name="Utilisateur")
    first_name = models.CharField(max_length=100, verbose_name="Prénom")
    last_name = models.CharField(max_length=100, verbose_name="Nom")
    specialization = models.CharField(max_length=200, verbose_name="Spécialité")
    email = models.EmailField(verbose_name="Email")
    phone = models.CharField(max_length=20, verbose_name="Téléphone")
    address = models.TextField(verbose_name="Adresse")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Médecin"
        verbose_name_plural = "Médecins"
        ordering = ['last_name', 'first_name']

    def __str__(self):
        return f"Dr {self.first_name} {self.last_name} - {self.specialization}"


class Patient(models.Model):
    """Modèle pour les patients"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='patient_profile', null=True, blank=True, verbose_name="Utilisateur")
    first_name = models.CharField(max_length=100, verbose_name="Prénom")
    last_name = models.CharField(max_length=100, verbose_name="Nom")
    date_of_birth = models.DateField(null=True, blank=True, verbose_name="Date de naissance")
    email = models.EmailField(verbose_name="Email")
    phone = models.CharField(max_length=20, verbose_name="Téléphone")
    address = models.TextField(verbose_name="Adresse")
    social_security_number = models.CharField(max_length=15, unique=True, null=True, blank=True, verbose_name="Numéro de sécurité sociale")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Patient"
        verbose_name_plural = "Patients"
        ordering = ['last_name', 'first_name']

    def __str__(self):
        return f"{self.first_name} {self.last_name}"
    
    @property
    def age(self):
        """Calculer l'âge de manière sécurisée"""
        from .utils import calculate_age
        return calculate_age(self.date_of_birth)


class Appointment(models.Model):
    """Modèle pour les rendez-vous"""
    STATUS_CHOICES = [
        ('scheduled', 'En attente'),
        ('confirmed', 'Confirmé'),
        ('rejected', 'Refusé'),
        ('rescheduled', 'Reporté'),
        ('cancelled', 'Annulé'),
        ('completed', 'Terminé'),
    ]

    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, verbose_name="Patient")
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE, verbose_name="Médecin")
    date = models.DateField(verbose_name="Date")
    time = models.TimeField(verbose_name="Heure")
    duration = models.DurationField(verbose_name="Durée", default=timedelta(minutes=30))
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='scheduled', verbose_name="Statut")
    notes = models.TextField(blank=True, null=True, verbose_name="Notes")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Rendez-vous"
        verbose_name_plural = "Rendez-vous"
        ordering = ['date', 'time']
        unique_together = ['doctor', 'date', 'time']  # Éviter les doublons

    def __str__(self):
        return f"Rdv {self.patient} avec Dr {self.doctor.last_name} le {self.date} à {self.time}"


class MedicalRecord(models.Model):
    """Modèle pour les dossiers médicaux"""
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, verbose_name="Patient")
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE, verbose_name="Médecin")
    appointment = models.ForeignKey(Appointment, on_delete=models.CASCADE, verbose_name="Rendez-vous")
    diagnosis = models.TextField(verbose_name="Diagnostic")
    treatment = models.TextField(verbose_name="Traitement")
    prescription = models.TextField(blank=True, null=True, verbose_name="Prescription")
    notes = models.TextField(blank=True, null=True, verbose_name="Notes supplémentaires")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Dossier médical"
        verbose_name_plural = "Dossiers médicaux"
        ordering = ['-created_at']

    def __str__(self):
        return f"Dossier médical de {self.patient} - {self.created_at.strftime('%d/%m/%Y')}"
