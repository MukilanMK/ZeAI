"""Creates all tables and seeds demo data: an admin account, a demo farmer with a
farm/crop/livestock, weather + market caches, and government schemes — enough for
every module's UI to render real data on first run without hitting a live API.

Run: python scripts/seed_db.py
"""
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.core.security import hash_password  # noqa: E402
from app.db.base import Base  # noqa: E402
from app.db.session import SessionLocal, engine  # noqa: E402
from app.models.crop import CropRecord  # noqa: E402
from app.models.farm import Farm  # noqa: E402
from app.models.livestock import Livestock  # noqa: E402
from app.models.market_cache import MarketPrice  # noqa: E402
from app.models.notification import Notification  # noqa: E402
from app.models.scheme import GovernmentScheme  # noqa: E402
from app.models.user import FarmerType, User, UserRole  # noqa: E402
from app.models.weather_cache import WeatherCache  # noqa: E402


def seed():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        if not db.query(User).filter_by(email="admin@krishivani.ai").first():
            db.add(User(
                full_name="KrishiVani Admin", email="admin@krishivani.ai",
                hashed_password=hash_password("Admin@123"), role=UserRole.ADMIN,
                preferred_language="en",
            ))

        demo = db.query(User).filter_by(email="farmer@krishivani.ai").first()
        if not demo:
            demo = User(
                full_name="Ramesh Kumar", email="farmer@krishivani.ai",
                hashed_password=hash_password("Farmer@123"), role=UserRole.FARMER,
                farmer_type=FarmerType.SMALL, preferred_language="hi",
                state="Tamil Nadu", district="Coimbatore", village="Sulur",
            )
            db.add(demo)
            db.flush()

            farm = Farm(
                owner_id=demo.id, name="Ramesh's Home Farm", area_acres=3.5,
                soil_type="red", water_source="borewell", state="Tamil Nadu",
                district="Coimbatore", village="Sulur", latitude=11.0018, longitude=77.1236,
                farming_practice="integrated",
            )
            db.add(farm)
            db.flush()

            db.add(CropRecord(
                farm_id=farm.id, crop_name="cotton", variety="Bt Cotton", season="kharif",
                sowing_date=date.today() - timedelta(days=45),
                expected_harvest_date=date.today() + timedelta(days=125),
                area_acres=2.0, status="active",
            ))
            db.add(Livestock(
                owner_id=demo.id, animal_type="goat", breed="Osmanabadi", count=6,
                age_months=14, health_status="healthy",
            ))
            db.add(Notification(
                user_id=demo.id, category="advisory", title="Welcome to KrishiVani AI",
                message="Your farm profile is set up. Try the Voice Assistant to get your first recommendation.",
                severity="info",
            ))

            db.add(WeatherCache(
                location_key="coimbatore,tamil nadu", latitude=11.0018, longitude=77.1236,
                current={"temp_c": 31, "humidity_pct": 58, "condition": "clear sky", "wind_kmh": 12, "rainfall_mm": 0},
                forecast=[
                    {"date": str(date.today() + timedelta(days=i)), "temp_c": 30 + (i % 3),
                     "condition": "partly cloudy" if i % 2 else "clear sky", "rain_probability_pct": 20 + i * 5}
                    for i in range(7)
                ],
                alerts=[], source="seeded",
            ))

        market_seed = [
            ("Cotton", "Coimbatore", "Tamil Nadu", 6800, 7400, 7100),
            ("Rice", "Thanjavur", "Tamil Nadu", 2000, 2300, 2150),
            ("Wheat", "Ludhiana", "Punjab", 2100, 2350, 2225),
            ("Tomato", "Coimbatore", "Tamil Nadu", 1200, 2200, 1700),
            ("Groundnut", "Coimbatore", "Tamil Nadu", 5200, 5900, 5550),
            ("Maize", "Nizamabad", "Telangana", 1800, 2100, 1950),
            ("Onion", "Nashik", "Maharashtra", 1000, 1800, 1400),
            ("Sugarcane", "Coimbatore", "Tamil Nadu", 280, 320, 300),
        ]
        if not db.query(MarketPrice).first():
            for commodity, market_name, state, lo, hi, modal in market_seed:
                db.add(MarketPrice(
                    commodity=commodity, market_name=f"{market_name} Mandi", state=state,
                    district=market_name, min_price=lo, max_price=hi, modal_price=modal,
                    unit="quintal", price_date=datetime.utcnow(), source="seeded",
                ))

        schemes_seed = [
            dict(
                name="PM-KISAN (Pradhan Mantri Kisan Samman Nidhi)", level="central", state=None,
                category="subsidy",
                description="Direct income support to landholding farmer families, paid in installments via Direct Benefit Transfer.",
                eligibility="Landholding farmer families as per state land records; certain categories (institutional landholders, income-tax payers) excluded.",
                benefits="Fixed annual income support paid directly to the farmer's bank account.",
                application_process="Apply via the PM-KISAN portal or through the local Common Service Centre (CSC) with land records and Aadhaar.",
                target_farmer_types=["small_farmer", "marginal_farmer"],
                official_url="https://pmkisan.gov.in",
            ),
            dict(
                name="Pradhan Mantri Fasal Bima Yojana (PMFBY)", level="central", state=None,
                category="insurance",
                description="Crop insurance scheme covering yield losses from natural calamities, pests, and diseases.",
                eligibility="All farmers growing notified crops in notified areas, both loanee and non-loanee.",
                benefits="Insurance payout on crop loss, with farmer premium share subsidized by the government.",
                application_process="Loanee farmers are enrolled automatically via their bank; non-loanee farmers apply through banks, CSCs, or the National Crop Insurance Portal before the season's cutoff date.",
                target_farmer_types=None,
                official_url="https://pmfby.gov.in",
            ),
            dict(
                name="Kisan Credit Card (KCC)", level="central", state=None, category="credit",
                description="Short-term credit for crop production, post-harvest expenses, and working capital at concessional interest rates.",
                eligibility="Farmers, tenant farmers, and sharecroppers; extended to animal husbandry and fisheries.",
                benefits="Concessional interest rate credit with interest subvention for timely repayment.",
                application_process="Apply through any nationalized bank, cooperative bank, or Regional Rural Bank with land/tenancy documents.",
                target_farmer_types=None,
                official_url="https://www.myscheme.gov.in/schemes/kcc",
            ),
            dict(
                name="Pradhan Mantri Krishi Sinchayee Yojana (PMKSY) - Per Drop More Crop", level="central", state=None,
                category="infrastructure",
                description="Capital subsidy support for micro-irrigation (drip/sprinkler) infrastructure to improve water-use efficiency.",
                eligibility="Farmers investing in drip/sprinkler irrigation systems; subsidy percentage varies by state and farmer category.",
                benefits="Partial capital subsidy toward micro-irrigation system installation cost.",
                application_process="Apply through the state agriculture/horticulture department or empanelled irrigation equipment dealers.",
                target_farmer_types=None,
                official_url="https://pmksy.gov.in",
            ),
            dict(
                name="Soil Health Card Scheme", level="central", state=None, category="training",
                description="Provides farmers a periodic report of soil nutrient status with crop-wise fertilizer recommendations.",
                eligibility="All farmers; soil samples collected periodically by local agriculture department.",
                benefits="Free soil testing report with tailored fertilizer/nutrient recommendations.",
                application_process="Contact the local Krishi Vigyan Kendra (KVK) or agriculture department for sample collection.",
                target_farmer_types=None,
                official_url="https://soilhealth.dac.gov.in",
            ),
            dict(
                name="National Livestock Mission", level="central", state=None, category="subsidy",
                description="Support for entrepreneurship development in poultry, goat/sheep, and piggery, plus feed and fodder development.",
                eligibility="Individual farmers, FPOs, and entrepreneurs in livestock rearing.",
                benefits="Capital subsidy and support for livestock enterprise setup and fodder development.",
                application_process="Apply through the state Animal Husbandry Department or the scheme's dedicated portal.",
                target_farmer_types=["dairy_farmer", "goat_farmer", "poultry_farmer"],
                official_url="https://dahd.nic.in",
            ),
        ]
        if not db.query(GovernmentScheme).first():
            for s in schemes_seed:
                db.add(GovernmentScheme(**s))

        db.commit()
        print("Seed complete.")
        print("  Admin login:  admin@krishivani.ai / Admin@123")
        print("  Farmer login: farmer@krishivani.ai / Farmer@123")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
