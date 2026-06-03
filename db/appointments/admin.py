# -*- coding: utf-8 -*-
from django.contrib import admin
from django.utils.html import format_html
from .models import Doctor, Patient, Appointment, MedicalRecord

# Configuration de l'administration
admin.site.site_header = "Administration MediRDV"
admin.site.site_title = "Administration MediRDV"
admin.site.index_title = "Tableau de bord MediRDV"


@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'specialization', 'email', 'phone', 'created_at')
    list_filter = ('specialization', 'created_at')
    search_fields = ('last_name', 'first_name', 'specialization', 'email', 'phone')
    ordering = ('last_name', 'first_name')
    readonly_fields = ('created_at', 'updated_at')
    
    fieldsets = (
        ('Informations personnelles', {
            'fields': ('user', 'first_name', 'last_name', 'specialization')
        }),
        ('Contact', {
            'fields': ('email', 'phone', 'address')
        }),
        ('Informations système', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def full_name(self, obj):
        return f"Dr {obj.first_name} {obj.last_name}"
    full_name.short_description = 'Nom complet'
    full_name.admin_order_field = 'last_name'


@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'age', 'email', 'phone', 'social_security_number', 'created_at')
    list_filter = ('date_of_birth', 'created_at')
    search_fields = ('last_name', 'first_name', 'email', 'social_security_number', 'phone')
    ordering = ('last_name', 'first_name')
    date_hierarchy = 'date_of_birth'
    readonly_fields = ('created_at', 'updated_at')
    
    fieldsets = (
        ('Informations personnelles', {
            'fields': ('first_name', 'last_name', 'date_of_birth', 'social_security_number')
        }),
        ('Contact', {
            'fields': ('email', 'phone', 'address')
        }),
        ('Compte utilisateur', {
            'fields': ('user',)
        }),
        ('Informations système', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def full_name(self, obj):
        return f"{obj.first_name} {obj.last_name}"
    full_name.short_description = 'Nom complet'
    full_name.admin_order_field = 'last_name'
    
    def age(self, obj):
        if obj.date_of_birth:
            return f"{obj.age} ans"
        return "N/A"
    age.short_description = 'Âge'


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ('patient_name', 'doctor_name', 'date', 'time', 'status_badge', 'status', 'duration', 'created_at')
    list_filter = ('status', 'date', 'doctor', 'created_at')
    search_fields = ('patient__last_name', 'patient__first_name', 'doctor__last_name', 'doctor__first_name', 'notes')
    ordering = ('date', 'time')
    date_hierarchy = 'date'
    list_editable = ('status',)
    readonly_fields = ('created_at', 'updated_at')
    
    fieldsets = (
        ('Informations du rendez-vous', {
            'fields': ('patient', 'doctor', 'date', 'time', 'duration', 'status')
        }),
        ('Notes', {
            'fields': ('notes',),
            'classes': ('collapse',)
        }),
        ('Informations système', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def patient_name(self, obj):
        return f"{obj.patient.first_name} {obj.patient.last_name}"
    patient_name.short_description = 'Patient'
    patient_name.admin_order_field = 'patient__last_name'
    
    def doctor_name(self, obj):
        return f"Dr {obj.doctor.first_name} {obj.doctor.last_name}"
    doctor_name.short_description = 'Médecin'
    doctor_name.admin_order_field = 'doctor__last_name'
    
    def status_badge(self, obj):
        colors = {
            'scheduled': '#ffc107',
            'confirmed': '#28a745',
            'cancelled': '#dc3545',
            'completed': '#6c757d'
        }
        color = colors.get(obj.status, '#6c757d')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 8px; border-radius: 12px; font-size: 12px; font-weight: 600;">{}</span>',
            color,
            obj.get_status_display()
        )
    status_badge.short_description = 'Statut'
    status_badge.admin_order_field = 'status'


@admin.register(MedicalRecord)
class MedicalRecordAdmin(admin.ModelAdmin):
    list_display = ('patient_name', 'doctor_name', 'diagnosis_preview', 'appointment_date', 'created_at')
    list_filter = ('created_at', 'doctor', 'appointment__date')
    search_fields = ('patient__last_name', 'patient__first_name', 'doctor__last_name', 'diagnosis', 'treatment')
    ordering = ('-created_at',)
    date_hierarchy = 'created_at'
    readonly_fields = ('created_at', 'updated_at')
    
    fieldsets = (
        ('Informations générales', {
            'fields': ('patient', 'doctor', 'appointment')
        }),
        ('Diagnostic et traitement', {
            'fields': ('diagnosis', 'treatment', 'prescription')
        }),
        ('Notes supplémentaires', {
            'fields': ('notes',),
            'classes': ('collapse',)
        }),
        ('Informations système', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def patient_name(self, obj):
        return f"{obj.patient.first_name} {obj.patient.last_name}"
    patient_name.short_description = 'Patient'
    patient_name.admin_order_field = 'patient__last_name'
    
    def doctor_name(self, obj):
        return f"Dr {obj.doctor.first_name} {obj.doctor.last_name}"
    doctor_name.short_description = 'Médecin'
    doctor_name.admin_order_field = 'doctor__last_name'
    
    def diagnosis_preview(self, obj):
        if len(obj.diagnosis) > 50:
            return obj.diagnosis[:50] + "..."
        return obj.diagnosis
    diagnosis_preview.short_description = 'Diagnostic'
    diagnosis_preview.admin_order_field = 'diagnosis'
    
    def appointment_date(self, obj):
        if obj.appointment:
            return f"{obj.appointment.date} à {obj.appointment.time}"
        return "N/A"
    appointment_date.short_description = 'Rendez-vous'
