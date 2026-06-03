from datetime import date

def calculate_age(birth_date):
    """
    Calculer l'âge de manière sécurisée.
    Retourne None si birth_date est None ou invalide.
    """
    if not birth_date:
        return None
    
    try:
        # S'assurer que birth_date est bien un objet date
        if hasattr(birth_date, 'date'):
            birth_date = birth_date.date()
        
        today = date.today()
        # Calcul d'âge précis
        age = today.year - birth_date.year - ((today.month, today.day) < (birth_date.month, birth_date.day))
        return age
    except (AttributeError, TypeError, ValueError):
        # Gérer tous les types d'erreurs possibles
        return None

def safe_date_difference(date1, date2):
    """
    Calculer la différence entre deux dates de manière sécurisée.
    Retourne un timedelta ou None en cas d'erreur.
    """
    try:
        if not date1 or not date2:
            return None
        
        # S'assurer que les deux sont des objets date
        if hasattr(date1, 'date'):
            date1 = date1.date()
        if hasattr(date2, 'date'):
            date2 = date2.date()
            
        return abs(date2 - date1)
    except (AttributeError, TypeError, ValueError):
        return None
