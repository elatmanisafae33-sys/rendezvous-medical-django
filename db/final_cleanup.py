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

from django.contrib.auth.models import User
from appointments.models import Doctor, Patient, Appointment

def cleanup_duplicates():
    print("--- DÉBUT DU NETTOYAGE DÉFINITIF DES DONNÉES ---")

    def process_model(model_class, profile_name):
        print(f"\nAnalyse des doublons pour {profile_name}...")
        all_objects = model_class.objects.all()
        user_map = {}
        to_delete = []
        
        for obj in all_objects:
            if obj.user_id:
                if obj.user_id in user_map:
                    # Doublon détecté !
                    existing = user_map[obj.user_id]
                    # On garde l'entrée qui a le plus d'informations ou la plus récente
                    # Ici, on garde l'ID le plus élevé (le plus récent)
                    if obj.id > existing.id:
                        print(f"  > Doublon trouvé pour User ID {obj.user_id} : On garde ID {obj.id}, on supprime ID {existing.id}")
                        to_delete.append(existing.id)
                        user_map[obj.user_id] = obj
                    else:
                        print(f"  > Doublon trouvé pour User ID {obj.user_id} : On garde ID {existing.id}, on supprime ID {obj.id}")
                        to_delete.append(obj.id)
                else:
                    user_map[obj.user_id] = obj
            else:
                # Profil sans user_id (orphelin)
                print(f"  > Profil {profile_name} ID {obj.id} sans User associé détecté.")
        
        if to_delete:
            model_class.objects.filter(id__in=to_delete).delete()
            print(f"  >> {len(to_delete)} doublons supprimés pour {profile_name}.")
        else:
            print(f"  >> Aucun doublon trouvé pour {profile_name}.")

    # Exécution du nettoyage
    process_model(Doctor, "Médecins")
    process_model(Patient, "Patients")

    print("\n--- NETTOYAGE TERMINÉ AVEC SUCCÈS ---")

if __name__ == "__main__":
    cleanup_duplicates()
