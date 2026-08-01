import csv
import math
import random
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
random.seed(7)


def risk(cpu: float, memory: float, disk: float) -> str:
    if cpu >= 1.15 or memory >= 0.88 or disk >= 0.92:
        return "critical"
    if cpu >= 0.75 or memory >= 0.72 or disk >= 0.82:
        return "watch"
    return "healthy"


def clamp(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


def main() -> None:
    DATA.mkdir(exist_ok=True)
    rows = []
    for minute in range(240):
        workload_wave = math.sin(minute / 18) * 0.16
        batch_spike = 0.42 if 92 <= minute <= 112 else 0
        model_spike = 0.38 if 171 <= minute <= 188 else 0
        cpu = clamp(0.34 + workload_wave + batch_spike + model_spike + random.gauss(0, 0.04), 0.05, 1.45)
        memory = clamp(0.48 + math.sin(minute / 27) * 0.12 + batch_spike * 0.45 + random.gauss(0, 0.03), 0.18, 0.97)
        disk = clamp(0.58 + minute * 0.00035 + random.gauss(0, 0.004), 0.55, 0.76)
        battery = clamp(96 - minute * 0.12 + random.gauss(0, 0.4), 45, 100)
        rows.append(
            {
                "minute": minute,
                "cpu_load_ratio": round(cpu, 4),
                "memory_pressure_ratio": round(memory, 4),
                "disk_usage_ratio": round(disk, 4),
                "battery_percent": round(battery, 2),
                "risk_label": risk(cpu, memory, disk),
                "simulated_workload": "batch_etl" if batch_spike else "local_llm" if model_spike else "normal_dashboard",
            }
        )
    with (DATA / "generated_demo_telemetry.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    print("Generated privacy-safe demo telemetry dataset.")


if __name__ == "__main__":
    main()
