

from __future__ import annotations
from .deps import Dict, List, Optional, Path, Tuple, csv, datetime, filedialog, hashlib, json, math, messagebox, os, scrolledtext, threading, time, tk, ttk
from .constants import ASCII_OWL, BG, BL, BORDER, CY, DEV, DM, FONT_BADGE, FONT_BOLD, FONT_LABEL, FONT_MONO, FONT_MONO_S, FONT_SMALL, GR, GRADES, MG, OR, PK, RD, SB, SB2, SITE, TOOL_NAME, VERSION, WH, YEAR, YL
from .engine import EntropyEngine
from .widgets import ToolTip, _InputDialog, _draw_grid_h, _ent_colour, _make_btn, _section_label

# ──────────────────────────────────────────────────────────────────────────────
#  MAIN APPLICATION
# ──────────────────────────────────────────────────────────────────────────────
class OEntropyApp(tk.Tk):

    def __init__(self):
        super().__init__()
        self.title(
            f"{TOOL_NAME}  ·  Entropy & Randomness Analyzer  ·  {SITE}"
        )
        self.geometry("1380x920")
        self.minsize(1100, 740)
        self.configure(bg=BG)

        # State
        self._history:     List[Dict] = []
        self._last_data:   Optional[bytes] = None
        self._last_report: Optional[Dict]  = None
        self._compare_data: Optional[bytes] = None
        self._busy         = False

        self._build_ui()
        self._configure_styles()

    # ──────────────────────────────────────────────────────────────────────────
    #  UI ASSEMBLY
    # ──────────────────────────────────────────────────────────────────────────
    def _build_ui(self):
        self._build_header()
        body = tk.Frame(self, bg=BG)
        body.pack(fill="both", expand=True)
        self._build_sidebar(body)
        tk.Frame(body, bg=BORDER, width=1).pack(side="left", fill="y")
        self._build_main(body)
        self._build_statusbar()

    def _configure_styles(self):
        s = ttk.Style()
        s.theme_use("clam")

        # Notebook
        s.configure("TNotebook",      background=BG,  borderwidth=0)
        s.configure("TNotebook.Tab",  background=SB,  foreground=DM,
                    font=FONT_BOLD,   padding=[16, 7], borderwidth=0)
        s.map("TNotebook.Tab",
              background=[("selected", BG)],
              foreground=[("selected", CY)])

        # Spinbox
        s.configure("TSpinbox", fieldbackground=SB, background=SB,
                    foreground=WH, arrowcolor=DM,
                    bordercolor=BORDER, lightcolor=BORDER,
                    darkcolor=BORDER)

        # Progressbar
        s.configure("Grade.Horizontal.TProgressbar",
                    troughcolor=BG, background=GR,
                    bordercolor=BORDER,
                    lightcolor=GR, darkcolor=GR)

        # Treeview
        s.configure("Hist.Treeview",
                    background=BG, foreground=WH,
                    fieldbackground=BG, rowheight=24,
                    font=FONT_SMALL, borderwidth=0)
        s.configure("Hist.Treeview.Heading",
                    background=SB2, foreground=YL,
                    font=FONT_BOLD, relief="flat")
        s.map("Hist.Treeview",
              background=[("selected", BORDER)],
              foreground=[("selected", CY)])

        # Scrollbar
        s.configure("Vertical.TScrollbar",
                    background=SB, troughcolor=BG,
                    arrowcolor=DM, bordercolor=BORDER)

    # ──────────────────────────────────────────────────────────────────────────
    #  HEADER
    # ──────────────────────────────────────────────────────────────────────────
    def _build_header(self):
        hdr = tk.Frame(self, bg=SB, height=68)
        hdr.pack(fill="x")
        hdr.pack_propagate(False)

        lf = tk.Frame(hdr, bg=SB)
        lf.pack(side="left", padx=20, pady=8)
        tk.Label(lf, text="◈ " + TOOL_NAME,
                 font=("Consolas", 20, "bold"), fg=CY, bg=SB).pack(side="left")
        tk.Label(lf,
                 text=f"  Entropy & Randomness Analyzer  ·  {VERSION}",
                 font=("Consolas", 11), fg=MG, bg=SB).pack(side="left", pady=2)

        rf = tk.Frame(hdr, bg=SB)
        rf.pack(side="right", padx=20)
        tk.Label(rf, text=f"{DEV}  ·  {SITE}  ·  {YEAR}",
                 font=FONT_SMALL, fg=DM, bg=SB).pack(anchor="e")
        tk.Label(rf, text="stdlib only  ·  no dependencies",
                 font=FONT_SMALL, fg=BORDER, bg=SB).pack(anchor="e")

        tk.Frame(self, bg=BORDER, height=1).pack(fill="x")

    # ──────────────────────────────────────────────────────────────────────────
    #  SIDEBAR
    # ──────────────────────────────────────────────────────────────────────────
    def _build_sidebar(self, parent: tk.Widget):
        sb = tk.Frame(parent, bg=SB, width=300)
        sb.pack(side="left", fill="y")
        sb.pack_propagate(False)

        # ── INPUT SOURCE ──────────────────────────────────────────────────────
        _section_label(sb, "INPUT SOURCE")
        sf = tk.Frame(sb, bg=SB)
        sf.pack(fill="x", padx=12, pady=4)

        btns = [
            ("📂  Analyze File",        CY, self._load_file,
             "Open any file for entropy analysis"),
            ("🔑  Key / Hex Input",      MG, self._analyze_hex,
             "Analyze a hex string, Base64 key, or raw text"),
            ("🎲  Generate Random Data", GR, self._gen_random,
             "Synthesize test data from selected RNG source"),
            ("📋  Paste Clipboard",      DM, self._paste_analyze,
             "Analyze text currently on clipboard"),
            ("⚖  Compare Two Buffers",  BL, self._compare_mode,
             "Load a second buffer and compare entropy metrics"),
        ]
        for text, col, cmd, tip in btns:
            btn = _make_btn(sf, text, col, cmd)
            btn.pack(fill="x", pady=2)
            ToolTip(btn, tip)

        # ── RNG SETTINGS ──────────────────────────────────────────────────────
        _section_label(sb, "RANDOM GENERATOR")
        rg = tk.Frame(sb, bg=SB)
        rg.pack(fill="x", padx=12, pady=4)

        tk.Label(rg, text="Size (bytes):", font=FONT_SMALL, fg=DM, bg=SB
                 ).pack(anchor="w")
        self._v_size = tk.IntVar(value=8192)
        ttk.Spinbox(rg, from_=64, to=4_000_000, increment=1024,
                    textvariable=self._v_size,
                    font=FONT_MONO, width=14).pack(anchor="w", pady=2)

        tk.Label(rg, text="Source:", font=FONT_SMALL, fg=DM, bg=SB
                 ).pack(anchor="w", pady=(4, 0))
        self._v_rng = tk.StringVar(value="os.urandom")
        rng_sources = [
            ("os.urandom",       "OS CSPRNG (best quality)"),
            ("hashlib chain",    "SHA-256 chain (deterministic CSPRNG)"),
            ("XOR pattern",      "XOR 0xA5 pattern (low entropy)"),
            ("Zero bytes",       "All zeros (entropy = 0)"),
            ("Alternating AA/55","0xAA / 0x55 alternation"),
            ("Repeating text",   "Repeating ASCII pattern"),
            ("Incremental",      "0x00 … 0xFF cyclic"),
        ]
        for src, tip in rng_sources:
            rb = tk.Radiobutton(rg, text=src, variable=self._v_rng, value=src,
                                font=FONT_SMALL, fg=DM, bg=SB,
                                activeforeground=WH, activebackground=SB,
                                selectcolor=BG)
            rb.pack(anchor="w")
            ToolTip(rb, tip)

        # ── ANALYSIS OPTIONS ──────────────────────────────────────────────────
        _section_label(sb, "ANALYSIS OPTIONS")
        ao = tk.Frame(sb, bg=SB)
        ao.pack(fill="x", padx=12, pady=4)

        for label, var_name, default, lo, hi, step in [
            ("Window (bytes):", "_v_window", 512,   64,    8192, 64),
            ("Step   (bytes):", "_v_step",   256,   32,    4096, 32),
            ("Block  (bytes):", "_v_block",  4096,  512,  65536, 512),
        ]:
            tk.Label(ao, text=label, font=FONT_SMALL, fg=DM, bg=SB
                     ).pack(anchor="w")
            var = tk.IntVar(value=default)
            setattr(self, var_name, var)
            ttk.Spinbox(ao, from_=lo, to=hi, increment=step,
                        textvariable=var, font=FONT_MONO, width=10
                        ).pack(anchor="w", pady=(0, 4))

        # ── LIVE METRICS ──────────────────────────────────────────────────────
        _section_label(sb, "LIVE METRICS")
        lm = tk.Frame(sb, bg=SB)
        lm.pack(fill="x", padx=12, pady=4)
        self._metric_lbls: Dict[str, tk.Label] = {}

        metrics = [
            ("entropy", "Shannon Entropy", CY),
            ("grade",   "Grade",           GR),
            ("chi",     "Chi-Square",      YL),
            ("pi",      "Monte Carlo π",   MG),
            ("serial",  "Serial Corr.",    DM),
            ("runs",    "Runs Z-Score",    BL),
            ("size",    "Data Size",       WH),
            ("magic",   "File Type",       OR),
        ]
        for key, label, col in metrics:
            row = tk.Frame(lm, bg=SB)
            row.pack(fill="x", pady=1)
            tk.Label(row, text=f"{label}:", font=FONT_SMALL,
                     fg=DM, bg=SB, width=16, anchor="w").pack(side="left")
            lbl = tk.Label(row, text="—", font=FONT_BOLD, fg=col, bg=SB)
            lbl.pack(side="left")
            self._metric_lbls[key] = lbl

        self._grade_bar = ttk.Progressbar(
            lm, orient="horizontal", mode="determinate",
            maximum=8.0, style="Grade.Horizontal.TProgressbar")
        self._grade_bar.pack(fill="x", pady=(4, 0))

        # ── EXPORT ────────────────────────────────────────────────────────────
        _section_label(sb, "EXPORT")
        exp = tk.Frame(sb, bg=SB)
        exp.pack(fill="x", padx=12, pady=4)
        export_btns = [
            ("💾  Export JSON",     DM, self._exp_json,   "Full structured report"),
            ("💾  Export TXT",      DM, self._exp_txt,    "Human-readable summary"),
            ("💾  Export CSV",      DM, self._exp_csv,    "Spreadsheet-friendly event table"),
            ("🗑   Clear History",  OR, self._clear_hist, "Remove all history entries"),
        ]
        for text, col, cmd, tip in export_btns:
            btn = _make_btn(exp, text, col, cmd)
            btn.pack(fill="x", pady=2)
            ToolTip(btn, tip)

    # ──────────────────────────────────────────────────────────────────────────
    #  MAIN NOTEBOOK
    # ──────────────────────────────────────────────────────────────────────────
    def _build_main(self, parent: tk.Widget):
        main = tk.Frame(parent, bg=BG)
        main.pack(side="left", fill="both", expand=True)

        self._nb = ttk.Notebook(main)
        self._nb.pack(fill="both", expand=True)

        tabs = [
            ("  OVERVIEW  ",          self._build_overview_tab),
            ("  BYTE DIST  ",         self._build_freq_tab),
            ("  ENTROPY TIMELINE  ",  self._build_timeline_tab),
            ("  BIGRAM HEATMAP  ",    self._build_bigram_tab),
            ("  HEX VIEWER  ",        self._build_hex_tab),
            ("  COMPARE  ",           self._build_compare_tab),
            ("  HISTORY  ",           self._build_history_tab),
            ("  ABOUT  ",             self._build_about_tab),
        ]
        for label, builder in tabs:
            frame = tk.Frame(self._nb, bg=BG)
            self._nb.add(frame, text=label)
            builder(frame)

    # ──────────────────────────────────────────────────────────────────────────
    #  STATUS BAR
    # ──────────────────────────────────────────────────────────────────────────
    def _build_statusbar(self):
        tk.Frame(self, bg=BORDER, height=1).pack(fill="x")
        bar = tk.Frame(self, bg=SB, height=26)
        bar.pack(fill="x")
        bar.pack_propagate(False)

        self._dot = tk.Label(bar, text="●", font=FONT_SMALL, fg=GR, bg=SB)
        self._dot.pack(side="left", padx=(12, 4))
        self._status_lbl = tk.Label(
            bar, text="Ready — load a file, generate data, or paste input",
            font=FONT_SMALL, fg=DM, bg=SB)
        self._status_lbl.pack(side="left")

        self._prog = ttk.Progressbar(bar, orient="horizontal",
                                     mode="indeterminate", length=120)
        self._prog.pack(side="right", padx=12, pady=4)

        tk.Label(bar, text=f"{TOOL_NAME}  ·  {DEV}  ·  {SITE}",
                 font=FONT_SMALL, fg=BORDER, bg=SB).pack(side="right", padx=12)

    # ──────────────────────────────────────────────────────────────────────────
    #  OVERVIEW TAB
    # ──────────────────────────────────────────────────────────────────────────
    def _build_overview_tab(self, parent: tk.Widget):
        top = tk.Frame(parent, bg=SB, height=30)
        top.pack(fill="x")
        top.pack_propagate(False)
        self._ov_lbl = tk.Label(
            top, text="┌─ OVERVIEW  ·  No data loaded",
            font=FONT_BOLD, fg=YL, bg=SB, padx=12)
        self._ov_lbl.pack(side="left", pady=4)

        # Grade badge row
        badge_row = tk.Frame(parent, bg=BG)
        badge_row.pack(fill="x", padx=14, pady=14)

        self._badge_lbl = tk.Label(
            badge_row, text="—",
            font=FONT_BADGE, fg=BORDER, bg=BG, width=3)
        self._badge_lbl.pack(side="left")

        badge_info = tk.Frame(badge_row, bg=BG)
        badge_info.pack(side="left", padx=20)

        self._entropy_big_lbl = tk.Label(
            badge_info, text="Shannon Entropy:  —",
            font=("Consolas", 19, "bold"), fg=CY, bg=BG)
        self._entropy_big_lbl.pack(anchor="w")

        self._classify_lbl = tk.Label(
            badge_info, text="Classification:  —",
            font=FONT_LABEL, fg=WH, bg=BG)
        self._classify_lbl.pack(anchor="w", pady=2)

        self._grade_desc_lbl = tk.Label(
            badge_info, text="Grade:  —",
            font=FONT_LABEL, fg=DM, bg=BG)
        self._grade_desc_lbl.pack(anchor="w")

        self._magic_lbl = tk.Label(
            badge_info, text="File type:  —",
            font=FONT_SMALL, fg=OR, bg=BG)
        self._magic_lbl.pack(anchor="w")

        tk.Frame(parent, bg=BORDER, height=1).pack(fill="x", padx=14)

        # Stats grid (2 × 4)
        grid = tk.Frame(parent, bg=BG)
        grid.pack(fill="x", padx=14, pady=10)
        self._stat_cards: Dict[str, tk.Label] = {}

        stat_defs = [
            ("Chi-Square",     "chi_square",     YL),
            ("Chi Verdict",    "chi_verdict",    WH),
            ("Chi p (approx)", "chi_p_approx",   DM),
            ("Monte Carlo π",  "monte_carlo_pi", MG),
            ("π Error %",      "pi_error_pct",   DM),
            ("π Samples",      "pi_samples",     DM),
            ("Serial Corr.",   "serial_corr",    CY),
            ("Runs Z-Score",   "runs_z",         BL),
        ]
        for idx, (label, key, col) in enumerate(stat_defs):
            card = tk.Frame(grid, bg=SB2, padx=12, pady=8)
            card.grid(row=idx // 4, column=idx % 4, padx=4, pady=4, sticky="ew")
            grid.columnconfigure(idx % 4, weight=1)
            tk.Label(card, text=label, font=FONT_SMALL,
                     fg=DM, bg=SB2).pack(anchor="w")
            lbl = tk.Label(card, text="—", font=FONT_BOLD, fg=col, bg=SB2)
            lbl.pack(anchor="w")
            self._stat_cards[key] = lbl

        # Detailed text output
        out_hdr = tk.Frame(parent, bg=SB, height=28)
        out_hdr.pack(fill="x")
        out_hdr.pack_propagate(False)
        tk.Label(out_hdr, text="┌─ DETAILED REPORT",
                 font=FONT_BOLD, fg=YL, bg=SB, padx=12).pack(side="left", pady=4)

        # Copy-report button
        _make_btn(out_hdr, "⎘ Copy", DM,
                  self._copy_overview).pack(side="right", padx=8, pady=2)

        self._overview_text = scrolledtext.ScrolledText(
            parent, font=FONT_MONO_S, bg=BG, fg=WH,
            relief="flat", padx=12, pady=6,
            highlightthickness=1,
            highlightbackground=BORDER,
            highlightcolor=BORDER,
            state="disabled")
        self._overview_text.pack(fill="both", expand=True)

        for tag, fg_, font_ in [
            ("head",  YL,  FONT_BOLD),
            ("key",   CY,  FONT_BOLD),
            ("val",   WH,  FONT_MONO_S),
            ("good",  GR,  FONT_BOLD),
            ("warn",  OR,  FONT_MONO_S),
            ("bad",   RD,  FONT_BOLD),
            ("hash",  DM,  FONT_SMALL),
            ("info",  BL,  FONT_MONO_S),
        ]:
            self._overview_text.tag_config(tag, foreground=fg_, font=font_)

    # ──────────────────────────────────────────────────────────────────────────
    #  BYTE FREQUENCY TAB
    # ──────────────────────────────────────────────────────────────────────────
    def _build_freq_tab(self, parent: tk.Widget):
        top = tk.Frame(parent, bg=SB, height=30)
        top.pack(fill="x")
        top.pack_propagate(False)
        tk.Label(top, text="┌─ BYTE FREQUENCY DISTRIBUTION  (0x00 – 0xFF)",
                 font=FONT_BOLD, fg=YL, bg=SB, padx=12).pack(side="left", pady=4)

        ctrl = tk.Frame(parent, bg=BG)
        ctrl.pack(fill="x", padx=14, pady=6)

        self._v_freq_mode = tk.StringVar(value="bar")
        for txt, val, tip in [
            ("Bar Chart",    "bar",  "Vertical bar per byte value"),
            ("Heat Row",     "heat", "Single-row colour intensity map"),
            ("Scatter Plot", "dot",  "Frequency scatter (log scale)"),
        ]:
            rb = tk.Radiobutton(
                ctrl, text=txt, variable=self._v_freq_mode, value=val,
                font=FONT_SMALL, fg=DM, bg=BG,
                activeforeground=WH, activebackground=BG,
                selectcolor=SB, command=self._redraw_freq)
            rb.pack(side="left", padx=10)
            ToolTip(rb, tip)

        self._v_freq_log = tk.BooleanVar(value=False)
        cb = tk.Checkbutton(ctrl, text="Log scale", variable=self._v_freq_log,
                            font=FONT_SMALL, fg=DM, bg=BG,
                            activeforeground=WH, activebackground=BG,
                            selectcolor=SB, command=self._redraw_freq)
        cb.pack(side="left", padx=10)

        self._freq_canvas = tk.Canvas(parent, bg=BG, relief="flat",
                                       highlightthickness=0)
        self._freq_canvas.pack(fill="both", expand=True, padx=14, pady=(0, 10))
        self._freq_canvas.bind("<Configure>", lambda _e: self._redraw_freq())
        self._freq_canvas.bind("<Motion>",    self._freq_mouse_move)

        self._freq_tooltip_lbl = tk.Label(
            parent, text="", font=FONT_SMALL, fg=CY, bg=SB,
            padx=6, pady=2)
        self._freq_tooltip_lbl.pack(side="bottom", anchor="w", padx=14)

    # ──────────────────────────────────────────────────────────────────────────
    #  ENTROPY TIMELINE TAB
    # ──────────────────────────────────────────────────────────────────────────
    def _build_timeline_tab(self, parent: tk.Widget):
        top = tk.Frame(parent, bg=SB, height=30)
        top.pack(fill="x")
        top.pack_propagate(False)
        tk.Label(top, text="┌─ ENTROPY TIMELINE  (sliding window)",
                 font=FONT_BOLD, fg=YL, bg=SB, padx=12).pack(side="left", pady=4)

        ctrl = tk.Frame(parent, bg=BG)
        ctrl.pack(fill="x", padx=14, pady=4)
        _make_btn(ctrl, "⟳ Recompute", CY,
                  self._recompute_timeline).pack(side="left", padx=4)
        self._v_show_mean  = tk.BooleanVar(value=True)
        self._v_show_fill  = tk.BooleanVar(value=True)
        for txt, var, tip in [
            ("Show mean",  self._v_show_mean,  "Draw horizontal mean-entropy line"),
            ("Fill area",  self._v_show_fill,  "Shade area under curve"),
        ]:
            cb = tk.Checkbutton(ctrl, text=txt, variable=var,
                                font=FONT_SMALL, fg=DM, bg=BG,
                                activeforeground=WH, activebackground=BG,
                                selectcolor=SB, command=self._redraw_timeline)
            cb.pack(side="left", padx=8)
            ToolTip(cb, tip)

        self._timeline_canvas = tk.Canvas(parent, bg=BG, relief="flat",
                                           highlightthickness=0)
        self._timeline_canvas.pack(fill="both", expand=True, padx=14, pady=(0, 10))
        self._timeline_canvas.bind("<Configure>",  lambda _e: self._redraw_timeline())
        self._timeline_canvas.bind("<Motion>",      self._timeline_mouse_move)

        self._timeline_info = tk.Label(
            parent, text="", font=FONT_SMALL, fg=DM, bg=SB, padx=6, pady=2)
        self._timeline_info.pack(side="bottom", anchor="w", padx=14)

    # ──────────────────────────────────────────────────────────────────────────
    #  BIGRAM HEATMAP TAB
    # ──────────────────────────────────────────────────────────────────────────
    def _build_bigram_tab(self, parent: tk.Widget):
        top = tk.Frame(parent, bg=SB, height=30)
        top.pack(fill="x")
        top.pack_propagate(False)
        tk.Label(top, text="┌─ BIGRAM HEATMAP  (16×16 high-nibble pairs)",
                 font=FONT_BOLD, fg=YL, bg=SB, padx=12).pack(side="left", pady=4)

        info = tk.Frame(parent, bg=BG)
        info.pack(fill="x", padx=14, pady=6)
        tk.Label(info,
                 text=(
                     "Random data → uniform grid (no bias).  "
                     "Structured data → visible diagonal / cluster patterns.  "
                     "Brighter cell = more frequent pair."
                 ),
                 font=FONT_SMALL, fg=DM, bg=BG).pack(side="left")

        ctrl = tk.Frame(parent, bg=BG)
        ctrl.pack(fill="x", padx=14)
        self._v_bigram_scheme = tk.StringVar(value="cyan")
        for scheme, tip in [
            ("cyan",    "Cyan-tinted (default)"),
            ("thermal", "Thermal yellow-red gradient"),
            ("green",   "Green terminal style"),
        ]:
            rb = tk.Radiobutton(ctrl, text=scheme.capitalize(),
                                variable=self._v_bigram_scheme, value=scheme,
                                font=FONT_SMALL, fg=DM, bg=BG,
                                activeforeground=WH, activebackground=BG,
                                selectcolor=SB, command=self._redraw_bigram)
            rb.pack(side="left", padx=8)
            ToolTip(rb, tip)

        self._bigram_canvas = tk.Canvas(parent, bg=BG, relief="flat",
                                         highlightthickness=0)
        self._bigram_canvas.pack(fill="both", expand=True, padx=14, pady=(4, 10))
        self._bigram_canvas.bind("<Configure>", lambda _e: self._redraw_bigram())
        self._bigram_canvas.bind("<Motion>",    self._bigram_mouse_move)

        self._bigram_info = tk.Label(
            parent, text="", font=FONT_SMALL, fg=CY, bg=SB, padx=6, pady=2)
        self._bigram_info.pack(side="bottom", anchor="w", padx=14)

    # ──────────────────────────────────────────────────────────────────────────
    #  HEX VIEWER TAB
    # ──────────────────────────────────────────────────────────────────────────
    def _build_hex_tab(self, parent: tk.Widget):
        top = tk.Frame(parent, bg=SB, height=30)
        top.pack(fill="x")
        top.pack_propagate(False)
        tk.Label(top, text="┌─ HEX VIEWER  (first 16 KB  ·  colour = entropy of 16-byte row)",
                 font=FONT_BOLD, fg=YL, bg=SB, padx=12).pack(side="left", pady=4)

        _make_btn(top, "⎘ Copy Hex", DM,
                  self._copy_hex).pack(side="right", padx=8, pady=2)

        self._hex_text = scrolledtext.ScrolledText(
            parent, font=("Consolas", 9), bg=BG, fg=WH,
            relief="flat", padx=10, pady=6,
            highlightthickness=1,
            highlightbackground=BORDER,
            highlightcolor=BORDER,
            state="disabled")
        self._hex_text.pack(fill="both", expand=True, padx=6, pady=6)

        for tag, col_ in [
            ("h_good",   GR),
            ("h_ok",     CY),
            ("h_warn",   YL),
            ("h_low",    OR),
            ("h_bad",    RD),
            ("h_offset", DM),
            ("h_ascii",  MG),
        ]:
            self._hex_text.tag_config(tag, foreground=col_)

    # ──────────────────────────────────────────────────────────────────────────
    #  COMPARE TAB
    # ──────────────────────────────────────────────────────────────────────────
    def _build_compare_tab(self, parent: tk.Widget):
        top = tk.Frame(parent, bg=SB, height=30)
        top.pack(fill="x")
        top.pack_propagate(False)
        tk.Label(top, text="┌─ COMPARE  ·  Side-by-side entropy metrics",
                 font=FONT_BOLD, fg=YL, bg=SB, padx=12).pack(side="left", pady=4)

        ctrl = tk.Frame(parent, bg=BG)
        ctrl.pack(fill="x", padx=14, pady=8)
        _make_btn(ctrl, "📂 Load Buffer B", BL,
                  self._load_compare_file).pack(side="left", padx=4)
        _make_btn(ctrl, "🔑 Hex/Key Buffer B", MG,
                  self._compare_hex_input).pack(side="left", padx=4)

        self._compare_text = scrolledtext.ScrolledText(
            parent, font=FONT_MONO_S, bg=BG, fg=WH,
            relief="flat", padx=12, pady=6,
            highlightthickness=1,
            highlightbackground=BORDER,
            state="disabled")
        self._compare_text.pack(fill="both", expand=True)

        for tag, col_ in [
            ("head", YL), ("key", CY), ("val", WH),
            ("good", GR), ("warn", OR), ("bad", RD),
            ("a_win", GR), ("b_win", BL),
        ]:
            self._compare_text.tag_config(tag, foreground=col_)

    # ──────────────────────────────────────────────────────────────────────────
    #  HISTORY TAB
    # ──────────────────────────────────────────────────────────────────────────
    def _build_history_tab(self, parent: tk.Widget):
        top = tk.Frame(parent, bg=SB, height=30)
        top.pack(fill="x")
        top.pack_propagate(False)
        tk.Label(top, text="┌─ ANALYSIS HISTORY",
                 font=FONT_BOLD, fg=YL, bg=SB, padx=12).pack(side="left", pady=4)
        _make_btn(top, "⟳ Re-analyze", CY,
                  self._reanalyze_selected).pack(side="right", padx=8, pady=2)
        _make_btn(top, "✘ Remove",     RD,
                  self._remove_selected).pack(side="right", padx=4, pady=2)

        cols = ("ts", "source", "size", "entropy", "grade",
                "chi_v", "magic", "classification")
        self._hist_tree = ttk.Treeview(
            parent, columns=cols, show="headings",
            style="Hist.Treeview")

        col_defs = [
            ("ts",             "Timestamp",      130),
            ("source",         "Source",         155),
            ("size",           "Size (B)",        90),
            ("entropy",        "Entropy",         90),
            ("grade",          "Grade",           60),
            ("chi_v",          "Chi Verdict",    200),
            ("magic",          "File Type",      140),
            ("classification", "Classification", 260),
        ]
        for col, hdr, w in col_defs:
            self._hist_tree.heading(col, text=hdr,
                                    command=lambda c=col: self._sort_hist(c))
            self._hist_tree.column(col, width=w, anchor="w")

        vs = ttk.Scrollbar(parent, orient="vertical",
                           command=self._hist_tree.yview)
        hs = ttk.Scrollbar(parent, orient="horizontal",
                           command=self._hist_tree.xview)
        self._hist_tree.configure(yscrollcommand=vs.set,
                                  xscrollcommand=hs.set)
        self._hist_tree.pack(fill="both", expand=True, side="top")
        vs.pack(side="right", fill="y")
        hs.pack(side="bottom", fill="x")

        for g, col_ in [
            ("A+", GR), ("A", GR), ("B+", CY), ("B", CY),
            ("C", YL),  ("D", OR), ("E", PK),  ("F", RD),
        ]:
            self._hist_tree.tag_configure(g, foreground=col_)

        self._hist_sort_col  = ""
        self._hist_sort_rev  = False

    # ──────────────────────────────────────────────────────────────────────────
    #  ABOUT TAB
    # ──────────────────────────────────────────────────────────────────────────
    def _build_about_tab(self, parent: tk.Widget):
        f = tk.Frame(parent, bg=BG)
        f.pack(expand=True)

        tk.Label(f, text=ASCII_OWL,
                 font=("Consolas", 14), fg=CY, bg=BG,
                 justify="center").pack(pady=20)
        tk.Label(f, text=TOOL_NAME,
                 font=("Consolas", 30, "bold"), fg=CY, bg=BG).pack()
        tk.Label(f, text="Entropy & Randomness Analyzer",
                 font=("Consolas", 13), fg=MG, bg=BG).pack(pady=4)
        tk.Frame(f, bg=BORDER, height=1, width=380).pack(pady=8)

        info = [
            ("Version",   VERSION),
            ("Developer", DEV),
            ("Website",   SITE),
            ("Year",      YEAR),
            ("Engine",    "Pure Python stdlib — zero pip dependencies"),
            ("Tests",     "Shannon · Chi-Square · Monte Carlo π · Serial Corr. · Runs"),
            ("Visuals",   "Frequency · Timeline · Bigram Heatmap · Hex Viewer"),
        ]
        for label, val in info:
            row = tk.Frame(f, bg=BG)
            row.pack(pady=1)
            tk.Label(row, text=f"{label}:", font=FONT_BOLD,
                     fg=DM, bg=BG, width=14, anchor="e").pack(side="left")
            tk.Label(row, text=val, font=FONT_LABEL,
                     fg=WH, bg=BG).pack(side="left", padx=6)

        tk.Frame(f, bg=BORDER, height=1, width=380).pack(pady=12)
        tk.Label(f, text="Grade Scale", font=FONT_BOLD, fg=YL, bg=BG).pack()
        for threshold, letter, col_, desc in GRADES:
            row = tk.Frame(f, bg=BG)
            row.pack()
            tk.Label(row, text=f"  {letter:<3}", font=FONT_BOLD,
                     fg=col_, bg=BG, width=5).pack(side="left")
            tk.Label(row, text=f"≥ {threshold:.2f}  —  {desc}",
                     font=FONT_SMALL, fg=DM, bg=BG).pack(side="left")

    # ──────────────────────────────────────────────────────────────────────────
    #  DATA LOADERS
    # ──────────────────────────────────────────────────────────────────────────
    def _load_file(self):
        fp = filedialog.askopenfilename(title="Select file to analyze")
        if not fp:
            return
        self._set_status(f"Loading {Path(fp).name} …", OR)

        def _read():
            try:
                data = Path(fp).read_bytes()
                self.after(0, lambda: self._run_analysis(data, Path(fp).name))
            except Exception as ex:
                self.after(0, lambda ex=ex: self._set_status(f"Read error: {ex}", RD))

        threading.Thread(target=_read, daemon=True).start()

    def _analyze_hex(self, initial: str = ""):
        dlg = _InputDialog(self, "Enter Key / Hex String",
                           "Paste hex string, Base64 key, or raw text:",
                           height=4, initial=initial)
        if not dlg.result:
            return
        txt = dlg.result.strip().replace(" ", "").replace("\n", "")
        try:
            data   = bytes.fromhex(txt)
            source = f"hex:{txt[:20]}…"
        except ValueError:
            try:
                import base64 as _b64
                data   = _b64.urlsafe_b64decode(txt + "===")
                source = f"b64:{txt[:20]}…"
            except Exception:
                data   = dlg.result.encode("utf-8", errors="replace")
                source = "text input"
        self._run_analysis(data, source)

    def _gen_random(self):
        size = max(64, self._v_size.get())
        src  = self._v_rng.get()
        self._set_status(f"Generating {size:,}B from [{src}] …", OR)

        def _gen():
            if src == "os.urandom":
                data = os.urandom(size)
            elif src == "hashlib chain":
                out  = b""
                seed = os.urandom(32)
                while len(out) < size:
                    seed = hashlib.sha256(seed).digest()
                    out += seed
                data = out[:size]
            elif src == "XOR pattern":
                data = bytes([(i ^ 0xA5) & 0xFF for i in range(size)])
            elif src == "Zero bytes":
                data = bytes(size)
            elif src == "Alternating AA/55":
                data = bytes([0xAA if i % 2 == 0 else 0x55 for i in range(size)])
            elif src == "Repeating text":
                pat  = b"OWLSec entropy test pattern. "
                data = (pat * (size // len(pat) + 1))[:size]
            elif src == "Incremental":
                data = bytes(i % 256 for i in range(size))
            else:
                data = os.urandom(size)
            self.after(0, lambda: self._run_analysis(data, f"[{src}] {size:,}B"))

        threading.Thread(target=_gen, daemon=True).start()

    def _paste_analyze(self):
        try:
            clip = self.clipboard_get().strip()
        except Exception:
            self._set_status("Clipboard is empty.", OR)
            return
        if not clip:
            self._set_status("Clipboard is empty.", OR)
            return
        self._run_analysis(clip.encode("utf-8", errors="replace"), "clipboard")

    def _compare_mode(self):
        """Prompt user to first ensure primary buffer, then load Buffer B."""
        if not self._last_data:
            messagebox.showinfo(
                TOOL_NAME,
                "Load or generate the primary buffer (Buffer A) first, "
                "then use Compare to load Buffer B.")
            return
        self._load_compare_file()

    def _load_compare_file(self):
        fp = filedialog.askopenfilename(title="Select Buffer B")
        if not fp:
            return

        def _read():
            try:
                data = Path(fp).read_bytes()
                self.after(0, lambda: self._set_compare(data, Path(fp).name))
            except Exception as ex:
                self.after(0, lambda ex=ex: self._set_status(f"Read error: {ex}", RD))

        threading.Thread(target=_read, daemon=True).start()

    def _compare_hex_input(self):
        dlg = _InputDialog(self, "Buffer B — Key / Hex",
                           "Paste hex string, Base64 key, or raw text:", height=4)
        if not dlg.result:
            return
        txt = dlg.result.strip().replace(" ", "").replace("\n", "")
        try:
            data   = bytes.fromhex(txt)
            source = f"hex:{txt[:20]}…"
        except ValueError:
            try:
                import base64 as _b64
                data   = _b64.urlsafe_b64decode(txt + "===")
                source = f"b64:{txt[:20]}…"
            except Exception:
                data   = dlg.result.encode()
                source = "text"
        self._set_compare(data, source)

    def _set_compare(self, data: bytes, name: str):
        self._compare_data = data
        self._nb.select(5)   # switch to Compare tab
        self._draw_compare(name)

    def _draw_compare(self, b_name: str):
        if not self._last_data or not self._compare_data:
            return
        a_rep = EntropyEngine.full_report(self._last_data)
        b_rep = EntropyEngine.full_report(self._compare_data)
        a_name = self._last_report.get("source", "Buffer A") \
                 if self._last_report else "Buffer A"

        t = self._compare_text
        t.config(state="normal")
        t.delete("1.0", "end")

        def w(txt, tag="val"):
            t.insert("end", txt, tag)

        w(f"\n  ╔{'═'*64}╗\n", "head")
        w(f"  ║  OEntropy Compare Report{' '*39}║\n", "head")
        w(f"  ╚{'═'*64}╝\n\n", "head")

        rows = [
            ("Source",       a_name,                        b_name),
            ("Size (bytes)", f"{a_rep['size']:,}",           f"{b_rep['size']:,}"),
            ("Shannon",      f"{a_rep['entropy']:.8f}",      f"{b_rep['entropy']:.8f}"),
            ("Grade",        a_rep["grade"],                  b_rep["grade"]),
            ("Chi-Square",   f"{a_rep['chi_square']:.4f}",   f"{b_rep['chi_square']:.4f}"),
            ("Chi Verdict",  a_rep["chi_verdict"][:30],       b_rep["chi_verdict"][:30]),
            ("MC π",         f"{a_rep['monte_carlo_pi']:.6f}",f"{b_rep['monte_carlo_pi']:.6f}"),
            ("π Error %",    f"{a_rep['pi_error_pct']:.4f}",  f"{b_rep['pi_error_pct']:.4f}"),
            ("Serial Corr.", f"{a_rep['serial_corr']:.6f}",   f"{b_rep['serial_corr']:.6f}"),
            ("Runs Z",       str(a_rep["runs_z"]),             str(b_rep["runs_z"])),
            ("Magic",        a_rep["magic"],                   b_rep["magic"]),
            ("MD5",          a_rep["md5"][:16] + "…",          b_rep["md5"][:16] + "…"),
        ]
        w(f"  {'Metric':<18}{'Buffer A':<36}{'Buffer B'}\n", "key")
        w(f"  {'─'*18}{'─'*36}{'─'*36}\n", "head")

        for metric, va, vb in rows:
            better: Optional[str] = None
            try:
                fa, fb = float(va.replace(",", "")), float(vb.replace(",", ""))
                if metric in ("Shannon",):
                    better = "a" if fa >= fb else "b"
                if metric in ("π Error %", "Serial Corr."):
                    better = "a" if abs(fa) <= abs(fb) else "b"
            except Exception:
                pass

            a_tag = "a_win" if better == "a" else "val"
            b_tag = "b_win" if better == "b" else "val"

            w(f"  {metric:<18}", "key")
            w(f"{va:<36}", a_tag)
            w(f"{vb}\n", b_tag)

        diff = abs(a_rep["entropy"] - b_rep["entropy"])
        w(f"\n  ┌─ Summary ──────────────────────────────────────────\n", "head")
        w(f"  │  Entropy delta : ", "key")
        w(f"{diff:.8f} bits/byte\n",
          "good" if diff < 0.05 else "warn" if diff < 0.5 else "bad")
        winner = "A" if a_rep["entropy"] >= b_rep["entropy"] else "B"
        w(f"  │  Higher entropy: ", "key")
        w(f"Buffer {winner}\n", "a_win" if winner == "A" else "b_win")
        w(f"  └───────────────────────────────────────────────────\n", "head")

        t.config(state="disabled")

    # ──────────────────────────────────────────────────────────────────────────
    #  CORE ANALYSIS PIPELINE
    # ──────────────────────────────────────────────────────────────────────────
    def _run_analysis(self, data: bytes, source: str):
        if self._busy:
            self._set_status("Analysis in progress — please wait…", OR)
            return
        self._busy = True
        self._last_data = data
        self._set_status(f"Analysing {len(data):,} bytes from [{source}] …", OR)
        self._prog.start(12)

        def _work():
            try:
                t0  = time.monotonic()
                rep = EntropyEngine.full_report(data)
                rep["source"]  = source
                rep["ts"]      = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                rep["elapsed"] = time.monotonic() - t0

                win  = max(64,  min(self._v_window.get(), len(data) // 2 or 64))
                step = max(16,  min(self._v_step.get(),   win // 2))
                blk  = max(512, min(self._v_block.get(),  len(data) // 4 or 512))

                rep["sliding"] = EntropyEngine.sliding_window(data, win, step)
                rep["blocks"]  = EntropyEngine.block_entropy(data, blk)
                rep["bigram"]  = EntropyEngine.bigram_matrix(data)

                self.after(0, lambda: self._display_report(rep))
            except Exception as ex:
                self.after(0, lambda ex=ex: self._set_status(f"Analysis error: {ex}", RD))
            finally:
                self.after(0, self._prog.stop)
                self._busy = False

        threading.Thread(target=_work, daemon=True).start()

    def _display_report(self, rep: Dict):
        self._last_report = rep
        ent = rep["entropy"]
        g, gc, gd = rep["grade"], rep["grade_col"], rep["grade_desc"]

        # ── Sidebar live metrics ───────────────────────────────────────────────
        self._metric_lbls["entropy"].config(
            text=f"{ent:.6f} bits/byte", fg=gc)
        self._metric_lbls["grade"].config(text=g, fg=gc)
        self._metric_lbls["chi"].config(
            text=f"{rep['chi_square']:.2f}")
        self._metric_lbls["pi"].config(
            text=f"{rep['monte_carlo_pi']:.6f}  (err {rep['pi_error_pct']:.3f}%)")
        self._metric_lbls["serial"].config(
            text=f"{rep['serial_corr']:.6f}")
        self._metric_lbls["runs"].config(
            text=f"{rep['runs_z']}  ({rep['runs_verdict'][:20]})")
        self._metric_lbls["size"].config(
            text=f"{rep['size']:,} bytes")
        self._metric_lbls["magic"].config(
            text=rep["magic"])
        self._grade_bar["value"] = ent

        # ── Badge ──────────────────────────────────────────────────────────────
        self._badge_lbl.config(text=g, fg=gc)
        self._entropy_big_lbl.config(
            text=f"Shannon Entropy:  {ent:.6f} bits/byte", fg=gc)
        self._classify_lbl.config(
            text=f"Classification:  {rep['classification']}", fg=WH)
        self._grade_desc_lbl.config(
            text=f"Grade:  {gd}", fg=gc)
        self._magic_lbl.config(
            text=f"File type:  {rep['magic']}", fg=OR)

        # ── Stat cards ─────────────────────────────────────────────────────────
        self._stat_cards["chi_square"].config(
            text=f"{rep['chi_square']:.4f}")
        self._stat_cards["chi_verdict"].config(
            text=rep["chi_verdict"][:36],
            fg=GR if "Random" in rep["chi_verdict"] else OR)
        self._stat_cards["chi_p_approx"].config(
            text=f"{rep['chi_p_approx']:.4f}")
        self._stat_cards["monte_carlo_pi"].config(
            text=f"{rep['monte_carlo_pi']:.8f}")
        self._stat_cards["pi_error_pct"].config(
            text=f"{rep['pi_error_pct']:.4f}%",
            fg=GR if rep["pi_error_pct"] < 1 else OR)
        self._stat_cards["pi_samples"].config(
            text=f"{rep['pi_samples']:,}")
        self._stat_cards["serial_corr"].config(
            text=f"{rep['serial_corr']:.6f}",
            fg=GR if abs(rep["serial_corr"]) < 0.05 else OR)
        self._stat_cards["runs_z"].config(
            text=str(rep["runs_z"]),
            fg=GR if abs(rep.get("runs_z", 99)) < 1.96 else OR)

        # ── Overview header ────────────────────────────────────────────────────
        self._ov_lbl.config(
            text=f"┌─ OVERVIEW  ·  {rep['source']}  ·  {rep['size']:,} B")

        # ── Detailed text ──────────────────────────────────────────────────────
        self._write_overview(rep)
        self._write_hex_view(self._last_data or b"")

        # ── Charts ─────────────────────────────────────────────────────────────
        self._redraw_freq()
        self._redraw_timeline()
        self._redraw_bigram()

        # ── History ────────────────────────────────────────────────────────────
        self._history.append(rep)
        self._hist_tree.insert("end", "",
            values=(
                rep["ts"], rep["source"],
                f"{rep['size']:,}",
                f"{ent:.4f}",
                g,
                rep["chi_verdict"][:30],
                rep["magic"],
                rep["classification"],
            ),
            tags=(g,))

        self._set_status(
            f"Done  ·  {rep['source']}  ·  "
            f"Entropy={ent:.4f}  Grade={g}  "
            f"({rep.get('elapsed',0)*1000:.0f} ms)",
            gc)

    # ──────────────────────────────────────────────────────────────────────────
    #  DETAILED TEXT WRITER
    # ──────────────────────────────────────────────────────────────────────────
    def _write_overview(self, rep: Dict):
        t = self._overview_text
        t.config(state="normal")
        t.delete("1.0", "end")

        def w(txt: str, tag: str = "val"):
            t.insert("end", txt, tag)

        W = 64
        w(f"\n  ╔{'═'*W}╗\n", "head")
        w(f"  ║{'  OEntropy Analysis Report — ' + SITE:<{W}}║\n", "head")
        w(f"  ╚{'═'*W}╝\n\n", "head")

        w(f"  Source         : ", "key"); w(f"{rep['source']}\n")
        w(f"  Timestamp      : ", "key"); w(f"{rep['ts']}\n")
        w(f"  Elapsed        : ", "key"); w(f"{rep.get('elapsed',0)*1000:.1f} ms\n")
        w(f"  Data Size      : ", "key"); w(f"{rep['size']:,} bytes\n")
        w(f"  File Magic     : ", "key"); w(f"{rep['magic']}\n\n", "info")

        ent = rep["entropy"]
        etag = "good" if ent > 7.5 else "warn" if ent > 4 else "bad"
        w(f"  ┌── Entropy ──────────────────────────────────────────\n", "head")
        w(f"  │  Shannon Entropy   : ", "key"); w(f"{ent:.8f} bits/byte\n", etag)
        w(f"  │  Max possible      : ", "key"); w("8.00000000 bits/byte\n")
        w(f"  │  Grade             : ", "key")
        w(f"{rep['grade']}  —  {rep['grade_desc']}\n", etag)
        w(f"  │  Classification    : ", "key"); w(f"{rep['classification']}\n")
        w(f"  └─────────────────────────────────────────────────────\n\n", "head")

        w(f"  ┌── Statistical Tests ─────────────────────────────────\n", "head")
        chi_t = "good" if "Random" in rep["chi_verdict"] else "warn"
        w(f"  │  Chi-Square        : ", "key")
        w(f"{rep['chi_square']:.6f}  →  {rep['chi_verdict']}\n", chi_t)
        w(f"  │  Chi p (approx)    : ", "key")
        w(f"{rep['chi_p_approx']:.4f}\n")

        pi_t = "good" if rep["pi_error_pct"] < 1 else "warn"
        w(f"  │  Monte Carlo π     : ", "key")
        w(f"{rep['monte_carlo_pi']:.8f}  "
          f"(error {rep['pi_error_pct']:.6f}%  samples={rep['pi_samples']:,})\n", pi_t)

        sc_t = "good" if abs(rep["serial_corr"]) < 0.05 else "warn"
        w(f"  │  Serial Corr.      : ", "key")
        w(f"{rep['serial_corr']:.8f}  "
          f"({'low correlation' if abs(rep['serial_corr']) < 0.05 else 'HIGH correlation'})\n",
          sc_t)

        rz_t = "good" if abs(rep["runs_z"]) < 1.96 else "warn"
        w(f"  │  Runs Z-score      : ", "key")
        w(f"{rep['runs_z']}  →  {rep['runs_verdict']}\n", rz_t)
        w(f"  └─────────────────────────────────────────────────────\n\n", "head")

        freq  = rep["byte_freq"]
        total = rep["size"] or 1
        max_f = max(freq) or 1
        top12 = sorted(range(256), key=lambda i: -freq[i])[:12]
        w(f"  ┌── Top 12 Bytes ──────────────────────────────────────\n", "head")
        for b in top12:
            bar = "█" * int(freq[b] / max_f * 28)
            pct = freq[b] / total * 100
            w(f"  │  0x{b:02X} ({b:3d})  {freq[b]:>8,}  ({pct:5.2f}%)  {bar}\n")
        w(f"  └─────────────────────────────────────────────────────\n\n", "head")

        w(f"  ┌── Digests ──────────────────────────────────────────\n", "head")
        w(f"  │  MD5    : ", "key"); w(f"{rep['md5']}\n",    "hash")
        w(f"  │  SHA-1  : ", "key"); w(f"{rep['sha1']}\n",   "hash")
        w(f"  │  SHA-256: ", "key"); w(f"{rep['sha256']}\n", "hash")
        w(f"  └─────────────────────────────────────────────────────\n", "head")

        t.config(state="disabled")

    # ──────────────────────────────────────────────────────────────────────────
    #  HEX VIEW WRITER
    # ──────────────────────────────────────────────────────────────────────────
    def _write_hex_view(self, data: bytes):
        t = self._hex_text
        t.config(state="normal")
        t.delete("1.0", "end")

        MAX_BYTES = 16 * 1024
        view = data[:MAX_BYTES]
        ROW  = 16

        for off in range(0, len(view), ROW):
            chunk = view[off: off + ROW]
            ent   = EntropyEngine.shannon(chunk)

            etag = (
                "h_good" if ent >= 7.5 else
                "h_ok"   if ent >= 6.0 else
                "h_warn" if ent >= 4.0 else
                "h_low"  if ent >= 2.0 else
                "h_bad"
            )

            # offset
            t.insert("end", f"  {off:08X}  ", "h_offset")
            # hex bytes
            hex_str = " ".join(f"{b:02X}" for b in chunk)
            hex_str += "   " * (ROW - len(chunk))
            t.insert("end", hex_str + "  ", etag)
            # ASCII
            ascii_str = "".join(chr(b) if 0x20 <= b < 0x7F else "." for b in chunk)
            t.insert("end", ascii_str + "\n", "h_ascii")

        if len(data) > MAX_BYTES:
            t.insert("end",
                     f"\n  … {len(data) - MAX_BYTES:,} more bytes not shown "
                     f"(display limited to 16 KB)\n",
                     "h_offset")

        t.config(state="disabled")

    # ──────────────────────────────────────────────────────────────────────────
    #  CANVAS REDRAWS
    # ──────────────────────────────────────────────────────────────────────────
    def _redraw_freq(self):
        c = self._freq_canvas
        c.delete("all")
        if not self._last_report:
            return
        freq  = self._last_report["byte_freq"]
        total = self._last_report["size"] or 1
        max_f = max(freq) or 1

        W = c.winfo_width()  or 800
        H = c.winfo_height() or 400
        if W < 20 or H < 20:
            return

        pad_l, pad_r, pad_t, pad_b = 55, 14, 20, 44
        chart_w = W - pad_l - pad_r
        chart_h = H - pad_t - pad_b

        mode     = self._v_freq_mode.get()
        use_log  = self._v_freq_log.get()

        expected = total / 256.0

        def _height(f: int) -> float:
            if use_log:
                return math.log1p(f) / math.log1p(max_f) * chart_h
            return f / max_f * chart_h

        if mode == "bar":
            bw = chart_w / 256
            # expected line
            exp_h = _height(int(expected))
            exp_y = pad_t + chart_h - exp_h
            c.create_line(pad_l, exp_y, W - pad_r, exp_y,
                          fill=DM, dash=(4, 4), width=1)
            c.create_text(W - pad_r - 2, exp_y - 6,
                          text="expected", font=FONT_SMALL, fill=DM, anchor="e")

            for i, f in enumerate(freq):
                x0  = pad_l + i * bw
                h   = _height(f)
                y0  = pad_t + chart_h - h
                ratio = f / expected if expected else 0
                bar_col = (RD if ratio > 2.0 else
                           OR if ratio > 1.5 else
                           YL if ratio > 1.2 else
                           MG if ratio < 0.4 else
                           CY)
                c.create_rectangle(x0, y0, x0 + max(bw - 0.5, 0.5),
                                   pad_t + chart_h, fill=bar_col, outline="")

            for i in range(0, 256, 32):
                x = pad_l + i * bw
                c.create_text(x, H - pad_b + 14, text=f"0x{i:02X}",
                              font=FONT_SMALL, fill=DM, anchor="n")

        elif mode == "heat":
            cell = chart_w / 256
            row_h = min(chart_h, 72)
            for i, f in enumerate(freq):
                intensity = int(f / max_f * 255)
                col_hex   = f"#{intensity:02x}{intensity // 4:02x}{min(255, intensity):02x}"
                x0 = pad_l + i * cell
                c.create_rectangle(x0, pad_t, x0 + cell + 0.5,
                                   pad_t + row_h, fill=col_hex, outline="")
            for i in range(0, 256, 32):
                x = pad_l + i * cell
                c.create_text(x, pad_t + row_h + 14, text=f"0x{i:02X}",
                              font=FONT_SMALL, fill=DM, anchor="n")

        else:  # dot / scatter
            bw = chart_w / 256
            for i, f in enumerate(freq):
                x  = pad_l + i * bw + bw / 2
                h  = _height(f)
                y  = pad_t + chart_h - h
                r  = max(1, bw * 0.35)
                ratio = f / expected if expected else 0
                dot_col = (RD if ratio > 2.0 else
                           OR if ratio > 1.5 else
                           CY if ratio > 0.5 else MG)
                c.create_oval(x - r, y - r, x + r, y + r,
                              fill=dot_col, outline="")

        # Y-axis
        c.create_line(pad_l, pad_t, pad_l, pad_t + chart_h, fill=BORDER)
        c.create_line(pad_l, pad_t + chart_h, W - pad_r, pad_t + chart_h, fill=BORDER)
        c.create_text(14, pad_t + chart_h // 2,
                      text="Count" + (" (log)" if use_log else ""),
                      font=FONT_SMALL, fill=DM, angle=90)

    def _freq_mouse_move(self, event: tk.Event):
        if not self._last_report:
            return
        W      = self._freq_canvas.winfo_width() or 800
        pad_l  = 55
        chart_w = W - 55 - 14
        i = int((event.x - pad_l) / chart_w * 256)
        if 0 <= i < 256:
            f   = self._last_report["byte_freq"][i]
            pct = f / (self._last_report["size"] or 1) * 100
            self._freq_tooltip_lbl.config(
                text=f"0x{i:02X}  ({i})  count={f:,}  ({pct:.3f}%)")

    def _redraw_timeline(self):
        c = self._timeline_canvas
        c.delete("all")
        if not self._last_report:
            return
        points = self._last_report.get("sliding", [])
        if len(points) < 2:
            c.create_text(
                (c.winfo_width() or 400) // 2,
                (c.winfo_height() or 200) // 2,
                text="Not enough data for sliding window",
                font=FONT_MONO_S, fill=DM)
            return

        W = c.winfo_width()  or 900
        H = c.winfo_height() or 320
        if W < 20 or H < 20:
            return

        pad_l, pad_r, pad_t, pad_b = 58, 22, 26, 48
        chart_w = W - pad_l - pad_r
        chart_h = H - pad_t - pad_b

        offsets  = [p[0] for p in points]
        entropies = [p[1] for p in points]
        min_e = max(0.0, min(entropies) - 0.2)
        max_e = min(8.0, max(entropies) + 0.2)
        span  = (max_e - min_e) or 0.001
        max_off = offsets[-1] or 1

        def px(off: int, ent: float) -> Tuple[float, float]:
            x = pad_l + (off / max_off) * chart_w
            y = pad_t + chart_h - ((ent - min_e) / span) * chart_h
            return x, y

        _draw_grid_h(c, pad_l, pad_t, chart_w, chart_h, min_e, max_e, 5)

        if self._v_show_fill.get():
            pts_flat = [pad_l, pad_t + chart_h]
            for off, ent in points:
                x, y = px(off, ent)
                pts_flat += [x, y]
            pts_flat += [W - pad_r, pad_t + chart_h]
            c.create_polygon(pts_flat, fill="#0e2a1d", outline="")

        # Colour-coded line segments
        for i in range(len(points) - 1):
            x0, y0 = px(points[i][0],     points[i][1])
            x1, y1 = px(points[i + 1][0], points[i + 1][1])
            avg    = (points[i][1] + points[i + 1][1]) / 2
            lc     = _ent_colour(avg)
            c.create_line(x0, y0, x1, y1, fill=lc, width=2)

        # Mean line
        if self._v_show_mean.get():
            mean_e = sum(entropies) / len(entropies)
            my = pad_t + chart_h - ((mean_e - min_e) / span) * chart_h
            c.create_line(pad_l, my, W - pad_r, my,
                          fill=MG, dash=(6, 3), width=1)
            c.create_text(W - pad_r - 4, my - 9,
                          text=f"μ={mean_e:.3f}", font=FONT_SMALL,
                          fill=MG, anchor="e")

        # Axes
        c.create_line(pad_l, pad_t, pad_l, pad_t + chart_h, fill=BORDER)
        c.create_line(pad_l, pad_t + chart_h,
                      W - pad_r, pad_t + chart_h, fill=BORDER)

        # X labels
        for frac in [0, 0.25, 0.5, 0.75, 1.0]:
            off = int(frac * max_off)
            x   = pad_l + frac * chart_w
            lbl = f"{off//1024}K" if off >= 1024 else str(off)
            c.create_text(x, H - pad_b + 14, text=lbl,
                          font=FONT_SMALL, fill=DM, anchor="n")

        # Title
        c.create_text(W // 2, pad_t - 8,
                      text=(f"Entropy over offset  ·  "
                            f"window={self._v_window.get()}B  "
                            f"step={self._v_step.get()}B  "
                            f"points={len(points)}"),
                      font=FONT_SMALL, fill=DM, anchor="s")

    def _timeline_mouse_move(self, event: tk.Event):
        if not self._last_report:
            return
        points = self._last_report.get("sliding", [])
        if not points:
            return
        W       = self._timeline_canvas.winfo_width() or 900
        pad_l   = 58
        chart_w = W - pad_l - 22
        max_off = points[-1][0] or 1
        if chart_w <= 0:
            return
        off = int((event.x - pad_l) / chart_w * max_off)
        # Find nearest point
        nearest = min(points, key=lambda p: abs(p[0] - off))
        self._timeline_info.config(
            text=f"Offset={nearest[0]:,}  Entropy={nearest[1]:.6f}")

    def _recompute_timeline(self):
        if self._last_data and self._last_report:
            win  = max(64,  min(self._v_window.get(), len(self._last_data) // 2 or 64))
            step = max(16,  min(self._v_step.get(),   win // 2))
            self._last_report["sliding"] = EntropyEngine.sliding_window(
                self._last_data, win, step)
            self._redraw_timeline()

    def _redraw_bigram(self):
        c = self._bigram_canvas
        c.delete("all")
        if not self._last_report:
            return
        mat = self._last_report.get("bigram")
        if not mat:
            return

        W = c.winfo_width()  or 560
        H = c.winfo_height() or 560
        if W < 20 or H < 20:
            return

        size = min(W, H) - 80
        cell = size / 16
        ox   = (W - size) // 2
        oy   = 34
        scheme = self._v_bigram_scheme.get()

        flat_vals = [mat[r][col_] for r in range(16) for col_ in range(16)]
        max_v     = max(flat_vals) or 1

        for r in range(16):
            for col_ in range(16):
                v   = mat[r][col_]
                t   = v / max_v
                if scheme == "cyan":
                    rc = int(t * 16);  gc_ = int(t * 197); bc = int(t * 207)
                elif scheme == "thermal":
                    rc = min(255, int(t * 255 * 2))
                    gc_ = max(0, min(255, int((t - 0.5) * 510)))
                    bc = 0
                else:  # green
                    rc = 0;  gc_ = min(255, int(t * 255)); bc = 0
                colour = f"#{rc:02x}{gc_:02x}{bc:02x}"
                x0 = ox + col_ * cell
                y0 = oy + r    * cell
                c.create_rectangle(x0, y0, x0 + cell, y0 + cell,
                                   fill=colour, outline=BG, width=0)

        # Labels
        hex_nibs = [f"{i:X}" for i in range(16)]
        for i in range(16):
            c.create_text(ox + i * cell + cell / 2, oy - 14,
                          text=hex_nibs[i], font=FONT_SMALL, fill=DM)
            c.create_text(ox - 14, oy + i * cell + cell / 2,
                          text=hex_nibs[i], font=FONT_SMALL, fill=DM)

        c.create_text(ox + size / 2, oy + size + 18,
                      text="Next-byte high nibble →",
                      font=FONT_SMALL, fill=DM)
        c.create_text(ox - 30, oy + size / 2,
                      text="Cur ↓", font=FONT_SMALL, fill=DM, angle=90)

        # Colour scale legend
        lw = 160
        lx = W - lw - 10
        ly = oy
        for i in range(lw):
            t   = i / lw
            if scheme == "cyan":
                col_ = f"#{int(t*16):02x}{int(t*197):02x}{int(t*207):02x}"
            elif scheme == "thermal":
                col_ = f"#{min(255,int(t*510)):02x}{max(0,min(255,int((t-0.5)*510))):02x}00"
            else:
                col_ = f"#00{min(255,int(t*255)):02x}00"
            c.create_line(lx + i, ly, lx + i, ly + 12, fill=col_)
        c.create_text(lx,      ly + 20, text="0",   font=FONT_SMALL, fill=DM, anchor="w")
        c.create_text(lx + lw, ly + 20, text="max", font=FONT_SMALL, fill=DM, anchor="e")

    def _bigram_mouse_move(self, event: tk.Event):
        if not self._last_report:
            return
        mat = self._last_report.get("bigram")
        if not mat:
            return
        W  = self._bigram_canvas.winfo_width()  or 560
        H  = self._bigram_canvas.winfo_height() or 560
        sz = min(W, H) - 80
        if sz <= 0:
            return
        cell = sz / 16
        ox   = (W - sz) // 2
        oy   = 34
        col_ = int((event.x - ox) / cell)
        row  = int((event.y - oy) / cell)
        if 0 <= row < 16 and 0 <= col_ < 16:
            v = mat[row][col_]
            self._bigram_info.config(
                text=(f"Pair  0x{row:X}?→0x{col_:X}?  "
                      f"count={v:,}"))

    # ──────────────────────────────────────────────────────────────────────────
    #  HISTORY MANAGEMENT
    # ──────────────────────────────────────────────────────────────────────────
    def _sort_hist(self, col: str):
        items = [(self._hist_tree.set(k, col), k)
                 for k in self._hist_tree.get_children("")]
        rev = (self._hist_sort_col == col and not self._hist_sort_rev)
        try:
            items.sort(key=lambda t: float(t[0].replace(",", "")), reverse=rev)
        except ValueError:
            items.sort(key=lambda t: t[0], reverse=rev)
        for idx, (_, k) in enumerate(items):
            self._hist_tree.move(k, "", idx)
        self._hist_sort_col = col
        self._hist_sort_rev = rev

    def _reanalyze_selected(self):
        sel = self._hist_tree.selection()
        if not sel:
            self._set_status("Select a history row first.", OR)
            return
        idx   = self._hist_tree.index(sel[0])
        entry = self._history[idx] if idx < len(self._history) else None
        if entry is None:
            return
        source = entry.get("source", "")
        if Path(source).is_file():
            try:
                data = Path(source).read_bytes()
            except OSError as ex:
                self._set_status(f"Read error: {ex}", RD)
                return
            self._run_analysis(data, source)
        else:
            self._set_status(
                f"Source file not available for re-analysis: {source}", OR)

    def _remove_selected(self):
        sel = self._hist_tree.selection()
        for item in sel:
            idx = self._hist_tree.index(item)
            self._hist_tree.delete(item)
            if idx < len(self._history):
                self._history.pop(idx)

    def _clear_hist(self):
        self._history.clear()
        for item in self._hist_tree.get_children():
            self._hist_tree.delete(item)
        self._set_status("History cleared.", DM)

    # ──────────────────────────────────────────────────────────────────────────
    #  COPY HELPERS
    # ──────────────────────────────────────────────────────────────────────────
    def _copy_overview(self):
        if not self._last_report:
            return
        txt = self._overview_text.get("1.0", "end")
        self.clipboard_clear()
        self.clipboard_append(txt)
        self._set_status("Overview text copied to clipboard.", GR)

    def _copy_hex(self):
        txt = self._hex_text.get("1.0", "end")
        self.clipboard_clear()
        self.clipboard_append(txt)
        self._set_status("Hex view copied to clipboard.", GR)

    # ──────────────────────────────────────────────────────────────────────────
    #  EXPORT
    # ──────────────────────────────────────────────────────────────────────────
    def _safe_records(self) -> List[Dict]:
        exclude = {"byte_freq", "sliding", "blocks", "bigram",
                   "grade_col"}
        return [{k: v for k, v in r.items() if k not in exclude}
                for r in self._history]

    def _exp_json(self):
        if not self._history:
            messagebox.showinfo(TOOL_NAME, "No history to export.")
            return
        fn = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON", "*.json")],
            initialfile=f"oentropy_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json")
        if not fn:
            return
        try:
            Path(fn).write_text(
                json.dumps({
                    "tool":     TOOL_NAME, "version": VERSION,
                    "dev":      DEV,       "site":    SITE,
                    "exported": datetime.now().isoformat(),
                    "records":  self._safe_records(),
                }, indent=2, ensure_ascii=False),
                encoding="utf-8")
            self._set_status(f"JSON exported → {fn}", GR)
        except Exception as ex:
            messagebox.showerror(TOOL_NAME, f"Export failed:\n{ex}")

    def _exp_txt(self):
        if not self._last_report:
            messagebox.showinfo(TOOL_NAME, "No analysis result yet.")
            return
        fn = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text", "*.txt")],
            initialfile=f"oentropy_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt")
        if not fn:
            return
        rep = self._last_report
        lines = [
            f"{TOOL_NAME} {VERSION}  —  {DEV}  ·  {SITE}",
            "=" * 66,
            f"Source             : {rep['source']}",
            f"Timestamp          : {rep['ts']}",
            f"Size               : {rep['size']:,} bytes",
            f"File Magic         : {rep['magic']}",
            "",
            f"Shannon Entropy    : {rep['entropy']:.8f} bits/byte",
            f"Grade              : {rep['grade']}  —  {rep['grade_desc']}",
            f"Classification     : {rep['classification']}",
            "",
            f"Chi-Square         : {rep['chi_square']:.6f}",
            f"Chi Verdict        : {rep['chi_verdict']}",
            f"Chi p (approx)     : {rep['chi_p_approx']:.4f}",
            f"Monte Carlo π      : {rep['monte_carlo_pi']:.8f}",
            f"π Error %          : {rep['pi_error_pct']:.6f}",
            f"π Samples          : {rep['pi_samples']:,}",
            f"Serial Correlation : {rep['serial_corr']:.8f}",
            f"Runs Z-score       : {rep['runs_z']}",
            f"Runs Verdict       : {rep['runs_verdict']}",
            "",
            f"MD5                : {rep['md5']}",
            f"SHA-1              : {rep['sha1']}",
            f"SHA-256            : {rep['sha256']}",
        ]
        try:
            Path(fn).write_text("\n".join(lines), encoding="utf-8")
            self._set_status(f"TXT exported → {fn}", GR)
        except Exception as ex:
            messagebox.showerror(TOOL_NAME, f"Export failed:\n{ex}")

    def _exp_csv(self):
        if not self._history:
            messagebox.showinfo(TOOL_NAME, "No history to export.")
            return
        fn = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV", "*.csv")],
            initialfile=f"oentropy_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv")
        if not fn:
            return
        records = self._safe_records()
        if not records:
            return
        try:
            with open(fn, "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=list(records[0].keys()),
                                        extrasaction="ignore")
                writer.writeheader()
                writer.writerows(records)
            self._set_status(f"CSV exported → {fn}", GR)
        except Exception as ex:
            messagebox.showerror(TOOL_NAME, f"Export failed:\n{ex}")

    # ──────────────────────────────────────────────────────────────────────────
    #  STATUS
    # ──────────────────────────────────────────────────────────────────────────
    def _set_status(self, text: str, col: str = DM):
        self._dot.config(fg=col)
        self._status_lbl.config(text=text, fg=col)
