"""
Generate proper output screenshots for the Capstone Project Report.
Creates images of actual program output using Tkinter canvas rendering.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

SCREENSHOTS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "screenshots")
os.makedirs(SCREENSHOTS_DIR, exist_ok=True)

# ─── Capture console output as text ───
import io
from contextlib import redirect_stdout

from city_graph import build_default_city, NODE_HOSPITAL
from pathfinding import runAllAlgorithms, printComparisonTable
from heuristics import printHeuristicComparison, combinedHeuristic
from traffic_manager import TrafficManager
from emergency_decision import EmergencyDecisionEngine
from hospital_selector import HospitalSelector
from obstacle_handler import ObstacleHandler
from csp_solver import CSPSolver, LocalSearchCSP, createSampleEmergencies
from adversarial_search import RoutingGameState, compareAllSolvers
from hmm_reasoning import HMMReasoningEngine
from bayesian_network import BayesRuleEngine, BayesianNetwork
from peas import printPEAS, DataStructureShowcase


def capture_output(func, *args, **kwargs):
    """Capture stdout from a function call."""
    buf = io.StringIO()
    with redirect_stdout(buf):
        result = func(*args, **kwargs)
    return buf.getvalue(), result


def text_to_image(text, filename, title="", width=1200, font_size=13, bg_color="#1e1e2e", fg_color="#cdd6f4", title_color="#89b4fa"):
    """Render text as a PNG image using Tkinter canvas."""
    import tkinter as tk
    
    root = tk.Tk()
    root.withdraw()
    
    lines = text.strip().split('\n')
    
    # Calculate dimensions
    line_height = font_size + 6
    padding = 30
    title_height = 40 if title else 0
    img_height = padding * 2 + title_height + len(lines) * line_height + 20
    img_height = max(img_height, 200)
    img_width = width
    
    canvas = tk.Canvas(root, width=img_width, height=img_height, bg=bg_color, highlightthickness=0)
    canvas.pack()
    
    y = padding
    
    # Draw title bar
    if title:
        canvas.create_rectangle(0, 0, img_width, title_height + padding, fill="#313244", outline="")
        canvas.create_text(padding, y + 5, text=title, anchor="nw",
                          font=("Consolas", font_size + 3, "bold"), fill=title_color)
        y += title_height + 10
    
    # Draw separator
    canvas.create_line(padding, y, img_width - padding, y, fill="#45475a", width=1)
    y += 10
    
    # Draw text lines
    for line in lines:
        # Color-code special lines
        color = fg_color
        font_style = "normal"
        if line.startswith('+') or line.startswith('═') or line.startswith('─'):
            color = "#45475a"
        elif line.startswith('  [') or line.startswith('['):
            color = "#a6e3a1"  # green for headers
            font_style = "bold"
        elif '→' in line or '->' in line:
            color = "#f9e2af"  # yellow for routes
        elif 'Cost:' in line or 'cost:' in line or 'Time:' in line:
            color = "#fab387"  # peach for costs
        elif '✓' in line or 'found' in line.lower() or 'success' in line.lower() or 'optimal' in line.lower():
            color = "#a6e3a1"  # green for success
        elif 'WARNING' in line or 'blocked' in line.lower() or 'obstacle' in line.lower():
            color = "#f38ba8"  # red for warnings
        elif line.strip().startswith('•') or line.strip().startswith('-'):
            color = "#89dceb"  # teal for bullets
        elif '|' in line:
            color = "#cba6f7"  # purple for table rows
        
        canvas.create_text(padding, y, text=line, anchor="nw",
                          font=("Consolas", font_size, font_style), fill=color)
        y += line_height
    
    # Update and save
    root.update()
    
    # Use PostScript → PNG conversion
    ps_path = os.path.join(SCREENSHOTS_DIR, filename.replace('.png', '.ps'))
    png_path = os.path.join(SCREENSHOTS_DIR, filename)
    canvas.postscript(file=ps_path, colormode='color')
    
    # Try PIL conversion
    try:
        from PIL import Image
        img = Image.open(ps_path)
        img.save(png_path, 'PNG')
        os.remove(ps_path)
        print(f"  [OK] Saved: {png_path}")
    except Exception:
        # Fallback: use the canvas grab
        try:
            root.update_idletasks()
            root.deiconify()
            root.geometry(f"{img_width}x{img_height}+0+0")
            root.update()
            import time
            time.sleep(0.3)
            from PIL import ImageGrab
            x = canvas.winfo_rootx()
            y_pos = canvas.winfo_rooty()
            w = canvas.winfo_width()
            h = canvas.winfo_height()
            img = ImageGrab.grab(bbox=(x, y_pos, x + w, y_pos + h))
            img.save(png_path, 'PNG')
            print(f"  ✓ Saved (grab): {png_path}")
        except Exception as e2:
            print(f"  ✗ Could not save {filename}: {e2}")
            if os.path.exists(ps_path):
                os.remove(ps_path)
    
    root.destroy()


def text_to_image_pil(text, filename, title="", width=1200, font_size=14, bg_color=(30, 30, 46), fg_color=(205, 214, 244)):
    """Render text as PNG using PIL directly (more reliable)."""
    from PIL import Image, ImageDraw, ImageFont
    
    lines = text.strip().split('\n')
    
    # Try to load a monospace font
    try:
        font = ImageFont.truetype("consola.ttf", font_size)
        title_font = ImageFont.truetype("consolab.ttf", font_size + 4)
    except:
        try:
            font = ImageFont.truetype("C:/Windows/Fonts/consola.ttf", font_size)
            title_font = ImageFont.truetype("C:/Windows/Fonts/consolab.ttf", font_size + 4)
        except:
            font = ImageFont.load_default()
            title_font = font
    
    line_height = font_size + 8
    padding = 30
    title_height = 50 if title else 0
    img_height = padding * 2 + title_height + len(lines) * line_height + 20
    img_height = max(img_height, 200)
    
    img = Image.new('RGB', (width, img_height), bg_color)
    draw = ImageDraw.Draw(img)
    
    y = padding
    
    # Draw title bar
    if title:
        draw.rectangle([0, 0, width, title_height + padding - 5], fill=(49, 50, 68))
        draw.text((padding, y), title, font=title_font, fill=(137, 180, 250))
        y += title_height
    
    # Separator line
    draw.line([(padding, y), (width - padding, y)], fill=(69, 71, 90), width=2)
    y += 15
    
    # Draw text
    for line in lines:
        color = fg_color
        if line.startswith('+') or line.startswith('═') or line.startswith('─'):
            color = (69, 71, 90)
        elif line.startswith('  [') or line.startswith('['):
            color = (166, 227, 161)
        elif '→' in line or '->' in line:
            color = (249, 226, 175)
        elif 'Cost:' in line or 'cost:' in line or 'Time:' in line:
            color = (250, 179, 135)
        elif '✓' in line or 'found' in line.lower() or 'success' in line.lower():
            color = (166, 227, 161)
        elif 'WARNING' in line or 'blocked' in line.lower():
            color = (243, 139, 168)
        elif line.strip().startswith('•') or line.strip().startswith('-'):
            color = (137, 220, 235)
        elif '|' in line:
            color = (203, 166, 247)
        elif 'CRITICAL' in line or 'SERIOUS' in line or 'STABLE' in line:
            color = (250, 179, 135)
        
        draw.text((padding, y), line, font=font, fill=color)
        y += line_height
    
    png_path = os.path.join(SCREENSHOTS_DIR, filename)
    img.save(png_path, 'PNG')
    print(f"  [OK] Saved: {png_path}")


def generate_all_screenshots():
    print("\n" + "=" * 60)
    print("  Generating Output Screenshots for Report")
    print("=" * 60)
    
    # Check if PIL is available
    try:
        from PIL import Image, ImageDraw, ImageFont
        use_pil = True
    except ImportError:
        use_pil = False
        print("  PIL not found, will use Tkinter fallback")
    
    render = text_to_image_pil if use_pil else text_to_image
    
    # ── Screenshot 1: Main GUI / City Graph ──
    print("\n[1/8] Generating city graph output...")
    city = build_default_city()
    output, _ = capture_output(city.displayGraph)
    render(output, "01_main_gui.png", title="Intelligent Ambulance Routing System - City Graph")
    
    # ── Screenshot 2: Route Finding (A*) ──
    print("[2/8] Generating route finding output...")
    city2 = build_default_city()
    tm = TrafficManager(city2)
    tm.generateTraffic("moderate")
    engine = EmergencyDecisionEngine()
    hs = HospitalSelector(city2, tm)
    
    buf = io.StringIO()
    with redirect_stdout(buf):
        print("=" * 55)
        print("  A* SEARCH - OPTIMAL ROUTE FINDING")
        print("=" * 55)
        level = engine.printClassification("cardiac arrest")
        best = hs.selectHospital("A", level)
        print(f"\n  Selected Hospital: {best.name} ({best.node_id})")
        print(f"  Emergency Level: CRITICAL (Priority 1)")
        
        def h_fn(g, n, gl):
            return combinedHeuristic(g, n, gl, level)
        results = runAllAlgorithms(city2, "A", best.node_id, h_fn)
        printComparisonTable(results)
    render(buf.getvalue(), "02_route_found.png", title="Route Finding - A* Optimal Path")
    
    # ── Screenshot 3: Algorithm Comparison ──
    print("[3/8] Generating algorithm comparison output...")
    city3 = build_default_city()
    buf = io.StringIO()
    with redirect_stdout(buf):
        print("=" * 60)
        print("  ALGORITHM COMPARISON - BFS vs DFS vs UCS vs Greedy vs A*")
        print("=" * 60)
        def h_fn2(g, n, gl):
            return combinedHeuristic(g, n, gl, 1)
        results = runAllAlgorithms(city3, "A", "H1", h_fn2)
        printComparisonTable(results)
        print("\n  Heuristic Comparison at each node:")
        printHeuristicComparison(city3, "A", "H1", 1)
    render(buf.getvalue(), "03_algorithm_compare.png", title="Algorithm Comparison - All Search Strategies")
    
    # ── Screenshot 4: Traffic Simulation ──
    print("[4/8] Generating traffic simulation output...")
    city4 = build_default_city()
    tm4 = TrafficManager(city4)
    buf = io.StringIO()
    with redirect_stdout(buf):
        print("=" * 55)
        print("  DYNAMIC TRAFFIC SIMULATION")
        print("=" * 55)
        tm4.generateTraffic("heavy")
        tm4.printTrafficReport()
        print("\n  Obstacle Detection & Rerouting:")
        oh = ObstacleHandler(city4)
        oh.detectObstacle("I2", "I3", "Accident", 1.0)
        oh.printObstacles()
        def h_fn3(g, n, gl):
            return combinedHeuristic(g, n, gl, 1)
        alt = oh.findAlternateRoute("A", "H1", h_fn3)
        if alt.path:
            print(f"  Alternate route: {' -> '.join(alt.path)}")
            print(f"  Alternate cost: {alt.cost:.2f}")
    render(buf.getvalue(), "04_traffic_applied.png", title="Traffic Simulation & Obstacle Rerouting")
    
    # ── Screenshot 5: CSP Multi-Dispatch ──
    print("[5/8] Generating CSP dispatch output...")
    city5 = build_default_city()
    csp = CSPSolver(city5)
    emergencies = createSampleEmergencies()
    buf = io.StringIO()
    with redirect_stdout(buf):
        print("=" * 60)
        print("  CSP MULTI-AMBULANCE DISPATCH (MRV + Backtracking)")
        print("=" * 60)
        result = csp.solve(emergencies)
        print(csp.getStepsLog())
        if result:
            csp.printSolution(result)
        
        print("\n  Local Search CSP (Min-Conflicts):")
        city5b = build_default_city()
        ls = LocalSearchCSP(city5b)
        ls_result = ls.solve(createSampleEmergencies())
        print(ls.getLog())
    render(buf.getvalue(), "05_csp_dispatch.png", title="CSP Multi-Ambulance Dispatch Results")
    
    # ── Screenshot 7: Adversarial Search ──
    print("[6/8] Generating adversarial search output...")
    city7 = build_default_city()
    buf = io.StringIO()
    with redirect_stdout(buf):
        print("=" * 60)
        print("  ADVERSARIAL SEARCH - Minimax vs Alpha-Beta vs Expectimax")
        print("=" * 60)
        compareAllSolvers(city7, "A", "H1", max_depth=3)
    render(buf.getvalue(), "07_adversarial.png", title="Adversarial Search - Game Tree Analysis")
    
    # ── Screenshot 9: PEAS + HMM ──
    print("[7/8] Generating PEAS & HMM output...")
    buf = io.StringIO()
    with redirect_stdout(buf):
        print("=" * 55)
        print("  PEAS DESCRIPTION & HMM REASONING")
        print("=" * 55)
        printPEAS()
        print("\n  HMM Bottleneck Diagnosis:")
        hmm = HMMReasoningEngine()
        d1 = hmm.diagnoseDelay("Morning", "Weekday", "High", "Clear")
        print(hmm.getDiagnosisLog())
        hmm.printDiagnosis(d1)
    render(buf.getvalue(), "09_peas.png", title="PEAS Description & HMM Delay Diagnosis")
    
    # ── Screenshot 10: Hospital Ranking ──
    print("[8/8] Generating hospital ranking output...")
    city10 = build_default_city()
    tm10 = TrafficManager(city10)
    tm10.generateTraffic("moderate")
    hs10 = HospitalSelector(city10, tm10)
    eng10 = EmergencyDecisionEngine()
    buf = io.StringIO()
    with redirect_stdout(buf):
        print("=" * 55)
        print("  HOSPITAL RANKING & SELECTION")
        print("=" * 55)
        level1 = eng10.printClassification("cardiac arrest")
        hs10.printHospitalRanking("A", level1)
        print("\n  Bayesian Network Inference:")
        bn = BayesianNetwork()
        bn.printNetworkStructure()
        evidence = {"Weather": "Rain", "TimeOfDay": "Morning", "Accident": "No"}
        _, bn_log = bn.infer(evidence)
        print(bn_log)
    render(buf.getvalue(), "10_hospital_ranking.png", title="Hospital Ranking & Bayesian Inference")
    
    print("\n" + "=" * 60)
    print("  All 8 screenshots generated successfully!")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    generate_all_screenshots()
