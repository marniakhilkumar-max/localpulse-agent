from dataclasses import dataclass, field
from time import time


@dataclass(frozen=True)
class MachineSnapshot:
    timestamp: float
    cpu_load_ratio: float
    memory_pressure_ratio: float
    disk_usage_ratio: float
    battery_percent: float | None
    battery_charging: bool | None
    uptime_seconds: float


@dataclass(frozen=True)
class AgentFinding:
    severity: str
    title: str
    detail: str
    recommendation: str


@dataclass
class RollingState:
    cpu_history: list[float] = field(default_factory=list)
    memory_history: list[float] = field(default_factory=list)
    disk_history: list[float] = field(default_factory=list)
    started_at: float = field(default_factory=time)

    def add(self, snapshot: MachineSnapshot, max_points: int = 60) -> None:
        self.cpu_history.append(snapshot.cpu_load_ratio)
        self.memory_history.append(snapshot.memory_pressure_ratio)
        self.disk_history.append(snapshot.disk_usage_ratio)
        self.cpu_history = self.cpu_history[-max_points:]
        self.memory_history = self.memory_history[-max_points:]
        self.disk_history = self.disk_history[-max_points:]
