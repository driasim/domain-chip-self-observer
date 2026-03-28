# domain-chip-self-observer

External self-observer chip for `spark-intelligence-builder`.

This repo implements only the chip side of Builder's observer handoff flow. Builder remains the authority for truth, packet persistence, watchtower state, and hook execution governance.

## Hook Contract

- Manifest: `spark-chip.json`
- IO protocol: `spark-hook-io.v1`
- Hook: `packets`
- Command form:

```bash
python -m src.domain_chip_self_observer packets --input <path> --output <path>
```

The hook reads a Builder handoff payload shaped as `spark-observer-handoff.v1`, performs bounded reasoning over `packet_bundle.packets`, and writes a single JSON object to `--output`.

## Runtime Rules

- Treat Builder packets as bounded evidence, not free-form truth.
- Do not mutate Builder state.
- Do not write files other than the required output file.
- Keep recommendations proposal-oriented and operator-mediated.
- Cite packet ids in every diagnosis, repair candidate, and security finding.
- Do not emit secret-like material.

## Local Verification

Run the tests:

```bash
python -m unittest discover -s tests -v
```

Run the hook against the fixture:

```bash
python -m src.domain_chip_self_observer packets --input tests/fixtures/observer_handoff.json --output out.json
```
