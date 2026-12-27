# IncidentIQ
ContextCon · Challenge 2 · Never Solve It Twice

What happens when a second agent gets the same checkout issue in different words? Follow ticket #401 through specialist review, approve it, then open #407. Switch to #402 to check that an identity case does not inherit a checkout fix.

[Watch the 42-second fixture replay](https://raw.githubusercontent.com/ankit-parekh-io/incident-iq/main/IncidentIQ.mp4)

## Run with Meko
Use Python 3.10+ and an initialized [Meko installation with meko-cli](https://docs.mekodata.ai/reference/meko-cli/). Start Meko and create a dedicated trusted sandbox once.

    meko-cli create_datapack incident-iq
    python3 app.py

Open http://127.0.0.1:8765 in the same machine's browser. Set IQ_PACK to select a different dedicated datapack. Approvals write synthetic memories to that pack. Wait for indexing and reselect the ticket if a recent write is missing. Errors are surfaced without switching to fixtures.

## Offline replay and tests
    python3 app.py --fixture
    python3 -m unittest
    python3 app.py --fixture --bench > local.jsonl

The fixture resets at server restart. For a live benchmark use a fresh, empty test datapack and run IQ_PACK=your-test-pack python3 app.py --bench. This explicitly simulates approval of the first six tickets and writes their fixes. Check the source field on all subsequent rows.

## Design and evidence
Three simulated shifts use one rule-based policy and a common Meko identity. Each ticket triggers a search across the datapack. Only an exact approved marker containing a known ticket, agent, service and catalog remedy permits reuse. Otherwise the specialist rule proposes a diagnostic check and a remedy. The operator can approve the note for add_memory. No remediation is executed. The marker is a data convention, not authentication. Only use a trusted isolated pack.

The bundled results.jsonl and video use a local in-memory fixture. Six initial approvals averaged 6 workflow steps and 39.5 selected-context tokens. All 30 repeats reused a remedy and averaged 3 steps and 19.53 tokens. Mean single-run Python processing times were 0.0495 and 0.009 ms respectively. These tiny timings exclude human time and UI overhead. Tokens are regex words and punctuation, not billing units. No LLM calls are made. This controlled set has one failure type per service. Adding multiple faults would require more specific matching. The CLI contract was tested with mocked responses. Live Meko retrieval and indexing remain unverified.
