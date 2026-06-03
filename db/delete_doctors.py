import os
import django
import sys

# Configuration de l'environnement Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'rendezvous_medical.settings')
try:
    django.setup()
except Exception as e:
    print(f"Erreur lors du setup Django : {e}")
    sys.exit(1)

from appointments.models import Doctor

def delete_doctors():
    print("--- NETTOYAGE RADICAL DES PROFILS MÉDECINS ---")
    try:
        count = Doctor.objects.count()
        Doctor.objects.all().delete()
        print(f"Succès : {count} profils Doctor ont été supprimés.")
        print("La table appointments_doctor est maintenant vide et prête pour la migration OneToOne.")
    except Exception as e:
        print(f"Erreur : Impossible de supprimer les médecins. La colonne user_id manque peut-être déjà.")
        print(f"Détail : {e}")

if __name__ == "__main__":
    delete_doctors()
