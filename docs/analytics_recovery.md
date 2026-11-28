# Analytics and recovery

## Monitoring

The Stage 16 dashboard analytics summarize workflow run counts, processed records, successful/failed operations, and average runtime over the last 30 days. A 14-day trend and recent failed runs are available under **Activity log**. The Connections tab labels credential/configuration readiness separately from live integration health; opening the dashboard does not call external providers.

## Recovery procedure

1. Open **Activity log** and note the failed workflow ID, name, time, and failure count.
2. Read the safe error message in the owning workflow's logs. Do not paste credentials or full secret-bearing logs into the dashboard.
3. Check local MySQL availability and confirm that the only configured database is `wellspring_gtm`.
4. Correct the cause before retrying. Re-run only after checking whether the operation already completed.
5. For CRM creation or exports, check for an existing result first. Human approval does not guarantee an operation is safe to repeat.
6. For outreach, do not retry automatically. Confirm channel, recipient, message, approval state, and whether any previous send occurred.

The app does not automatically reset a failed or running execution, resend an email, re-create a CRM record, or replay an export. A row with status `running` may still belong to active work; inspect the owning process before recovery. Stage 16 adds visibility and manual recovery guidance, not unattended retries. This avoids duplicate external writes while idempotency and integration credentials are still being established.

## Scope and limits

Analytics are derived from local records in `wellspring_gtm`; they are not a performance forecast or ICP score. The dashboard must be open and the local laptop awake for live monitoring. A future hosted deployment and its access/security design are Stage 17 work.
