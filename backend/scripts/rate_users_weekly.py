# backend/scripts/run_weekly_rating.py
import sys, logging
from datetime import datetime
from pathlib import Path
from backend.app import create_app, db  # adjust import to your factory/module
from backend.models.users import Users   # adjust to your actual Users model
from backend.models.user_predictions import UserPrediction


# project root = two levels up from this file: stock_app/
ROOT = Path(__file__).resolve().parents[2]
LOG_DIR = ROOT / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)
LOG_FILE = LOG_DIR / "weekly_rating.log"

logging.basicConfig(
    filename=str(LOG_FILE),      # -> stock_app/logs/weekly_rating.log
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)

def main():
    app = create_app()  # or however you init your app/db
    with app.app_context():
        errors = 0
        try:
            UserPrediction.rate_users(all_predictions=False)
            logging.info(f"Rated all users OK")
        except Exception as e:
            db.session.rollback()
            errors += 1
            logging.exception(f"Rating failed for all users: {e}")
        return 1 if errors else 0

if __name__ == "__main__":
    sys.exit(main())
