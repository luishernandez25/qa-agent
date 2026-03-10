from config import STORAGE_MODE

if STORAGE_MODE == "databricks":
    from .databricks import save_test_cases, get_test_cases, search_test_cases
else:
    from .local import save_test_cases, get_test_cases, search_test_cases
