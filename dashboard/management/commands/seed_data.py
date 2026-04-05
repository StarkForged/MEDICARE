"""
Seeds the database with the exact mock data defined in healthcare-staffing-dashboard.jsx.
Run once after migrations: python manage.py seed_data
"""
from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from dashboard.models import Hospital, Client, Worker, Shift, UserProfile


MOCK_HOSPITALS = [
    {"id": "H-001", "name": "St. Mary's Hospital",     "location": "London"},
    {"id": "H-002", "name": "Oakfield Care Home",       "location": "Manchester"},
    {"id": "H-003", "name": "Royal Infirmary",          "location": "Birmingham"},
    {"id": "H-004", "name": "Willowbrook Nursing",      "location": "London"},
    {"id": "H-005", "name": "Greenfield Lodge",         "location": "London"},
]

MOCK_CLIENTS = [
    {"id": "C-001", "name": "Apex Healthcare Staffing", "status": "active"},
    {"id": "C-002", "name": "CareFirst Agency",          "status": "active"},
    {"id": "C-003", "name": "NurseLink Solutions",       "status": "active"},
]

MOCK_WORKERS = [
    {"id": "W-001", "name": "Sarah Obi",    "role": "Registered Nurse",    "status": "approved", "phone": "07700 900123", "client": "C-001"},
    {"id": "W-002", "name": "James Patel",  "role": "Healthcare Assistant", "status": "approved", "phone": "07700 900456", "client": "C-001"},
    {"id": "W-003", "name": "Emily Chen",   "role": "Senior Carer",         "status": "approved", "phone": "07700 900789", "client": "C-001"},
    {"id": "W-004", "name": "Daniel Kofi",  "role": "Registered Nurse",     "status": "pending",  "phone": "07700 900321", "client": "C-001"},
    {"id": "W-005", "name": "Amy Wilson",   "role": "Healthcare Assistant",  "status": "rejected", "phone": "07700 900654", "client": "C-001"},
    {"id": "W-006", "name": "Priya Singh",  "role": "Senior Carer",          "status": "pending",  "phone": "07700 900987", "client": "C-001"},
]

MOCK_USERS = [
    {"username": "admin", "password": "adminpass", "first_name": "Site", "last_name": "Admin", "email": "admin@example.com", "role": "admin"},
    {"username": "client_apex", "password": "clientpass", "first_name": "Apex", "last_name": "Client", "email": "client@example.com", "role": "client", "client": "C-001"},
    {"username": "hospital_stmary", "password": "hospitalpass", "first_name": "StMary", "last_name": "Hospital", "email": "hospital@example.com", "role": "hospital", "hospital": "H-001"},
]

MOCK_SHIFTS = [
    {"id": "SH-001", "hospital": "St. Mary's Hospital",  "date": "2026-04-06", "time": "07:00 \u2013 19:00", "role": "Registered Nurse",    "location": "Ward 3B",          "status": "open",   "postedAt": "2 min ago",  "urgency": "high",   "filledBy": None},
    {"id": "SH-002", "hospital": "Oakfield Care Home",   "date": "2026-04-06", "time": "19:00 \u2013 07:00", "role": "Healthcare Assistant", "location": "Dementia Unit",    "status": "open",   "postedAt": "8 min ago",  "urgency": "medium", "filledBy": None},
    {"id": "SH-003", "hospital": "Royal Infirmary",      "date": "2026-04-07", "time": "07:00 \u2013 15:00", "role": "Senior Carer",         "location": "A&E",              "status": "filled", "postedAt": "22 min ago", "urgency": "low",    "filledBy": "W-001"},
    {"id": "SH-004", "hospital": "Willowbrook Nursing",  "date": "2026-04-07", "time": "15:00 \u2013 23:00", "role": "Registered Nurse",    "location": "Palliative Wing",  "status": "open",   "postedAt": "35 min ago", "urgency": "high",   "filledBy": None},
    {"id": "SH-005", "hospital": "St. Mary's Hospital",  "date": "2026-04-08", "time": "07:00 \u2013 19:00", "role": "Healthcare Assistant", "location": "Surgical Ward",    "status": "open",   "postedAt": "1 hr ago",   "urgency": "low",    "filledBy": None},
    {"id": "SH-006", "hospital": "Greenfield Lodge",     "date": "2026-04-08", "time": "19:00 \u2013 07:00", "role": "Senior Carer",         "location": "Residential Unit", "status": "filled", "postedAt": "2 hr ago",   "urgency": "low",    "filledBy": "W-002"},
]


class Command(BaseCommand):
    help = "Seed database with mock data from healthcare-staffing-dashboard.jsx"

    def handle(self, *args, **kwargs):
        self.stdout.write("Seeding hospitals...")
        hospital_map = {}
        for h in MOCK_HOSPITALS:
            obj, _ = Hospital.objects.get_or_create(
                hospital_id=h["id"],
                defaults={"name": h["name"], "location": h["location"]},
            )
            hospital_map[h["name"]] = obj

        self.stdout.write("Seeding clients...")
        client_map = {}
        for c in MOCK_CLIENTS:
            obj, _ = Client.objects.get_or_create(
                client_id=c["id"],
                defaults={"name": c["name"], "status": c["status"]},
            )
            client_map[c["id"]] = obj

        self.stdout.write("Seeding users...")
        for u in MOCK_USERS:
            user, _ = User.objects.update_or_create(
                username=u["username"],
                defaults={
                    "first_name": u.get("first_name", ""),
                    "last_name": u.get("last_name", ""),
                    "email": u.get("email", ""),
                },
            )
            user.set_password(u["password"])
            user.save()
            UserProfile.objects.update_or_create(
                user=user,
                defaults={
                    "role": u["role"],
                    "client": client_map.get(u.get("client")),
                    "hospital": hospital_map.get(u.get("hospital")),
                },
            )

        self.stdout.write("Seeding workers...")
        worker_map = {}
        for w in MOCK_WORKERS:
            obj, _ = Worker.objects.get_or_create(
                worker_id=w["id"],
                defaults={
                    "name": w["name"],
                    "role": w["role"],
                    "status": w["status"],
                    "phone": w["phone"],
                    "client": client_map.get(w["client"]),
                },
            )
            worker_map[w["id"]] = obj

        self.stdout.write("Seeding shifts...")
        for s in MOCK_SHIFTS:
            filled_by = worker_map.get(s["filledBy"]) if s["filledBy"] else None
            Shift.objects.get_or_create(
                shift_id=s["id"],
                defaults={
                    "hospital": hospital_map[s["hospital"]],
                    "date": s["date"],
                    "time": s["time"],
                    "role": s["role"],
                    "location": s["location"],
                    "status": s["status"],
                    "posted_at": s["postedAt"],
                    "urgency": s["urgency"],
                    "filled_by": filled_by,
                },
            )

        self.stdout.write(self.style.SUCCESS("Done! Database seeded with mock data."))
