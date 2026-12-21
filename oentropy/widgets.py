

from __future__ import annotations
from .deps import Callable, Optional, scrolledtext, tk
from .constants import BG, BORDER, BORDER2, CY, DM, FONT_BOLD, FONT_LABEL, FONT_MONO, FONT_SMALL, GR, OR, RD, SB, SB2, WH, YL

# ──────────────────────────────────────────────────────────────────────────────
#  TOOLTIP HELPER
# ──────────────────────────────────────────────────────────────────────────────
class ToolTip:
    def __init__(self, widget: tk.Widget, text: str):
        self._widget = widget
        self._text   = text
        self._tip: Optional[tk.Toplevel] = None
        widget.bind("<Enter>",  self._show)
        widget.bind("<Leave>",  self._hide)

    def _show(self, _event=None):
        if self._tip:
            return
        x = self._widget.winfo_rootx() + 20
        y = self._widget.winfo_rooty() + self._widget.winfo_height() + 4
        self._tip = tk.Toplevel(self._widget)
        self._tip.wm_overrideredirect(True)
        self._tip.wm_geometry(f"+{x}+{y}")
        lbl = tk.Label(
            self._tip, text=self._text,
            font=FONT_SMALL, fg=WH, bg=SB2,
            relief="flat", padx=8, pady=4,
            highlightthickness=1, highlightbackground=BORDER)
        lbl.pack()

    def _hide(self, _event=None):
        if self._tip:
            self._tip.destroy()
            self._tip = None


# ──────────────────────────────────────────────────────────────────────────────
#  INPUT DIALOG
# ──────────────────────────────────────────────────────────────────────────────
class _InputDialog(tk.Toplevel):
    def __init__(self, master: tk.Tk, title: str, prompt: str,
                 height: int = 4, initial: str = ""):
        super().__init__(master)
        self.title(title)
        self.configure(bg=BG)
        self.transient(master)
        self.grab_set()
        self.result: Optional[str] = None
        self.resizable(False, False)

        master.update_idletasks()
        w, h = 580, 230
        x = master.winfo_x() + master.winfo_width()  // 2 - w // 2
        y = master.winfo_y() + master.winfo_height() // 2 - h // 2
        self.geometry(f"{w}x{h}+{x}+{y}")

        tk.Frame(self, bg=BORDER, height=2).pack(fill="x")
        tk.Label(self, text=prompt, font=FONT_LABEL,
                 fg=WH, bg=BG).pack(padx=16, pady=(12, 4), anchor="w")

        self._txt = scrolledtext.ScrolledText(
            self, font=FONT_MONO, bg=SB, fg=WH,
            insertbackground=CY, relief="flat",
            height=height,
            highlightthickness=1,
            highlightbackground=BORDER,
            highlightcolor=CY)
        self._txt.pack(fill="x", padx=16)
        if initial:
            self._txt.insert("1.0", initial)

        bf = tk.Frame(self, bg=BG)
        bf.pack(pady=10)
        _make_btn(bf, "  OK  ", GR,    self._ok).pack(side="left", padx=8)
        _make_btn(bf, "Cancel", DM, self.destroy).pack(side="left", padx=8)

        self.bind("<Escape>", lambda _: self.destroy())
        self._txt.focus_set()
        master.wait_window(self)

    def _ok(self):
        self.result = self._txt.get("1.0", "end").strip()
        self.destroy()


# ──────────────────────────────────────────────────────────────────────────────
#  SHARED WIDGET FACTORIES
# ──────────────────────────────────────────────────────────────────────────────
def _make_btn(
    parent: tk.Widget,
    text:   str,
    colour: str,
    cmd:    Callable,
    **kw,
) -> tk.Button:
    btn = tk.Button(
        parent, text=text, font=FONT_BOLD,
        fg=colour, bg=BG,
        activeforeground=BG, activebackground=colour,
        relief="flat", cursor="hand2",
        bd=0, highlightthickness=1,
        highlightbackground=BORDER, highlightcolor=colour,
        padx=10, pady=5, command=cmd, **kw)
    btn.bind("<Enter>", lambda _e: btn.config(bg=colour, fg=BG))
    btn.bind("<Leave>", lambda _e: btn.config(bg=BG,     fg=colour))
    return btn

def _section_label(parent: tk.Widget, text: str, fg: str = YL):
    tk.Frame(parent, bg=BORDER, height=1).pack(fill="x", padx=10, pady=(8, 0))
    tk.Label(parent, text=f"┌─ {text}",
             font=FONT_BOLD, fg=fg, bg=SB,
             padx=10).pack(anchor="w", pady=(2, 1))


# ──────────────────────────────────────────────────────────────────────────────
#  CANVAS DRAWING UTILITIES
# ──────────────────────────────────────────────────────────────────────────────
def _ent_colour(ent: float) -> str:
    if ent >= 7.75: return GR
    if ent >= 6.50: return CY
    if ent >= 5.00: return YL
    if ent >= 3.00: return OR
    return RD

def _draw_grid_h(canvas: tk.Canvas, pad_l: int, pad_t: int,
                 chart_w: int, chart_h: int,
                 min_v: float, max_v: float, n_lines: int = 5):
    span = (max_v - min_v) or 1
    for i in range(n_lines + 1):
        frac = i / n_lines
        v    = min_v + frac * span
        y    = pad_t + chart_h * (1 - frac)
        canvas.create_line(pad_l, y, pad_l + chart_w, y,
                           fill=BORDER2, dash=(2, 5))
        canvas.create_text(pad_l - 6, y, text=f"{v:.1f}",
                           font=FONT_SMALL, fill=DM, anchor="e")
