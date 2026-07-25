from statistics import mean

from .models import AgentFinding, MachineSnapshot, RollingState


def classify_risk(snapshot: MachineSnapshot) -> str:
    if snapshot.cpu_load_ratio >= 1.15 or snapshot.memory_pressure_ratio >= 0.88 or snapshot.disk_usage_ratio >= 0.92:
        return "critical"
    if snapshot.cpu_load_ratio >= 0.75 or snapshot.memory_pressure_ratio >= 0.72 or snapshot.disk_usage_ratio >= 0.82:
        return "watch"
    return "healthy"


def detect_anomalies(snapshot: MachineSnapshot, state: RollingState) -> list[AgentFinding]:
    findings: list[AgentFinding] = []
    if len(state.cpu_history) >= 8:
        baseline = mean(state.cpu_history[-8:])
        if snapshot.cpu_load_ratio > baseline + 0.35 and snapshot.cpu_load_ratio > 0.65:
            findings.append(
                AgentFinding(
                    severity="watch",
                    title="CPU workload spike",
                    detail=f"CPU load ratio is {snapshot.cpu_load_ratio:.2f}, above recent baseline {baseline:.2f}.",
                    recommendation="Pause heavy local jobs or wait before starting another model/dashboard process.",
                )
            )
    if len(state.memory_history) >= 8:
        baseline = mean(state.memory_history[-8:])
        if snapshot.memory_pressure_ratio > baseline + 0.2 and snapshot.memory_pressure_ratio > 0.7:
            findings.append(
                AgentFinding(
                    severity="watch",
                    title="Memory pressure rising",
                    detail=f"Memory pressure is {snapshot.memory_pressure_ratio:.2f}, above recent baseline {baseline:.2f}.",
                    recommendation="Close unused notebooks, dashboards, or local model processes before running heavier workloads.",
                )
            )
    return findings


def generate_recommendations(snapshot: MachineSnapshot, risk: str) -> list[AgentFinding]:
    findings: list[AgentFinding] = []
    if snapshot.cpu_load_ratio >= 0.75:
        findings.append(
            AgentFinding(
                severity=risk,
                title="High CPU load",
                detail=f"Current CPU load ratio is {snapshot.cpu_load_ratio:.2f}.",
                recommendation="Avoid launching additional local LLM or data-processing jobs until CPU load settles.",
            )
        )
    if snapshot.memory_pressure_ratio >= 0.72:
        findings.append(
            AgentFinding(
                severity=risk,
                title="Memory pressure elevated",
                detail=f"Memory pressure ratio is {snapshot.memory_pressure_ratio:.2f}.",
                recommendation="Use smaller batches, close idle tools, or run one local model workflow at a time.",
            )
        )
    if snapshot.disk_usage_ratio >= 0.82:
        findings.append(
            AgentFinding(
                severity=risk,
                title="Disk capacity attention needed",
                detail=f"Disk usage is {snapshot.disk_usage_ratio:.0%}.",
                recommendation="Archive old generated artifacts and clear build caches before large experiments.",
            )
        )
    if snapshot.battery_percent is not None and snapshot.battery_percent < 25 and not snapshot.battery_charging:
        findings.append(
            AgentFinding(
                severity="watch",
                title="Battery is low",
                detail=f"Battery is at {snapshot.battery_percent:.0f}% and not charging.",
                recommendation="Connect power before running long local AI workloads.",
            )
        )
    if not findings:
        findings.append(
            AgentFinding(
                severity="healthy",
                title="Machine is ready",
                detail="No major aggregate machine health risks detected.",
                recommendation="Safe to run light local dashboards, tests, and small AI experiments.",
            )
        )
    return findings


def analyze_snapshot(snapshot: MachineSnapshot, state: RollingState | None = None) -> dict:
    state = state or RollingState()
    risk = classify_risk(snapshot)
    anomaly_findings = detect_anomalies(snapshot, state)
    recommendations = generate_recommendations(snapshot, risk)
    state.add(snapshot)
    all_findings = anomaly_findings + recommendations
    return {
        "risk": risk,
        "snapshot": snapshot.__dict__,
        "findings": [finding.__dict__ for finding in all_findings],
        "privacy": {
            "collects_file_names": False,
            "collects_process_names": False,
            "collects_environment_variables": False,
            "collects_network_payloads": False,
            "safe_aggregate_metrics_only": True,
        },
    }
