# n8n workflow exports

## Stage 12: read-only pending approval review

`exports/n8n/wellspring-pending-approval-review.json` is an importable n8n workflow template. It starts manually and runs a read-only `SELECT` against `wellspring_gtm.approval_requests`, listing up to 100 pending, unexpired requests. It does not approve or reject requests, send email, or run an approved action.

### Import and connect

1. Open your self-hosted n8n Community Edition instance.
2. Import the JSON file from the workflow editor's **Import from File** option.
3. Create an n8n MySQL-compatible credential for the project's TiDB Cloud instance using the host, port, database, and username shown in the TiDB Cloud **Connect** panel. Enable TLS/SSL and certificate verification as required by that cluster. Use a dedicated database user with `SELECT` access only for this review workflow; do not put credentials in the workflow JSON or GitHub.
4. Select the credential in **Read Pending Approval Queue**, save, then run the workflow manually.

The workflow is inactive by default. Do not activate a scheduled trigger for this template. It is intended as a local workflow demonstration and read-only check; the Streamlit command centre in Stage 14 remains the planned place for the operator's review decisions.

No n8n instance was connected or modified during Stage 12, and this workflow has not been imported or run in an n8n runtime. n8n supports importing and exporting workflow JSON through the editor; see [official export/import instructions](https://docs.n8n.io/workflows/export-import/). n8n's MySQL node supports executing SQL and uses the database configured in its credential; see [official MySQL node documentation](https://docs.n8n.io/integrations/builtin/app-nodes/n8n-nodes-base.mysql/).

## Stage 13: scheduled read-only check

`exports/n8n/wellspring-scheduled-approval-check.json` is a separate, inactive workflow that runs the same read-only query every 15 minutes in the `Africa/Lagos` timezone. It is disabled by default and has no SMTP or other side effects. To use it, import it, configure the same least-privilege TiDB Cloud credential using the MySQL-compatible connection, verify TLS and the timezone, and publish it manually. n8n schedule triggers run only when the instance is running and the workflow is published; a laptop that sleeps or shuts down will miss the schedule unless the instance is hosted elsewhere. See [Schedule Trigger documentation](https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.scheduletrigger/).

No n8n instance was connected, imported, or activated. This is a prepared schedule definition, not a live recurring monitor. The workflow uses n8n's MySQL node because TiDB supports the MySQL protocol; the credential must point to the existing TiDB Cloud database, not a new local MySQL database.
