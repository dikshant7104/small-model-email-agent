from datetime import date


def is_valid_date(text):
    try:
        # 1. try to turn text into a date
        # 2. if that worked, return True
    except ValueError:
        # 3. it wasn't a real date, so return False


print(is_valid_date("2026-12-11"))   # should print True
print(is_valid_date("next Friday"))  # should print False
