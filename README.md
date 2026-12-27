# IncidentIQ
ContextCon · Challenge 2 · Never Solve It Twice

What happens when a second agent gets the same checkout issue in different words? Follow ticket #401 through specialist review, approve it, then open #407. Switch to #402 to check that an identity case does not inherit a checkout fix.

[Watch the 48-second replay of the live Meko benchmark](https://raw.githubusercontent.com/ankit-parekh-io/incident-iq/main/IncidentIQ.mp4)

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

## Verified Meko run

[GitHub run 52133573967](https://github.com/ankit-parekh-io/incident-iq/actions/runs/52133573967) used the official Meko 1.20261215.0 Linux x64 release with bundled local models. The one-time workflow has been removed. To repeat the experiment with Meko running, execute python3 verify.py. It creates a new synthetic datapack, simulates six approvals, then checks each repeat against its expected source. It replaces live.jsonl, so copy the bundled evidence first if needed.

| Cohort | Count | Steps | Mean selected tokens | Mean backend time |
|---|---:|---:|---:|---:|
| Initial approvals | 6 | 6 | 39.50 | 81.36 ms |
| Repeat tickets | 30 | 3 | 19.53 | 48.91 ms |

All 30 repeats identified the correct approved ticket. Meko ranked it first for 28. Tickets 418 and 430 used the second result after validation. The clip replays actual response records in the app UI, including the simulated approval outcomes. The first six records involve a write, repeats only search. Timing covers Python and CLI work for the successful attempt, excluding human review, browser overhead and any retry waits. Tokens count words and punctuation in selected context, not billing units. No LLM costs were measured. The six services each have one fault type. These results do not establish performance on unseen faults. results.jsonl is the separate offline baseline.
