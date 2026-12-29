from __future__ import annotations

import json
import time

from django.core.management.base import BaseCommand
from django.utils import timezone

from core.jobs import claim_next_job, mark_job_succeeded


class Command(BaseCommand):
    help = "Run the PostgreSQL transactional outbox worker."

    def add_arguments(self, parser):
        parser.add_argument("--once", action="store_true", help="Process at most one eligible job.")
        parser.add_argument("--poll-seconds", type=float, default=2.0)

    def log_event(self, *, message, job):
        self.stdout.write(
            json.dumps(
                {
                    "level": "info",
                    "time": timezone.now().isoformat(),
                    "request_id": f"outbox-job-{job.id}",
                    "message": message,
                    "job_id": job.id,
                }
            )
        )

    def handle(self, *args, **options):
        while True:
            job = claim_next_job()
            if job is None:
                if options["once"]:
                    return
                time.sleep(options["poll_seconds"])
                continue

            self.log_event(message="outbox_job_claimed", job=job)
            mark_job_succeeded(job)
            self.log_event(message="outbox_job_completed", job=job)

            if options["once"]:
                return

