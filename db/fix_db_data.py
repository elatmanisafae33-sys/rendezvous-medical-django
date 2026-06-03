import os
import django

# Configuration de l'environnement Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'rendezvous_medical.settings')
django.setup()

from django.contrib.auth.models import User
from appointments.models import Doctor, Patient, Appointment

def cleanup():
    print("--- Début du nettoyage de la base de données ---")

    # 1. Nettoyage des Doctors
    print("\nVérification des doublons Doctor...")
    user_doctors = {}
    doctors_to_delete = []
    
    for doctor in Doctor.objects.all():
        if doctor.user_id:
            if doctor.user_id in user_doctors:
                # On a trouvé un doublon, on garde le plus récent (ID plus élevé)
                old_doctor = user_doctors[doctor.user_id]
                if doctor.id > old_doctor.id:
                    print(f"Doublon trouvé pour User ID {doctor.user_id}: Suppression du Doctor ID {old_doctor.id} (Dr {old_doctor.last_name})")
                    doctors_to_delete.append(old_doctor.id)
                    user_doctors[doctor.user_id] = doctor
                else:
                    print(f"Doublon trouvé pour User ID {doctor.user_id}: Suppression du Doctor ID {doctor.id} (Dr {doctor.last_name})")
                    doctors_to_delete.append(doctor.id)
            else:
                user_doctors[doctor.user_id] = doctor
    
    if doctors_to_delete:
        # Avant de supprimer, on réaffecte les rendez-vous si nécessaire
        # Pour simplifier, on supprime juste les doublons de tests
        Doctor.objects.filter(id__in=doctors_to_delete).delete()
        print(f"Supprimé {len(doctors_to_delete)} médecins en doublon.")
    else:
        print("Aucun doublon Doctor trouvé.")

    # 2. Nettoyage des Patients
    print("\nVérification des doublons Patient...")
    user_patients = {}
    patients_to_delete = []
    
    for patient in Patient.objects.all():
        if patient.user_id:
            if patient.user_id in user_patients:
                old_patient = user_patients[patient.user_id]
                if patient.id > old_patient.id:
                    print(f"Doublon trouvé pour User ID {patient.user_id}: Suppression du Patient ID {old_patient.id} ({old_patient.last_name})")
                    patients_to_delete.append(old_patient.id)
                    user_patients[patient.user_id] = patient
                else:
                    print(f"Doublon trouvé pour User ID {patient.user_id}: Suppression du Patient ID {patient.id} ({patient.last_name})")
                    patients_to_delete.append(patient.id)
            else:
                user_patients[patient.user_id] = patient
                
    if patients_to_delete:
        Patient.objects.filter(id__in=patients_to_delete).delete()
        print(f"Supprimé {len(patients_to_delete)} patients en doublon.")
    else:
        print("Aucun doublon Patient trouvé.")

    print("\n--- Nettoyage terminé ---")

if __name__ == "__main__":
    cleanup()
