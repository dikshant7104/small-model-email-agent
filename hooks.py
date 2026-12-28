from datetime import date


def is_valid_date(text):
    try:
        real_date = date.fromisoformat(text)
        return real_date.isoformat() == text   
    except ValueError: 
        return False

print(is_valid_date("2026-12-11"))   
print(is_valid_date("next Friday"))  
