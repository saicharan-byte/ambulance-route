"""
============================================================
  USER INTERFACE MODULE — Tkinter GUI
============================================================
  Interactive GUI with city map visualization,
  route display, hospital selection, and controls.
============================================================
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import math
import threading
import time

from city_graph import build_default_city, NODE_HOSPITAL, NODE_AMBULANCE, NODE_SIGNAL, NODE_EMERGENCY
from pathfinding import bfs, dfs, ucs, greedy_bfs, astar, runAllAlgorithms
from heuristics import combinedHeuristic, compareHeuristics
from traffic_manager import TrafficManager
from emergency_decision import EmergencyDecisionEngine, EMERGENCY_LABELS
from obstacle_handler import ObstacleHandler, OBSTACLE_ACCIDENT, OBSTACLE_ROADBLOCK, OBSTACLE_FLOOD
from hospital_selector import HospitalSelector
from performance import PerformanceEvaluator
from csp_solver import CSPSolver, LocalSearchCSP, SATConstraintChecker, EmergencyCall, HospitalOption, createSampleEmergencies
from hmm_reasoning import HMMReasoningEngine, STATE_LABELS as HMM_STATE_LABELS
from map_manager import MapManager
from peas import PEAS_DEFINITION, AGENT_TYPE, ENVIRONMENT_PROPERTIES
from adversarial_search import RoutingGameState, MinimaxSolver, AlphaBetaSolver, ExpectimaxSolver, MultiAgentSolver, evaluateState
from bayesian_network import BayesRuleEngine, BayesianNetwork


# ============================================================
#  Color Palette  —  Healthcare Dashboard Theme
# ============================================================
BG_MAIN       = "#F8FAFC"          # Main background — light gray
BG_SIDEBAR    = "#0F172A"          # Sidebar — dark navy
BG_CARD       = "#FFFFFF"          # Cards — white
FG_TEXT        = "#1E293B"         # Primary text
FG_SECONDARY   = "#64748B"        # Secondary text
FG_SIDEBAR     = "#E2E8F0"        # Sidebar text — light
FG_SIDEBAR_DIM = "#94A3B8"        # Sidebar muted text
ACCENT_BLUE    = "#2563EB"         # Primary accent — blue
ACCENT_GREEN   = "#10B981"         # Ambulance / find route
ACCENT_RED     = "#EF4444"         # Hospitals / danger
ACCENT_ORANGE  = "#F97316"         # Traffic / obstacles
ACCENT_PURPLE  = "#8B5CF6"         # Compare
ACCENT_GOLD    = "#F59E0B"         # Best route / animate
ACCENT_CYAN    = "#06B6D4"         # Alternative route
ACCENT_SKY     = "#0EA5E9"         # Apply traffic
ACCENT_INDIGO  = "#6366F1"         # CSP dispatch
ACCENT_TEAL    = "#14B8A6"         # HMM bottleneck
ACCENT_SLATE   = "#64748B"         # Reset
BLOCKED_RED    = "#B91C1C"         # Blocked roads

NODE_COLORS = {
    "Hospital":      "#EF4444",
    "Ambulance":     "#10B981",
    "TrafficSignal": "#F59E0B",
    "EmergencyZone": "#F97316",
    "Intersection":  "#2563EB",
    "RestrictedZone":"#EA580C",
    "NoEntryZone":   "#B91C1C",
}

TRAFFIC_COLORS = {
    1: "#10B981",   # Low — green
    2: "#34D399",   # Medium — light green
    3: "#F59E0B",   # Moderate — yellow
    4: "#F97316",   # Heavy — orange
    5: "#EF4444",   # Severe — red
}


class AmbulanceRoutingGUI:
    """Main GUI application for the Intelligent Ambulance Routing System."""

    def __init__(self):
        # ---- Map Manager ----
        self.map_manager = MapManager()

        # ---- Data (loaded from map manager) ----
        current_md = self.map_manager.currentMap()
        self.graph = current_md.restore() if current_md else build_default_city()

        self.traffic_manager    = TrafficManager(self.graph)
        self.emergency_engine   = EmergencyDecisionEngine()
        self.obstacle_handler   = ObstacleHandler(self.graph)
        self.hospital_selector  = HospitalSelector(self.graph, self.traffic_manager)
        self.evaluator          = PerformanceEvaluator(self.graph)
        self.csp_solver         = CSPSolver(self.graph, self.traffic_manager)
        self.hmm_engine         = HMMReasoningEngine()

        self.current_path       = []
        self.current_algo       = "A*"
        self.ambulance_pos      = "A"
        self.animation_running  = False

        # ---- Window ----
        self.root = tk.Tk()
        self.root.title("Intelligent Ambulance Routing System")
        self.root.geometry("1360x800")
        self.root.configure(bg=BG_MAIN)
        self.root.resizable(True, True)

        # Configure ttk styles for modern look
        self.style = ttk.Style()
        self.style.theme_use('clam')
        self.style.configure('TCombobox', fieldbackground='#FFFFFF', background='#E2E8F0',
                             foreground=FG_TEXT, padding=5)
        self.style.configure('Sidebar.TCombobox', fieldbackground='#1E293B',
                             background='#334155', foreground='#E2E8F0', padding=5)
        self.style.map('Sidebar.TCombobox', fieldbackground=[('readonly','#1E293B')],
                       foreground=[('readonly','#E2E8F0')])

        self._build_ui()
        # Map will be drawn after window renders via root.after in run()

    # ====================================================
    #  UI CONSTRUCTION
    # ====================================================
    def _build_ui(self):
        # Main layout: left panel (controls) + center (map) + right (output)
        self.root.columnconfigure(1, weight=1)
        self.root.rowconfigure(0, weight=1)

        # ---------- LEFT PANEL (Dark Navy Sidebar with Scroll) ----------
        left_outer = tk.Frame(self.root, bg=BG_SIDEBAR, width=270)
        left_outer.grid(row=0, column=0, sticky="ns", padx=0, pady=0)
        left_outer.grid_propagate(False)

        # Scrollable canvas inside the sidebar
        sidebar_canvas = tk.Canvas(left_outer, bg=BG_SIDEBAR, highlightthickness=0,
                                   width=270, borderwidth=0)
        sidebar_canvas.pack(side="left", fill="both", expand=True)

        left = tk.Frame(sidebar_canvas, bg=BG_SIDEBAR, width=270)
        sidebar_window = sidebar_canvas.create_window((0, 0), window=left, anchor="nw",
                                                       width=270)

        def _on_sidebar_configure(event):
            sidebar_canvas.configure(scrollregion=sidebar_canvas.bbox("all"))

        left.bind("<Configure>", _on_sidebar_configure)

        # Mousewheel scrolling for the sidebar
        def _on_mousewheel(event):
            sidebar_canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

        def _bind_mousewheel(event):
            sidebar_canvas.bind_all("<MouseWheel>", _on_mousewheel)

        def _unbind_mousewheel(event):
            sidebar_canvas.unbind_all("<MouseWheel>")

        sidebar_canvas.bind("<Enter>", _bind_mousewheel)
        sidebar_canvas.bind("<Leave>", _unbind_mousewheel)

        # Title bar
        title_frame = tk.Frame(left, bg="#1E293B", height=60, width=270)
        title_frame.pack(fill="x", padx=0, pady=0)
        title_frame.pack_propagate(False)
        tk.Label(title_frame, text="🚑", font=("Segoe UI", 18),
                 bg="#1E293B", fg="#FFFFFF").pack(side="left", padx=(15,5), pady=10)
        tk.Label(title_frame, text="Ambulance Router", font=("Segoe UI", 13, "bold"),
                 bg="#1E293B", fg="#FFFFFF").pack(side="left", pady=10)
        tk.Frame(left, bg="#334155", height=1).pack(fill="x")

        # --- Ambulance location ---
        self._section_label(left, "Ambulance Location")
        self.amb_var = tk.StringVar(value="A")
        node_ids = sorted(self.graph.nodes.keys())
        amb_frame = tk.Frame(left, bg=BG_SIDEBAR)
        amb_frame.pack(fill="x", padx=15)
        self.amb_combo = ttk.Combobox(amb_frame, textvariable=self.amb_var,
                                       values=node_ids, width=20, state="readonly")
        self.amb_combo.pack(pady=2)
        self.amb_combo.bind("<<ComboboxSelected>>", lambda e: self._draw_map())

        # --- Patient condition ---
        self._section_label(left, "Patient Condition")
        self.condition_var = tk.StringVar(value="Cardiac arrest")
        conditions = ["Cardiac arrest", "Severe trauma", "Stroke",
                       "Broken leg with bleeding", "Chest pain",
                       "High fever", "Mild headache", "Minor cut"]
        cond_combo = ttk.Combobox(left, textvariable=self.condition_var,
                                   values=conditions, width=25, style='Sidebar.TCombobox')
        cond_combo.pack(padx=15, pady=4)

        # --- Algorithm selection ---
        self._section_label(left, "Algorithm")
        self.algo_var = tk.StringVar(value="A*")
        algos = ["BFS", "DFS", "UCS", "Greedy BFS", "A*"]
        algo_frame = tk.Frame(left, bg=BG_SIDEBAR)
        algo_frame.pack(fill="x", padx=15)
        for a in algos:
            tk.Radiobutton(algo_frame, text=a, variable=self.algo_var, value=a,
                           bg=BG_SIDEBAR, fg=FG_SIDEBAR, selectcolor="#1E293B",
                           activebackground=BG_SIDEBAR, activeforeground=ACCENT_GOLD,
                           font=("Segoe UI", 9), indicatoron=True).pack(anchor="w")

        # --- Traffic scenario ---
        self._section_label(left, "Traffic Scenario")
        self.traffic_var = tk.StringVar(value="low")
        traffics = ["low", "medium", "heavy", "peak_hour", "night", "rain", "accident"]
        ttk.Combobox(left, textvariable=self.traffic_var, style='Sidebar.TCombobox',
                     values=traffics, width=25, state="readonly").pack(padx=15, pady=4)

        # --- Buttons ---
        btn_frame = tk.Frame(left, bg=BG_SIDEBAR)
        btn_frame.pack(fill="x", padx=12, pady=8)

        self._make_button(btn_frame, "🔍 Find Best Route", self._on_find_route, ACCENT_GREEN)
        self._make_button(btn_frame, "📊 Compare Algorithms", self._on_compare, ACCENT_PURPLE)
        self._make_button(btn_frame, "🚧 Add Obstacle", self._on_add_obstacle, ACCENT_ORANGE)
        self._make_button(btn_frame, "🔄 Apply Traffic", self._on_apply_traffic, ACCENT_SKY)
        self._make_button(btn_frame, "🏥 Rank Hospitals", self._on_rank_hospitals, ACCENT_RED)
        self._make_button(btn_frame, "▶ Animate Route", self._on_animate, ACCENT_GOLD)
        self._make_button(btn_frame, "🧩 CSP Dispatch", self._on_csp_dispatch, ACCENT_INDIGO)
        self._make_button(btn_frame, "📋 Local Search CSP", self._on_local_search_csp, "#7C3AED")
        self._make_button(btn_frame, "🔬 HMM Bottleneck", self._on_hmm_diagnosis, ACCENT_TEAL)
        self._make_button(btn_frame, "🎯 Bayes / BayesNet", self._on_bayes_diagnosis, "#0D9488")
        self._make_button(btn_frame, "⚔ Adversarial Search", self._on_adversarial, "#DC2626")
        self._make_button(btn_frame, "📄 Show PEAS", self._on_show_peas, "#4B5563")
        self._make_button(btn_frame, "🧹 Reset Map", self._on_reset, ACCENT_SLATE)

        # --- Legend ---
        self._section_label(left, "Legend")
        legend_data = [
            (ACCENT_GREEN,  "Ambulance"),
            (ACCENT_RED,    "Hospital"),
            (ACCENT_GOLD,   "Traffic Signal"),
            (ACCENT_ORANGE, "Emergency Zone"),
            (ACCENT_BLUE,   "Intersection"),
        ]
        for color, label in legend_data:
            row = tk.Frame(left, bg=BG_SIDEBAR)
            row.pack(anchor="w", padx=20, pady=1)
            dot = tk.Canvas(row, width=14, height=14, bg=BG_SIDEBAR,
                            highlightthickness=0, borderwidth=0)
            dot.pack(side="left", padx=(0, 6))
            dot.create_oval(2, 2, 12, 12, fill=color, outline=color)
            tk.Label(row, text=label, font=("Segoe UI", 9),
                     bg=BG_SIDEBAR, fg=FG_SIDEBAR_DIM).pack(side="left")

        # --- Map Controls (below legend) ---
        self._section_label(left, "Map Controls")
        self.map_label_var = tk.StringVar(value=self.map_manager.currentLabel())
        map_ctrl_frame = tk.Frame(left, bg=BG_SIDEBAR)
        map_ctrl_frame.pack(fill="x", padx=12, pady=(2, 10))

        # Navigation row: ◀  ▶
        nav_row = tk.Frame(map_ctrl_frame, bg=BG_SIDEBAR)
        nav_row.pack(fill="x", pady=(0, 4))

        self.btn_prev = tk.Button(nav_row, text=" ◀ ", command=self._on_prev_map,
                                  font=("Segoe UI", 9, "bold"), relief="flat",
                                  bg="#334155", fg="#E2E8F0", activebackground="#475569",
                                  cursor="hand2", padx=6, pady=3, state="disabled",
                                  borderwidth=0, highlightthickness=0)
        self.btn_prev.pack(side="left", padx=(0, 4))

        self.btn_next = tk.Button(nav_row, text=" ▶ ", command=self._on_next_map,
                                  font=("Segoe UI", 9, "bold"), relief="flat",
                                  bg="#334155", fg="#E2E8F0", activebackground="#475569",
                                  cursor="hand2", padx=6, pady=3, state="disabled",
                                  borderwidth=0, highlightthickness=0)
        self.btn_next.pack(side="left", padx=(0, 8))

        self.map_label_sidebar = tk.Label(nav_row, textvariable=self.map_label_var,
                                          font=("Segoe UI", 8), bg=BG_SIDEBAR,
                                          fg=FG_SIDEBAR_DIM, anchor="w")
        self.map_label_sidebar.pack(side="left", fill="x", expand=True)

        # Action row: Generate  |  Save
        act_row = tk.Frame(map_ctrl_frame, bg=BG_SIDEBAR)
        act_row.pack(fill="x")

        tk.Button(act_row, text="🗺 Generate Map", command=self._on_generate_map,
                  font=("Segoe UI", 9, "bold"), relief="flat",
                  bg=ACCENT_BLUE, fg="#FFFFFF", activebackground="#3B82F6",
                  cursor="hand2", padx=8, pady=4,
                  borderwidth=0, highlightthickness=0).pack(side="left", fill="x", expand=True, padx=(0, 3))

        tk.Button(act_row, text="💾 Save Map", command=self._on_save_map,
                  font=("Segoe UI", 9, "bold"), relief="flat",
                  bg=ACCENT_TEAL, fg="#FFFFFF", activebackground="#2DD4BF",
                  cursor="hand2", padx=8, pady=4,
                  borderwidth=0, highlightthickness=0).pack(side="left", fill="x", expand=True, padx=(3, 0))

        self._update_map_controls()

        # ---------- CENTER: MAP CANVAS ----------
        map_container = tk.Frame(self.root, bg=BG_MAIN)
        map_container.grid(row=0, column=1, sticky="nsew", padx=8, pady=8)
        map_container.columnconfigure(0, weight=1)
        map_container.rowconfigure(1, weight=1)

        # Map header
        map_header = tk.Frame(map_container, bg=BG_CARD, height=40)
        map_header.grid(row=0, column=0, sticky="ew", pady=(0,4))
        map_header.grid_propagate(False)
        tk.Label(map_header, text="🗺️  City Map — Route Visualization",
                 font=("Segoe UI", 11, "bold"), bg=BG_CARD, fg=FG_TEXT).pack(
                 side="left", padx=12, pady=8)
        # map_label_var already initialized in sidebar section
        tk.Label(map_header, textvariable=self.map_label_var,
                 font=("Segoe UI", 9), bg=BG_CARD, fg=FG_SECONDARY).pack(
                 side="right", padx=12, pady=8)

        self.canvas = tk.Canvas(map_container, bg="#FFFFFF", highlightthickness=1,
                                highlightbackground="#E2E8F0")
        self.canvas.grid(row=1, column=0, sticky="nsew")

        # Redraw map when canvas is resized
        self._resize_after_id = None
        def _on_canvas_resize(event):
            if self._resize_after_id:
                self.root.after_cancel(self._resize_after_id)
            self._resize_after_id = self.root.after(150, lambda: self._draw_map(self.current_path or None))
        self.canvas.bind("<Configure>", _on_canvas_resize)



        # ---------- RIGHT PANEL: OUTPUT ----------
        right = tk.Frame(self.root, bg=BG_CARD, width=330)
        right.grid(row=0, column=2, sticky="ns", padx=(0,8), pady=8)
        right.grid_propagate(False)

        # Output header
        out_header = tk.Frame(right, bg=BG_CARD, height=40)
        out_header.pack(fill="x")
        out_header.pack_propagate(False)
        tk.Label(out_header, text="📋 Output Console", font=("Segoe UI", 11, "bold"),
                 bg=BG_CARD, fg=FG_TEXT).pack(side="left", padx=12, pady=8)

        self.output_text = scrolledtext.ScrolledText(
            right, wrap=tk.WORD, font=("Consolas", 9),
            bg="#F8FAFC", fg=FG_TEXT, insertbackground=FG_TEXT,
            relief="flat", borderwidth=0,
            width=38, height=40
        )
        self.output_text.pack(fill="both", expand=True, padx=8, pady=(0,8))

        # Info bar at bottom
        self.info_var = tk.StringVar(value="Ready. Select ambulance location and find a route.")
        info_bar = tk.Label(self.root, textvariable=self.info_var,
                            font=("Segoe UI", 10), bg="#0F172A", fg="#10B981",
                            anchor="w", padx=15, pady=6)
        info_bar.grid(row=1, column=0, columnspan=3, sticky="ew")

    def _section_label(self, parent, text):
        tk.Label(parent, text=text, font=("Segoe UI", 9, "bold"),
                 bg=BG_SIDEBAR, fg=FG_SIDEBAR_DIM).pack(anchor="w", padx=15, pady=(10,3))

    def _make_button(self, parent, text, command, color):
        btn = tk.Button(parent, text=text, command=command,
                        font=("Segoe UI", 9, "bold"),
                        bg=color, fg="#FFFFFF", activebackground=color,
                        activeforeground="#FFFFFF",
                        relief="flat", cursor="hand2", padx=8, pady=5,
                        borderwidth=0, highlightthickness=0)
        btn.pack(fill="x", pady=2)
        # Hover: lighten on enter
        def on_enter(e, b=btn, c=color):
            try:
                r, g, b_ = b.winfo_rgb(c)
                r = min(65535, r + 8000); g = min(65535, g + 8000); b_ = min(65535, b_ + 8000)
                lighter = f"#{r>>8:02x}{g>>8:02x}{b_>>8:02x}"
                b.configure(bg=lighter)
            except: pass
        def on_leave(e, b=btn, c=color):
            b.configure(bg=c)
        btn.bind("<Enter>", on_enter)
        btn.bind("<Leave>", on_leave)

    # ====================================================
    #  MAP DRAWING
    # ====================================================
    def _draw_map(self, highlight_path=None):
        self.canvas.delete("all")
        w = self.canvas.winfo_width()
        h = self.canvas.winfo_height()
        # Canvas returns 1 before it's rendered; use safe defaults
        if w <= 1:
            w = 800
        if h <= 1:
            h = 600

        # Scale coordinates to canvas
        xs = [n.x for n in self.graph.nodes.values()]
        ys = [n.y for n in self.graph.nodes.values()]
        if not xs:
            return
        min_x, max_x = min(xs), max(xs)
        min_y, max_y = min(ys), max(ys)
        range_x = max_x - min_x or 1
        range_y = max_y - min_y or 1
        margin = 50

        def tx(x):
            return margin + (x - min_x) / range_x * (w - 2 * margin)
        def ty(y):
            return margin + (y - min_y) / range_y * (h - 2 * margin)

        path_edges = set()
        if highlight_path:
            for i in range(len(highlight_path) - 1):
                path_edges.add((highlight_path[i], highlight_path[i+1]))
                path_edges.add((highlight_path[i+1], highlight_path[i]))

        # Draw edges
        seen = set()
        for src_id, edges in self.graph.adj.items():
            for edge in edges:
                key = (min(src_id, edge.destination), max(src_id, edge.destination))
                if key in seen:
                    continue
                seen.add(key)

                s = self.graph.nodes.get(src_id)
                d = self.graph.nodes.get(edge.destination)
                if not s or not d:
                    continue

                x1, y1 = tx(s.x), ty(s.y)
                x2, y2 = tx(d.x), ty(d.y)

                if not edge.available:
                    color = BLOCKED_RED
                    width = 2
                    dash = (4, 4)
                elif (src_id, edge.destination) in path_edges:
                    color = ACCENT_GOLD
                    width = 5
                    dash = ()
                else:
                    color = TRAFFIC_COLORS.get(edge.traffic_level, "#94A3B8")
                    width = 2
                    dash = ()

                self.canvas.create_line(x1, y1, x2, y2, fill=color,
                                         width=width, dash=dash)

                # Weight label
                mx, my = (x1+x2)/2, (y1+y2)/2
                self.canvas.create_text(mx, my-8, text=f"{edge.weight:.1f}",
                                         fill="#94A3B8", font=("Segoe UI", 7))

        # Draw nodes (ambulance & hospitals drawn larger with glow)
        selected_amb = self.amb_var.get()
        for nid, node in self.graph.nodes.items():
            cx, cy = tx(node.x), ty(node.y)

            is_ambulance = (nid == selected_amb)
            is_hospital  = (node.node_type == "Hospital")
            is_key       = is_ambulance or is_hospital

            if is_ambulance:
                color = NODE_COLORS.get("Ambulance", ACCENT_GREEN)
                r = 20
            elif is_hospital:
                color = NODE_COLORS.get("Hospital", ACCENT_RED)
                r = 18
            else:
                color = NODE_COLORS.get(node.node_type, ACCENT_BLUE)
                r = 8

            # Outer glow ring for ambulance & hospitals
            if is_key:
                glow_color = ACCENT_GREEN if is_ambulance else ACCENT_RED
                self.canvas.create_oval(cx-r-8, cy-r-8, cx+r+8, cy+r+8,
                                         fill="", outline=glow_color, width=2, dash=(4, 2))
                self.canvas.create_oval(cx-r-4, cy-r-4, cx+r+4, cy+r+4,
                                         fill="", outline=glow_color, width=1)

            # Glow for path nodes
            if highlight_path and nid in highlight_path:
                self.canvas.create_oval(cx-r-5, cy-r-5, cx+r+5, cy+r+5,
                                         fill="", outline=ACCENT_GOLD, width=3)

            # Node circle
            outline_color = "#0F172A" if is_key else "#CBD5E1"
            outline_w = 3 if is_key else 1
            self.canvas.create_oval(cx-r, cy-r, cx+r, cy+r,
                                     fill=color, outline=outline_color, width=outline_w)

            # Icon text inside key nodes
            if is_ambulance:
                self.canvas.create_text(cx, cy, text="🚑", font=("Segoe UI", 11))
            elif is_hospital:
                self.canvas.create_text(cx, cy, text="🏥", font=("Segoe UI", 10))

            # Label — show name for ambulance & hospitals, ID for others
            if is_ambulance:
                label = f"{nid} - AMBULANCE"
                offset = r + 14
                self.canvas.create_text(cx, cy + offset, text=label,
                                         fill="#059669", font=("Segoe UI", 9, "bold"))
            elif is_hospital:
                label = f"{nid} - {node.name}"
                offset = r + 14
                self.canvas.create_text(cx, cy + offset, text=label,
                                         fill="#DC2626", font=("Segoe UI", 9, "bold"))
            else:
                offset = r + 10
                self.canvas.create_text(cx, cy + offset, text=nid,
                                         fill=FG_SECONDARY, font=("Segoe UI", 7))

    # ====================================================
    #  BUTTON HANDLERS
    # ====================================================
    def _log(self, text):
        self.output_text.insert(tk.END, text + "\n")
        self.output_text.see(tk.END)

    def _on_find_route(self):
        start = self.amb_var.get()
        condition = self.condition_var.get()
        algo = self.algo_var.get()

        self._log(f"\n{'='*40}")
        self._log(f"  Finding route from {start}")
        self._log(f"  Condition: {condition}")
        self._log(f"  Algorithm: {algo}")
        self._log(f"{'='*40}")

        # Classify emergency
        level = self.emergency_engine.classifyEmergency(condition)
        rules = self.emergency_engine.assignPriority(level)
        self._log(f"  Emergency: {EMERGENCY_LABELS[level]} (Level {level})")
        self._log(f"  Strategy: {rules['route_priority']}")

        # Select hospital
        self.hospital_selector = HospitalSelector(self.graph, self.traffic_manager)
        best = self.hospital_selector.selectHospital(start, level)
        if not best:
            self._log("  ❌ No reachable hospital!")
            self.info_var.set("No reachable hospital found.")
            return

        self._log(f"  Target: {best.name} (score={best.score:.3f})")
        goal = best.node_id

        # Run selected algorithm
        def h_fn(g, n, gl):
            return combinedHeuristic(g, n, gl, level)

        algo_map = {
            "BFS": lambda: bfs(self.graph, start, goal),
            "DFS": lambda: dfs(self.graph, start, goal),
            "UCS": lambda: ucs(self.graph, start, goal),
            "Greedy BFS": lambda: greedy_bfs(self.graph, start, goal, h_fn),
            "A*": lambda: astar(self.graph, start, goal, h_fn),
        }

        result = algo_map[algo]()

        if result.path:
            self.current_path = result.path
            eta = self.traffic_manager.estimateETA(result.path)
            self._log(f"\n  ✅ Route found!")
            self._log(f"  Path: {' → '.join(result.path)}")
            self._log(f"  Cost: {result.cost:.2f}")
            self._log(f"  ETA: {eta}")
            self._log(f"  Nodes explored: {result.explored}")
            self._log(f"  Execution time: {result.exec_time*1000:.4f} ms")
            self.info_var.set(f"Route: {' → '.join(result.path)} | Cost: {result.cost:.2f} | ETA: {eta}")
            self._draw_map(result.path)
        else:
            self.current_path = []
            self._log("  ❌ No path found!")
            self.info_var.set("No path available. Try removing obstacles.")
            self._draw_map()

    def _on_compare(self):
        start = self.amb_var.get()
        condition = self.condition_var.get()
        level = self.emergency_engine.classifyEmergency(condition)

        self.hospital_selector = HospitalSelector(self.graph, self.traffic_manager)
        best = self.hospital_selector.selectHospital(start, level)
        if not best:
            self._log("  No hospital reachable for comparison.")
            return
        goal = best.node_id

        self._log(f"\n{'='*45}")
        self._log(f"  ALGORITHM COMPARISON: {start} → {goal}")
        self._log(f"{'='*45}")

        comparison = self.evaluator.compareAlgorithms(start, goal, level)
        self._log(f"  {'Algo':<10} {'Cost':<10} {'Explored':<10} {'Time(ms)':<10} {'Optimal'}")
        self._log("-"*45)
        for c in comparison:
            cost_str = f"{c['cost']:.2f}" if c['cost'] < float('inf') else "N/A"
            opt = "✓" if c['optimal'] else "✗"
            self._log(f"  {c['algorithm']:<10} {cost_str:<10} "
                      f"{c['explored']:<10} {c['exec_time_ms']:<10.4f} {opt}")

        self._log(f"{'='*45}")
        self.info_var.set("Algorithm comparison complete. See output console.")

    def _on_add_obstacle(self):
        obs = self.obstacle_handler.detectObstacle()
        if obs:
            s_name = self.graph.nodes[obs.source].name if obs.source in self.graph.nodes else obs.source
            d_name = self.graph.nodes[obs.destination].name if obs.destination in self.graph.nodes else obs.destination
            self._log(f"\n  🚧 Obstacle: {obs.obstacle_type}")
            self._log(f"     Road: {s_name} → {d_name}")
            self._log(f"     Severity: {obs.severity:.1f}")
            self.info_var.set(f"Obstacle added: {obs.obstacle_type} on {s_name} → {d_name}")
        self._draw_map(self.current_path)

    def _on_apply_traffic(self):
        scenario = self.traffic_var.get()
        self.traffic_manager.generateTraffic(scenario)
        self._log(f"\n  🚦 Traffic applied: {scenario}")
        self.info_var.set(f"Traffic scenario: {scenario}")
        self._draw_map(self.current_path)

    def _on_rank_hospitals(self):
        start = self.amb_var.get()
        condition = self.condition_var.get()
        level = self.emergency_engine.classifyEmergency(condition)

        self.hospital_selector = HospitalSelector(self.graph, self.traffic_manager)
        ranked = self.hospital_selector.rankHospitals(start, level)

        self._log(f"\n{'='*45}")
        self._log(f"  HOSPITAL RANKING ({EMERGENCY_LABELS[level]})")
        self._log(f"{'='*45}")
        self._log(f"  {'#':<4} {'Hospital':<23} {'Score':<8} {'Dist':<8} {'ICU'}")
        self._log("-"*45)
        for i, h in enumerate(ranked, 1):
            dist_s = f"{h.distance:.1f}" if h.distance < 9999 else "N/A"
            self._log(f"  {i:<4} {h.name:<23} {h.score:<8.3f} {dist_s:<8} {h.available_icu}")
        self._log(f"{'='*45}")
        self.info_var.set(f"Top hospital: {ranked[0].name}" if ranked else "No hospitals.")

    def _on_animate(self):
        if not self.current_path:
            self._log("  No route to animate. Find a route first.")
            return
        if self.animation_running:
            return
        self.animation_running = True
        threading.Thread(target=self._animate_thread, daemon=True).start()

    def _on_csp_dispatch(self):
        """Run CSP solver with MRV for multi-ambulance dispatch."""
        self.csp_solver = CSPSolver(self.graph, self.traffic_manager)

        emergencies = createSampleEmergencies()

        self._log(f"\n{'='*50}")
        self._log(f"  CSP MULTI-DISPATCH (MRV + Backtracking)")
        self._log(f"{'='*50}")
        self._log(f"  Solving {len(emergencies)} simultaneous emergencies...")

        result = self.csp_solver.solve(emergencies)

        # Print step-by-step log
        self._log(self.csp_solver.getStepsLog())

        if result:
            self._log(f"\n  {'Call':<8} {'Condition':<22} {'Level':<10} "
                      f"{'Hospital':<25} {'Dist'}")
            self._log("-" * 50)
            for a in result:
                level = EMERGENCY_LABELS.get(a.priority_level, "?")
                self._log(f"  {a.call_id:<8} {a.patient_condition:<22} "
                          f"{level:<10} {a.hospital_name:<25} "
                          f"{a.distance:.1f}")
            self._log(f"{'='*50}")
            self._log(f"  Nodes explored: {self.csp_solver.nodes_explored}")
            self._log(f"  Backtracks: {self.csp_solver.backtracks}")
            self.info_var.set(
                f"CSP solved! {len(result)} emergencies assigned. "
                f"Backtracks: {self.csp_solver.backtracks}"
            )
        else:
            self._log("\n  ❌ CSP: No valid assignment found!")
            self.info_var.set("CSP failed — no valid assignment possible.")

    def _on_hmm_diagnosis(self):
        """Run HMM bottleneck diagnosis for delay analysis."""
        self._log(f"\n{'='*50}")
        self._log(f"  HMM BOTTLENECK DIAGNOSIS (Module 5)")
        self._log(f"{'='*50}")

        # Determine scenario parameters from current state
        import datetime
        hour = datetime.datetime.now().hour
        if 6 <= hour < 12:
            time_obs = "Morning"
        elif 12 <= hour < 17:
            time_obs = "Afternoon"
        elif 17 <= hour < 21:
            time_obs = "Evening"
        else:
            time_obs = "Night"

        day_obs = "Weekday"  # default
        import datetime as dt
        if dt.datetime.now().weekday() >= 5:
            day_obs = "Weekend"

        # Map current traffic scenario to observation
        traffic_scenario = self.traffic_var.get()
        traffic_map = {
            "low": "Low", "medium": "Medium", "heavy": "High",
            "peak_hour": "Severe", "night": "Low",
            "rain": "High", "accident": "Severe"
        }
        traffic_obs = traffic_map.get(traffic_scenario, "Medium")

        weather_map = {
            "low": "Clear", "medium": "Clear", "heavy": "Cloudy",
            "peak_hour": "Clear", "night": "Clear",
            "rain": "Rain", "accident": "Clear"
        }
        weather_obs = weather_map.get(traffic_scenario, "Clear")

        condition = self.condition_var.get()

        # Run diagnosis
        diagnosis = self.hmm_engine.diagnoseDelay(
            time_obs, day_obs, traffic_obs, weather_obs, condition
        )
        self._log(self.hmm_engine.getDiagnosisLog())

        # Route delay analysis if path exists
        if self.current_path and len(self.current_path) > 1:
            self._log(f"\n  ROUTE DELAY PROBABILITY ANALYSIS:")
            self._log(f"  {'Segment':<28} {'Delay':<10} {'Risk'}")
            self._log("-" * 50)
            delays = self.hmm_engine.routeDelayProbability(
                self.current_path, self.graph, self.traffic_manager
            )
            for src, dst, prob, risk in delays:
                s_name = self.graph.nodes[src].name if src in self.graph.nodes else src
                d_name = self.graph.nodes[dst].name if dst in self.graph.nodes else dst
                seg = f"{s_name[:12]}→{d_name[:12]}"
                marker = {"HIGH": "🔴", "MEDIUM": "🟡", "LOW": "🟢"}.get(risk, "⚪")
                self._log(f"  {seg:<28} {prob:>6.1%}    {marker} {risk}")
            self._log("=" * 50)

        cause = HMM_STATE_LABELS.get(diagnosis.primary_cause, diagnosis.primary_cause)
        self.info_var.set(
            f"HMM Diagnosis: {cause} ({diagnosis.primary_prob:.0%}) | "
            f"Rec: {diagnosis.recommendation[:60]}..."
        )

    def _animate_thread(self):
        path = list(self.current_path)
        for i in range(len(path)):
            sub_path = path[:i+1]
            node = self.graph.nodes.get(path[i])
            name = node.name if node else path[i]
            self.root.after(0, lambda sp=sub_path: self._draw_map(sp))
            self.root.after(0, lambda n=name, idx=i:
                            self.info_var.set(f"🚑 Step {idx+1}/{len(path)}: {n}"))
            time.sleep(0.5)
        self.root.after(0, lambda: self.info_var.set(
            f"✅ Arrived at {self.graph.nodes.get(path[-1]).name}!"))
        self.root.after(0, lambda: self._log(f"\n  ✅ Animation complete."))
        self.animation_running = False

    # ====================================================
    #  MAP MANAGEMENT HANDLERS
    # ====================================================
    def _load_graph_from_map(self, map_data):
        """Replace the active graph with one restored from a MapData snapshot."""
        self.graph = map_data.restore()
        self.traffic_manager    = TrafficManager(self.graph)
        self.obstacle_handler   = ObstacleHandler(self.graph)
        self.hospital_selector  = HospitalSelector(self.graph, self.traffic_manager)
        self.evaluator          = PerformanceEvaluator(self.graph)
        self.csp_solver         = CSPSolver(self.graph, self.traffic_manager)
        self.current_path       = []

        # Update ambulance combo with new node ids
        node_ids = sorted(self.graph.nodes.keys())
        self.amb_combo['values'] = node_ids
        # Pick first ambulance node, or first node
        amb_nodes = [n for n in node_ids if n.startswith('A')]
        self.amb_var.set(amb_nodes[0] if amb_nodes else node_ids[0])

        self._update_map_controls()
        self._draw_map()

    def _update_map_controls(self):
        """Enable/disable prev/next buttons based on map history position."""
        try:
            self.btn_prev.configure(
                state="normal" if self.map_manager.hasPrevious() else "disabled")
            self.btn_next.configure(
                state="normal" if self.map_manager.hasNext() else "disabled")
            self.map_label_var.set(self.map_manager.currentLabel())
        except AttributeError:
            pass  # Controls not built yet

    def _on_prev_map(self):
        md = self.map_manager.previousMap()
        if md:
            self._load_graph_from_map(md)
            self._log(f"\n  ◀ Loaded: {md.name}")
            self.info_var.set(f"Loaded: {md.name}")

    def _on_next_map(self):
        md = self.map_manager.nextMap()
        if md:
            self._load_graph_from_map(md)
            self._log(f"\n  ▶ Loaded: {md.name}")
            self.info_var.set(f"Loaded: {md.name}")

    def _on_generate_map(self):
        md = self.map_manager.generateRandomMap()
        self._load_graph_from_map(md)
        self._log(f"\n  🗺 Generated: {md.name}")
        self._log(f"     Nodes: {len(self.graph.nodes)}")
        self._log(f"     Edges: {len(self.graph.getAllEdges())}")
        self.info_var.set(f"New map generated: {md.name}")

    def _on_save_map(self):
        md = self.map_manager.saveCurrentMap(self.graph)
        self._update_map_controls()
        self._log(f"\n  💾 Map saved successfully.")
        self._log(f"     Name: {md.name}")
        self._log(f"     Total saved: {self.map_manager.totalMaps()}")
        self.info_var.set("Map saved successfully.")
        messagebox.showinfo("Save Map", "Map saved successfully.")

    def _on_show_peas(self):
        """Display PEAS description for the ambulance routing agent."""
        self._log(f"\n{'='*50}")
        self._log(f"  MODULE 1 — PEAS DESCRIPTION")
        self._log(f"{'='*50}")
        self._log(f"  Agent: {PEAS_DEFINITION['Agent']}")
        for category in ['Performance', 'Environment', 'Actuators', 'Sensors']:
            self._log(f"\n  [{category.upper()}]")
            for item in PEAS_DEFINITION[category]:
                self._log(f"    - {item}")
        self._log(f"\n  Agent Type: {AGENT_TYPE['type']}")
        self._log(f"  {AGENT_TYPE['description']}")
        self._log(f"\n  Environment Properties:")
        for prop, val in ENVIRONMENT_PROPERTIES.items():
            self._log(f"    {prop}: {val}")
        self._log(f"{'='*50}")
        self.info_var.set("PEAS description displayed. See output console.")

    def _on_adversarial(self):
        """Run adversarial search comparison (Minimax vs Alpha-Beta vs Expectimax)."""
        start = self.amb_var.get()
        condition = self.condition_var.get()
        level = self.emergency_engine.classifyEmergency(condition)
        self.hospital_selector = HospitalSelector(self.graph, self.traffic_manager)
        best = self.hospital_selector.selectHospital(start, level)
        if not best:
            self._log("  No hospital reachable for adversarial search.")
            return
        goal = best.node_id

        self._log(f"\n{'='*55}")
        self._log(f"  MODULE 4 — ADVERSARIAL SEARCH")
        self._log(f"  Route: {start} -> {goal} ({best.name})")
        self._log(f"{'='*55}")

        depth = 3
        # Minimax
        state1 = RoutingGameState(self.graph, start, goal)
        mm = MinimaxSolver(max_depth=depth)
        mm_move, mm_score = mm.solve(state1)
        mm_name = mm_move[0] if mm_move else 'None'
        self._log(f"\n  Minimax:       move={mm_name}, score={mm_score:.2f}, nodes={mm.nodes_explored}")

        # Alpha-Beta
        state2 = RoutingGameState(self.graph, start, goal)
        ab = AlphaBetaSolver(max_depth=depth)
        ab_move, ab_score = ab.solve(state2)
        ab_name = ab_move[0] if ab_move else 'None'
        self._log(f"  Alpha-Beta:    move={ab_name}, score={ab_score:.2f}, nodes={ab.nodes_explored}, pruned={ab.pruned}")

        # Expectimax
        state3 = RoutingGameState(self.graph, start, goal)
        ex = ExpectimaxSolver(max_depth=depth)
        ex_move, ex_score = ex.solve(state3)
        ex_name = ex_move[0] if ex_move else 'None'
        self._log(f"  Expectimax:    move={ex_name}, score={ex_score:.2f}, nodes={ex.nodes_explored}")

        if mm.nodes_explored > 0:
            savings = (1 - ab.nodes_explored / mm.nodes_explored) * 100
            self._log(f"\n  Alpha-Beta saved {savings:.1f}% nodes vs Minimax")
            self._log(f"  Pruned {ab.pruned} branches")
        self._log(f"{'='*55}")
        self.info_var.set(f"Adversarial: Minimax={mm_name}, A-B={ab_name}, Expecti={ex_name}")

    def _on_bayes_diagnosis(self):
        """Run Bayes' Rule and Bayesian Network inference."""
        self._log(f"\n{'='*55}")
        self._log(f"  MODULE 5 — BAYES' RULE & BAYESIAN NETWORK")
        self._log(f"{'='*55}")

        # Map traffic scenario to evidence
        traffic_scenario = self.traffic_var.get()
        is_heavy = traffic_scenario in ('heavy', 'peak_hour', 'accident')
        is_rain = traffic_scenario == 'rain'
        import datetime
        is_morning = 6 <= datetime.datetime.now().hour < 12

        # Bayes' Rule
        evidence = {'high_traffic': is_heavy, 'rain': is_rain, 'morning': is_morning}
        bayes = BayesRuleEngine()
        posteriors = bayes.computePosterior(evidence)
        self._log(f"\n  BAYES' RULE:")
        self._log(f"  Evidence: {evidence}")
        self._log(f"  {'Cause':<22} {'Posterior':<12}")
        self._log("-" * 40)
        for cause in sorted(posteriors, key=posteriors.get, reverse=True):
            self._log(f"  {cause:<22} {posteriors[cause]:.1%}")
        best_bayes = max(posteriors, key=posteriors.get)

        # Bayesian Network
        weather_map = {'low': 'Clear', 'medium': 'Clear', 'heavy': 'Cloudy',
                       'peak_hour': 'Clear', 'night': 'Clear', 'rain': 'Rain', 'accident': 'Clear'}
        time_map = {range(6,12): 'Morning', range(12,17): 'Afternoon',
                    range(17,21): 'Evening'}
        hour = datetime.datetime.now().hour
        time_obs = 'Night'
        for r, t in time_map.items():
            if hour in r:
                time_obs = t
                break
        bn_evidence = {'Weather': weather_map.get(traffic_scenario, 'Clear'),
                       'TimeOfDay': time_obs, 'Accident': 'No'}
        bn = BayesianNetwork()
        bn_result, bn_log = bn.infer(bn_evidence)
        self._log(f"\n  BAYESIAN NETWORK:")
        self._log(f"  Evidence: {bn_evidence}")
        self._log(f"  {'Cause':<22} {'Probability':<12}")
        self._log("-" * 40)
        for cause in sorted(bn_result, key=bn_result.get, reverse=True):
            self._log(f"  {cause:<22} {bn_result[cause]:.1%}")
        self._log(f"{'='*55}")
        self.info_var.set(f"Bayes: {best_bayes} ({posteriors[best_bayes]:.0%}) | BayesNet inference complete")

    def _on_local_search_csp(self):
        """Run Local Search CSP with Min-Conflicts."""
        self._log(f"\n{'='*50}")
        self._log(f"  MODULE 3 — LOCAL SEARCH CSP (Min-Conflicts)")
        self._log(f"{'='*50}")
        ls_solver = LocalSearchCSP(self.graph)
        emergencies = createSampleEmergencies()
        self._log(f"  Solving {len(emergencies)} emergencies...")
        result = ls_solver.solve(emergencies)
        self._log(ls_solver.getLog())
        if result:
            self._log(f"\n  {'Call':<8} {'Condition':<22} {'Hospital':<25} {'Dist'}")
            self._log("-" * 50)
            for a in result:
                self._log(f"  {a.call_id:<8} {a.patient_condition:<22} {a.hospital_name:<25} {a.distance:.1f}")
            self.info_var.set(f"Local Search CSP solved in {ls_solver.iterations} iterations!")
        else:
            self._log("  Local Search CSP failed to find a valid assignment.")
            self.info_var.set("Local Search CSP: no solution found.")
        self._log(f"{'='*50}")

    def _on_reset(self):
        self.graph.reset()
        self.obstacle_handler.clearAllObstacles()
        self.current_path = []
        self._draw_map()
        self._log("\n  Map reset to defaults.")
        self.info_var.set("Map reset. Ready.")

    # ====================================================
    #  RUN
    # ====================================================
    def run(self):
        # Draw initial map after window fully renders
        self.root.after(300, self._draw_map)
        self.root.mainloop()


# ============================================================
def getUserInput():
    """Launch the GUI application (entry point)."""
    app = AmbulanceRoutingGUI()
    app.run()


if __name__ == "__main__":
    getUserInput()
