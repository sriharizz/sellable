import os
import sys

# Ensure backend root is in PYTHONPATH
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../backend")))

from app.db.base import Base
from app.db.session import sync_engine
from scripts.seed_database import seed


def reset():
    print("[*] Resetting demo database to pristine state...")
    Base.metadata.drop_all(bind=sync_engine)
    seed()
    print("[SUCCESS] Demo environment successfully reset!")


if __name__ == "__main__":
    reset()
