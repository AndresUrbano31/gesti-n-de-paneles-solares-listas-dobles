"""
================================================================================
  SISTEMA DE GESTIÓN DE PANELES SOLARES — GRANJA FOTOVOLTAICA
  Solar Farm Panel Management System

  Caso de estudio: Gestión dinámica de paneles solares en una granja
  fotovoltaica mediante una Lista Doblemente Enlazada.

  Cada panel es un nodo de la lista doble. La estructura permite:
    - Insertar paneles nuevos en cualquier posición del circuito
    - Eliminar paneles dañados en O(1) sin detener el resto del circuito
    - Navegar hacia el panel anterior / siguiente para inspección
    - Detectar y aislar paneles con falla manteniendo la cadena activa

  Universidad Cooperativa de Colombia
  Docente: Jhonatan Andres Mideros Narvaez — Estructuras de Datos
  Semestre: Cuarto | Abril 07, 2026

  Tecnologías: Python 3.12 · Tkinter · OOP · Doubly Linked List
  Código:       English
  Interfaz:     Español
================================================================================
"""

# ==============================================================================
# IMPORTS
# ==============================================================================
import tkinter as tk
from tkinter import ttk, messagebox, font as tkfont
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Optional
import random
import math


# ==============================================================================
# DOMAIN LAYER ── Enums & Data Models
# ==============================================================================

class PanelStatus(Enum):
    """Operational status of a solar panel."""
    ACTIVE    = ("ACTIVO",    "#F0A500", "#3D2E00")
    DEGRADED  = ("DEGRADADO", "#E07B00", "#3D1E00")
    FAILED    = ("FALLA",     "#E03030", "#3D0000")
    ISOLATED  = ("AISLADO",   "#6B7280", "#1F2937")
    REPLACED  = ("REEMPLAZADO","#10B981", "#064E3B")

    def __init__(self, label: str, fg: str, bg: str):
        self.label = label
        self.fg    = fg
        self.bg    = bg


@dataclass
class SolarPanel:
    """
    Represents a single solar panel in the photovoltaic farm.
    Each panel is a node in the doubly linked list (circuit chain).
    """
    panel_id:        str
    model:           str
    capacity_wp:     float          # Watts peak
    efficiency_pct:  float          # 0.0 – 1.0
    temperature_c:   float          # Operating temperature
    current_output:  float          # Current power output (W)
    status:          PanelStatus
    install_date:    datetime       = field(default_factory=datetime.now)
    last_inspection: Optional[datetime] = None
    row:             int            = 0
    column:          int            = 0

    @property
    def output_pct(self) -> float:
        """Current output as percentage of peak capacity."""
        if self.capacity_wp == 0:
            return 0.0
        return (self.current_output / self.capacity_wp) * 100

    @property
    def health_score(self) -> int:
        """0-100 health score based on efficiency and status."""
        base = self.efficiency_pct * 100
        if self.status == PanelStatus.FAILED:
            return 0
        if self.status == PanelStatus.ISOLATED:
            return 0
        if self.status == PanelStatus.DEGRADED:
            return max(0, int(base * 0.6))
        return int(base)

    @property
    def display_id(self) -> str:
        return f"P-{self.panel_id}"


# ==============================================================================
# DATA STRUCTURE LAYER ── Doubly Linked List
# ==============================================================================

class PanelNode:
    """
    Node of the doubly linked list.
    Contains a SolarPanel and bidirectional pointers.
    """
    __slots__ = ("panel", "next", "prev")

    def __init__(self, panel: SolarPanel):
        self.panel: SolarPanel            = panel
        self.next:  Optional["PanelNode"] = None
        self.prev:  Optional["PanelNode"] = None


class SolarCircuit:
    """
    Doubly Linked List representing the solar panel circuit chain.

    Best practices applied (2026):
      ✓ Sentinel nodes — eliminate NULL-check edge cases
      ✓ Size counter — O(1) length query
      ✓ Symmetry invariant: node.next.prev is node (always)
      ✓ Pointer cleanup on deletion — prevent memory leaks
      ✓ Descriptive method names — clean code
      ✓ Single responsibility per method
    """

    def __init__(self):
        # Sentinel nodes — never hold real panel data
        self._head: PanelNode = PanelNode(None)   # type: ignore
        self._tail: PanelNode = PanelNode(None)   # type: ignore
        self._head.next = self._tail
        self._tail.prev = self._head
        self._size: int = 0
        self._current_node: Optional[PanelNode] = None

    # ── Private helpers ────────────────────────────────────────────────────────

    def _link_between(self, prev_node: PanelNode,
                      new_node: PanelNode,
                      next_node: PanelNode) -> None:
        """Insert new_node between prev_node and next_node. Updates 4 pointers."""
        prev_node.next = new_node
        new_node.prev  = prev_node
        new_node.next  = next_node
        next_node.prev = new_node

    def _unlink(self, node: PanelNode) -> None:
        """Remove node from chain and clear its pointers (prevent leaks)."""
        node.prev.next = node.next
        node.next.prev = node.prev
        node.next = None
        node.prev = None

    def _find_node(self, panel_id: str) -> Optional[PanelNode]:
        """Traverse list to find node by panel_id. O(n)."""
        current = self._head.next
        while current is not self._tail:
            if current.panel.panel_id == panel_id:
                return current
            current = current.next
        return None

    # ── Public API ─────────────────────────────────────────────────────────────

    def append(self, panel: SolarPanel) -> None:
        """Add panel at end of circuit chain. O(1)."""
        new_node = PanelNode(panel)
        self._link_between(self._tail.prev, new_node, self._tail)
        self._size += 1
        if self._current_node is None:
            self._current_node = new_node

    def prepend(self, panel: SolarPanel) -> None:
        """Add panel at beginning of circuit chain. O(1)."""
        new_node = PanelNode(panel)
        self._link_between(self._head, new_node, self._head.next)
        self._size += 1
        if self._current_node is None:
            self._current_node = new_node

    def insert_after(self, panel_id: str, new_panel: SolarPanel) -> bool:
        """Insert new_panel immediately after the panel with given id. O(n)."""
        target = self._find_node(panel_id)
        if target is None:
            return False
        new_node = PanelNode(new_panel)
        self._link_between(target, new_node, target.next)
        self._size += 1
        return True

    def remove(self, panel_id: str) -> Optional[SolarPanel]:
        """
        Remove panel from circuit without stopping adjacent panels. O(n).
        This is the key advantage of the doubly linked list:
        adjacent nodes reconnect instantly in O(1) once the node is found.
        """
        target = self._find_node(panel_id)
        if target is None:
            return None

        removed_panel = target.panel

        # If the current inspection pointer was on this node, advance it
        if self._current_node is target:
            next_real = target.next if target.next is not self._tail else None
            prev_real = target.prev if target.prev is not self._head else None
            self._current_node = next_real or prev_real

        self._unlink(target)
        self._size -= 1
        return removed_panel

    def navigate_next(self) -> Optional[SolarPanel]:
        """Move inspection cursor to next panel. O(1)."""
        if self._current_node is None:
            return None
        next_node = self._current_node.next
        if next_node is self._tail:
            return None
        self._current_node = next_node
        return self._current_node.panel

    def navigate_previous(self) -> Optional[SolarPanel]:
        """Move inspection cursor to previous panel. O(1)."""
        if self._current_node is None:
            return None
        prev_node = self._current_node.prev
        if prev_node is self._head:
            return None
        self._current_node = prev_node
        return self._current_node.panel

    def navigate_to(self, panel_id: str) -> Optional[SolarPanel]:
        """Move cursor to specific panel by id. O(n)."""
        target = self._find_node(panel_id)
        if target is None:
            return None
        self._current_node = target
        return target.panel

    def current_panel(self) -> Optional[SolarPanel]:
        """Return the panel currently under inspection cursor."""
        if self._current_node is None:
            return None
        return self._current_node.panel

    def to_list(self) -> list[SolarPanel]:
        """Return all panels in circuit order. O(n)."""
        panels  = []
        current = self._head.next
        while current is not self._tail:
            panels.append(current.panel)
            current = current.next
        return panels

    def total_output_kw(self) -> float:
        """Sum of all active panel outputs in kW. O(n)."""
        total   = 0.0
        current = self._head.next
        while current is not self._tail:
            if current.panel.status in (PanelStatus.ACTIVE, PanelStatus.DEGRADED):
                total += current.panel.current_output
            current = current.next
        return total / 1000

    def failed_count(self) -> int:
        count   = 0
        current = self._head.next
        while current is not self._tail:
            if current.panel.status == PanelStatus.FAILED:
                count += 1
            current = current.next
        return count

    def is_empty(self) -> bool:
        return self._size == 0

    @property
    def size(self) -> int:
        return self._size

    @property
    def current_panel_id(self) -> Optional[str]:
        if self._current_node is None:
            return None
        return self._current_node.panel.panel_id


# ==============================================================================
# SERVICE LAYER ── Business Logic
# ==============================================================================

class PanelFactory:
    """Responsible for creating SolarPanel instances with realistic data."""

    MODELS = [
        "SunPower Maxeon 6",
        "LG NeON R Prime",
        "Jinko Tiger Pro",
        "Canadian Solar HiKu7",
        "REC Alpha Pure",
        "Longi Hi-MO 6",
    ]

    @staticmethod
    def create(panel_id: str, row: int, col: int,
               status: PanelStatus = PanelStatus.ACTIVE) -> SolarPanel:
        capacity  = round(random.uniform(380, 500), 1)
        efficiency = round(random.uniform(0.78, 0.97), 3)

        if status == PanelStatus.FAILED:
            output = 0.0
            efficiency = round(random.uniform(0.10, 0.30), 3)
        elif status == PanelStatus.DEGRADED:
            output = round(capacity * efficiency * random.uniform(0.4, 0.65), 1)
            efficiency = round(random.uniform(0.50, 0.72), 3)
        elif status == PanelStatus.ISOLATED:
            output = 0.0
        else:
            output = round(capacity * efficiency * random.uniform(0.75, 0.95), 1)

        return SolarPanel(
            panel_id       = panel_id,
            model          = random.choice(PanelFactory.MODELS),
            capacity_wp    = capacity,
            efficiency_pct = efficiency,
            temperature_c  = round(random.uniform(28, 68), 1),
            current_output = output,
            status         = status,
            row            = row,
            column         = col,
        )

    @staticmethod
    def create_replacement(panel_id: str, row: int, col: int) -> SolarPanel:
        panel = PanelFactory.create(panel_id, row, col, PanelStatus.ACTIVE)
        panel.status = PanelStatus.REPLACED
        panel.efficiency_pct = round(random.uniform(0.92, 0.97), 3)
        panel.current_output = round(
            panel.capacity_wp * panel.efficiency_pct * 0.90, 1
        )
        return panel


class FarmService:
    """
    Orchestrates all operations on the solar farm.
    Separation of concerns: business logic stays here, not in the UI.
    """

    def __init__(self):
        self.circuit = SolarCircuit()
        self._id_counter = 0
        self._initialize_demo_farm()

    def _next_id(self) -> str:
        self._id_counter += 1
        return f"{self._id_counter:03d}"

    def _initialize_demo_farm(self) -> None:
        """Populate the circuit with a realistic initial set of panels."""
        statuses = (
            [PanelStatus.ACTIVE]   * 10 +
            [PanelStatus.DEGRADED] * 3  +
            [PanelStatus.FAILED]   * 2
        )
        random.shuffle(statuses)
        for i, status in enumerate(statuses):
            row = i // 5
            col = i  % 5
            panel = PanelFactory.create(self._next_id(), row, col, status)
            self.circuit.append(panel)

    # ── Operations ─────────────────────────────────────────────────────────────

    def add_panel(self, after_id: Optional[str] = None) -> SolarPanel:
        row   = self.circuit.size // 5
        col   = self.circuit.size  % 5
        panel = PanelFactory.create(self._next_id(), row, col)
        if after_id:
            self.circuit.insert_after(after_id, panel)
        else:
            self.circuit.append(panel)
        return panel

    def isolate_panel(self, panel_id: str) -> bool:
        """Isolate a failed panel from circuit without removing it."""
        node = self.circuit._find_node(panel_id)
        if node is None:
            return False
        node.panel.status = PanelStatus.ISOLATED
        node.panel.current_output = 0.0
        return True

    def replace_panel(self, panel_id: str) -> Optional[SolarPanel]:
        """Replace a failed/isolated panel with a new one in the same position."""
        target = self.circuit._find_node(panel_id)
        if target is None:
            return None
        old_panel  = target.panel
        new_panel  = PanelFactory.create_replacement(
            self._next_id(), old_panel.row, old_panel.column
        )
        # Insert new panel after target, then remove old one
        self.circuit.insert_after(panel_id, new_panel)
        self.circuit.remove(panel_id)
        return new_panel

    def simulate_tick(self) -> None:
        """Simulate one time step: fluctuate outputs, randomly degrade panels."""
        for panel in self.circuit.to_list():
            if panel.status == PanelStatus.ACTIVE:
                fluctuation = random.uniform(-0.05, 0.05)
                panel.current_output = round(
                    max(0, panel.current_output * (1 + fluctuation)), 1
                )
                panel.temperature_c = round(
                    panel.temperature_c + random.uniform(-0.5, 0.5), 1
                )
                # Random chance of degradation
                if random.random() < 0.01:
                    panel.status = PanelStatus.DEGRADED
                    panel.current_output *= 0.55
            elif panel.status == PanelStatus.DEGRADED:
                if random.random() < 0.03:
                    panel.status = PanelStatus.FAILED
                    panel.current_output = 0.0

    # ── Stats ──────────────────────────────────────────────────────────────────

    def stats(self) -> dict:
        panels     = self.circuit.to_list()
        total      = len(panels)
        active     = sum(1 for p in panels if p.status == PanelStatus.ACTIVE)
        degraded   = sum(1 for p in panels if p.status == PanelStatus.DEGRADED)
        failed     = sum(1 for p in panels if p.status == PanelStatus.FAILED)
        isolated   = sum(1 for p in panels if p.status == PanelStatus.ISOLATED)
        replaced   = sum(1 for p in panels if p.status == PanelStatus.REPLACED)
        output_kw  = self.circuit.total_output_kw()
        capacity_kw = sum(p.capacity_wp for p in panels) / 1000
        efficiency = (output_kw / capacity_kw * 100) if capacity_kw > 0 else 0

        return {
            "total":       total,
            "active":      active,
            "degraded":    degraded,
            "failed":      failed,
            "isolated":    isolated,
            "replaced":    replaced,
            "output_kw":   round(output_kw, 2),
            "capacity_kw": round(capacity_kw, 2),
            "efficiency":  round(efficiency, 1),
        }


# ==============================================================================
# UI LAYER ── Tkinter Frontend (Todo en Español)
# ==============================================================================

# ── Color palette ──────────────────────────────────────────────────────────────
C = {
    "bg_deep":    "#0A0C0F",
    "bg_panel":   "#111418",
    "bg_card":    "#161B22",
    "bg_hover":   "#1C2330",
    "border":     "#2D3748",
    "border_acc": "#F0A500",
    "amber":      "#F0A500",
    "amber_dim":  "#A06B00",
    "amber_glow": "#FFD166",
    "green":      "#10B981",
    "red":        "#EF4444",
    "orange":     "#F97316",
    "gray":       "#6B7280",
    "text_pri":   "#F9FAFB",
    "text_sec":   "#9CA3AF",
    "text_dim":   "#4B5563",
    "active":     "#F0A500",
    "degraded":   "#F97316",
    "failed":     "#EF4444",
    "isolated":   "#6B7280",
    "replaced":   "#10B981",
}


class StatusBadge(tk.Frame):
    """Compact colored status badge widget."""

    def __init__(self, parent, status: PanelStatus, **kwargs):
        super().__init__(parent, **kwargs)
        color = {
            PanelStatus.ACTIVE:    (C["amber"],   C["bg_deep"]),
            PanelStatus.DEGRADED:  (C["orange"],  C["bg_deep"]),
            PanelStatus.FAILED:    (C["red"],      C["bg_deep"]),
            PanelStatus.ISOLATED:  (C["gray"],     C["bg_deep"]),
            PanelStatus.REPLACED:  (C["green"],    C["bg_deep"]),
        }[status]
        self.config(bg=color[0], padx=6, pady=2)
        tk.Label(self, text=status.label, bg=color[0],
                 fg=color[1], font=("Courier", 8, "bold")).pack()


class PanelCard(tk.Frame):
    """Visual card representing one solar panel node in the circuit."""

    WIDTH  = 110
    HEIGHT = 80

    def __init__(self, parent, panel: SolarPanel,
                 is_current: bool, on_click, **kwargs):
        super().__init__(parent, **kwargs)
        self._panel     = panel
        self._on_click  = on_click
        self._is_current = is_current
        self._build()

    def _build(self):
        border_color = {
            PanelStatus.ACTIVE:   C["amber"],
            PanelStatus.DEGRADED: C["orange"],
            PanelStatus.FAILED:   C["red"],
            PanelStatus.ISOLATED: C["gray"],
            PanelStatus.REPLACED: C["green"],
        }[self._panel.status]

        bg = C["bg_hover"] if self._is_current else C["bg_card"]
        highlight = C["amber_glow"] if self._is_current else border_color

        self.config(
            bg=bg,
            highlightbackground=highlight,
            highlightthickness=2 if self._is_current else 1,
            cursor="hand2",
            width=self.WIDTH,
            height=self.HEIGHT,
        )
        self.pack_propagate(False)

        # Panel ID
        id_lbl = tk.Label(
            self, text=self._panel.display_id,
            bg=bg, fg=C["amber_glow"] if self._is_current else C["text_pri"],
            font=("Courier", 9, "bold")
        )
        id_lbl.pack(pady=(6, 0))

        # Status indicator dot
        dot_color = border_color
        dot = tk.Label(self, text="●", bg=bg, fg=dot_color, font=("Courier", 8))
        dot.pack()

        # Output
        out_text = f"{self._panel.current_output:.0f}W"
        out_lbl  = tk.Label(
            self, text=out_text,
            bg=bg, fg=C["text_sec"], font=("Courier", 8)
        )
        out_lbl.pack()

        # Efficiency bar (mini)
        bar_frame = tk.Frame(self, bg=bg)
        bar_frame.pack(pady=(2, 4), padx=8, fill="x")
        canvas = tk.Canvas(bar_frame, bg=C["bg_deep"], height=4,
                           highlightthickness=0, bd=0)
        canvas.pack(fill="x")
        canvas.after(50, lambda: self._draw_bar(canvas, border_color))

        # Click binding on all children
        for widget in [self, id_lbl, dot, out_lbl, bar_frame, canvas]:
            widget.bind("<Button-1>",
                        lambda e, pid=self._panel.panel_id: self._on_click(pid))

    def _draw_bar(self, canvas, color):
        w = canvas.winfo_width()
        if w < 2:
            canvas.after(50, lambda: self._draw_bar(canvas, color))
            return
        pct = self._panel.output_pct / 100
        canvas.create_rectangle(0, 0, w, 4, fill=C["bg_deep"], outline="")
        canvas.create_rectangle(0, 0, int(w * pct), 4,
                                 fill=color, outline="")


class DetailPanel(tk.Frame):
    """Right-side panel showing full details of the currently selected panel."""

    def __init__(self, parent, **kwargs):
        super().__init__(parent, bg=C["bg_card"],
                         highlightbackground=C["border"],
                         highlightthickness=1, **kwargs)
        self._panel: Optional[SolarPanel] = None
        self._build()

    def _build(self):
        # Header
        hdr = tk.Frame(self, bg=C["bg_panel"],
                       highlightbackground=C["border_acc"],
                       highlightthickness=1)
        hdr.pack(fill="x")
        tk.Label(hdr, text="PANEL SELECCIONADO",
                 bg=C["bg_panel"], fg=C["amber"],
                 font=("Courier", 10, "bold")).pack(pady=8)

        # Content frame
        self._content = tk.Frame(self, bg=C["bg_card"])
        self._content.pack(fill="both", expand=True, padx=16, pady=12)
        self._show_empty()

    def _show_empty(self):
        for w in self._content.winfo_children():
            w.destroy()
        tk.Label(self._content,
                 text="Selecciona un panel\nen el circuito",
                 bg=C["bg_card"], fg=C["text_dim"],
                 font=("Courier", 10)).pack(expand=True)

    def _row(self, label: str, value: str, val_color: str = None):
        frm = tk.Frame(self._content, bg=C["bg_card"])
        frm.pack(fill="x", pady=3)
        tk.Label(frm, text=label, bg=C["bg_card"],
                 fg=C["text_sec"], font=("Courier", 9),
                 width=18, anchor="w").pack(side="left")
        tk.Label(frm, text=value, bg=C["bg_card"],
                 fg=val_color or C["text_pri"],
                 font=("Courier", 9, "bold")).pack(side="left")

    def update_panel(self, panel: Optional[SolarPanel]):
        self._panel = panel
        for w in self._content.winfo_children():
            w.destroy()

        if panel is None:
            self._show_empty()
            return

        status_colors = {
            PanelStatus.ACTIVE:   C["amber"],
            PanelStatus.DEGRADED: C["orange"],
            PanelStatus.FAILED:   C["red"],
            PanelStatus.ISOLATED: C["gray"],
            PanelStatus.REPLACED: C["green"],
        }

        # Large ID display
        tk.Label(self._content, text=panel.display_id,
                 bg=C["bg_card"], fg=C["amber_glow"],
                 font=("Courier", 20, "bold")).pack(pady=(4, 2))

        # Status badge
        s_color = status_colors[panel.status]
        tk.Label(self._content, text=f"● {panel.status.label}",
                 bg=C["bg_card"], fg=s_color,
                 font=("Courier", 10, "bold")).pack(pady=(0, 10))

        # Separator
        tk.Frame(self._content, bg=C["border"], height=1).pack(fill="x", pady=4)

        # Fields
        self._row("Modelo:",        panel.model[:22])
        self._row("Posición:",      f"Fila {panel.row+1} · Col {panel.column+1}")
        self._row("Capacidad:",     f"{panel.capacity_wp:.1f} Wp")
        self._row("Producción:",    f"{panel.current_output:.1f} W",
                  C["amber"] if panel.current_output > 0 else C["red"])
        self._row("Eficiencia:",    f"{panel.efficiency_pct*100:.1f}%")
        self._row("Temperatura:",   f"{panel.temperature_c:.1f} °C",
                  C["red"] if panel.temperature_c > 60 else C["text_pri"])
        self._row("Salud:",         f"{panel.health_score}/100")

        # Health bar
        tk.Label(self._content, text="Salud del panel:",
                 bg=C["bg_card"], fg=C["text_sec"],
                 font=("Courier", 9)).pack(anchor="w", pady=(8, 2))
        bar_outer = tk.Frame(self._content, bg=C["bg_deep"], height=10)
        bar_outer.pack(fill="x")
        bar_outer.pack_propagate(False)
        bar_inner = tk.Frame(bar_outer, bg=s_color, height=10)
        bar_inner.place(relwidth=panel.health_score / 100, relheight=1)

        tk.Label(self._content,
                 text=f"Instalado: {panel.install_date.strftime('%d/%m/%Y %H:%M')}",
                 bg=C["bg_card"], fg=C["text_dim"],
                 font=("Courier", 8)).pack(anchor="w", pady=(10, 0))


class StatsBar(tk.Frame):
    """Top stats bar showing global farm metrics."""

    def __init__(self, parent, **kwargs):
        super().__init__(parent, bg=C["bg_panel"],
                         highlightbackground=C["border"],
                         highlightthickness=1, **kwargs)
        self._labels: dict[str, tk.Label] = {}
        self._build()

    def _stat(self, parent, key: str, label: str, value: str,
              fg: str = C["amber"]):
        frm = tk.Frame(parent, bg=C["bg_panel"])
        frm.pack(side="left", padx=18, pady=6)
        tk.Label(frm, text=label, bg=C["bg_panel"],
                 fg=C["text_sec"], font=("Courier", 8)).pack()
        lbl = tk.Label(frm, text=value, bg=C["bg_panel"],
                       fg=fg, font=("Courier", 13, "bold"))
        lbl.pack()
        self._labels[key] = lbl

    def _build(self):
        tk.Label(self, text="☀  GRANJA FOTOVOLTAICA — ESTADO GENERAL",
                 bg=C["bg_panel"], fg=C["amber"],
                 font=("Courier", 10, "bold")).pack(side="left", padx=16)

        self._stat(self, "output",    "PRODUCCIÓN ACTUAL",  "0.0 kW",  C["amber_glow"])
        self._stat(self, "capacity",  "CAPACIDAD TOTAL",    "0.0 kW",  C["text_sec"])
        self._stat(self, "eff",       "EFICIENCIA",         "0%",      C["green"])
        self._stat(self, "active",    "ACTIVOS",            "0",       C["amber"])
        self._stat(self, "degraded",  "DEGRADADOS",         "0",       C["orange"])
        self._stat(self, "failed",    "EN FALLA",           "0",       C["red"])
        self._stat(self, "total",     "TOTAL PANELES",      "0",       C["text_pri"])

    def refresh(self, stats: dict):
        self._labels["output"].config(   text=f"{stats['output_kw']} kW")
        self._labels["capacity"].config( text=f"{stats['capacity_kw']} kW")
        self._labels["eff"].config(      text=f"{stats['efficiency']}%")
        self._labels["active"].config(   text=str(stats["active"]))
        self._labels["degraded"].config( text=str(stats["degraded"]))
        self._labels["failed"].config(   text=str(stats["failed"]))
        self._labels["total"].config(    text=str(stats["total"]))


class CircuitView(tk.Frame):
    """Scrollable canvas showing all panels as linked nodes with connectors."""

    CARD_W   = PanelCard.WIDTH
    CARD_H   = PanelCard.HEIGHT
    GAP_X    = 20
    GAP_Y    = 20
    COLS     = 5
    PAD      = 24

    def __init__(self, parent, on_select, **kwargs):
        super().__init__(parent, bg=C["bg_deep"], **kwargs)
        self._on_select  = on_select
        self._cards: dict[str, PanelCard] = {}
        self._build()

    def _build(self):
        # Scroll canvas
        canvas_frame = tk.Frame(self, bg=C["bg_deep"])
        canvas_frame.pack(fill="both", expand=True)

        self._canvas = tk.Canvas(canvas_frame, bg=C["bg_deep"],
                                  highlightthickness=0)
        vbar = ttk.Scrollbar(canvas_frame, orient="vertical",
                              command=self._canvas.yview)
        self._canvas.configure(yscrollcommand=vbar.set)
        vbar.pack(side="right", fill="y")
        self._canvas.pack(side="left", fill="both", expand=True)

        self._inner = tk.Frame(self._canvas, bg=C["bg_deep"])
        self._canvas_window = self._canvas.create_window(
            (0, 0), window=self._inner, anchor="nw"
        )
        self._inner.bind("<Configure>", self._on_resize)
        self._canvas.bind("<Configure>", self._on_canvas_resize)

        # Mousewheel
        self._canvas.bind_all("<MouseWheel>",
                               lambda e: self._canvas.yview_scroll(
                                   -1 if e.delta > 0 else 1, "units"))

    def _on_resize(self, event):
        self._canvas.configure(scrollregion=self._canvas.bbox("all"))

    def _on_canvas_resize(self, event):
        self._canvas.itemconfig(self._canvas_window, width=event.width)

    def _draw_connector(self, parent: tk.Frame, is_last: bool):
        """Arrow connector between panel cards."""
        frm = tk.Frame(parent, bg=C["bg_deep"],
                        width=self.GAP_X, height=self.CARD_H)
        frm.pack_propagate(False)
        frm.pack(side="left")
        if not is_last:
            tk.Label(frm, text="→", bg=C["bg_deep"],
                     fg=C["amber_dim"], font=("Courier", 12)).place(
                         relx=0.5, rely=0.5, anchor="center")

    def refresh(self, panels: list[SolarPanel], current_id: Optional[str]):
        # Clear existing
        for w in self._inner.winfo_children():
            w.destroy()
        self._cards.clear()

        if not panels:
            tk.Label(self._inner,
                     text="No hay paneles en el circuito",
                     bg=C["bg_deep"], fg=C["text_dim"],
                     font=("Courier", 12)).pack(expand=True, pady=60)
            return

        # Title row
        tk.Label(self._inner,
                 text="CIRCUITO DE PANELES — LISTA DOBLEMENTE ENLAZADA",
                 bg=C["bg_deep"], fg=C["amber_dim"],
                 font=("Courier", 9)).pack(anchor="w", padx=self.PAD, pady=(12, 4))

        row_frame = None
        for i, panel in enumerate(panels):
            if i % self.COLS == 0:
                row_frame = tk.Frame(self._inner, bg=C["bg_deep"])
                row_frame.pack(anchor="w", padx=self.PAD,
                                pady=(0, self.GAP_Y))

            is_current = panel.panel_id == current_id
            card = PanelCard(
                row_frame, panel, is_current,
                on_click=self._on_select,
                bg=C["bg_card"]
            )
            card.pack(side="left", pady=4)
            self._cards[panel.panel_id] = card

            # Connector arrow (not after last in row or last overall)
            is_last_in_row  = (i % self.COLS == self.COLS - 1)
            is_last_overall = (i == len(panels) - 1)
            if not is_last_in_row and not is_last_overall:
                self._draw_connector(row_frame, False)

        # Legend
        legend = tk.Frame(self._inner, bg=C["bg_deep"])
        legend.pack(anchor="w", padx=self.PAD, pady=(4, 12))
        tk.Label(legend, text="Leyenda: ", bg=C["bg_deep"],
                 fg=C["text_dim"], font=("Courier", 8)).pack(side="left")
        for status, color in [
            ("ACTIVO", C["amber"]), ("DEGRADADO", C["orange"]),
            ("FALLA", C["red"]),    ("AISLADO", C["gray"]),
            ("REEMPLAZADO", C["green"])
        ]:
            tk.Label(legend, text=f"● {status}  ", bg=C["bg_deep"],
                     fg=color, font=("Courier", 8)).pack(side="left")


class LogView(tk.Frame):
    """Scrollable event log at the bottom."""

    def __init__(self, parent, **kwargs):
        super().__init__(parent, bg=C["bg_panel"],
                         highlightbackground=C["border"],
                         highlightthickness=1, **kwargs)
        self._build()

    def _build(self):
        hdr = tk.Frame(self, bg=C["bg_panel"])
        hdr.pack(fill="x")
        tk.Label(hdr, text="REGISTRO DE EVENTOS",
                 bg=C["bg_panel"], fg=C["amber"],
                 font=("Courier", 9, "bold")).pack(side="left", padx=12, pady=4)

        self._text = tk.Text(
            self, height=5, bg=C["bg_deep"],
            fg=C["text_sec"], font=("Courier", 8),
            insertbackground=C["amber"],
            selectbackground=C["border_acc"],
            relief="flat", bd=0, wrap="word",
            state="disabled"
        )
        sb = ttk.Scrollbar(self, command=self._text.yview)
        self._text.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        self._text.pack(fill="both", expand=True, padx=4, pady=4)

        self._text.tag_configure("ts",    foreground=C["text_dim"])
        self._text.tag_configure("ok",    foreground=C["green"])
        self._text.tag_configure("warn",  foreground=C["orange"])
        self._text.tag_configure("error", foreground=C["red"])
        self._text.tag_configure("info",  foreground=C["amber"])

    def log(self, message: str, level: str = "info"):
        ts  = datetime.now().strftime("%H:%M:%S")
        self._text.config(state="normal")
        self._text.insert("end", f"[{ts}] ", "ts")
        self._text.insert("end", f"{message}\n", level)
        self._text.see("end")
        self._text.config(state="disabled")


class ControlPanel(tk.Frame):
    """Left sidebar with action buttons."""

    def __init__(self, parent, callbacks: dict, **kwargs):
        super().__init__(parent, bg=C["bg_card"],
                         highlightbackground=C["border"],
                         highlightthickness=1, **kwargs)
        self._cb = callbacks
        self._build()

    def _btn(self, parent, text: str, cmd, fg=C["bg_deep"],
             bg=C["amber"], pady=6):
        btn = tk.Button(
            parent, text=text, command=cmd,
            bg=bg, fg=fg, activebackground=C["amber_glow"],
            activeforeground=C["bg_deep"],
            font=("Courier", 9, "bold"),
            relief="flat", cursor="hand2",
            pady=pady, padx=8
        )
        btn.pack(fill="x", pady=3, padx=12)
        return btn

    def _section(self, title: str):
        frm = tk.Frame(self, bg=C["bg_card"])
        frm.pack(fill="x", pady=(12, 2))
        tk.Label(frm, text=f"── {title} ──",
                 bg=C["bg_card"], fg=C["amber_dim"],
                 font=("Courier", 8, "bold")).pack(padx=12, anchor="w")
        return frm

    def _build(self):
        tk.Label(self, text="CONTROLES",
                 bg=C["bg_card"], fg=C["amber"],
                 font=("Courier", 11, "bold")).pack(pady=(16, 4))
        tk.Frame(self, bg=C["border"], height=1).pack(fill="x")

        # Navigation
        self._section("NAVEGACIÓN")
        self._btn(self, "◀  Panel Anterior", self._cb["nav_prev"],
                  bg=C["bg_hover"], fg=C["amber"])
        self._btn(self, "Panel Siguiente  ▶", self._cb["nav_next"],
                  bg=C["bg_hover"], fg=C["amber"])

        # Operations
        self._section("OPERACIONES")
        self._btn(self, "+ Agregar Panel",     self._cb["add_panel"])
        self._btn(self, "⚡ Aislar Panel",     self._cb["isolate"],
                  bg=C["gray"], fg=C["text_pri"])
        self._btn(self, "↺  Reemplazar Panel", self._cb["replace"],
                  bg=C["orange"], fg=C["bg_deep"])
        self._btn(self, "✕  Eliminar Panel",   self._cb["remove"],
                  bg=C["red"], fg=C["text_pri"])

        # Simulation
        self._section("SIMULACIÓN")
        self._btn(self, "▶  Simular Ciclo",   self._cb["simulate"],
                  bg=C["bg_hover"], fg=C["green"])

        # Info
        tk.Frame(self, bg=C["border"], height=1).pack(fill="x", pady=12)
        tk.Label(self, text="Lista Doblemente\nEnlazada",
                 bg=C["bg_card"], fg=C["text_dim"],
                 font=("Courier", 8)).pack()
        tk.Label(self, text="Prev ← Nodo → Next",
                 bg=C["bg_card"], fg=C["amber_dim"],
                 font=("Courier", 8)).pack(pady=2)


# ==============================================================================
# MAIN APPLICATION
# ==============================================================================

class SolarFarmApp:
    """
    Main application controller.
    Wires together service layer, data structure, and UI components.
    Follows separation of concerns: UI knows nothing about data structure internals.
    """

    APP_TITLE  = "Gestión de Granja Fotovoltaica — Lista Doblemente Enlazada"
    WIN_SIZE   = "1280x820"
    MIN_SIZE   = (1100, 700)

    def __init__(self):
        self._service = FarmService()
        self._root    = self._create_window()
        self._build_ui()
        self._refresh()
        self._log.log("Sistema iniciado. Granja fotovoltaica cargada con 15 paneles.", "ok")
        self._log.log(
            "Lista doblemente enlazada activa — navega con ◀ ▶ o haz clic en un panel.",
            "info"
        )

    # ── Window ─────────────────────────────────────────────────────────────────

    def _create_window(self) -> tk.Tk:
        root = tk.Tk()
        root.title(self.APP_TITLE)
        root.geometry(self.WIN_SIZE)
        root.minsize(*self.MIN_SIZE)
        root.configure(bg=C["bg_deep"])
        root.resizable(True, True)
        return root

    # ── UI Build ───────────────────────────────────────────────────────────────

    def _build_ui(self):
        # ── Stats bar (top) ──
        self._stats_bar = StatsBar(self._root)
        self._stats_bar.pack(fill="x", side="top")

        # ── Main body ──
        body = tk.Frame(self._root, bg=C["bg_deep"])
        body.pack(fill="both", expand=True)

        # Left: controls
        self._ctrl = ControlPanel(body, callbacks={
            "nav_prev":  self._nav_prev,
            "nav_next":  self._nav_next,
            "add_panel": self._add_panel,
            "isolate":   self._isolate_panel,
            "replace":   self._replace_panel,
            "remove":    self._remove_panel,
            "simulate":  self._simulate_tick,
        })
        self._ctrl.pack(side="left", fill="y", padx=(0, 0))

        # Center + right split
        center_right = tk.Frame(body, bg=C["bg_deep"])
        center_right.pack(side="left", fill="both", expand=True)

        # Center: circuit view
        self._circuit_view = CircuitView(center_right, on_select=self._select_panel)
        self._circuit_view.pack(side="left", fill="both", expand=True)

        # Right: detail panel
        self._detail = DetailPanel(center_right, width=220)
        self._detail.pack(side="right", fill="y", padx=(0, 0))

        # ── Log bar (bottom) ──
        self._log = LogView(self._root)
        self._log.pack(fill="x", side="bottom")

    # ── Actions ────────────────────────────────────────────────────────────────

    def _select_panel(self, panel_id: str):
        panel = self._service.circuit.navigate_to(panel_id)
        if panel:
            self._detail.update_panel(panel)
            self._circuit_view.refresh(
                self._service.circuit.to_list(),
                self._service.circuit.current_panel_id
            )
            self._log.log(f"Panel {panel.display_id} seleccionado — "
                          f"{panel.status.label} · {panel.current_output:.0f}W", "info")

    def _nav_prev(self):
        panel = self._service.circuit.navigate_previous()
        if panel is None:
            self._log.log("Ya estás en el primer panel del circuito.", "warn")
            return
        self._detail.update_panel(panel)
        self._circuit_view.refresh(
            self._service.circuit.to_list(),
            self._service.circuit.current_panel_id
        )
        self._log.log(f"← Navegando a panel anterior: {panel.display_id}", "info")

    def _nav_next(self):
        panel = self._service.circuit.navigate_next()
        if panel is None:
            self._log.log("Ya estás en el último panel del circuito.", "warn")
            return
        self._detail.update_panel(panel)
        self._circuit_view.refresh(
            self._service.circuit.to_list(),
            self._service.circuit.current_panel_id
        )
        self._log.log(f"→ Navegando a panel siguiente: {panel.display_id}", "info")

    def _add_panel(self):
        current_id = self._service.circuit.current_panel_id
        panel      = self._service.add_panel(after_id=current_id)
        self._refresh()
        self._log.log(
            f"Panel {panel.display_id} agregado al circuito "
            f"{'después de P-' + current_id if current_id else 'al final'}.",
            "ok"
        )

    def _isolate_panel(self):
        current = self._service.circuit.current_panel()
        if current is None:
            self._log.log("Selecciona un panel primero.", "warn")
            return
        if current.status == PanelStatus.ISOLATED:
            self._log.log(f"Panel {current.display_id} ya está aislado.", "warn")
            return
        self._service.isolate_panel(current.panel_id)
        self._refresh()
        self._log.log(
            f"Panel {current.display_id} AISLADO — circuito reconectado sin interrupciones.",
            "warn"
        )

    def _replace_panel(self):
        current = self._service.circuit.current_panel()
        if current is None:
            self._log.log("Selecciona un panel primero.", "warn")
            return
        new_panel = self._service.replace_panel(current.panel_id)
        if new_panel:
            self._refresh()
            self._log.log(
                f"Panel {current.display_id} REEMPLAZADO → nuevo panel "
                f"{new_panel.display_id} instalado. Eficiencia: "
                f"{new_panel.efficiency_pct*100:.1f}%",
                "ok"
            )

    def _remove_panel(self):
        current = self._service.circuit.current_panel()
        if current is None:
            self._log.log("Selecciona un panel primero.", "warn")
            return
        confirm = messagebox.askyesno(
            "Confirmar eliminación",
            f"¿Eliminar panel {current.display_id} del circuito?\n"
            "Los nodos adyacentes se reconectarán automáticamente (O(1))."
        )
        if not confirm:
            return
        self._service.circuit.remove(current.panel_id)
        self._detail.update_panel(self._service.circuit.current_panel())
        self._refresh()
        self._log.log(
            f"Panel {current.display_id} eliminado. "
            f"Punteros prev/next reconectados — lista intacta.",
            "error"
        )

    def _simulate_tick(self):
        self._service.simulate_tick()
        self._refresh()
        stats = self._service.stats()
        self._log.log(
            f"Ciclo simulado — Producción: {stats['output_kw']} kW · "
            f"Fallos: {stats['failed']} · Degradados: {stats['degraded']}",
            "info"
        )
        if stats["failed"] > 0:
            self._log.log(
                f"⚠ {stats['failed']} panel(es) en falla. "
                "Selecciona y usa 'Reemplazar Panel'.",
                "error"
            )

    # ── Refresh ────────────────────────────────────────────────────────────────

    def _refresh(self):
        panels     = self._service.circuit.to_list()
        current_id = self._service.circuit.current_panel_id
        stats      = self._service.stats()

        self._stats_bar.refresh(stats)
        self._circuit_view.refresh(panels, current_id)
        self._detail.update_panel(self._service.circuit.current_panel())

    # ── Run ────────────────────────────────────────────────────────────────────

    def run(self):
        self._root.mainloop()


# ==============================================================================
# ENTRY POINT
# ==============================================================================

if __name__ == "__main__":
    app = SolarFarmApp()
    app.run()
