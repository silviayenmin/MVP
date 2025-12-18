from backend.db import add_user, init_db
import traceback

print("Initializing DB...")
try:
    init_db()
    print("DB Initialized.")
except Exception:
    traceback.print_exc()

print("Adding User...")
try:
    result = add_user("debug_admin", "debug_pass", "Admin")
    print(f"Add User Result: {result}")
except Exception:
    traceback.print_exc()
