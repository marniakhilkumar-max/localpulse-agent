import os
import platform
import shutil
import subprocess
from time import time

from .models import MachineSnapshot


STARTED_AT = time()


def _safe_cpu_load_ratio() -> float:
    try:
        one_minute_load = os.getloadavg()[0]
        cpu_count = os.cpu_count() or 1
        return round(min(one_minute_load / cpu_count, 2), 4)
    except OSError:
        return 0.0


def _safe_memory_pressure_ratio() -> float:
    if platform.system() == "Darwin":
        return _darwin_memory_pressure()
    if platform.system() == "Linux":
        return _linux_memory_pressure()
    return 0.0


def _darwin_memory_pressure() -> float:
    try:
        output = subprocess.check_output(["vm_stat"], text=True, timeout=1.5)
    except (subprocess.SubprocessError, FileNotFoundError):
        return 0.0

    values: dict[str, int] = {}
    for line in output.splitlines():
        if ":" not in line:
            continue
        label, raw_value = line.split(":", 1)
        digits = "".join(char for char in raw_value if char.isdigit())
        if digits:
            values[label.strip()] = int(digits)

    free = values.get("Pages free", 0)
    inactive = values.get("Pages inactive", 0)
    speculative = values.get("Pages speculative", 0)
    wired = values.get("Pages wired down", 0)
    active = values.get("Pages active", 0)
    compressed = values.get("Pages occupied by compressor", 0)
    total = free + inactive + speculative + wired + active + compressed
    if total <= 0:
        return 0.0
    pressure = (wired + active + compressed) / total
    return round(min(max(pressure, 0), 1), 4)


def _linux_memory_pressure() -> float:
    try:
        meminfo = {}
        with open("/proc/meminfo", encoding="utf-8") as handle:
            for line in handle:
                key, value = line.split(":", 1)
                meminfo[key] = int(value.strip().split()[0])
        total = meminfo.get("MemTotal", 0)
        available = meminfo.get("MemAvailable", 0)
        if total <= 0:
            return 0.0
        return round(1 - (available / total), 4)
    except (OSError, ValueError):
        return 0.0


def _safe_disk_usage_ratio() -> float:
    usage = shutil.disk_usage(os.path.expanduser("~"))
    return round(usage.used / usage.total, 4)


def _safe_battery_status() -> tuple[float | None, bool | None]:
    if platform.system() != "Darwin":
        return None, None
    try:
        output = subprocess.check_output(["pmset", "-g", "batt"], text=True, timeout=1.5)
    except (subprocess.SubprocessError, FileNotFoundError):
        return None, None
    percent = None
    charging = "charging" in output.lower() and "discharging" not in output.lower()
    for token in output.replace(";", " ").split():
        if token.endswith("%"):
            try:
                percent = float(token.rstrip("%"))
            except ValueError:
                percent = None
    return percent, charging


def collect_safe_snapshot() -> MachineSnapshot:
    battery_percent, battery_charging = _safe_battery_status()
    return MachineSnapshot(
        timestamp=time(),
        cpu_load_ratio=_safe_cpu_load_ratio(),
        memory_pressure_ratio=_safe_memory_pressure_ratio(),
        disk_usage_ratio=_safe_disk_usage_ratio(),
        battery_percent=battery_percent,
        battery_charging=battery_charging,
        uptime_seconds=round(time() - STARTED_AT, 2),
    )
