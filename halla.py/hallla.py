"""
Cloud OS Simulator - Professional Educational Desktop Application
Simulates Operating Systems concepts and Cloud Computing resource management.
Tech: Python 3.12+, PyQt6, matplotlib, psutil
"""

import sys
import random
import time
import math
from collections import deque
from dataclasses import dataclass, field
from typing import Optional
from datetime import datetime

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QComboBox, QSpinBox, QTableWidget,
    QTableWidgetItem, QGraphicsView, QGraphicsScene, QGraphicsRectItem,
    QGraphicsEllipseItem, QGraphicsTextItem, QSplitter, QScrollArea,
    QFrame, QGridLayout, QProgressBar, QTextEdit, QTabWidget,
    QGroupBox, QSlider, QGraphicsLineItem, QSizePolicy, QHeaderView,
    QGraphicsItem, QStackedWidget, QListWidget, QListWidgetItem
)
from PyQt6.QtCore import (
    Qt, QTimer, QThread, pyqtSignal, QPropertyAnimation,
    QRectF, QPointF, QEasingCurve, QObject, pyqtProperty, QRect
)
from PyQt6.QtGui import (
    QColor, QPainter, QBrush, QPen, QFont, QLinearGradient,
    QPalette, QPixmap, QIcon, QFontMetrics, QPainterPath, QPolygonF
)

# ─────────────────────────────────────────────
#  THEME & CONSTANTS
# ─────────────────────────────────────────────
BG        = "#0F172A"
SECONDARY = "#111827"
PANEL     = "#1E293B"
ACCENT    = "#38BDF8"
SUCCESS   = "#22C55E"
WARNING   = "#F59E0B"
DANGER    = "#EF4444"
TEXT      = "#E2E8F0"
MUTED     = "#64748B"
BORDER    = "#334155"

STYLESHEET = f"""
QMainWindow, QWidget {{ background: {BG}; color: {TEXT}; font-family: 'Segoe UI', sans-serif; font-size: 13px; }}
QFrame {{ background: {PANEL}; border-radius: 8px; }}
QLabel {{ background: transparent; color: {TEXT}; }}
QPushButton {{
    background: {PANEL}; color: {TEXT}; border: 1px solid {BORDER};
    border-radius: 6px; padding: 6px 14px; font-weight: 600;
}}
QPushButton:hover {{ background: {ACCENT}; color: #000; border-color: {ACCENT}; }}
QPushButton:pressed {{ background: #0ea5e9; }}
QPushButton#accent {{ background: {ACCENT}; color: #000; border-color: {ACCENT}; }}
QPushButton#danger {{ background: {DANGER}; color: #fff; border-color: {DANGER}; }}
QPushButton#success {{ background: {SUCCESS}; color: #000; border-color: {SUCCESS}; }}
QComboBox {{
    background: {SECONDARY}; color: {TEXT}; border: 1px solid {BORDER};
    border-radius: 6px; padding: 5px 10px;
}}
QComboBox QAbstractItemView {{ background: {SECONDARY}; color: {TEXT}; selection-background-color: {ACCENT}; }}
QSpinBox {{
    background: {SECONDARY}; color: {TEXT}; border: 1px solid {BORDER};
    border-radius: 6px; padding: 5px;
}}
QTableWidget {{
    background: {SECONDARY}; color: {TEXT}; border: none;
    gridline-color: {BORDER}; border-radius: 6px;
}}
QTableWidget::item {{ padding: 4px 8px; }}
QTableWidget::item:selected {{ background: {ACCENT}; color: #000; }}
QHeaderView::section {{
    background: {PANEL}; color: {MUTED}; border: none;
    padding: 6px 8px; font-weight: 600; font-size: 11px; letter-spacing: 1px;
}}
QScrollBar:vertical {{ background: {SECONDARY}; width: 8px; border-radius: 4px; }}
QScrollBar::handle:vertical {{ background: {BORDER}; border-radius: 4px; min-height: 20px; }}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}
QScrollBar:horizontal {{ background: {SECONDARY}; height: 8px; border-radius: 4px; }}
QScrollBar::handle:horizontal {{ background: {BORDER}; border-radius: 4px; }}
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{ width: 0; }}
QTextEdit {{
    background: {SECONDARY}; color: {TEXT}; border: 1px solid {BORDER};
    border-radius: 6px; font-family: 'Consolas', monospace; font-size: 12px;
}}
QProgressBar {{
    background: {SECONDARY}; border: none; border-radius: 4px; height: 6px; text-align: center;
}}
QProgressBar::chunk {{ background: {ACCENT}; border-radius: 4px; }}
QTabWidget::pane {{ border: 1px solid {BORDER}; border-radius: 8px; background: {PANEL}; }}
QTabBar::tab {{
    background: {SECONDARY}; color: {MUTED}; border-radius: 6px 6px 0 0;
    padding: 8px 18px; margin-right: 2px;
}}
QTabBar::tab:selected {{ background: {PANEL}; color: {TEXT}; border-bottom: 2px solid {ACCENT}; }}
QListWidget {{
    background: {SECONDARY}; border: 1px solid {BORDER}; border-radius: 6px; color: {TEXT};
}}
QListWidget::item:selected {{ background: {ACCENT}; color: #000; border-radius: 4px; }}
QGroupBox {{
    border: 1px solid {BORDER}; border-radius: 8px; margin-top: 8px;
    font-weight: 600; color: {MUTED};
}}
QGroupBox::title {{ subcontrol-origin: margin; left: 12px; padding: 0 4px; }}
QSlider::groove:horizontal {{ background: {BORDER}; height: 4px; border-radius: 2px; }}
QSlider::handle:horizontal {{
    background: {ACCENT}; width: 14px; height: 14px;
    border-radius: 7px; margin: -5px 0;
}}
QGraphicsView {{ background: {SECONDARY}; border: 1px solid {BORDER}; border-radius: 8px; }}
"""

# ─────────────────────────────────────────────
#  DATA MODELS
# ─────────────────────────────────────────────
@dataclass
class Process:
    pid: int
    name: str
    arrival: int = 0
    burst: int = 5
    priority: int = 1
    remaining: int = 0
    start_time: int = -1
    finish_time: int = -1
    wait_time: int = 0
    state: str = "ready"   # ready | running | waiting | done
    color: str = ACCENT

    def __post_init__(self):
        if self.remaining == 0:
            self.remaining = self.burst

@dataclass
class MemoryBlock:
    start: int
    size: int
    pid: Optional[int] = None
    free: bool = True
    color: str = SUCCESS

@dataclass
class DiskRequest:
    track: int
    pid: int
    name: str

@dataclass
class VMachine:
    vm_id: int
    name: str
    cpu: int = 0
    mem: int = 0
    server_id: int = 0
    state: str = "running"
    color: str = ACCENT

@dataclass
class CloudServer:
    server_id: int
    name: str
    cpu_cap: int = 100
    mem_cap: int = 100
    cpu_used: int = 0
    mem_used: int = 0
    vms: list = field(default_factory=list)
    online: bool = True

# ─────────────────────────────────────────────
#  SIMULATION ENGINES
# ─────────────────────────────────────────────
class CPUScheduler(QObject):
    update_signal = pyqtSignal(dict)
    log_signal    = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.processes: list[Process] = []
        self.ready_queue: deque[Process] = deque()
        self.running: Optional[Process] = None
        self.completed: list[Process] = []
        self.waiting: list[Process] = []
        self.algorithm = "Round Robin"
        self.quantum = 3
        self.time_slice = 0
        self.clock = 0
        self.pid_counter = 1
        self.colors = [ACCENT, SUCCESS, WARNING, DANGER, "#A78BFA", "#F472B6", "#34D399"]

    def add_process(self, burst=None, priority=None, arrival=None):
        pid = self.pid_counter
        self.pid_counter += 1
        burst    = burst    or random.randint(2, 10)
        priority = priority or random.randint(1, 5)
        arrival  = arrival  if arrival is not None else self.clock
        p = Process(
            pid=pid, name=f"P{pid}", arrival=arrival,
            burst=burst, priority=priority,
            color=self.colors[(pid - 1) % len(self.colors)]
        )
        self.processes.append(p)
        self.ready_queue.append(p)
        self.log_signal.emit(f"Process {p.name} added  burst={burst} priority={priority}")
        return p

    def step(self):
        self.clock += 1
        algo = self.algorithm

        # check arrivals from global list
        for p in self.processes:
            if p.arrival == self.clock and p.state == "ready" and p not in self.ready_queue and p != self.running:
                self.ready_queue.append(p)

        if self.running and self.running.state == "done":
            self.running = None

        if algo == "FCFS":
            self._fcfs()
        elif algo == "SJF":
            self._sjf()
        elif algo == "Round Robin":
            self._rr()
        elif algo == "Priority":
            self._priority()

        # update wait times for queued
        for p in self.ready_queue:
            p.wait_time += 1

        self._emit()

    def _fcfs(self):
        if not self.running and self.ready_queue:
            self.running = self.ready_queue.popleft()
            self.running.state = "running"
            if self.running.start_time == -1:
                self.running.start_time = self.clock
            self.log_signal.emit(f"[{self._ts()}] {self.running.name} entered CPU (FCFS)")
        if self.running:
            self.running.remaining -= 1
            if self.running.remaining <= 0:
                self._complete(self.running)

    def _sjf(self):
        if not self.running and self.ready_queue:
            shortest = min(self.ready_queue, key=lambda p: p.remaining)
            self.ready_queue.remove(shortest)
            self.running = shortest
            self.running.state = "running"
            if self.running.start_time == -1:
                self.running.start_time = self.clock
            self.log_signal.emit(f"[{self._ts()}] {self.running.name} entered CPU (SJF)")
        if self.running:
            self.running.remaining -= 1
            if self.running.remaining <= 0:
                self._complete(self.running)

    def _rr(self):
        if not self.running and self.ready_queue:
            self.running = self.ready_queue.popleft()
            self.running.state = "running"
            self.time_slice = 0
            if self.running.start_time == -1:
                self.running.start_time = self.clock
            self.log_signal.emit(f"[{self._ts()}] {self.running.name} entered CPU (RR q={self.quantum})")
        if self.running:
            self.running.remaining -= 1
            self.time_slice += 1
            if self.running.remaining <= 0:
                self._complete(self.running)
            elif self.time_slice >= self.quantum:
                self.log_signal.emit(f"[{self._ts()}] {self.running.name} preempted (quantum expired)")
                self.running.state = "ready"
                self.ready_queue.append(self.running)
                self.running = None
                self.time_slice = 0

    def _priority(self):
        if not self.running and self.ready_queue:
            highest = min(self.ready_queue, key=lambda p: p.priority)
            self.ready_queue.remove(highest)
            self.running = highest
            self.running.state = "running"
            if self.running.start_time == -1:
                self.running.start_time = self.clock
            self.log_signal.emit(f"[{self._ts()}] {self.running.name} entered CPU (Priority {self.running.priority})")
        if self.running:
            self.running.remaining -= 1
            if self.running.remaining <= 0:
                self._complete(self.running)

    def _complete(self, p: Process):
        p.state = "done"
        p.finish_time = self.clock
        self.completed.append(p)
        self.log_signal.emit(f"[{self._ts()}] {p.name} completed  TAT={p.finish_time - p.arrival}  WT={p.wait_time}")
        self.running = None

    def _ts(self):
        return datetime.now().strftime("%H:%M:%S")

    def _emit(self):
        avg_tat = 0
        avg_wt  = 0
        if self.completed:
            avg_tat = sum(p.finish_time - p.arrival for p in self.completed) / len(self.completed)
            avg_wt  = sum(p.wait_time for p in self.completed) / len(self.completed)
        self.update_signal.emit({
            "ready":     list(self.ready_queue),
            "running":   self.running,
            "completed": self.completed[-8:],
            "clock":     self.clock,
            "avg_tat":   avg_tat,
            "avg_wt":    avg_wt,
            "throughput": len(self.completed) / max(self.clock, 1)
        })

    def reset(self):
        self.processes.clear()
        self.ready_queue.clear()
        self.completed.clear()
        self.waiting.clear()
        self.running = None
        self.clock = 0
        self.pid_counter = 1
        self.time_slice = 0


class MemoryManager(QObject):
    update_signal = pyqtSignal(list)
    log_signal    = pyqtSignal(str)

    TOTAL = 512  # MB

    def __init__(self):
        super().__init__()
        self.blocks: list[MemoryBlock] = [MemoryBlock(0, self.TOTAL)]
        self.algorithm = "First Fit"
        self.pid_counter = 1

    def allocate(self, size: int) -> bool:
        pid = self.pid_counter
        self.pid_counter += 1
        block = None
        if self.algorithm == "First Fit":
            for b in self.blocks:
                if b.free and b.size >= size:
                    block = b; break
        elif self.algorithm == "Best Fit":
            candidates = [b for b in self.blocks if b.free and b.size >= size]
            if candidates:
                block = min(candidates, key=lambda b: b.size)
        elif self.algorithm == "Worst Fit":
            candidates = [b for b in self.blocks if b.free and b.size >= size]
            if candidates:
                block = max(candidates, key=lambda b: b.size)
        if block is None:
            self.log_signal.emit(f"[{self._ts()}] Allocation FAILED for P{pid} size={size}MB (no space)")
            return False
        idx = self.blocks.index(block)
        if block.size > size:
            new_free = MemoryBlock(block.start + size, block.size - size)
            self.blocks.insert(idx + 1, new_free)
        colors = [ACCENT, SUCCESS, WARNING, "#A78BFA", "#F472B6", "#34D399", "#FB923C"]
        block.size  = size
        block.free  = False
        block.pid   = pid
        block.color = colors[(pid - 1) % len(colors)]
        self.log_signal.emit(f"[{self._ts()}] P{pid} allocated {size}MB at {block.start}MB ({self.algorithm})")
        self.update_signal.emit(self.blocks)
        return True

    def free_block(self, pid: int):
        for b in self.blocks:
            if not b.free and b.pid == pid:
                b.free = True
                b.pid  = None
                self.log_signal.emit(f"[{self._ts()}] P{pid} memory freed at {b.start}MB")
                self._merge()
                self.update_signal.emit(self.blocks)
                return

    def _merge(self):
        i = 0
        while i < len(self.blocks) - 1:
            if self.blocks[i].free and self.blocks[i+1].free:
                self.blocks[i].size += self.blocks[i+1].size
                self.blocks.pop(i+1)
            else:
                i += 1

    def fragmentation(self):
        free_blocks = [b for b in self.blocks if b.free]
        if not free_blocks: return 0
        total_free = sum(b.size for b in free_blocks)
        largest    = max(b.size for b in free_blocks)
        return round((1 - largest / total_free) * 100, 1) if total_free else 0

    def _ts(self):
        return datetime.now().strftime("%H:%M:%S")

    def reset(self):
        self.blocks = [MemoryBlock(0, self.TOTAL)]
        self.pid_counter = 1
        self.update_signal.emit(self.blocks)


class PagingSimulator(QObject):
    update_signal = pyqtSignal(dict)
    log_signal    = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.frame_count = 4
        self.frames: list[Optional[int]] = [None] * self.frame_count
        self.page_table: dict[int, int] = {}
        self.hits = 0
        self.faults = 0
        self.algorithm = "LRU"
        self.access_history: deque[int] = deque()
        self.future_accesses: list[int] = []
        self.future_idx = 0

    def access(self, page: int):
        if page in self.frames:
            self.hits += 1
            self.log_signal.emit(f"[{self._ts()}] Page {page} → HIT  (frames: {self.frames})")
            if self.algorithm == "LRU":
                self.access_history = deque(
                    [x for x in self.access_history if x != page] + [page]
                )
        else:
            self.faults += 1
            if None in self.frames:
                idx = self.frames.index(None)
                self.frames[idx] = page
            else:
                victim = self._choose_victim(page)
                self.log_signal.emit(f"[{self._ts()}] Page Fault! Replacing page {self.frames[victim]} with page {page}")
                self.frames[victim] = page
            if self.algorithm == "LRU":
                if page in self.access_history:
                    self.access_history.remove(page)
                self.access_history.append(page)
            self.log_signal.emit(f"[{self._ts()}] Page {page} → FAULT  (frames: {self.frames})")
        self.future_idx += 1
        self._emit()

    def _choose_victim(self, incoming: int) -> int:
        if self.algorithm == "FIFO":
            oldest = self.access_history[0] if self.access_history else self.frames[0]
            for i, f in enumerate(self.frames):
                if f == oldest:
                    self.access_history.popleft()
                    return i
            return 0
        elif self.algorithm == "LRU":
            lru_page = self.access_history[0]
            for i, f in enumerate(self.frames):
                if f == lru_page:
                    self.access_history.popleft()
                    return i
            return 0
        elif self.algorithm == "Optimal":
            farthest = -1
            victim = 0
            remaining = self.future_accesses[self.future_idx:]
            for i, f in enumerate(self.frames):
                try:
                    dist = remaining.index(f)
                except ValueError:
                    return i
                if dist > farthest:
                    farthest = dist
                    victim = i
            return victim
        return 0

    def _ts(self):
        return datetime.now().strftime("%H:%M:%S")

    def _emit(self):
        total = self.hits + self.faults
        self.update_signal.emit({
            "frames":   list(self.frames),
            "hits":     self.hits,
            "faults":   self.faults,
            "hit_rate": round(self.hits / total * 100, 1) if total else 0
        })

    def reset(self):
        self.frames = [None] * self.frame_count
        self.page_table.clear()
        self.hits = 0
        self.faults = 0
        self.access_history.clear()
        self.future_idx = 0
        self._emit()


class DiskScheduler(QObject):
    update_signal = pyqtSignal(dict)
    log_signal    = pyqtSignal(str)

    TRACKS = 200

    def __init__(self):
        super().__init__()
        self.head = 50
        self.requests: list[DiskRequest] = []
        self.served: list[int] = []
        self.algorithm = "SSTF"
        self.total_seek = 0
        self.direction = 1   # +1 = right, -1 = left  (SCAN)
        self.history: list[int] = [50]

    def add_request(self, track: int):
        pid = random.randint(1, 99)
        req = DiskRequest(track=track, pid=pid, name=f"P{pid}")
        self.requests.append(req)
        self.log_signal.emit(f"[{self._ts()}] Disk request: track {track} from {req.name}")

    def step(self):
        if not self.requests:
            return
        algo = self.algorithm
        if algo == "FCFS":
            next_req = self.requests.pop(0)
        elif algo == "SSTF":
            next_req = min(self.requests, key=lambda r: abs(r.track - self.head))
            self.requests.remove(next_req)
        elif algo == "SCAN":
            # move in direction, serve requests along the way
            in_direction = [r for r in self.requests if (r.track - self.head) * self.direction >= 0]
            if in_direction:
                next_req = min(in_direction, key=lambda r: abs(r.track - self.head))
            else:
                self.direction *= -1
                next_req = min(self.requests, key=lambda r: abs(r.track - self.head))
            self.requests.remove(next_req)
        elif algo == "C-SCAN":
            ahead = [r for r in self.requests if r.track >= self.head]
            if ahead:
                next_req = min(ahead, key=lambda r: r.track)
            else:
                self.head = 0
                next_req = min(self.requests, key=lambda r: r.track)
            self.requests.remove(next_req)
        else:
            next_req = self.requests.pop(0)

        seek = abs(next_req.track - self.head)
        self.total_seek += seek
        old = self.head
        self.head = next_req.track
        self.history.append(self.head)
        if len(self.history) > 20:
            self.history.pop(0)
        self.served.append(next_req.track)
        self.log_signal.emit(f"[{self._ts()}] Head {old} → {self.head}  seek={seek}  ({algo})")
        self._emit()

    def _ts(self):
        return datetime.now().strftime("%H:%M:%S")

    def _emit(self):
        avg = self.total_seek / max(len(self.served), 1)
        self.update_signal.emit({
            "head":       self.head,
            "requests":   [r.track for r in self.requests],
            "served":     self.served[-10:],
            "total_seek": self.total_seek,
            "avg_seek":   round(avg, 1),
            "history":    list(self.history)
        })

    def reset(self):
        self.head = 50
        self.requests.clear()
        self.served.clear()
        self.total_seek = 0
        self.history = [50]
        self._emit()


class CloudSimulator(QObject):
    update_signal = pyqtSignal(dict)
    log_signal    = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.servers: list[CloudServer] = []
        self.vms: list[VMachine] = []
        self.vm_counter = 1
        self.migrations = 0
        self._init_servers()

    def _init_servers(self):
        for i in range(4):
            s = CloudServer(server_id=i, name=f"Server-{i+1}",
                            cpu_cap=100, mem_cap=100)
            self.servers.append(s)

    def spawn_vm(self):
        vm = VMachine(
            vm_id=self.vm_counter,
            name=f"VM-{self.vm_counter}",
            cpu=random.randint(10, 30),
            mem=random.randint(10, 30)
        )
        self.vm_counter += 1
        target = self._select_server(vm)
        if target is None:
            self.log_signal.emit(f"[{self._ts()}] No capacity for {vm.name}!")
            return
        vm.server_id = target.server_id
        target.vms.append(vm)
        target.cpu_used += vm.cpu
        target.mem_used += vm.mem
        self.vms.append(vm)
        self.log_signal.emit(f"[{self._ts()}] {vm.name} spawned on {target.name} (CPU:{vm.cpu}% MEM:{vm.mem}%)")
        self._emit()

    def _select_server(self, vm: VMachine) -> Optional[CloudServer]:
        candidates = [
            s for s in self.servers
            if s.online
            and s.cpu_used + vm.cpu <= s.cpu_cap
            and s.mem_used + vm.mem <= s.mem_cap
        ]
        if not candidates:
            return None
        return min(candidates, key=lambda s: s.cpu_used)

    def migrate_vm(self):
        if len(self.vms) < 2:
            return
        vm = random.choice(self.vms)
        old_server = next((s for s in self.servers if s.server_id == vm.server_id), None)
        if old_server is None:
            return
        new_server = self._select_server(vm)
        if new_server is None or new_server.server_id == vm.server_id:
            return
        old_server.vms.remove(vm)
        old_server.cpu_used -= vm.cpu
        old_server.mem_used -= vm.mem
        new_server.vms.append(vm)
        new_server.cpu_used += vm.cpu
        new_server.mem_used += vm.mem
        vm.server_id = new_server.server_id
        self.migrations += 1
        self.log_signal.emit(f"[{self._ts()}] {vm.name} migrated  {old_server.name} → {new_server.name}")
        self._emit()

    def remove_vm(self):
        if not self.vms:
            return
        vm = random.choice(self.vms)
        server = next((s for s in self.servers if s.server_id == vm.server_id), None)
        if server:
            if vm in server.vms:
                server.vms.remove(vm)
            server.cpu_used = max(0, server.cpu_used - vm.cpu)
            server.mem_used = max(0, server.mem_used - vm.mem)
        self.vms.remove(vm)
        self.log_signal.emit(f"[{self._ts()}] {vm.name} terminated on Server-{vm.server_id+1}")
        self._emit()

    def _ts(self):
        return datetime.now().strftime("%H:%M:%S")

    def _emit(self):
        self.update_signal.emit({
            "servers": self.servers,
            "vms":     self.vms,
            "migrations": self.migrations
        })

    def reset(self):
        self.servers.clear()
        self.vms.clear()
        self.vm_counter = 1
        self.migrations = 0
        self._init_servers()
        self._emit()


# ─────────────────────────────────────────────
#  REUSABLE UI WIDGETS
# ─────────────────────────────────────────────
class StatCard(QFrame):
    def __init__(self, title: str, value: str = "0", unit: str = "", color: str = ACCENT):
        super().__init__()
        self.color = color
        self.setFixedHeight(90)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 10, 14, 10)
        layout.setSpacing(2)
        self.lbl_title = QLabel(title.upper())
        self.lbl_title.setStyleSheet(f"color:{MUTED}; font-size:10px; font-weight:700; letter-spacing:1px;")
        self.lbl_value = QLabel(value)
        self.lbl_value.setStyleSheet(f"color:{color}; font-size:26px; font-weight:800;")
        self.lbl_unit = QLabel(unit)
        self.lbl_unit.setStyleSheet(f"color:{MUTED}; font-size:11px;")
        layout.addWidget(self.lbl_title)
        row = QHBoxLayout()
        row.addWidget(self.lbl_value)
        row.addWidget(self.lbl_unit)
        row.addStretch()
        layout.addLayout(row)
        self.setStyleSheet(f"QFrame{{background:{PANEL}; border-radius:8px; border-left:3px solid {color};}}")

    def set_value(self, v):
        self.lbl_value.setText(str(v))


class MiniBar(QWidget):
    def __init__(self, label: str, color: str = ACCENT):
        super().__init__()
        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(8)
        lbl = QLabel(label)
        lbl.setFixedWidth(80)
        lbl.setStyleSheet(f"color:{TEXT}; font-size:12px;")
        self.bar = QProgressBar()
        self.bar.setRange(0, 100)
        self.bar.setFixedHeight(6)
        self.bar.setStyleSheet(
            f"QProgressBar{{background:{SECONDARY};border:none;border-radius:3px;}}"
            f"QProgressBar::chunk{{background:{color};border-radius:3px;}}"
        )
        self.val = QLabel("0%")
        self.val.setFixedWidth(36)
        self.val.setAlignment(Qt.AlignmentFlag.AlignRight)
        self.val.setStyleSheet(f"color:{MUTED}; font-size:11px;")
        lay.addWidget(lbl)
        lay.addWidget(self.bar)
        lay.addWidget(self.val)

    def set_value(self, v: int):
        self.bar.setValue(v)
        self.val.setText(f"{v}%")


class SectionTitle(QLabel):
    def __init__(self, text: str):
        super().__init__(text)
        self.setStyleSheet(f"color:{TEXT}; font-size:15px; font-weight:700; background:transparent;")


class LogPanel(QTextEdit):
    def __init__(self):
        super().__init__()
        self.setReadOnly(True)
        self.setMaximumWidth(340)
        self.setPlaceholderText("Event log...")

    def append_log(self, msg: str):
        color_map = {
            "FAULT": DANGER, "ERROR": DANGER, "FAIL": DANGER,
            "HIT": SUCCESS, "complete": SUCCESS, "spawned": SUCCESS, "allocated": SUCCESS,
            "migrated": WARNING, "preempted": WARNING, "SCAN": ACCENT
        }
        color = TEXT
        for k, c in color_map.items():
            if k.lower() in msg.lower():
                color = c
                break
        self.append(f'<span style="color:{color}; font-size:11px;">{msg}</span>')
        sb = self.verticalScrollBar()
        sb.setValue(sb.maximum())


# ─────────────────────────────────────────────
#  VIEWS
# ─────────────────────────────────────────────
class DashboardView(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(16)

        layout.addWidget(SectionTitle("System Dashboard"))

        # Stat cards row 1
        cards1 = QHBoxLayout()
        cards1.setSpacing(12)
        self.card_cpu   = StatCard("CPU Usage",   "0",  "%",  ACCENT)
        self.card_mem   = StatCard("Memory",      "0",  "MB", SUCCESS)
        self.card_disk  = StatCard("Disk I/O",    "0",  "MB/s", WARNING)
        self.card_proc  = StatCard("Processes",   "0",  "",   "#A78BFA")
        for c in [self.card_cpu, self.card_mem, self.card_disk, self.card_proc]:
            cards1.addWidget(c)
        layout.addLayout(cards1)

        # Stat cards row 2
        cards2 = QHBoxLayout()
        cards2.setSpacing(12)
        self.card_threads = StatCard("Threads",     "0",  "",  "#F472B6")
        self.card_queue   = StatCard("Queue Len",   "0",  "",  DANGER)
        self.card_nodes   = StatCard("Cloud Nodes", "4",  "",  ACCENT)
        self.card_vms     = StatCard("Active VMs",  "0",  "",  SUCCESS)
        for c in [self.card_threads, self.card_queue, self.card_nodes, self.card_vms]:
            cards2.addWidget(c)
        layout.addLayout(cards2)

        # Resource bars
        bars_frame = QFrame()
        bars_frame.setStyleSheet(f"QFrame{{background:{PANEL};border-radius:8px;}}")
        bars_lay = QVBoxLayout(bars_frame)
        bars_lay.setContentsMargins(16, 14, 16, 14)
        bars_lay.setSpacing(10)
        bars_lay.addWidget(QLabel("Resource Overview").setParent(bars_frame) or QLabel("Resource Overview"))
        lbl = QLabel("Resource Overview")
        lbl.setStyleSheet(f"color:{TEXT}; font-weight:700; font-size:13px;")
        bars_lay.insertWidget(0, lbl)
        self.bar_cpu  = MiniBar("CPU",    ACCENT)
        self.bar_mem  = MiniBar("Memory", SUCCESS)
        self.bar_disk = MiniBar("Disk",   WARNING)
        self.bar_net  = MiniBar("Network", "#A78BFA")
        for b in [self.bar_cpu, self.bar_mem, self.bar_disk, self.bar_net]:
            bars_lay.addWidget(b)
        layout.addWidget(bars_frame)

        # Mini canvas chart
        self.canvas = LiveMiniChart()
        layout.addWidget(self.canvas, 1)

        self._tick = 0
        self._timer = QTimer()
        self._timer.timeout.connect(self._update)
        self._timer.start(1000)

    def _update(self):
        self._tick += 1
        cpu  = random.randint(20, 80)
        mem  = random.randint(30, 70)
        disk = random.randint(5, 60)
        net  = random.randint(10, 50)
        self.card_cpu.set_value(f"{cpu}")
        self.card_mem.set_value(f"{mem * 5}")
        self.card_disk.set_value(f"{disk}")
        self.card_proc.set_value(random.randint(5, 25))
        self.card_threads.set_value(random.randint(20, 80))
        self.card_queue.set_value(random.randint(0, 10))
        self.bar_cpu.set_value(cpu)
        self.bar_mem.set_value(mem)
        self.bar_disk.set_value(disk)
        self.bar_net.set_value(net)
        self.canvas.push(cpu, mem)


class LiveMiniChart(QWidget):
    def __init__(self):
        super().__init__()
        self.setMinimumHeight(120)
        self.cpu_data: deque = deque([0]*60, maxlen=60)
        self.mem_data: deque = deque([0]*60, maxlen=60)

    def push(self, cpu: int, mem: int):
        self.cpu_data.append(cpu)
        self.mem_data.append(mem)
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()
        p.fillRect(0, 0, w, h, QColor(SECONDARY))

        def draw_line(data, color):
            if len(data) < 2:
                return
            pen = QPen(QColor(color), 2)
            p.setPen(pen)
            pts = list(data)
            n = len(pts)
            path = QPainterPath()
            x0 = 0
            y0 = h - int(pts[0] / 100 * (h - 20)) - 10
            path.moveTo(x0, y0)
            for i, v in enumerate(pts[1:], 1):
                x = int(i / (n - 1) * w)
                y = h - int(v / 100 * (h - 20)) - 10
                path.lineTo(x, y)
            p.drawPath(path)

        draw_line(self.cpu_data, ACCENT)
        draw_line(self.mem_data, SUCCESS)

        p.setPen(QColor(MUTED))
        p.setFont(QFont("Segoe UI", 9))
        p.drawText(6, h - 6, "— CPU   — MEM")


# ── CPU View ──────────────────────────────────
class CPUView(QWidget):
    def __init__(self, scheduler: CPUScheduler, log: LogPanel):
        super().__init__()
        self.scheduler = scheduler
        self.log = log
        self._build()
        scheduler.update_signal.connect(self._on_update)
        scheduler.log_signal.connect(log.append_log)

    def _build(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(16, 16, 16, 16)
        root.setSpacing(12)
        root.addWidget(SectionTitle("CPU Scheduling"))

        # Controls
        ctrl = QHBoxLayout()
        ctrl.setSpacing(8)
        self.algo_box = QComboBox()
        self.algo_box.addItems(["Round Robin", "FCFS", "SJF", "Priority"])
        self.algo_box.currentTextChanged.connect(self._algo_changed)
        ctrl.addWidget(QLabel("Algorithm:"))
        ctrl.addWidget(self.algo_box)
        ctrl.addWidget(QLabel("Quantum:"))
        self.quantum_spin = QSpinBox()
        self.quantum_spin.setRange(1, 20)
        self.quantum_spin.setValue(3)
        self.quantum_spin.valueChanged.connect(lambda v: setattr(self.scheduler, 'quantum', v))
        ctrl.addWidget(self.quantum_spin)
        btn_add = QPushButton("+ Add Process")
        btn_add.setObjectName("accent")
        btn_add.clicked.connect(self._add_process)
        ctrl.addWidget(btn_add)
        ctrl.addStretch()
        self.lbl_clock = QLabel("T=0")
        self.lbl_clock.setStyleSheet(f"color:{ACCENT}; font-weight:700; font-size:15px;")
        ctrl.addWidget(self.lbl_clock)
        root.addLayout(ctrl)

        # Queue view scene
        self.scene = QGraphicsScene()
        self.scene.setBackgroundBrush(QBrush(QColor(SECONDARY)))
        self.gview = QGraphicsView(self.scene)
        self.gview.setMinimumHeight(200)
        self.gview.setRenderHint(QPainter.RenderHint.Antialiasing)
        root.addWidget(self.gview)

        # Metrics
        metrics = QHBoxLayout()
        metrics.setSpacing(12)
        self.s_tat  = StatCard("Avg TAT",    "0", "T", ACCENT)
        self.s_wt   = StatCard("Avg Wait",   "0", "T", WARNING)
        self.s_thr  = StatCard("Throughput", "0", "p/T", SUCCESS)
        self.s_done = StatCard("Completed",  "0", "",  "#A78BFA")
        for s in [self.s_tat, self.s_wt, self.s_thr, self.s_done]:
            metrics.addWidget(s)
        root.addLayout(metrics)

        # Table
        self.table = QTableWidget(0, 7)
        self.table.setHorizontalHeaderLabels(["PID","Name","Burst","Priority","Remaining","Wait","State"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setMaximumHeight(160)
        root.addWidget(self.table)

    def _algo_changed(self, text):
        self.scheduler.algorithm = text

    def _add_process(self):
        self.scheduler.add_process()
        self._refresh_table()

    def _on_update(self, data: dict):
        self.lbl_clock.setText(f"T={data['clock']}")
        self.s_tat.set_value(f"{data['avg_tat']:.1f}")
        self.s_wt.set_value(f"{data['avg_wt']:.1f}")
        self.s_thr.set_value(f"{data['throughput']:.2f}")
        self.s_done.set_value(len(data['completed']))
        self._draw_scene(data)
        self._refresh_table()

    def _draw_scene(self, data: dict):
        self.scene.clear()
        W = max(self.gview.width() - 20, 600)
        H = 160
        self.scene.setSceneRect(0, 0, W, H)

        def label(text, x, y, color=TEXT, size=10, bold=False):
            t = QGraphicsTextItem(text)
            font = QFont("Segoe UI", size)
            font.setBold(bold)
            t.setFont(font)
            t.setDefaultTextColor(QColor(color))
            t.setPos(x, y)
            self.scene.addItem(t)

        def box(x, y, w, h, color, text, text_color="#000"):
            r = QGraphicsRectItem(x, y, w, h)
            r.setBrush(QBrush(QColor(color)))
            r.setPen(QPen(Qt.PenStyle.NoPen))
            self.scene.addItem(r)
            label(text, x + 4, y + h/2 - 8, text_color, 9, True)

        # Sections
        label("READY QUEUE", 10, 8, MUTED, 9)
        label("CPU", W//2 - 30, 8, MUTED, 9)
        label("COMPLETED", W - 180, 8, MUTED, 9)

        # Ready queue boxes
        for i, p in enumerate(list(data["ready"])[:8]):
            x = 10 + i * 75
            box(x, 28, 68, 36, p.color, f"{p.name}\nb={p.remaining}", "#000")

        # Running
        if data["running"]:
            p = data["running"]
            cx = W // 2 - 45
            r = QGraphicsRectItem(cx, 20, 90, 50)
            r.setBrush(QBrush(QColor(p.color)))
            r.setPen(QPen(QColor(ACCENT), 2))
            self.scene.addItem(r)
            label(p.name, cx + 8, 26, "#000", 11, True)
            label(f"rem={p.remaining}", cx + 8, 42, "#000", 9)

        # Completed
        for i, p in enumerate(list(data["completed"])[-6:]):
            x = W - 175 + i * 28
            box(x, 28, 24, 36, SUCCESS, "✓", TEXT)

        # Dividers
        for x in [W//2 - 60, W - 185]:
            line = QGraphicsLineItem(x, 10, x, H - 10)
            line.setPen(QPen(QColor(BORDER), 1, Qt.PenStyle.DashLine))
            self.scene.addItem(line)

    def _refresh_table(self):
        all_p = self.scheduler.processes
        self.table.setRowCount(len(all_p))
        state_colors = {"ready": ACCENT, "running": SUCCESS, "done": MUTED, "waiting": WARNING}
        for i, p in enumerate(all_p):
            items = [str(p.pid), p.name, str(p.burst), str(p.priority),
                     str(p.remaining), str(p.wait_time), p.state]
            for j, txt in enumerate(items):
                item = QTableWidgetItem(txt)
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                if j == 6:
                    item.setForeground(QBrush(QColor(state_colors.get(p.state, TEXT))))
                self.table.setItem(i, j, item)


# ── Memory View ───────────────────────────────
class MemoryView(QWidget):
    def __init__(self, mgr: MemoryManager, log: LogPanel):
        super().__init__()
        self.mgr = mgr
        self._build()
        mgr.update_signal.connect(self._on_update)
        mgr.log_signal.connect(log.append_log)

    def _build(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(16, 16, 16, 16)
        root.setSpacing(12)
        root.addWidget(SectionTitle("Memory Management"))

        ctrl = QHBoxLayout()
        ctrl.setSpacing(8)
        self.algo_box = QComboBox()
        self.algo_box.addItems(["First Fit", "Best Fit", "Worst Fit"])
        self.algo_box.currentTextChanged.connect(lambda t: setattr(self.mgr, 'algorithm', t))
        ctrl.addWidget(QLabel("Algorithm:"))
        ctrl.addWidget(self.algo_box)
        ctrl.addWidget(QLabel("Size (MB):"))
        self.size_spin = QSpinBox()
        self.size_spin.setRange(8, 128)
        self.size_spin.setValue(32)
        ctrl.addWidget(self.size_spin)
        btn_alloc = QPushButton("Allocate")
        btn_alloc.setObjectName("accent")
        btn_alloc.clicked.connect(self._allocate)
        btn_free = QPushButton("Free Random")
        btn_free.clicked.connect(self._free_random)
        ctrl.addWidget(btn_alloc)
        ctrl.addWidget(btn_free)
        ctrl.addStretch()
        root.addLayout(ctrl)

        self.scene = QGraphicsScene()
        self.scene.setBackgroundBrush(QBrush(QColor(SECONDARY)))
        self.gview = QGraphicsView(self.scene)
        self.gview.setMinimumHeight(160)
        root.addWidget(self.gview)

        metrics = QHBoxLayout()
        self.s_used  = StatCard("Used",          "0", "MB", ACCENT)
        self.s_free  = StatCard("Free",          "512", "MB", SUCCESS)
        self.s_frag  = StatCard("Fragmentation", "0", "%", WARNING)
        self.s_blocks= StatCard("Blocks",        "1", "",  "#A78BFA")
        for s in [self.s_used, self.s_free, self.s_frag, self.s_blocks]:
            metrics.addWidget(s)
        root.addLayout(metrics)

        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(["Start (MB)", "Size (MB)", "PID", "Status"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        root.addWidget(self.table)

    def _allocate(self):
        self.mgr.allocate(self.size_spin.value())

    def _free_random(self):
        occupied = [b for b in self.mgr.blocks if not b.free and b.pid]
        if occupied:
            self.mgr.free_block(random.choice(occupied).pid)

    def _on_update(self, blocks: list):
        W = max(self.gview.width() - 20, 500)
        H = 80
        self.scene.clear()
        self.scene.setSceneRect(0, 0, W, H + 30)
        total = MemoryManager.TOTAL
        used  = sum(b.size for b in blocks if not b.free)
        free  = total - used

        for b in blocks:
            x  = int(b.start / total * W)
            bw = max(int(b.size  / total * W), 2)
            color = b.color if not b.free else BORDER
            rect = QGraphicsRectItem(x, 20, bw - 1, H - 10)
            rect.setBrush(QBrush(QColor(color)))
            rect.setPen(QPen(QColor(SECONDARY), 1))
            self.scene.addItem(rect)
            if bw > 40:
                t = QGraphicsTextItem(f"P{b.pid}" if not b.free else "FREE")
                t.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
                t.setDefaultTextColor(QColor("#000" if not b.free else MUTED))
                t.setPos(x + 4, 40)
                self.scene.addItem(t)

        self.s_used.set_value(used)
        self.s_free.set_value(free)
        self.s_frag.set_value(self.mgr.fragmentation())
        self.s_blocks.set_value(len(blocks))

        self.table.setRowCount(len(blocks))
        for i, b in enumerate(blocks):
            items = [str(b.start), str(b.size), str(b.pid) if b.pid else "-", "Free" if b.free else "Used"]
            for j, txt in enumerate(items):
                item = QTableWidgetItem(txt)
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                if j == 3:
                    item.setForeground(QBrush(QColor(SUCCESS if b.free else ACCENT)))
                self.table.setItem(i, j, item)


# ── Paging View ───────────────────────────────
class PagingView(QWidget):
    def __init__(self, pager: PagingSimulator, log: LogPanel):
        super().__init__()
        self.pager = pager
        self._build()
        pager.update_signal.connect(self._on_update)
        pager.log_signal.connect(log.append_log)

    def _build(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(16, 16, 16, 16)
        root.setSpacing(12)
        root.addWidget(SectionTitle("Page Replacement"))

        ctrl = QHBoxLayout()
        self.algo_box = QComboBox()
        self.algo_box.addItems(["LRU", "FIFO", "Optimal"])
        self.algo_box.currentTextChanged.connect(lambda t: setattr(self.pager, 'algorithm', t))
        ctrl.addWidget(QLabel("Algorithm:"))
        ctrl.addWidget(self.algo_box)
        ctrl.addWidget(QLabel("Frames:"))
        self.frame_spin = QSpinBox()
        self.frame_spin.setRange(2, 8)
        self.frame_spin.setValue(4)
        self.frame_spin.valueChanged.connect(self._change_frames)
        ctrl.addWidget(self.frame_spin)
        ctrl.addWidget(QLabel("Page:"))
        self.page_spin = QSpinBox()
        self.page_spin.setRange(0, 15)
        ctrl.addWidget(self.page_spin)
        btn_access = QPushButton("Access Page")
        btn_access.setObjectName("accent")
        btn_access.clicked.connect(lambda: self.pager.access(self.page_spin.value()))
        ctrl.addWidget(btn_access)
        btn_rand = QPushButton("Random Access")
        btn_rand.clicked.connect(lambda: self.pager.access(random.randint(0, 7)))
        ctrl.addWidget(btn_rand)
        ctrl.addStretch()
        root.addLayout(ctrl)

        metrics = QHBoxLayout()
        self.s_hits   = StatCard("Page Hits",   "0", "",  SUCCESS)
        self.s_faults = StatCard("Page Faults", "0", "",  DANGER)
        self.s_rate   = StatCard("Hit Rate",    "0", "%", ACCENT)
        self.s_frames = StatCard("Frames",      "4", "",  "#A78BFA")
        for s in [self.s_hits, self.s_faults, self.s_rate, self.s_frames]:
            metrics.addWidget(s)
        root.addLayout(metrics)

        self.scene = QGraphicsScene()
        self.scene.setBackgroundBrush(QBrush(QColor(SECONDARY)))
        self.gview = QGraphicsView(self.scene)
        self.gview.setMinimumHeight(150)
        root.addWidget(self.gview)

    def _change_frames(self, n: int):
        self.pager.frame_count = n
        self.pager.reset()

    def _on_update(self, data: dict):
        self.s_hits.set_value(data["hits"])
        self.s_faults.set_value(data["faults"])
        self.s_rate.set_value(data["hit_rate"])
        self.s_frames.set_value(len(data["frames"]))
        self._draw(data["frames"])

    def _draw(self, frames):
        self.scene.clear()
        W = max(self.gview.width() - 20, 400)
        H = 120
        self.scene.setSceneRect(0, 0, W, H)
        n = len(frames)
        bw = min(100, (W - 40) // n)
        start_x = (W - bw * n) // 2
        for i, page in enumerate(frames):
            x = start_x + i * bw
            color = ACCENT if page is not None else BORDER
            r = QGraphicsRectItem(x, 30, bw - 8, 60)
            r.setBrush(QBrush(QColor(color)))
            r.setPen(QPen(QColor(SECONDARY), 2))
            self.scene.addItem(r)
            t = QGraphicsTextItem(str(page) if page is not None else "—")
            t.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
            t.setDefaultTextColor(QColor("#000" if page is not None else MUTED))
            t.setPos(x + bw // 2 - 10, 45)
            self.scene.addItem(t)
            lbl = QGraphicsTextItem(f"Frame {i}")
            lbl.setFont(QFont("Segoe UI", 8))
            lbl.setDefaultTextColor(QColor(MUTED))
            lbl.setPos(x, 12)
            self.scene.addItem(lbl)


# ── Disk View ─────────────────────────────────
class DiskView(QWidget):
    def __init__(self, disk: DiskScheduler, log: LogPanel):
        super().__init__()
        self.disk = disk
        self._build()
        disk.update_signal.connect(self._on_update)
        disk.log_signal.connect(log.append_log)

    def _build(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(16, 16, 16, 16)
        root.setSpacing(12)
        root.addWidget(SectionTitle("Disk Scheduling"))

        ctrl = QHBoxLayout()
        self.algo_box = QComboBox()
        self.algo_box.addItems(["SSTF", "FCFS", "SCAN", "C-SCAN"])
        self.algo_box.currentTextChanged.connect(lambda t: setattr(self.disk, 'algorithm', t))
        ctrl.addWidget(QLabel("Algorithm:"))
        ctrl.addWidget(self.algo_box)
        ctrl.addWidget(QLabel("Track (0-199):"))
        self.track_spin = QSpinBox()
        self.track_spin.setRange(0, 199)
        self.track_spin.setValue(random.randint(0, 199))
        ctrl.addWidget(self.track_spin)
        btn_req = QPushButton("Add Request")
        btn_req.setObjectName("accent")
        btn_req.clicked.connect(lambda: self.disk.add_request(self.track_spin.value()))
        btn_rand = QPushButton("Random Requests")
        btn_rand.clicked.connect(self._add_random)
        btn_step = QPushButton("▶ Step")
        btn_step.clicked.connect(self.disk.step)
        for b in [btn_req, btn_rand, btn_step]:
            ctrl.addWidget(b)
        ctrl.addStretch()
        root.addLayout(ctrl)

        metrics = QHBoxLayout()
        self.s_head  = StatCard("Head Pos",   "50", "",   ACCENT)
        self.s_total = StatCard("Total Seek", "0",  "trk", WARNING)
        self.s_avg   = StatCard("Avg Seek",   "0",  "trk", SUCCESS)
        self.s_queue = StatCard("Queue",      "0",  "req", "#A78BFA")
        for s in [self.s_head, self.s_total, self.s_avg, self.s_queue]:
            metrics.addWidget(s)
        root.addLayout(metrics)

        self.scene = QGraphicsScene()
        self.scene.setBackgroundBrush(QBrush(QColor(SECONDARY)))
        self.gview = QGraphicsView(self.scene)
        self.gview.setMinimumHeight(200)
        root.addWidget(self.gview)

    def _add_random(self):
        for _ in range(random.randint(3, 8)):
            self.disk.add_request(random.randint(0, 199))

    def _on_update(self, data: dict):
        self.s_head.set_value(data["head"])
        self.s_total.set_value(data["total_seek"])
        self.s_avg.set_value(data["avg_seek"])
        self.s_queue.set_value(len(data["requests"]))
        self._draw(data)

    def _draw(self, data: dict):
        self.scene.clear()
        W = max(self.gview.width() - 20, 500)
        H = 180
        self.scene.setSceneRect(0, 0, W, H)
        TRACKS = DiskScheduler.TRACKS
        pad = 30

        def tx(track):
            return pad + int(track / TRACKS * (W - pad * 2))

        # Track line
        line = QGraphicsLineItem(pad, H // 2, W - pad, H // 2)
        line.setPen(QPen(QColor(BORDER), 2))
        self.scene.addItem(line)

        # Tick marks
        for t in range(0, TRACKS + 1, 20):
            x = tx(t)
            tick = QGraphicsLineItem(x, H // 2 - 5, x, H // 2 + 5)
            tick.setPen(QPen(QColor(BORDER), 1))
            self.scene.addItem(tick)
            lbl = QGraphicsTextItem(str(t))
            lbl.setFont(QFont("Segoe UI", 7))
            lbl.setDefaultTextColor(QColor(MUTED))
            lbl.setPos(x - 8, H // 2 + 8)
            self.scene.addItem(lbl)

        # History path
        hist = data["history"]
        for i in range(len(hist) - 1):
            x1 = tx(hist[i])
            x2 = tx(hist[i+1])
            y1 = H // 2 - 30 + i * 4
            y2 = H // 2 - 30 + (i+1) * 4
            pl = QGraphicsLineItem(x1, y1, x2, y2)
            alpha = int(80 + i * (175 / max(len(hist), 1)))
            c = QColor(ACCENT)
            c.setAlpha(min(alpha, 255))
            pl.setPen(QPen(c, 2))
            self.scene.addItem(pl)

        # Pending requests
        for r in data["requests"]:
            x = tx(r)
            dot = QGraphicsEllipseItem(x - 5, H // 2 - 5, 10, 10)
            dot.setBrush(QBrush(QColor(WARNING)))
            dot.setPen(QPen(Qt.PenStyle.NoPen))
            self.scene.addItem(dot)

        # Head
        hx = tx(data["head"])
        head = QGraphicsEllipseItem(hx - 8, H // 2 - 8, 16, 16)
        head.setBrush(QBrush(QColor(DANGER)))
        head.setPen(QPen(QColor("#fff"), 2))
        self.scene.addItem(head)
        ht = QGraphicsTextItem(str(data["head"]))
        ht.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
        ht.setDefaultTextColor(QColor(TEXT))
        ht.setPos(hx - 10, H // 2 - 28)
        self.scene.addItem(ht)


# ── Cloud View ────────────────────────────────
class CloudView(QWidget):
    def __init__(self, cloud: CloudSimulator, log: LogPanel):
        super().__init__()
        self.cloud = cloud
        self._build()
        cloud.update_signal.connect(self._on_update)
        cloud.log_signal.connect(log.append_log)

    def _build(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(16, 16, 16, 16)
        root.setSpacing(12)
        root.addWidget(SectionTitle("Cloud Resource Management"))

        ctrl = QHBoxLayout()
        btn_spawn = QPushButton("+ Spawn VM")
        btn_spawn.setObjectName("accent")
        btn_spawn.clicked.connect(self.cloud.spawn_vm)
        btn_migrate = QPushButton("⇄ Migrate VM")
        btn_migrate.clicked.connect(self.cloud.migrate_vm)
        btn_remove = QPushButton("✕ Remove VM")
        btn_remove.setObjectName("danger")
        btn_remove.clicked.connect(self.cloud.remove_vm)
        for b in [btn_spawn, btn_migrate, btn_remove]:
            ctrl.addWidget(b)
        ctrl.addStretch()
        self.lbl_vms = QLabel("VMs: 0")
        self.lbl_vms.setStyleSheet(f"color:{ACCENT}; font-weight:700;")
        ctrl.addWidget(self.lbl_vms)
        root.addLayout(ctrl)

        # Server bars
        self.server_frame = QFrame()
        self.server_frame.setFixedHeight(90)
        self.server_lay = QHBoxLayout(self.server_frame)
        self.server_lay.setSpacing(12)
        self.server_bars: list[tuple] = []
        for i in range(4):
            grp = QGroupBox(f"Server-{i+1}")
            glay = QVBoxLayout(grp)
            glay.setSpacing(4)
            cpu_bar = MiniBar("CPU", ACCENT)
            mem_bar = MiniBar("MEM", SUCCESS)
            glay.addWidget(cpu_bar)
            glay.addWidget(mem_bar)
            self.server_bars.append((cpu_bar, mem_bar))
            self.server_lay.addWidget(grp)
        root.addWidget(self.server_frame)

        self.scene = QGraphicsScene()
        self.scene.setBackgroundBrush(QBrush(QColor(SECONDARY)))
        self.gview = QGraphicsView(self.scene)
        self.gview.setMinimumHeight(220)
        root.addWidget(self.gview)

        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(["VM","CPU%","MEM%","Server","State"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setMaximumHeight(140)
        root.addWidget(self.table)

    def _on_update(self, data: dict):
        servers = data["servers"]
        vms     = data["vms"]
        self.lbl_vms.setText(f"VMs: {len(vms)}")

        for i, s in enumerate(servers):
            if i < len(self.server_bars):
                cpu_pct = int(s.cpu_used / s.cpu_cap * 100)
                mem_pct = int(s.mem_used / s.mem_cap * 100)
                self.server_bars[i][0].set_value(cpu_pct)
                self.server_bars[i][1].set_value(mem_pct)

        self._draw(servers, vms)

        self.table.setRowCount(len(vms))
        for i, vm in enumerate(vms):
            row = [vm.name, str(vm.cpu), str(vm.mem), f"Server-{vm.server_id+1}", vm.state]
            for j, txt in enumerate(row):
                item = QTableWidgetItem(txt)
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.table.setItem(i, j, item)

    def _draw(self, servers, vms):
        self.scene.clear()
        W = max(self.gview.width() - 20, 500)
        H = 200
        self.scene.setSceneRect(0, 0, W, H)
        n = len(servers)
        sw = (W - 40) // n

        for i, s in enumerate(servers):
            sx = 20 + i * sw
            color = SUCCESS if s.cpu_used < 70 else (WARNING if s.cpu_used < 90 else DANGER)
            r = QGraphicsRectItem(sx, 10, sw - 10, H - 20)
            r.setBrush(QBrush(QColor(PANEL)))
            r.setPen(QPen(QColor(color), 2))
            self.scene.addItem(r)
            lbl = QGraphicsTextItem(s.name)
            lbl.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
            lbl.setDefaultTextColor(QColor(TEXT))
            lbl.setPos(sx + 4, 12)
            self.scene.addItem(lbl)

            # VMs on this server
            svms = [v for v in vms if v.server_id == s.server_id]
            for j, vm in enumerate(svms[:6]):
                row = j // 3
                col = j % 3
                vx = sx + 4 + col * (sw - 14) // 3
                vy = 34 + row * 36
                vr = QGraphicsRectItem(vx, vy, (sw - 20) // 3, 28)
                vr.setBrush(QBrush(QColor(ACCENT)))
                vr.setPen(QPen(Qt.PenStyle.NoPen))
                self.scene.addItem(vr)
                vt = QGraphicsTextItem(vm.name)
                vt.setFont(QFont("Segoe UI", 7))
                vt.setDefaultTextColor(QColor("#000"))
                vt.setPos(vx + 2, vy + 6)
                self.scene.addItem(vt)


# ── Analytics View ────────────────────────────
class AnalyticsView(QWidget):
    def __init__(self, scheduler: CPUScheduler, mgr: MemoryManager, cloud: CloudSimulator):
        super().__init__()
        self.scheduler = scheduler
        self.mgr       = mgr
        self.cloud     = cloud
        self._cpu_hist: deque = deque([0]*40, maxlen=40)
        self._mem_hist: deque = deque([0]*40, maxlen=40)
        self._build()
        self._timer = QTimer()
        self._timer.timeout.connect(self._update)
        self._timer.start(1500)

    def _build(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(16, 16, 16, 16)
        root.setSpacing(14)
        root.addWidget(SectionTitle("Analytics & Performance"))

        self.canvas = AnalyticsCanvas(self._cpu_hist, self._mem_hist)
        self.canvas.setMinimumHeight(220)
        root.addWidget(self.canvas)

        self.report = QTextEdit()
        self.report.setReadOnly(True)
        root.addWidget(self.report)

    def _update(self):
        used = sum(b.size for b in self.mgr.blocks if not b.free)
        mem_pct = int(used / MemoryManager.TOTAL * 100)
        cpu_pct = random.randint(20, 80)
        self._cpu_hist.append(cpu_pct)
        self._mem_hist.append(mem_pct)
        self.canvas.update()

        sched = self.scheduler
        completed = len(sched.completed)
        avg_tat = sum(p.finish_time - p.arrival for p in sched.completed) / max(completed, 1)
        avg_wt  = sum(p.wait_time for p in sched.completed) / max(completed, 1)

        report = f"""<span style="color:{ACCENT}; font-size:14px; font-weight:700;">📊 Simulation Report</span><br><br>
<b style="color:{TEXT};">CPU Scheduling</b><br>
Algorithm: <span style="color:{ACCENT};">{sched.algorithm}</span><br>
Completed Processes: <span style="color:{SUCCESS};">{completed}</span><br>
Average Turnaround Time: <span style="color:{WARNING};">{avg_tat:.2f}</span><br>
Average Waiting Time: <span style="color:{WARNING};">{avg_wt:.2f}</span><br>
Throughput: <span style="color:{SUCCESS};">{completed/max(sched.clock,1):.3f} proc/tick</span><br><br>

<b style="color:{TEXT};">Memory Management</b><br>
Algorithm: <span style="color:{ACCENT};">{self.mgr.algorithm}</span><br>
Used: <span style="color:{ACCENT};">{used} MB</span> / {MemoryManager.TOTAL} MB<br>
Fragmentation: <span style="color:{WARNING if self.mgr.fragmentation()>30 else SUCCESS};">{self.mgr.fragmentation()}%</span><br>
Blocks: <span style="color:{TEXT};">{len(self.mgr.blocks)}</span><br><br>

<b style="color:{TEXT};">Cloud Infrastructure</b><br>
Active Servers: <span style="color:{SUCCESS};">{len(self.cloud.servers)}</span><br>
Active VMs: <span style="color:{ACCENT};">{len(self.cloud.vms)}</span><br>
Total Migrations: <span style="color:{WARNING};">{self.cloud.migrations}</span><br>
"""
        self.report.setHtml(report)


class AnalyticsCanvas(QWidget):
    def __init__(self, cpu_data, mem_data):
        super().__init__()
        self.cpu_data = cpu_data
        self.mem_data = mem_data

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()
        pad = 40
        inner_w = w - pad * 2
        inner_h = h - pad * 2

        p.fillRect(0, 0, w, h, QColor(SECONDARY))
        p.setPen(QPen(QColor(BORDER), 1))
        for i in range(5):
            y = pad + int(i * inner_h / 4)
            p.drawLine(pad, y, w - pad, y)
            p.setPen(QPen(QColor(MUTED)))
            p.setFont(QFont("Segoe UI", 8))
            p.drawText(4, y + 4, f"{100 - i*25}%")
            p.setPen(QPen(QColor(BORDER), 1))

        def draw_series(data, color, label):
            pts = list(data)
            if len(pts) < 2:
                return
            n = len(pts)
            path = QPainterPath()
            x0 = pad
            y0 = pad + inner_h - int(pts[0] / 100 * inner_h)
            path.moveTo(x0, y0)
            for i, v in enumerate(pts[1:], 1):
                x = pad + int(i / (n - 1) * inner_w)
                y = pad + inner_h - int(v / 100 * inner_h)
                path.lineTo(x, y)
            pen = QPen(QColor(color), 2)
            p.setPen(pen)
            p.drawPath(path)

        draw_series(self.cpu_data, ACCENT, "CPU")
        draw_series(self.mem_data, SUCCESS, "MEM")

        p.setFont(QFont("Segoe UI", 9))
        p.setPen(QPen(QColor(ACCENT)))
        p.drawText(pad, h - 6, "─── CPU %")
        p.setPen(QPen(QColor(SUCCESS)))
        p.drawText(pad + 80, h - 6, "─── MEM %")
        p.setPen(QPen(QColor(MUTED)))
        p.drawText(w // 2 - 60, 16, "Resource Utilization Over Time")


# ─────────────────────────────────────────────
#  MAIN WINDOW
# ─────────────────────────────────────────────
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Cloud OS Simulator — Professional Edition")
        self.resize(1440, 900)
        self.setMinimumSize(1100, 700)

        # Simulation engines
        self.scheduler = CPUScheduler()
        self.mem_mgr   = MemoryManager()
        self.pager     = PagingSimulator()
        self.disk      = DiskScheduler()
        self.cloud     = CloudSimulator()

        self.running   = False
        self.speed     = 1
        self._clock    = 0

        self._build_ui()
        self._setup_timer()
        self._apply_nav(0)

        # Seed initial data
        for _ in range(3):
            self.scheduler.add_process()
        self.mem_mgr.allocate(64)
        self.mem_mgr.allocate(128)
        for t in [30, 80, 120, 45, 170]:
            self.disk.add_request(t)
        for _ in range(3):
            self.cloud.spawn_vm()

    # ── Build UI ──────────────────────────────
    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        main_lay = QVBoxLayout(central)
        main_lay.setContentsMargins(0, 0, 0, 0)
        main_lay.setSpacing(0)

        # Top bar
        topbar = self._build_topbar()
        main_lay.addWidget(topbar)

        # Body
        body = QHBoxLayout()
        body.setContentsMargins(0, 0, 0, 0)
        body.setSpacing(0)

        sidebar = self._build_sidebar()
        body.addWidget(sidebar)

        # Stack
        content_and_log = QHBoxLayout()
        content_and_log.setContentsMargins(8, 8, 8, 8)
        content_and_log.setSpacing(8)

        self.log_panel = LogPanel()

        self.stack = QStackedWidget()
        content_and_log.addWidget(self.stack, 1)
        content_and_log.addWidget(self.log_panel)

        body_widget = QWidget()
        body_widget.setLayout(content_and_log)
        body_widget.setStyleSheet(f"background:{BG};")
        body.addWidget(body_widget, 1)

        body_container = QWidget()
        body_container.setLayout(body)
        main_lay.addWidget(body_container, 1)

        # Status bar
        statusbar = self._build_statusbar()
        main_lay.addWidget(statusbar)

        # Pages
        self.dash_view  = DashboardView()
        self.cpu_view   = CPUView(self.scheduler, self.log_panel)
        self.mem_view   = MemoryView(self.mem_mgr, self.log_panel)
        self.paging_view= PagingView(self.pager, self.log_panel)
        self.disk_view  = DiskView(self.disk, self.log_panel)
        self.cloud_view = CloudView(self.cloud, self.log_panel)
        self.analytics_view = AnalyticsView(self.scheduler, self.mem_mgr, self.cloud)

        for v in [self.dash_view, self.cpu_view, self.mem_view,
                  self.paging_view, self.disk_view, self.cloud_view, self.analytics_view]:
            scroll = QScrollArea()
            scroll.setWidget(v)
            scroll.setWidgetResizable(True)
            scroll.setStyleSheet(f"QScrollArea{{border:none; background:{BG};}}")
            self.stack.addWidget(scroll)

    def _build_topbar(self) -> QWidget:
        bar = QFrame()
        bar.setFixedHeight(52)
        bar.setStyleSheet(f"QFrame{{background:{SECONDARY}; border-bottom:1px solid {BORDER}; border-radius:0;}}")
        lay = QHBoxLayout(bar)
        lay.setContentsMargins(16, 0, 16, 0)
        lay.setSpacing(8)

        # Logo
        logo = QLabel("⚡ Cloud OS Simulator")
        logo.setStyleSheet(f"color:{ACCENT}; font-size:16px; font-weight:800; background:transparent;")
        lay.addWidget(logo)
        lay.addSpacing(20)

        # Control buttons
        self.btn_start  = QPushButton("▶ Start")
        self.btn_start.setObjectName("accent")
        self.btn_start.clicked.connect(self._start)
        self.btn_pause  = QPushButton("⏸ Pause")
        self.btn_pause.clicked.connect(self._pause)
        self.btn_resume = QPushButton("▷ Resume")
        self.btn_resume.clicked.connect(self._resume)
        self.btn_reset  = QPushButton("↺ Reset")
        self.btn_reset.setObjectName("danger")
        self.btn_reset.clicked.connect(self._reset)
        for b in [self.btn_start, self.btn_pause, self.btn_resume, self.btn_reset]:
            b.setFixedHeight(32)
            lay.addWidget(b)

        lay.addSpacing(16)

        # Speed
        lay.addWidget(QLabel("Speed:"))
        for spd, label in [(1, "×1"), (2, "×2"), (4, "×4")]:
            b = QPushButton(label)
            b.setFixedHeight(28)
            b.setFixedWidth(40)
            b.clicked.connect(lambda _, s=spd: self._set_speed(s))
            lay.addWidget(b)

        lay.addStretch()

        # Clock
        self.top_clock = QLabel("T = 0")
        self.top_clock.setStyleSheet(f"color:{ACCENT}; font-weight:700; font-size:14px; background:transparent;")
        lay.addWidget(self.top_clock)

        lay.addSpacing(12)
        now = datetime.now().strftime("%H:%M:%S")
        self.top_time = QLabel(now)
        self.top_time.setStyleSheet(f"color:{MUTED}; font-size:12px; background:transparent;")
        lay.addWidget(self.top_time)
        time_refresh = QTimer(self)
        time_refresh.timeout.connect(
            lambda: self.top_time.setText(datetime.now().strftime("%H:%M:%S"))
        )
        time_refresh.start(1000)

        return bar

    def _build_sidebar(self) -> QWidget:
        sidebar = QFrame()
        sidebar.setFixedWidth(200)
        sidebar.setStyleSheet(f"QFrame{{background:{SECONDARY}; border-right:1px solid {BORDER}; border-radius:0;}}")
        lay = QVBoxLayout(sidebar)
        lay.setContentsMargins(8, 16, 8, 16)
        lay.setSpacing(4)

        nav_items = [
            ("🏠", "Dashboard"),
            ("⚙️", "CPU Scheduling"),
            ("💾", "Memory"),
            ("📑", "Paging"),
            ("💿", "Disk Scheduling"),
            ("☁️", "Cloud Manager"),
            ("📊", "Analytics"),
        ]

        self.nav_buttons: list[QPushButton] = []
        for idx, (icon, label) in enumerate(nav_items):
            btn = QPushButton(f"  {icon}  {label}")
            btn.setCheckable(True)
            btn.setFixedHeight(40)
            btn.setStyleSheet(f"""
                QPushButton {{
                    text-align: left; background: transparent;
                    color: {MUTED}; border: none; border-radius: 6px;
                    padding: 0 8px; font-size: 13px;
                }}
                QPushButton:hover {{ background: {PANEL}; color: {TEXT}; }}
                QPushButton:checked {{
                    background: {PANEL}; color: {ACCENT};
                    border-left: 3px solid {ACCENT};
                    font-weight: 700;
                }}
            """)
            btn.clicked.connect(lambda _, i=idx: self._apply_nav(i))
            self.nav_buttons.append(btn)
            lay.addWidget(btn)

        lay.addStretch()

        # Info blurb
        info = QLabel("Educational OS\nSimulator v1.0")
        info.setStyleSheet(f"color:{MUTED}; font-size:10px; text-align:center; background:transparent;")
        info.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lay.addWidget(info)

        return sidebar

    def _build_statusbar(self) -> QWidget:
        bar = QFrame()
        bar.setFixedHeight(28)
        bar.setStyleSheet(f"QFrame{{background:{SECONDARY}; border-top:1px solid {BORDER}; border-radius:0;}}")
        lay = QHBoxLayout(bar)
        lay.setContentsMargins(16, 0, 16, 0)
        lay.setSpacing(20)

        self.status_sim  = QLabel("● Idle")
        self.status_sim.setStyleSheet(f"color:{MUTED}; font-size:11px; background:transparent;")
        self.status_proc = QLabel("Processes: 0")
        self.status_proc.setStyleSheet(f"color:{MUTED}; font-size:11px; background:transparent;")
        self.status_vms  = QLabel("VMs: 0")
        self.status_vms.setStyleSheet(f"color:{MUTED}; font-size:11px; background:transparent;")

        lay.addWidget(self.status_sim)
        lay.addWidget(self.status_proc)
        lay.addWidget(self.status_vms)
        lay.addStretch()
        lay.addWidget(QLabel("Python + PyQt6  |  Cloud OS Simulator").setParent(bar) or
                      (lambda l: (l.setStyleSheet(f"color:{MUTED}; font-size:11px; background:transparent;"), l)[1])(
                          QLabel("Python + PyQt6  |  Cloud OS Simulator")))
        lbl_right = QLabel("Python + PyQt6  |  Cloud OS Simulator")
        lbl_right.setStyleSheet(f"color:{MUTED}; font-size:11px; background:transparent;")
        lay.addWidget(lbl_right)

        return bar

    # ── Navigation ────────────────────────────
    def _apply_nav(self, idx: int):
        for i, btn in enumerate(self.nav_buttons):
            btn.setChecked(i == idx)
        self.stack.setCurrentIndex(idx)

    # ── Timer / Simulation control ────────────
    def _setup_timer(self):
        self.sim_timer = QTimer()
        self.sim_timer.timeout.connect(self._tick)

    def _tick(self):
        self._clock += 1
        self.top_clock.setText(f"T = {self._clock}")
        self.scheduler.step()
        self.status_proc.setText(f"Processes: {len(self.scheduler.processes)}")
        self.status_vms.setText(f"VMs: {len(self.cloud.vms)}")
        self.dash_view.card_vms.set_value(len(self.cloud.vms))
        self.dash_view.card_proc.set_value(len(self.scheduler.processes))
        self.dash_view.card_queue.set_value(len(self.scheduler.ready_queue))
        # Occasionally spawn cloud events
        if self._clock % 8 == 0:
            self.cloud.spawn_vm()
        if self._clock % 20 == 0:
            self.cloud.migrate_vm()
        if self._clock % 15 == 0 and self.disk.requests:
            self.disk.step()
        if self._clock % 5 == 0:
            self.pager.access(random.randint(0, 7))

    def _start(self):
        self.running = True
        interval = max(50, int(800 / self.speed))
        self.sim_timer.start(interval)
        self.status_sim.setText("● Running")
        self.status_sim.setStyleSheet(f"color:{SUCCESS}; font-size:11px; background:transparent;")
        self.log_panel.append_log(f"[{datetime.now().strftime('%H:%M:%S')}] Simulation started (speed ×{self.speed})")

    def _pause(self):
        self.sim_timer.stop()
        self.running = False
        self.status_sim.setText("⏸ Paused")
        self.status_sim.setStyleSheet(f"color:{WARNING}; font-size:11px; background:transparent;")
        self.log_panel.append_log(f"[{datetime.now().strftime('%H:%M:%S')}] Simulation paused")

    def _resume(self):
        if not self.running:
            self._start()

    def _reset(self):
        self.sim_timer.stop()
        self.running = False
        self._clock  = 0
        self.top_clock.setText("T = 0")
        self.scheduler.reset()
        self.mem_mgr.reset()
        self.pager.reset()
        self.disk.reset()
        self.cloud.reset()
        self.status_sim.setText("● Idle")
        self.status_sim.setStyleSheet(f"color:{MUTED}; font-size:11px; background:transparent;")
        self.log_panel.clear()
        self.log_panel.append_log(f"[{datetime.now().strftime('%H:%M:%S')}] Simulation reset")

    def _set_speed(self, s: int):
        self.speed = s
        if self.running:
            self.sim_timer.setInterval(max(50, int(800 / s)))
        self.log_panel.append_log(f"[{datetime.now().strftime('%H:%M:%S')}] Speed set to ×{s}")


# ─────────────────────────────────────────────
#  ENTRY POINT
# ─────────────────────────────────────────────
def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Cloud OS Simulator")
    app.setStyle("Fusion")

    # Dark palette baseline
    palette = QPalette()
    palette.setColor(QPalette.ColorRole.Window,          QColor(BG))
    palette.setColor(QPalette.ColorRole.WindowText,      QColor(TEXT))
    palette.setColor(QPalette.ColorRole.Base,            QColor(SECONDARY))
    palette.setColor(QPalette.ColorRole.AlternateBase,   QColor(PANEL))
    palette.setColor(QPalette.ColorRole.Text,            QColor(TEXT))
    palette.setColor(QPalette.ColorRole.Button,          QColor(PANEL))
    palette.setColor(QPalette.ColorRole.ButtonText,      QColor(TEXT))
    palette.setColor(QPalette.ColorRole.Highlight,       QColor(ACCENT))
    palette.setColor(QPalette.ColorRole.HighlightedText, QColor("#000"))
    app.setPalette(palette)
    app.setStyleSheet(STYLESHEET)

    win = MainWindow()
    win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()