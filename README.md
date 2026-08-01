# LocalPulse Agent

**Privacy-Preserving Real-Time Machine Intelligence Agent**

LocalPulse Agent is a local-first Agentic AI/data project that turns safe machine telemetry into real-time operational insight. It monitors only aggregate, non-sensitive signals from the user's machine, detects workload anomalies, and generates practical recommendations through a lightweight agent workflow.

This project is designed to show a real-world use case without exposing private information, credentials, files, process names, browser history, command history, or network payloads.

## What It Does

- Streams real-time machine health snapshots from a local Python server.
- Collects only safe aggregate metrics:
  - CPU load ratio
  - memory pressure
  - disk usage percentage
  - battery status when available
  - local dashboard uptime
- Classifies system state as `healthy`, `watch`, or `critical`.
- Detects workload anomalies using rolling baseline logic.
- Generates agent-style recommendations for performance, reliability, and safe local operation.
- Serves a polished browser dashboard with live cards, trend charts, risk timeline, and recommendation panels.
- Includes safety controls so sensitive data is never collected or displayed.

## Generated Demo Dataset

LocalPulse includes a generated privacy-safe telemetry dataset for GitHub review and offline demos:

- `data/generated_demo_telemetry.csv` - 240 simulated time steps with CPU load, memory pressure, disk usage, battery percentage, risk label, and simulated workload type.

The generated dataset does not include machine identifiers, file names, process names, user names, secrets, browser data, or network payloads.

Regenerate it with:

```bash
python3 scripts/generate_demo_telemetry.py
```

## Why This Is Useful

Many AI portfolios only show static demos. LocalPulse Agent shows a live use case running on the user's own machine:

- real-time data collection
- local dashboard
- agentic decision layer
- anomaly detection
- privacy-first design
- testable backend
- recruiter-friendly documentation

## Privacy Design

LocalPulse Agent intentionally avoids:

- reading personal files
- collecting file names
- listing running process names
- reading command history
- reading environment variables
- inspecting browser tabs
- capturing network payloads
- storing secrets

Only aggregate system-level telemetry is used.

## Agent Workflow

```mermaid
flowchart LR
    A[Safe Machine Snapshot] --> B[Signal Normalizer]
    B --> C[Risk Classifier]
    C --> D[Anomaly Detector]
    D --> E[Recommendation Agent]
    E --> F[Live Dashboard]
    F --> G[Privacy-Safe Event Log]
```

## Run Locally

```bash
python3 -m src.localpulse_agent.server
```

Open:

```text
http://127.0.0.1:8765
```

Run tests:

```bash
python3 -m pytest
```

## Recruiter Summary

Built a privacy-preserving real-time machine intelligence agent that streams safe local telemetry, detects workload anomalies, classifies operational risk, and generates actionable recommendations through a local dashboard without exposing sensitive user information.

## Tech Stack

- Python standard library
- Local HTTP API
- JavaScript dashboard
- Rolling anomaly detection
- Agent-style recommendation engine
- Pytest

## Disclaimer

This project is for educational and portfolio demonstration purposes. It is not a security scanner, antivirus product, intrusion detection tool, or hacking utility.
