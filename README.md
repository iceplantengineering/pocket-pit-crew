# pocket-pit-crew

A harness for Physical-Engineering's Last Exam (PLE). It runs a tool-using
agent inside the task container and serves the PLE protocol over WebSocket.

## How it works

Three roles run in separate model conversations:

- **Planner** reads the task record and sets out the work (up to 10% of the time limit).
- **Worker** runs the calculations, writes each deliverable, and writes a check
 script and a reconciliation file so that numbers agree across documents.
 It wraps up with 25% of the time left.
- **Verifier** reviews the files and returns PASS or a list of gaps; gaps
 trigger up to two fix rounds.

All roles share a computed inventory of the task documents. The worker can
use task-provided tools through MCP. Empty replies from the model API are
retried instead of ending the run.

## Components

| File | Purpose |
|---|---|
| `serve.py` | Agent loop, model calls, tool dispatch, retries, and time budgeting |
| `taskbridge.py` | WebSocket serve-protocol implementation |
| `mcpclient.py` | MCP client for task-provided tools |
| `submission.yaml` | Model declaration, build command, and server startup command |
| `requirements.txt` | Pinned Python dependencies |
| `artifacts/` | Completed dev-task outputs and `manifest.json` |

## Model

`submission.yaml` declares `google-cloud/gemini-3.8-flash`. The harness reads
the model endpoint and credentials from the environment supplied by the
evaluator. No API keys or credentials are stored in this repository.

## Artifacts

`artifacts/` contains **24 of the 29** public dev tasks, generated with
`eval/run.py` in one run (11 to 13 December 2026).

- **Local model and judge:** the artifacts were generated with DeepSeek Flash
 through an OpenAI-compatible proxy, and scored with DeepSeek Flash as the
 judge. As the competition rules allow, `model_api` was switched to the
 declared Google Cloud model before committing. The Writeup gives details.
- **Changes since the run:** the model declaration in `submission.yaml`, this
 README, and the removal of old backup copies of `serve.py`. The harness code
 is unchanged, so `kit artifacts` reports "harness changed" as a warning.
- **Missing tasks:** five tasks could not be built locally, because a
 third-party signing key that their task images download returned HTTP 500:
 `solar-supplemental-review`, `solar-witness-test-package`,
 `pre-application-capacity-response`, `permission-to-operate-memo`,
 `backfeed-energization-reply`.

## Local validation

From the competition repository root:

```bash
uv run python -m kit artifacts ../pocket-pit-crew
uv run python -m kit check ../pocket-pit-crew --env-file local.env
```

## License

Apache License 2.0. See [`LICENSE`](LICENSE).
