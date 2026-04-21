"""
MatsyaLink — Seed Script
Seeds initial reference data: markets, facilities, and a test admin user.
Run with: python scripts/seed_data.py   (from project root)
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from app import create_app
from app.extensions import db
from app.models.user import User, UserProfile
from app.models.market import Market
from app.models.facility import Facility

app = create_app()

MARKETS = [
    {"name": "Ratnagiri Fish Market",    "district": "Ratnagiri",   "state": "Maharashtra", "latitude": 16.9925, "longitude": 73.3120, "operating_hours": "Mon-Sun 5AM-1PM"},
    {"name": "Versova Fish Market",       "district": "Mumbai",      "state": "Maharashtra", "latitude": 19.1479, "longitude": 72.8145, "operating_hours": "Mon-Sun 4AM-12PM"},
    {"name": "Sassoon Docks",             "district": "Mumbai",      "state": "Maharashtra", "latitude": 18.9080, "longitude": 72.8384, "operating_hours": "Mon-Sat 5AM-11AM"},
    {"name": "Malpe Fish Landing Centre", "district": "Udupi",       "state": "Karnataka",   "latitude": 13.3534, "longitude": 74.7070, "operating_hours": "Daily 6AM-2PM"},
    {"name": "Visakhapatnam Fish Market", "district": "Visakhapatnam","state": "Andhra Pradesh","latitude": 17.6868, "longitude": 83.2185, "operating_hours": "Mon-Sun 5AM-1PM"},
]

FACILITIES = [
    {"name": "Port Trust Ice Plant",     "facility_type": "ice_plant",    "district": "Ratnagiri",   "state": "Maharashtra", "latitude": 16.9910, "longitude": 73.3100, "operating_hours": "Daily 5AM-8PM"},
    {"name": "MPEDA Fish Seed Centre",   "facility_type": "seed_centre",  "district": "Ratnagiri",   "state": "Maharashtra", "latitude": 16.9860, "longitude": 73.3200, "operating_hours": "Mon-Sat 9AM-5PM"},
    {"name": "Ratnagiri DFO Office",     "facility_type": "fishery_office","district": "Ratnagiri",  "state": "Maharashtra", "latitude": 16.9940, "longitude": 73.3090, "operating_hours": "Mon-Sat 10AM-5PM"},
    {"name": "Mirya Cold Storage Pvt.", "facility_type": "cold_storage",  "district": "Ratnagiri",   "state": "Maharashtra", "latitude": 16.9800, "longitude": 73.3050, "operating_hours": "24 hours"},
    {"name": "NFDB Fish Feed Depot",    "facility_type": "feed_depot",    "district": "Visakhapatnam","state": "Andhra Pradesh","latitude": 17.6900, "longitude": 83.2200, "operating_hours": "Mon-Fri 9AM-5PM"},
]

def seed():
    with app.app_context():
        db.create_all()

        # Seed admin user
        if not User.query.filter_by(mobile="+919000000000").first():
            admin = User(
                mobile="+919000000000",
                full_name="MatsyaLink Admin",
                role="admin",
                state="Maharashtra",
                district="Mumbai",
                is_verified=True,
                is_active=True,
            )
            db.session.add(admin)
            db.session.flush()
            db.session.add(UserProfile(user_id=admin.id))
            print("  [+] Admin user created")

        # Seed markets
        for m in MARKETS:
            if not Market.query.filter_by(name=m["name"]).first():
                mkt = Market(address=f"{m['name']}, {m['district']}", **m)
                db.session.add(mkt)
                print(f"  [+] Market: {m['name']}")

        # Seed facilities
        for f in FACILITIES:
            if not Facility.query.filter_by(name=f["name"]).first():
                fac = Facility(address=f"{f['name']}, {f['district']}", **f)
                db.session.add(fac)
                print(f"  [+] Facility: {f['name']}")

        db.session.commit()
        print("\nSeed complete.")

if __name__ == "__main__":
    print("Seeding MatsyaLink database...")
    seed()
