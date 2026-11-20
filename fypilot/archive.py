"""FYP archive browser — module2.js."""
from __future__ import annotations

ARCHIVE = [
    {"id": 1, "title": "Deep-Rehab: CNN-Based Physiotherapy Coach", "year": 2025, "cat": "ai", "sup": "Dr. Tahir", "sim": "low",
     "sum": "A web app that uses a CNN to guide patients through prescribed physiotherapy exercises and tracks range-of-motion progress."},
    {"id": 2, "title": "CampusRide: Ride-Sharing for FAST NUCES", "year": 2025, "cat": "web", "sup": "Dr. Ahmed", "sim": "mid",
     "sum": "A ride-matching platform for students and staff with route suggestions and safety check-ins."},
    {"id": 3, "title": "PhishGuard: Real-Time Phishing URL Detection", "year": 2024, "cat": "cs", "sup": "Dr. Malik", "sim": "low",
     "sum": "A browser extension and REST classifier that scores URLs for phishing risk before the user clicks."},
    {"id": 4, "title": "AgriSense: IoT Crop-Health Monitoring", "year": 2024, "cat": "iot", "sup": "Dr. Raza", "sim": "low",
     "sum": "IoT sensor nodes report soil moisture and temperature to a dashboard with alert rules for farmers."},
    {"id": 5, "title": "HalalEats: Local Food Discovery", "year": 2023, "cat": "web", "sup": "Dr. Ahmed", "sim": "high",
     "sum": "A discovery and review platform that helps users find verified halal options nearby."},
    {"id": 6, "title": "UrbanSense: Air-Quality Analytics", "year": 2023, "cat": "ds", "sup": "Dr. Raza", "sim": "mid",
     "sum": "Time-series forecasting of PM2.5 readings with interpretable visualisations for city dashboards."},
    {"id": 7, "title": "SafeLocker: FIDO2 Passwordless Auth", "year": 2022, "cat": "cs", "sup": "Dr. Malik", "sim": "low",
     "sum": "An open-source demo of passwordless web authentication using hardware security keys."},
]

CATEGORIES = {"ai": "AI & ML", "web": "Web & Mobile", "cs": "Cyber Security", "iot": "IoT & Embedded", "ds": "Data Science"}


def search(query: str = "", category: str = "all", data=None) -> list:
    """Case-insensitive search over title + summary, optional category filter."""
    data = ARCHIVE if data is None else data
    if category != "all" and category not in CATEGORIES:
        raise ValueError(f"Unknown category: {category!r}")
    q = (query or "").strip().lower()
    return [
        a for a in data
        if (not q or q in a["title"].lower() or q in a["sum"].lower())
        and (category == "all" or a["cat"] == category)
    ]


def get_project(project_id: int, data=None) -> dict:
    data = ARCHIVE if data is None else data
    for a in data:
        if a["id"] == project_id:
            return a
    raise LookupError(f"No archived FYP with id {project_id}")


def count_label(n: int) -> str:
    return f"{n} {'project' if n == 1 else 'projects'} shown"
