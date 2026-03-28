# domain-chip-self-observer

External self-observer chip for `spark-intelligence-builder`.

This repo implements only the chip side of Builder's observer handoff flow. Builder remains the authority for truth, packet persistence, watchtower state, and hook execution governance.

## Status

This runtime is implemented and Builder-compatible.

What is already proven:

- manifest-backed chip discovery works
- the `packets` hook runs through `spark-hook-io.v1`
- `spark-observer-handoff.v1` payload validation works
- empty bundles are safe
- unsupported schema versions fail clearly
- Builder can invoke the chip in isolated and live homes

What is not yet proven:

- long-run behavior on real organic observer traffic

## Hook Contract

- Manifest: `spark-chip.json`
- IO protocol: `spark-hook-io.v1`
- Hook: `packets`
- Command form:

```bash
python -m src.domain_chip_self_observer packets --input <path> --output <path>
```

The hook reads a Builder handoff payload shaped as `spark-observer-handoff.v1`, performs bounded reasoning over `packet_bundle.packets`, and writes a single JSON object to `--output`.

The output contract is one JSON object with:

- top-level `returncode`, `stdout`, `stderr`, and `metrics`
- `result.packet_count` and `result.packet_kinds`
- bounded `analysis`
- `recommended_actions`
- packet-id-backed `diagnoses`
- proposal-only `repair_candidates`
- packet-id-backed `security_findings`
- `reflection`

## Runtime Rules

- Treat Builder packets as bounded evidence, not free-form truth.
- Do not mutate Builder state.
- Do not write files other than the required output file.
- Keep recommendations proposal-oriented and operator-mediated.
- Cite packet ids in every diagnosis, repair candidate, and security finding.
- Do not emit secret-like material.

## Repo Layout

- `spark-chip.json`: chip manifest
- `src/domain_chip_self_observer/cli.py`: CLI entrypoint for the `packets` hook
- `src/domain_chip_self_observer/runtime.py`: validation, clustering, diagnosis, repair, and reflection logic
- `tests/test_packets_hook.py`: unit coverage for contract and safety paths
- `tests/fixtures/observer_handoff.json`: realistic Builder handoff fixture

## Verification

### Local tests

Run the tests:

```bash
python -m unittest discover -s tests -v
```

### Manual hook smoke

Run the hook against the fixture:

```bash
python -m src.domain_chip_self_observer packets --input tests/fixtures/observer_handoff.json --output out.json
```

Safe manual variations that were exercised:

- fixture-backed realistic bundle
- empty bundle
- unsupported schema version

### Builder-side smoke

Builder-side handoffs were exercised successfully in:

- an isolated Builder home with an empty-bundle handoff
- an isolated Builder home with a seeded non-empty handoff
- the real Builder home with the chip attached

## Operational Note

In the real Builder home, the synthetic non-empty observer residue was cleaned back out after integration verification.

One empty-bundle smoke handoff was intentionally retained in the live home as provenance evidence while the chip remains active. That is a Builder-side operational choice, not a requirement of this repo's runtime.
