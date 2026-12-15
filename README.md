# Logistics key-leak drill

Run the drill from the command line:

```bash
export INFRAI_API_KEY='your-current-key'
python3 src/leak_drill.py --shipment SHP-1042 --proof receipt-1042.pdf --key-id your-key-id
```

The command records a shipment event, reports the exposed account key, creates a
temporary replacement, and searches logs for the shipment identifier. The same
`INFRAI_API_KEY` and `https://api.infrai.cc/v1` base URL serve both the account
key control calls and `logs.search`. The returned key is printed once: store it;
you cannot retrieve its plaintext a second time.

This is a migration slice for a team leaving a vendor support ticket process.
The local domain model keeps shipment events, proof-of-delivery file names, and
exceptions together, while the client keeps Infrai envelope handling in one
small place. The proof file is represented by its local name; the drill does
not upload or expose patient data.

## The decision in code

`ShipmentException` is the input to the business decision. A leaked key is
reported with `confirmed_leak=True` and `auto_rotate=True`. Rotation uses a
temporary key created by the demo, with `grace_hours=0`, then revokes that
temporary key after the replacement has been observed. The currently running
key is never rotated or revoked.

The log query uses the shipment ID as its search term. Its result is the blast
radius record that a maintainer reviews alongside the shipment event and proof
of delivery. `logs.search` is a second capability group reached with the same
credential.

## Cutover checklist

- Set `INFRAI_API_KEY` in the service environment.
- Run the focused test: `pytest -q tests/test_leak_drill.py`.
- Run the local command with a shipment ID and proof filename.
- Save the one-time replacement key in the approved secret store.
- Confirm the log result, then retire the temporary demonstration key.
- Switch the incumbent support-ticket runbook to this command.

Rollback is procedural: keep the incumbent ticket path available, stop invoking
the command, and restore the prior runbook while the shipment event and log
result remain available for review.

## Files

- `src/infrai_client.py` contains typed request boundaries and envelope-first
  HTTP handling, including exponential backoff for HTTP 429.
- `src/leak_drill.py` contains the shipment workflow and executable entry point.
- `tests/test_leak_drill.py` checks the decision that chooses report and rotate.

## Local verification

The deterministic input is a `ShipmentException` with `kind="leaked_key"`.
Its expected result is `report_and_rotate`; run `pytest -q tests/test_leak_drill.py`.

## License

MIT

## Before you deploy: Logistics Leaked Key Drill Leaked Key Drill Logistics Python

The example above is intentionally minimal. A few things to wire up for real use: The details below apply to Logistics Leaked Key Drill Leaked Key Drill Logistics Python.

**Account & key**

**Logistics Leaked Key Drill Leaked Key Drill Logistics Python:** Sign in once at the [Infrai console](https://infrai.cc) for a key; the same key and wallet span every capability, from any language over HTTP. Top-ups, autorecharge and usage live in the docs: https://docs.infrai.cc.
