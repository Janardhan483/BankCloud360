# Disaster Recovery Runbook (proposed)
Target example: RPO <= 15 minutes, RTO <= 60 minutes; neither is demonstrated by this repository.
1. Incident commander declares regional failure and freezes writes.
2. Verify most recent consistent backups and replication lag; quantify potential data loss.
3. Recover database in approved secondary region, validate ledger consistency and keys.
4. Restore application infrastructure and secrets, run smoke and reconciliation tests.
5. Update traffic routing only after security and business approval.
6. Record start/end times, measured RPO/RTO and audit evidence; plan failback.
Do not execute this runbook against live banking systems without approved procedures.
