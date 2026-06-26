"""
Capture screenshots from the Ambulance Routing GUI for the report.
"""
import tkinter as tk
from tkinter import ttk
import time
import threading
import os

SCREENSHOTS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "screenshots")
os.makedirs(SCREENSHOTS_DIR, exist_ok=True)

from gui import AmbulanceRoutingGUI

def capture_after_delay(app, actions):
    """Run actions after the GUI renders."""
    time.sleep(2)  # wait for GUI to render

    # Screenshot 1: Main GUI window
    try:
        app.root.after(0, lambda: _capture_window(app.root, os.path.join(SCREENSHOTS_DIR, "01_main_gui.png")))
    except:
        pass
    time.sleep(1)

    # Action 1: Find route
    try:
        app.root.after(0, app._on_find_route)
    except:
        pass
    time.sleep(2)

    # Screenshot 2: Route found
    try:
        app.root.after(0, lambda: _capture_window(app.root, os.path.join(SCREENSHOTS_DIR, "02_route_found.png")))
    except:
        pass
    time.sleep(1)

    # Action 2: Compare algorithms
    try:
        app.root.after(0, app._on_compare)
    except:
        pass
    time.sleep(2)

    # Screenshot 3: Algorithm comparison
    try:
        app.root.after(0, lambda: _capture_window(app.root, os.path.join(SCREENSHOTS_DIR, "03_algorithm_compare.png")))
    except:
        pass
    time.sleep(1)

    # Action 3: Apply traffic
    try:
        app.root.after(0, app._on_apply_traffic)
    except:
        pass
    time.sleep(1)

    # Screenshot 4: Traffic applied
    try:
        app.root.after(0, lambda: _capture_window(app.root, os.path.join(SCREENSHOTS_DIR, "04_traffic_applied.png")))
    except:
        pass
    time.sleep(1)

    # Action 4: CSP dispatch
    try:
        app.root.after(0, app._on_csp_dispatch)
    except:
        pass
    time.sleep(2)

    # Screenshot 5: CSP dispatch
    try:
        app.root.after(0, lambda: _capture_window(app.root, os.path.join(SCREENSHOTS_DIR, "05_csp_dispatch.png")))
    except:
        pass
    time.sleep(1)

    # Action 5: HMM diagnosis
    try:
        app.root.after(0, app._on_hmm_diagnosis)
    except:
        pass
    time.sleep(2)

    # Screenshot 6: HMM
    try:
        app.root.after(0, lambda: _capture_window(app.root, os.path.join(SCREENSHOTS_DIR, "06_hmm_diagnosis.png")))
    except:
        pass
    time.sleep(1)

    # Action 6: Adversarial search
    try:
        app.root.after(0, app._on_adversarial)
    except:
        pass
    time.sleep(2)

    # Screenshot 7: Adversarial
    try:
        app.root.after(0, lambda: _capture_window(app.root, os.path.join(SCREENSHOTS_DIR, "07_adversarial.png")))
    except:
        pass
    time.sleep(1)

    # Action 7: Bayes
    try:
        app.root.after(0, app._on_bayes_diagnosis)
    except:
        pass
    time.sleep(2)

    # Screenshot 8: Bayes
    try:
        app.root.after(0, lambda: _capture_window(app.root, os.path.join(SCREENSHOTS_DIR, "08_bayes.png")))
    except:
        pass
    time.sleep(1)

    # Action 8: Show PEAS
    try:
        app.root.after(0, app._on_show_peas)
    except:
        pass
    time.sleep(2)

    # Screenshot 9: PEAS
    try:
        app.root.after(0, lambda: _capture_window(app.root, os.path.join(SCREENSHOTS_DIR, "09_peas.png")))
    except:
        pass
    time.sleep(1)

    # Action 9: Rank hospitals
    try:
        app.root.after(0, app._on_rank_hospitals)
    except:
        pass
    time.sleep(2)

    # Screenshot 10: Hospital ranking
    try:
        app.root.after(0, lambda: _capture_window(app.root, os.path.join(SCREENSHOTS_DIR, "10_hospital_ranking.png")))
    except:
        pass
    time.sleep(1)

    # Close
    time.sleep(1)
    app.root.after(0, app.root.destroy)


def _capture_window(root, filepath):
    """Capture window using PIL."""
    try:
        from PIL import ImageGrab
        x = root.winfo_rootx()
        y = root.winfo_rooty()
        w = root.winfo_width()
        h = root.winfo_height()
        img = ImageGrab.grab(bbox=(x, y, x + w, y + h))
        img.save(filepath)
        print(f"  Saved: {filepath}")
    except Exception as e:
        print(f"  Screenshot error: {e}")


if __name__ == "__main__":
    app = AmbulanceRoutingGUI()

    # Start capture thread
    t = threading.Thread(target=capture_after_delay, args=(app, None), daemon=True)
    t.start()

    app.run()
    print("\nAll screenshots captured!")
