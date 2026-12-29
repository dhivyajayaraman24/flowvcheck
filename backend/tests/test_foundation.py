import json
from pathlib import Path
from datetime import timedelta

from django.db import transaction
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from core.jobs import StaleClaimError, claim_next_job, enqueue_outbox_job, mark_job_succeeded, recover_stale_claims
from core.models import OutboxJob


PROJECT_ROOT = Path(__file__).resolve().parents[2]


class FoundationTests(TestCase):
    # run_id 80ae5780be1c4626a67d71b6c949a148, TASK-001, AC-001:
    # verifies preview npm wiring exposes Django /api/health through the relative React dev origin.
    def test_ac_001_preview_wiring_exposes_relative_health_route(self):
        response = self.client.get(reverse("health"))
        backend_package = json.loads((PROJECT_ROOT / "backend" / "package.json").read_text())
        frontend_package = json.loads((PROJECT_ROOT / "frontend" / "package.json").read_text())
        vite_config = (PROJECT_ROOT / "frontend" / "vite.config.js").read_text()
        frontend_entry = (PROJECT_ROOT / "frontend" / "src" / "main.jsx").read_text()

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok"})
        self.assertEqual(backend_package["scripts"]["start"], "node preview.mjs")
        self.assertIn("vite --host 0.0.0.0", frontend_package["scripts"]["dev"])
        self.assertIn('"/api"', vite_config)
        self.assertIn("backendTarget", vite_config)
        self.assertIn('fetch("/api/health")', frontend_entry)

    def test_ready_route_returns_plain_status(self):
        response = self.client.get(reverse("ready"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ready"})

    # run_id 80ae5780be1c4626a67d71b6c949a148, TASK-001, AC-002:
    # verifies an outbox enqueue inside a rolled-back transaction leaves no durable worker job.
    def test_ac_002_rolled_back_transaction_leaves_no_worker_job(self):
        with self.assertRaises(RuntimeError):
            with transaction.atomic():
                enqueue_outbox_job(stable_key="renewal-confirmation-1001", payload={"record_id": "1001"})
                raise RuntimeError("rollback domain write")

        self.assertFalse(OutboxJob.objects.filter(stable_key="renewal-confirmation-1001").exists())

    # run_id 80ae5780be1c4626a67d71b6c949a148, TASK-001, AC-002:
    # verifies an interrupted claim becomes eligible again and the committed job is not lost.
    def test_ac_002_interrupted_claim_recovers_committed_job(self):
        enqueue_outbox_job(stable_key="booking-confirmation-2002", payload={"record_id": "2002"})
        claimed = claim_next_job()
        self.assertIsNotNone(claimed)
        self.assertEqual(claimed.state, OutboxJob.State.CLAIMED)

        OutboxJob.objects.filter(id=claimed.id).update(
            claimed_at=timezone.now() - timedelta(seconds=600),
            state=OutboxJob.State.CLAIMED,
        )
        recovered_count = recover_stale_claims()
        recovered = claim_next_job()

        self.assertEqual(recovered_count, 1)
        self.assertIsNotNone(recovered)
        self.assertEqual(recovered.id, claimed.id)
        self.assertEqual(recovered.state, OutboxJob.State.CLAIMED)
        self.assertEqual(recovered.attempts, 2)

    # run_id 80ae5780be1c4626a67d71b6c949a148, TASK-001, AC-002:
    # verifies a recovered job cannot be completed by a stale worker claim token.
    def test_ac_002_stale_claim_token_cannot_complete_reclaimed_job(self):
        enqueue_outbox_job(stable_key="payment-marker-3003", payload={"record_id": "3003"})
        stale_claim = claim_next_job()
        self.assertIsNotNone(stale_claim)

        OutboxJob.objects.filter(id=stale_claim.id).update(
            claimed_at=timezone.now() - timedelta(seconds=600),
            state=OutboxJob.State.CLAIMED,
        )
        recover_stale_claims()
        active_claim = claim_next_job()

        self.assertIsNotNone(active_claim)
        self.assertNotEqual(active_claim.claim_token, stale_claim.claim_token)
        with self.assertRaises(StaleClaimError):
            mark_job_succeeded(stale_claim)

        active_claim.refresh_from_db()
        self.assertEqual(active_claim.state, OutboxJob.State.CLAIMED)

