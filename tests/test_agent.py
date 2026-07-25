from src.localpulse_agent.agent import analyze_snapshot, classify_risk
from src.localpulse_agent.models import MachineSnapshot, RollingState


def snapshot(cpu=0.2, memory=0.3, disk=0.4):
    return MachineSnapshot(
        timestamp=1,
        cpu_load_ratio=cpu,
        memory_pressure_ratio=memory,
        disk_usage_ratio=disk,
        battery_percent=80,
        battery_charging=True,
        uptime_seconds=10,
    )


def test_classifies_healthy_snapshot():
    assert classify_risk(snapshot()) == "healthy"


def test_classifies_watch_snapshot():
    assert classify_risk(snapshot(cpu=0.8)) == "watch"


def test_classifies_critical_snapshot():
    assert classify_risk(snapshot(memory=0.9)) == "critical"


def test_analysis_includes_privacy_contract():
    result = analyze_snapshot(snapshot(), RollingState())
    assert result["privacy"]["safe_aggregate_metrics_only"] is True
    assert result["privacy"]["collects_file_names"] is False
    assert result["findings"]


def test_anomaly_detector_flags_cpu_spike():
    state = RollingState()
    for _ in range(8):
        state.add(snapshot(cpu=0.2))
    result = analyze_snapshot(snapshot(cpu=0.85), state)
    titles = [finding["title"] for finding in result["findings"]]
    assert "CPU workload spike" in titles
