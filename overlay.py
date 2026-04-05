import math
import queue
import tkinter as tk


# ── Palette ────────────────────────────────────────────────────────────────────
BG          = "#0d0d0f"
PILL_FILL   = "#161618"
PILL_BORDER = "#2a2a2e"
BAR_COLOR   = "#7c6fff"   # base purple
BAR_GLOW    = "#a99dff"   # lighter glow variant
LABEL_FG    = "#6b6b80"
SPINNER_CLR = "#7c6fff"


class OverlayWindow:
    BAR_COUNT  = 16
    WIDTH      = 420
    HEIGHT     = 100
    TICK_MS    = 30          # ~33 fps
    LERP_UP    = 0.55        # how fast bars rise  (higher = snappier)
    LERP_DOWN  = 0.18        # how fast bars fall  (lower  = smoother decay)
    MIN_BAR_H  = 3           # minimum bar half-height (px)
    MAX_BAR_H  = 34          # maximum bar half-height (px)
    IDLE_AMP   = 0.08        # gentle breathing amplitude when no sound

    def __init__(self, recorder=None):
        self._recorder    = recorder
        self.command_queue = queue.Queue()
        self._state       = "hidden"
        self._bar_levels  = [0.0] * self.BAR_COUNT
        self._tick_count  = 0
        self._spin_angle  = 0.0

        self.root = tk.Tk()
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)
        self.root.attributes("-alpha", 0.95)
        self.root.configure(bg=BG)
        self.root.withdraw()

        # ── Position: centered, 78 % down ────────────────────────────────────
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        x  = (sw - self.WIDTH)  // 2
        y  = int(sh * 0.78)
        self.root.geometry(f"{self.WIDTH}x{self.HEIGHT}+{x}+{y}")

        # Single canvas covers the whole window
        self._cv = tk.Canvas(
            self.root,
            width=self.WIDTH, height=self.HEIGHT,
            bg=BG, highlightthickness=0,
        )
        self._cv.pack()

        self.root.after(self.TICK_MS, self._tick)

    # ── Public API (call from any thread) ─────────────────────────────────────

    def show_listening(self):   self.command_queue.put("show_listening")
    def show_processing(self):  self.command_queue.put("show_processing")
    def hide(self):             self.command_queue.put("hide")

    # ── Main tick ─────────────────────────────────────────────────────────────

    def _tick(self):
        try:
            while True:
                self._apply(self.command_queue.get_nowait())
        except queue.Empty:
            pass

        if self._state == "listening":
            self._draw_waveform()
        elif self._state == "processing":
            self._draw_spinner()

        self._tick_count += 1
        self.root.after(self.TICK_MS, self._tick)

    def _apply(self, cmd):
        if cmd == "show_listening":
            self._state = "listening"
            self._bar_levels = [0.0] * self.BAR_COUNT
            self.root.deiconify()
            self._draw_pill()
            self._draw_label("Listening...")
        elif cmd == "show_processing":
            self._state = "processing"
            self._spin_angle = 0.0
            self._draw_pill()
            self._draw_label("Transcribing...")
        elif cmd == "hide":
            self._state = "hidden"
            self.root.withdraw()

    # ── Background pill ───────────────────────────────────────────────────────

    def _draw_pill(self):
        self._cv.delete("all")
        r  = 18
        x0, y0, x1, y1 = 8, 8, self.WIDTH - 8, self.HEIGHT - 8
        # Outer glow rings (stacked outlines, decreasing opacity via color steps)
        glow_colors = ["#1e1830", "#181228", "#120e1e", "#0e0a16"]
        for i, gc in enumerate(glow_colors, start=1):
            self._rounded_rect(x0 - i*2, y0 - i*2, x1 + i*2, y1 + i*2,
                                r + i*2, fill=gc, outline="")
        # Pill body
        self._rounded_rect(x0, y0, x1, y1, r, fill=PILL_FILL, outline=PILL_BORDER)

    def _rounded_rect(self, x0, y0, x1, y1, r, **kw):
        pts = [
            x0 + r, y0,  x1 - r, y0,
            x1,     y0,  x1,     y0 + r,
            x1,     y1 - r,
            x1,     y1,  x1 - r, y1,
            x0 + r, y1,
            x0,     y1,  x0,     y1 - r,
            x0,     y0 + r,
            x0,     y0,  x0 + r, y0,
        ]
        return self._cv.create_polygon(pts, smooth=True, **kw)

    def _draw_label(self, text):
        self._cv.delete("label")
        self._cv.create_text(
            self.WIDTH // 2, self.HEIGHT - 16,
            text=text, fill=LABEL_FG,
            font=("Segoe UI", 9), anchor="center", tags="label",
        )

    # ── Waveform ──────────────────────────────────────────────────────────────

    def _draw_waveform(self):
        level = self._recorder.get_current_level() if self._recorder else 0.0

        bar_w  = 5
        gap    = 6
        total  = self.BAR_COUNT * (bar_w + gap) - gap
        cx     = self.WIDTH  // 2
        cy     = (self.HEIGHT - 28) // 2 + 8   # vertical center of bar area
        x0     = cx - total // 2
        t      = self._tick_count * 0.08        # time phase

        self._cv.delete("bar")

        for i in range(self.BAR_COUNT):
            # Per-bar phase offset creates a flowing wave look
            phase   = i * (math.pi / (self.BAR_COUNT - 1))
            # Idle breathing wave even when silent
            idle    = self.IDLE_AMP * (0.5 + 0.5 * math.sin(t + phase))
            # Drive from mic level, shaped to spread across bars
            drive   = level * (0.5 + 0.5 * math.sin(t * 1.8 + phase * 1.2))
            target  = min(1.0, idle + drive)

            cur = self._bar_levels[i]
            if target > cur:
                cur = cur + (target - cur) * self.LERP_UP
            else:
                cur = cur + (target - cur) * self.LERP_DOWN
            self._bar_levels[i] = cur

            bh   = self.MIN_BAR_H + cur * (self.MAX_BAR_H - self.MIN_BAR_H)
            bh   = max(self.MIN_BAR_H, bh)
            x    = x0 + i * (bar_w + gap)

            # Gradient: brighter at the top of taller bars
            brightness = 0.55 + 0.45 * cur
            color = self._lerp_color("#4a3fd4", "#c4b8ff", brightness)

            # Main bar (rounded ends via oval trick)
            self._cv.create_rectangle(
                x, cy - bh + 3, x + bar_w, cy + bh - 3,
                fill=color, outline="", tags="bar",
            )
            self._cv.create_oval(
                x, cy - bh, x + bar_w, cy - bh + 6,
                fill=color, outline="", tags="bar",
            )
            self._cv.create_oval(
                x, cy + bh - 6, x + bar_w, cy + bh,
                fill=color, outline="", tags="bar",
            )

    # ── Spinner ───────────────────────────────────────────────────────────────

    def _draw_spinner(self):
        self._cv.delete("bar")
        cx = self.WIDTH  // 2
        cy = (self.HEIGHT - 28) // 2 + 8
        r  = 18
        self._spin_angle = (self._spin_angle + 8) % 360

        # Faded track circle
        self._cv.create_oval(
            cx - r, cy - r, cx + r, cy + r,
            outline="#2a2a2e", width=3, tags="bar",
        )
        # Spinning arc
        self._cv.create_arc(
            cx - r, cy - r, cx + r, cy + r,
            start=self._spin_angle, extent=260,
            outline=SPINNER_CLR, width=3, style="arc", tags="bar",
        )
        # Small leading dot
        angle_rad = math.radians(self._spin_angle)
        dx = cx + r * math.cos(angle_rad)
        dy = cy - r * math.sin(angle_rad)
        self._cv.create_oval(
            dx - 3, dy - 3, dx + 3, dy + 3,
            fill=BAR_GLOW, outline="", tags="bar",
        )

    # ── Helpers ───────────────────────────────────────────────────────────────

    @staticmethod
    def _lerp_color(hex_a: str, hex_b: str, t: float) -> str:
        """Linear interpolate between two hex colors."""
        ra, ga, ba = int(hex_a[1:3], 16), int(hex_a[3:5], 16), int(hex_a[5:7], 16)
        rb, gb, bb = int(hex_b[1:3], 16), int(hex_b[3:5], 16), int(hex_b[5:7], 16)
        r = int(ra + (rb - ra) * t)
        g = int(ga + (gb - ga) * t)
        b = int(ba + (bb - ba) * t)
        return f"#{r:02x}{g:02x}{b:02x}"

    def run(self):
        self.root.mainloop()
