# Orbital Brain

Orbital Brain is a synthetic mission-operations playground that fuses structured spacecraft telemetry with large language model (LLM) agents. It ingests simulated state bundles, builds rolling mission-state windows, and orchestrates specialist agents to produce mission health assessments, orbit insights, and strategic guidance.

## Key Features

- **Synthetic data ingest** – Stores TLE/OEM/AEM/telemetry/log artifacts per mission for reproducible experiments.
- **Mission state builder** – Reconstructs mission snapshots and rolling windows from recent data.
- **LLM agent stack** – Health, orbit, synthesis, predictive, and explainability agents powered by Anthropic Claude via AWS Bedrock.
- **End-to-end demo** – `demo.py` runs the ingest pipeline, builds a state window, and aggregates reports.

## Repository Layout

| Path | Description |
| --- | --- |
| `Agents/agents.py` | LLM agent prompts, orchestration, and report shaping. |
| `App_Constants/constants.py` | Token and timeout configuration for Claude calls. |
| `Ingest_modules/` | State ingest pipeline and helper functions. |
| `Raw_data/sample_raw_data.py` | Synthetic sample state generator used for demos. |
| `State_Builder_modules/` | Utilities for assembling mission states and rolling windows. |
| `Utils/module_1_utils.py` | Shared helpers for filesystem, timestamps, and metadata tracking. |
| `clients/llm_client.py` | Anthropic Bedrock client bootstrap. |
| `data/` | Output artifact store (TLE, OEM, AEM, telemetry JSON, logs, metadata index). |
| `.env` | Environment variables for AWS credentials and Claude model identifiers. *Never commit real secrets.* |

## Prerequisites

- Python 3.11+
- AWS account with Bedrock Anthropic access (Claude Sonnet 4.5)
- Anthropic Python SDK (`anthropic`), AWS SDK (`boto3`, `botocore`), `python-dotenv`

Install dependencies:

```bash
python -m venv .venv
. .venv/bin/activate  # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Environment Variables

Create a `.env` file at the project root (do **not** commit secrets). Required keys:

| Variable | Purpose |
| --- | --- |
| `AWS_ACCESS_KEY` | AWS access key ID with Bedrock permissions. |
| `AWS_SECRET_KEY` | AWS secret access key. |
| `AWS_REGION` | AWS region hosting Bedrock (e.g., `us-east-2`). |
| `CLAUDE_MODEL_45` | Fully-qualified Claude Sonnet Bedrock model ARN. |
| `CLAUDE_MODEL_4` | (Optional) Alternate Claude model identifier. |

## Quickstart

1. **Generate synthetic state data**
   ```bash
   python Ingest_modules/main_ingest.py
   ```
   This writes synthetic telemetry, attitude, orbit, and log artifacts under `data/` and registers metadata.

2. **Run the agent demo**
   ```bash
   python demo.py
   ```
   The demo builds a rolling mission state window, executes the agent stack, and prints structured reports for health, orbit, operations synthesis, mission guidelines, predictive foresight, and explainability.

Outputs are persisted to `data/` for inspection and replay.

## Data Flow Overview

```
┌──────────────┐     ┌────────────────┐     ┌────────────────────┐
│ Raw_data     │ --> │ Ingest_modules │ --> │ State_Builder      │
│ synthetic    │     │ store artifacts│     │ build state window │
└──────────────┘     └────────────────┘     └─────────┬──────────┘
                                                      │
                                               ┌───────▼────────┐
                                               │ Agents layer   │
                                               │ Claude prompts │
                                               └───────┬────────┘
                                                      │
                                               ┌───────▼────────┐
                                               │ Reports / CLI  │
                                               └────────────────┘
```

## Testing & Dev Notes

- The project currently ships with demo scripts instead of automated tests. Consider adding unit tests for ingest helpers and state-window builders as you extend the codebase.
- Data artifacts accumulate under `data/`; purge as needed during development.
- Avoid checking `.env` or `data/` into version control when sharing the project.

## Contributing

1. Fork or create a feature branch.
2. Follow existing module patterns and keep prompts concise.
3. Run the demo end-to-end to verify ingest + agent reports.
4. Submit a PR with context on the scenario or agent behavior you improved.

## License

Specify licensing terms here if/when the project adopts one.
