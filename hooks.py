from datetime import date


def is_valid_date(text):
    try:
        real_date = date.fromisoformat(text)
        return real_date.isoformat() == text   
    except (ValueError, TypeError): 
        return False

