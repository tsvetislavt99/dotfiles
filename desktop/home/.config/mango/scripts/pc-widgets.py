#!/usr/bin/env python3
"""PC usage widgets for the vertical monitor, styled like the Waybar config.

Sits on the desktop as a layer surface and keeps its own space, like the bar.
With the Caelestia look, colors follow the wallpaper. With Everforest, they are the
ones below, from ~/.config/waybar/style.css; change them here if the bar changes.
"""
import glob
import json
import math
import os
import re
import shutil
import signal
import subprocess
import sys
import threading
import time
from collections import deque

os.environ["GDK_BACKEND"] = "wayland"
import gi

gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
gi.require_version("GtkLayerShell", "0.1")
gi.require_version("PangoCairo", "1.0")
gi.require_foreign("cairo")
from gi.repository import Gdk, GLib, Gtk, GtkLayerShell, Pango, PangoCairo
import cairo

INTERVAL = 2  # seconds between updates
HISTORY = 60  # points in each graph
MARGIN, PAD, GAP = 6, 8, 8
BIG, SMALL, SLIM = 206, 92, 48
HEIGHT = PAD * 2 + BIG + SMALL * 2 + SLIM + GAP * 3
MOUSE_CHECK = 180  # seconds between mouse battery checks
MOUSE_USB = "1b1c:2b22"  # the mouse itself, when it is on its cable
FONT = "JetBrainsMono Nerd Font Mono"

BG, CARD, TRACK, BORDER = "#141617", "#1e2326", "#2e383c", "#2e383c"
FG, MUTED = "#d3c6aa", "#7a8478"
GREEN, AQUA, BLUE = "#a7c080", "#83c092", "#7fbbb3"
YELLOW, ORANGE, RED, PURPLE = "#dbbc7f", "#e69875", "#e67e80", "#d699b6"
LOW = ORANGE  # low mouse battery

LOOK = os.path.expanduser("~/.config/mango/look.conf")
SCHEME = os.path.expanduser("~/.local/state/caelestia/scheme.json")
# Which Caelestia color replaces each of the ones above
CAELESTIA = {
    "BG": "surface", "CARD": "surfaceContainer", "TRACK": "surfaceContainerHighest",
    "BORDER": "outlineVariant", "FG": "onSurface", "MUTED": "onSurfaceVariant",
    "AQUA": "primary", "PURPLE": "primary", "GREEN": "tertiary", "YELLOW": "tertiary",
    "BLUE": "secondary", "ORANGE": "secondary", "RED": "error", "LOW": "error",
}
EVERFOREST = {name: globals()[name] for name in CAELESTIA}


def read(path, default=None):
    try:
        with open(path) as f:
            return f.read().strip()
    except (OSError, TypeError):
        return default


def load_colors():
    """Use the colors of the current look. Returns True if they changed."""
    colors = EVERFOREST
    if "look-caelestia" in read(LOOK, ""):
        try:
            scheme = json.loads(read(SCHEME, ""))["colours"]
            colors = {name: "#" + scheme[key] for name, key in CAELESTIA.items()}
        except (ValueError, KeyError, TypeError):
            return False  # missing or half written: keep the current ones
        if not all(re.fullmatch("#[0-9a-fA-F]{6}", c) for c in colors.values()):
            return False
    changed = any(globals()[name] != c for name, c in colors.items())
    globals().update(colors)
    return changed


def number(path):
    try:
        return int(read(path))
    except (TypeError, ValueError):
        return None


def hwmon(name):
    for d in glob.glob("/sys/class/hwmon/hwmon*"):
        if read(d + "/name") == name:
            return d
    return None


def size(n, digits=1, step=1000):
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if n < step or unit == "TB":
            return f"{n:.0f} {unit}" if unit in ("B", "KB") else f"{n:.{digits}f} {unit}"
        n /= step


class Stats:
    def __init__(self):
        self.cpu_dir, self.gpu_dir = hwmon("k10temp") or hwmon("coretemp"), hwmon("amdgpu")
        self.gpu_dev = self.gpu_dir and self.gpu_dir + "/device"
        self.cpu_hist = deque([0.0] * HISTORY, HISTORY)
        self.gpu_hist = deque([0.0] * HISTORY, HISTORY)
        self.last_cpu, self.last_net, self.last_time = None, None, None
        self.cpu = self.gpu = 0.0
        self.down = self.up = 0.0
        self.update()

    def update(self):
        t = [int(x) for x in read("/proc/stat").splitlines()[0].split()[1:9]]
        total, idle = sum(t), t[3] + t[4]
        if self.last_cpu and total > self.last_cpu[0]:
            busy = 1 - (idle - self.last_cpu[1]) / (total - self.last_cpu[0])
            self.cpu = min(1, max(0, busy))
            self.cpu_hist.append(self.cpu)
        self.last_cpu = (total, idle)

        self.cpu_temp = self.milli(self.cpu_dir, "temp1_input", 1000)
        mhz = [int(x) for x in (read(p) for p in glob.glob(
            "/sys/devices/system/cpu/cpu[0-9]*/cpufreq/scaling_cur_freq")) if x]
        self.cpu_ghz = max(mhz) / 1e6 if mhz else None

        self.gpu = (self.gpu_dev and number(self.gpu_dev + "/gpu_busy_percent") or 0) / 100
        self.gpu_hist.append(self.gpu)
        self.gpu_temp = self.milli(self.gpu_dir, "temp1_input", 1000)
        self.gpu_watt = self.milli(self.gpu_dir, "power1_average", 1e6)
        self.vram = (number(f"{self.gpu_dev}/mem_info_vram_used") or 0,
                     number(f"{self.gpu_dev}/mem_info_vram_total") or 1)

        m = {k: int(v.split()[0]) * 1024 for k, v in
             (line.split(":") for line in read("/proc/meminfo").splitlines())}
        self.mem = (m["MemTotal"] - m["MemAvailable"], m["MemTotal"])
        d = shutil.disk_usage("/")
        self.disk = (d.used, d.used + d.free)

        now, rx, tx = time.monotonic(), 0, 0
        for dev in glob.glob("/sys/class/net/*/device"):  # real adapters only
            stats = os.path.dirname(dev) + "/statistics/"
            rx += number(stats + "rx_bytes") or 0
            tx += number(stats + "tx_bytes") or 0
        if self.last_net:
            dt = max(0.1, now - self.last_time)
            self.down = max(0, rx - self.last_net[0]) / dt
            self.up = max(0, tx - self.last_net[1]) / dt
        self.last_net, self.last_time = (rx, tx), now

    @staticmethod
    def milli(folder, name, scale):
        v = folder and number(f"{folder}/{name}")
        return None if v is None else v / scale


class Mouse:
    """Battery level from ~/.local/bin/mouse-battery, read in the background."""
    def __init__(self):
        self.level, self.note = None, "checking"
        threading.Thread(target=self.watch, daemon=True).start()

    def watch(self):
        while True:
            self.check()
            time.sleep(MOUSE_CHECK if self.note == "" else 30)

    def check(self):
        try:
            out = subprocess.run([os.path.expanduser("~/.local/bin/mouse-battery")],
                                 capture_output=True, text=True, timeout=15).stdout
        except (OSError, subprocess.TimeoutExpired):
            out = ""
        found = re.search(r"(\d+)%(?: \((.+)\))?", out)
        if found:
            self.level = int(found[1])
            self.note = "" if found[2] in (None, "on battery") else found[2]
        elif any(f"{read(d)}:{read(d[:-8] + 'idProduct')}" == MOUSE_USB
                 for d in glob.glob("/sys/bus/usb/devices/*/idVendor")):
            self.level, self.note = None, "on cable"
        else:  # keep the last level, dimmed
            self.note = "asleep" if self.level is not None else "not found"


def rgba(cr, color, alpha=1.0):
    cr.set_source_rgba(*(int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)), alpha)


def rounded(cr, x, y, w, h, r):
    r = min(r, w / 2, h / 2)
    cr.new_sub_path()
    for cx, cy, a in ((x + w - r, y + r, -90), (x + w - r, y + h - r, 0),
                      (x + r, y + h - r, 90), (x + r, y + r, 180)):
        cr.arc(cx, cy, r, math.radians(a), math.radians(a + 90))
    cr.close_path()


def box(cr, x, y, w, h, r, fill, alpha=1.0):
    rounded(cr, x + .5, y + .5, w - 1, h - 1, r)
    rgba(cr, fill, alpha)
    cr.fill_preserve()
    rgba(cr, BORDER)
    cr.set_line_width(1)
    cr.stroke()


def text(cr, s, x, y, px, color, align=0.0, weight=500):
    """Draw text vertically centred on y. align: 0 left, 0.5 centre, 1 right."""
    layout = PangoCairo.create_layout(cr)
    font = Pango.FontDescription(FONT)
    font.set_absolute_size(px * Pango.SCALE)
    font.set_weight(Pango.Weight(weight))
    layout.set_font_description(font)
    layout.set_text(s, -1)
    w, h = layout.get_pixel_size()
    cr.move_to(round(x - w * align), round(y - h / 2))
    rgba(cr, color)
    PangoCairo.show_layout(cr, layout)
    return w


def heat(t):
    return MUTED if t is None else RED if t >= 90 else ORANGE


def title(cr, x, y, icon, name, color):
    text(cr, icon, x - 2, y, 26, color)
    text(cr, name, x + 24, y, 14, FG, weight=600)


def ring(cr, cx, cy, r, value, color):
    cr.set_line_width(10)
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.new_sub_path()
    cr.arc(cx, cy, r, 0, math.tau)
    rgba(cr, TRACK)
    cr.stroke()
    if value > 0.004:
        cr.arc(cx, cy, r, -math.pi / 2, -math.pi / 2 + math.tau * min(value, .9999))
        rgba(cr, color)
        cr.stroke()
    text(cr, f"{value * 100:.0f}%", cx, cy, 26, FG, .5, 600)


def graph(cr, x, y, w, h, values, color):
    rgba(cr, TRACK, .7)
    cr.set_line_width(1)
    for i in (0, .5, 1):
        cr.move_to(x, round(y + h * i) + .5)
        cr.line_to(x + w, round(y + h * i) + .5)
    cr.stroke()
    step = w / (len(values) - 1)
    pts = [(x + i * step, y + h - v * h) for i, v in enumerate(values)]
    cr.move_to(*pts[0])
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        mid = (x0 + x1) / 2
        cr.curve_to(mid, y0, mid, y1, x1, y1)
    line = cr.copy_path()
    cr.line_to(x + w, y + h)
    cr.line_to(x, y + h)
    cr.close_path()
    fade = cairo.LinearGradient(0, y, 0, y + h)
    rgb = [int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    fade.add_color_stop_rgba(0, *rgb, .45)
    fade.add_color_stop_rgba(1, *rgb, .04)
    cr.set_source(fade)
    cr.fill()
    cr.append_path(line)
    rgba(cr, color)
    cr.set_line_width(2)
    cr.set_line_join(cairo.LINE_JOIN_ROUND)
    cr.stroke()


def load_card(cr, x, y, w, icon, name, model, value, hist, temp, extra, color):
    box(cr, x, y, w, BIG, 8, CARD)
    title(cr, x + 16, y + 24, icon, name, color)
    text(cr, model, x + w - 16, y + 24, 12, MUTED, 1)
    ring(cr, x + 84, y + 122, 56, value, color)
    left, right = x + 168, x + w - 16
    text(cr, "\uf2c9", left, y + 66, 18, heat(temp))
    text(cr, "--" if temp is None else f"{temp:.0f}°C", left + 20, y + 66, 18, heat(temp), weight=600)
    text(cr, extra, right, y + 66, 14, MUTED, 1)
    graph(cr, left, y + 92, right - left, 92, hist, color)


def bar_card(cr, x, y, w, icon, name, used, total, color, step=1000):
    box(cr, x, y, w, SMALL, 8, CARD)
    title(cr, x + 16, y + 28, icon, name, color)
    share = min(1, used / total)
    offset = text(cr, f"{share * 100:.0f}%", x + w - 16, y + 28, 14, FG, 1, 600)
    text(cr, f"{size(used, 1, step)} / {size(total, 0, step)}", x + w - 28 - offset, y + 28, 12, MUTED, 1)
    bw = w - 32
    rounded(cr, x + 16, y + 56, bw, 12, 6)
    rgba(cr, TRACK)
    cr.fill()
    rounded(cr, x + 16, y + 56, max(12, bw * share), 12, 6)
    rgba(cr, RED if share >= .92 else color)
    cr.fill()


def net_card(cr, x, y, w, s):
    box(cr, x, y, w, SMALL, 8, CARD)
    title(cr, x + 16, y + 28, "\U000f0200", "Network", BLUE)
    for i, (arrow, rate, color) in enumerate((("\uf063", s.down, BLUE), ("\uf062", s.up, GREEN))):
        px = x + 16 + i * (w - 32) / 2
        text(cr, arrow, px, y + 62, 16, color)
        text(cr, size(rate) + "/s", px + 22, y + 62, 16, FG, weight=600)


def mouse_card(cr, x, y, w, m):
    level, note = m.level, m.note  # may change in the background while drawing
    box(cr, x, y, w, SLIM, 8, CARD)
    mid = y + SLIM / 2
    low = level is not None and level < 20
    color = GREEN if not low else RED if level < 10 else LOW
    if level is None or note == "asleep":
        color = MUTED
    title(cr, x + 16, mid, "\U000f037d", "Mouse", color)
    if level is None:
        text(cr, note, x + w - 16, mid, 12, MUTED, 1)
        return
    text(cr, f"{level}%", x + w - 16, mid, 14, color if low else FG, 1, 600)
    if note:
        text(cr, note, x + w - 66, mid, 12, MUTED, 1)
    left, right = x + 110, x + w - 180
    rounded(cr, left, mid - 6, right - left, 12, 6)
    rgba(cr, TRACK)
    cr.fill()
    rounded(cr, left, mid - 6, max(12, (right - left) * level / 100), 12, 6)
    rgba(cr, color)
    cr.fill()


def cpu_model():
    for line in read("/proc/cpuinfo", "").splitlines():
        if line.startswith("model name"):
            return line.split(":")[1].replace("AMD ", "").split(" 8-Core")[0].strip()
    return ""


class Widgets(Gtk.Window):
    def __init__(self, monitor):
        super().__init__()
        load_colors()
        self.stats, self.mouse, self.model = Stats(), Mouse(), cpu_model()
        self.set_app_paintable(True)
        visual = self.get_screen().get_rgba_visual()
        if visual:
            self.set_visual(visual)
        GtkLayerShell.init_for_window(self)
        GtkLayerShell.set_namespace(self, "pc-widgets")
        GtkLayerShell.set_monitor(self, monitor)
        GtkLayerShell.set_layer(self, GtkLayerShell.Layer.BOTTOM)
        for edge in (GtkLayerShell.Edge.LEFT, GtkLayerShell.Edge.RIGHT, GtkLayerShell.Edge.BOTTOM):
            GtkLayerShell.set_anchor(self, edge, True)
            GtkLayerShell.set_margin(self, edge, MARGIN)
        GtkLayerShell.set_exclusive_zone(self, HEIGHT)
        self.set_size_request(-1, HEIGHT)
        area = Gtk.DrawingArea()
        area.connect("draw", self.draw)
        self.add(area)
        self.area = area
        # Clicks pass through to the desktop
        self.connect("realize", lambda w: w.get_window().input_shape_combine_region(cairo.Region(), 0, 0))
        self.connect("destroy", Gtk.main_quit)
        GLib.timeout_add_seconds(INTERVAL, self.tick)
        GLib.timeout_add(500, self.recolor)
        self.show_all()

    def recolor(self):
        if load_colors():
            self.area.queue_draw()
        return True

    def tick(self):
        self.stats.update()
        self.area.queue_draw()
        return True

    def draw(self, area, cr):
        s, w = self.stats, area.get_allocated_width()
        cr.set_operator(cairo.OPERATOR_CLEAR)
        cr.paint()
        cr.set_operator(cairo.OPERATOR_OVER)
        box(cr, 0, 0, w, HEIGHT, 6, BG, .99)
        cw = (w - PAD * 2 - GAP) / 2
        x1, x2, y = PAD, PAD + cw + GAP, PAD
        ghz = f"{s.cpu_ghz:.1f} GHz" if s.cpu_ghz else ""
        watt = f"{s.gpu_watt:.0f} W" if s.gpu_watt is not None else ""
        load_card(cr, x1, y, cw, "\uf4bc", "Processor", self.model, s.cpu, s.cpu_hist, s.cpu_temp, ghz, AQUA)
        load_card(cr, x2, y, cw, "\U000f08ae", "Graphics", "RX 7600 XT", s.gpu, s.gpu_hist, s.gpu_temp, watt, GREEN)
        y += BIG + GAP
        bar_card(cr, x1, y, cw, "\uefc5", "Memory", *s.mem, PURPLE, 1024)
        bar_card(cr, x2, y, cw, "\U000f08ae", "Video memory", *s.vram, YELLOW, 1024)
        y += SMALL + GAP
        bar_card(cr, x1, y, cw, "\U000f02ca", "Disk", *s.disk, ORANGE)
        net_card(cr, x2, y, cw, s)
        y += SMALL + GAP
        mouse_card(cr, x1, y, w - PAD * 2, self.mouse)


def restart(*_):
    """Start over when a monitor is plugged in or out."""
    GLib.timeout_add(1500, lambda: os.execv(sys.executable, [sys.executable, os.path.abspath(__file__)]))


def main():
    signal.signal(signal.SIGINT, signal.SIG_DFL)
    signal.signal(signal.SIGTERM, signal.SIG_DFL)
    display = Gdk.Display.get_default()
    if display is None or not GtkLayerShell.is_supported():
        sys.exit("pc-widgets needs a Wayland desktop with layer-shell, such as Mango")
    monitors = [display.get_monitor(i) for i in range(display.get_n_monitors())]
    upright = [m for m in monitors if m.get_geometry().height > m.get_geometry().width]
    display.connect("monitor-added", restart)
    display.connect("monitor-removed", restart)
    if upright:  # with no vertical monitor connected, wait for one
        Widgets(upright[0])
    Gtk.main()


main()
