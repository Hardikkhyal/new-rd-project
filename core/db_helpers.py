# utils/db_helpers.py (or you can delete this file if unused)

def param(count):
    return ",".join([f":{i+1}" for i in range(count)])