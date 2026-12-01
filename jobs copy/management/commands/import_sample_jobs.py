import csv
from pathlib import Path

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError

from jobs.models import Job


class Command(BaseCommand):
    help = "Import the 100 fictional sample job records from data/jobs/jobs_sample.csv"

    def add_arguments(self, parser):
        parser.add_argument(
            "--recruiter-username",
            required=True,
            help="Username of an existing account whose role is recruiter.",
        )

    def handle(self, *args, **options):
        User = get_user_model()
        username = options["recruiter_username"]
        recruiter = User.objects.filter(username=username, role="recruiter").first()
        if recruiter is None:
            raise CommandError(
                f"No recruiter account found with username '{username}'. "
                "Create/register a recruiter account first, then run this command again."
            )

        csv_path = Path(settings.BASE_DIR) / "data" / "jobs" / "jobs_sample.csv"
        if not csv_path.exists():
            raise CommandError(
                f"Dataset not found: {csv_path}. Extract the dataset pack into the folder containing manage.py."
            )

        allowed_categories = {value for value, _ in Job.CATEGORY_CHOICES}
        allowed_employment = {value for value, _ in Job.EMPLOYMENT_CHOICES}
        created_count = 0
        updated_count = 0
        skipped_count = 0

        with csv_path.open("r", encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            required_columns = {
                "title", "company_name", "category", "location", "employment_type",
                "salary_min", "salary_max", "description", "requirements", "required_skills",
            }
            missing = required_columns - set(reader.fieldnames or [])
            if missing:
                raise CommandError("CSV is missing columns: " + ", ".join(sorted(missing)))

            for line_number, row in enumerate(reader, start=2):
                category = row["category"].strip()
                employment = row["employment_type"].strip()
                if category not in allowed_categories or employment not in allowed_employment:
                    self.stderr.write(
                        f"Skipped CSV line {line_number}: invalid category or employment type."
                    )
                    skipped_count += 1
                    continue

                try:
                    salary_min = int(row["salary_min"] or 0)
                    salary_max = int(row["salary_max"] or 0)
                except ValueError:
                    self.stderr.write(f"Skipped CSV line {line_number}: salary must be a whole number.")
                    skipped_count += 1
                    continue

                lookup = {
                    "recruiter": recruiter,
                    "title": row["title"].strip(),
                    "company_name": row["company_name"].strip(),
                    "location": row["location"].strip(),
                }
                defaults = {
                    "category": category,
                    "employment_type": employment,
                    "salary_min": salary_min,
                    "salary_max": salary_max,
                    "description": row["description"].strip(),
                    "requirements": row["requirements"].strip(),
                    "required_skills": row["required_skills"].strip(),
                    "is_active": True,
                }
                obj, created = Job.objects.update_or_create(**lookup, defaults=defaults)
                if created:
                    created_count += 1
                else:
                    updated_count += 1

        self.stdout.write(self.style.SUCCESS(
            f"Sample job import complete. Created: {created_count}; Updated: {updated_count}; Skipped: {skipped_count}."
        ))
