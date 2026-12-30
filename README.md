# ShipFast

[![CI](https://github.com/PavanKalyan-1718/ShipFast/actions/workflows/test.yml/badge.svg)](https://github.com/PavanKalyan-1718/ShipFast/actions)

Keep inventory, orders, and outgoing events consistent under retries.

**Status: working local implementation. See limitations below.**

![Implemented architecture](architecture.svg)

## Run and verify

```sh
python3 -m unittest discover -s tests -v
```

## Verified evidence

Run `python3 demo.py` for a reproducible local report. The demo performs real local operations, not cloud deployment or production benchmarking.

4 tests passed covering retry safety, insufficient stock rollback, conflicting idempotency keys, and two concurrent buyers competing for the last item. No payment provider or load benchmark used.

## Architecture and decisions

Order request → Idempotency check → Inventory transaction → Order record → Durable outbox.

The small local core isolates correctness invariants before introducing network services. Tests run without cloud accounts or credentials. All sample inputs are synthetic; employer/client code and data are excluded. This repository contains project code, not employer implementation details.

## Scope still to build

Java/Python microservices, REST contracts, React UI, Kafka publishing, Redis/document store, Kubernetes, k6, and production telemetry are not implemented. Outbox delivery worker is not implemented.

## Next engineering milestone

Add integration tests and realistic failure injection before introducing the distributed components above. Keep benchmark inputs, hardware, methodology, and raw output with any future performance claim. Do not replace missing measurements with target numbers.
