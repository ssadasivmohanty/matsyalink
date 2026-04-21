"""
MatsyaLink — Scheme Seeder
Seeds the government scheme catalogue with pre-researched schemes.
Run: python scripts/seed_schemes.py
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from datetime import date
from app import create_app
from app.extensions import db
from app.models.scheme import Scheme

app = create_app()

SCHEMES = [
    {
        "name": "Pradhan Mantri Matsya Sampada Yojana (PMSSY)",
        "description": "Flagship scheme for fisheries development with focus on sustainable and responsible development of fisheries sector in India.",
        "category": "subsidy",
        "state": "CENTRAL",
        "level": "central",
        "max_benefit_amount": 300000,
        "subsidy_percentage": 60,
        "ministry": "Ministry of Fisheries, Animal Husbandry & Dairying",
        "eligibility_criteria": {
            "roles": ["fisherman", "fish_farmer"],
            "min_experience_years": 1,
            "requires_license": True,
        },
        "required_documents": [
            {"name": "Aadhaar Card", "description": "Valid Aadhaar card of applicant"},
            {"name": "Boat License", "description": "State fishery department boat license"},
            {"name": "Bank Passbook", "description": "First page of bank passbook for DBT"},
            {"name": "Caste Certificate", "description": "If applicable for additional subsidy"},
        ],
        "application_deadline": date(2026, 6, 30),
        "scheme_url": "https://pmmsy.dof.gov.in",
    },
    {
        "name": "Kisan Credit Card (KCC) for Fishermen",
        "description": "Provides short-term credit support to fishermen and fish farmers at subsidised interest rates for working capital needs.",
        "category": "loan",
        "state": "CENTRAL",
        "level": "central",
        "max_benefit_amount": 200000,
        "interest_rate": 7.0,
        "ministry": "NABARD / Ministry of Finance",
        "eligibility_criteria": {
            "roles": ["fisherman", "fish_farmer"],
            "min_age": 18,
            "max_age": 70,
        },
        "required_documents": [
            {"name": "Aadhaar Card", "description": "Identity proof"},
            {"name": "Proof of Fishing Activity", "description": "License or village panchayat certificate"},
            {"name": "Land/Lease Document", "description": "For fish farmers with pond"},
            {"name": "Passport Photo", "description": "Recent passport size photograph"},
        ],
        "application_deadline": None,
        "scheme_url": "https://www.nabard.org",
    },
    {
        "name": "Group Accident Insurance Scheme for Active Fishermen",
        "description": "Free personal accident insurance for all active sea-going fishermen covering death and disability.",
        "category": "insurance",
        "state": "CENTRAL",
        "level": "central",
        "max_benefit_amount": 500000,
        "subsidy_percentage": 100,
        "ministry": "Ministry of Fisheries, Animal Husbandry & Dairying",
        "eligibility_criteria": {
            "roles": ["fisherman"],
            "age_range": [18, 70],
            "active_fisherman": True,
        },
        "required_documents": [
            {"name": "Aadhaar Card", "description": "Mandatory for enrollment"},
            {"name": "Boat License", "description": "Valid boat license"},
            {"name": "Nominee Details", "description": "Name and Aadhaar of nominee"},
        ],
        "application_deadline": date(2026, 5, 31),
    },
    {
        "name": "Fisheries and Aquaculture Infrastructure Development Fund (FIDF)",
        "description": "Provides concessional finance for creation of fisheries infrastructure like cold chains, fish landing centres, and processing plants.",
        "category": "infrastructure",
        "state": "CENTRAL",
        "level": "central",
        "max_benefit_amount": 5000000,
        "interest_rate": 5.0,
        "ministry": "National Fisheries Development Board (NFDB)",
        "eligibility_criteria": {
            "roles": ["fish_farmer"],
            "entity_type": ["cooperative", "SHG", "company"],
        },
        "required_documents": [
            {"name": "Project Report", "description": "Detailed project report with financials"},
            {"name": "Entity Registration", "description": "Cooperative/company registration certificate"},
            {"name": "Land Documents", "description": "Ownership or lease proof"},
        ],
        "application_deadline": None,
    },
]

def seed():
    with app.app_context():
        for s in SCHEMES:
            if not Scheme.query.filter_by(name=s["name"]).first():
                scheme = Scheme(**s)
                db.session.add(scheme)
                print(f"  [+] Scheme: {s['name'][:50]}...")
        db.session.commit()
        print(f"\nSeeded {len(SCHEMES)} schemes.")

if __name__ == "__main__":
    print("Seeding scheme catalogue...")
    seed()
