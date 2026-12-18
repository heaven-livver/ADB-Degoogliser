from pathlib import Path
import shutil
import subprocess
import tempfile
import threading
import tkinter as tk
from tkinter import messagebox, ttk

try:
    import customtkinter as ctk
    HAS_CTK = True
except ImportError:
    HAS_CTK = False

try:
    from PIL import Image
    HAS_PIL = True
except ImportError:
    HAS_PIL = False


LOGO_FILENAME = "logo.png"

PACKAGES = [
    ("com.google.android.youtube", "safe", "YouTube app"),
    ("com.google.android.gm", "safe", "Gmail app"),
    ("com.google.android.apps.tachyon", "safe", "Google Meet / Duo"),
    ("com.google.android.music", "safe", "Google Play Music (legacy)"),
    ("com.google.android.apps.docs", "safe", "Google Drive / Docs"),
    ("com.google.android.apps.maps", "safe", "Google Maps"),
    ("com.google.android.videos", "safe", "Google TV / Play Movies"),
    ("com.google.android.apps.photos", "safe", "Google Photos"),
    ("com.google.android.googlequicksearchbox", "caution", "Google Search / Assistant"),
    ("com.google.android.marvin.talkback", "caution", "TalkBack screen reader"),
    ("com.google.android.tts", "caution", "Text-to-Speech engine"),
    ("com.google.android.printservice.recommendation", "caution", "Print service recommendation"),
    ("com.google.android.syncadapters.contacts", "caution", "Contacts sync adapter"),
    ("com.google.android.syncadapters.calendar", "caution", "Calendar sync adapter"),
    ("com.google.android.backuptransport", "caution", "Google Backup Transport"),
    ("com.google.android.onetimeinitializer", "caution", "One-time initializer"),
    ("com.google.android.partnersetup", "caution", "Partner setup service"),
    ("com.google.android.configupdater", "caution", "Config updater"),
    ("com.google.android.ext.services", "critical", "System extension services"),
    ("com.google.android.ext.shared", "critical", "Shared system library"),
    ("com.google.android.overlay.managedprovisioning", "critical", "Managed provisioning overlay"),
    ("com.google.android.overlay.settingsProvider", "critical", "Settings provider overlay"),
    ("com.google.android.apps.work.oobconfig", "critical", "Enterprise OOB config"),
    ("com.google.android.setupwizard", "critical", "Setup Wizard (boot/reset)"),
    ("com.google.android.overlay.gmsconfig", "critical", "GMS configuration overlay"),
    ("com.google.android.webview", "critical", "Android System WebView"),
    ("com.google.android.packageinstaller", "critical", "Package installer"),
    ("com.google.android.gms", "critical", "Google Play Services"),
    ("com.google.android.gsf", "critical", "Google Services Framework"),
]

# 80bee inspired dark carbon + warm honey/amber palette
THEME = {
    "bg": "#0c0d10",
    "panel": "#13151b",
    "card": "#181b22",
    "elevated": "#20242e",
    "border": "#282d3a",
    "text": "#f8fafc",
    "subtext": "#9ca3af",
    "honey": "#f59e0b",
    "honey_bright": "#fbbf24",
    "honey_hover": "#d97706",
    "honey_dark": "#452706",
    "danger": "#ef4444",
    "danger_hover": "#dc2626",
}

RISK_META = {
    "safe": {
        "label": "SAFE",
        "accent": "#22c55e",
        "pill_bg": "#112b1c",
        "pill_fg": "#86efac",
        "card_bg": "#141917",
        "card_sel": "#19241e",
        "border": "#223329",
    },
    "caution": {
        "label": "CAUTION",
        "accent": "#f59e0b",
        "pill_bg": "#362107",
        "pill_fg": "#fcd34d",
        "card_bg": "#1b1711",
        "card_sel": "#262015",
        "border": "#382d1b",
    },
    "critical": {
        "label": "CRITICAL",
        "accent": "#ef4444",
        "pill_bg": "#381014",
        "pill_fg": "#fca5a5",
        "card_bg": "#1c1215",
        "card_sel": "#29171c",
        "border": "#3d2027",
    },
}


def resolve_logo_path() -> Path | None:
    script_dir = Path(__file__).resolve().parent
    candidates = [
        script_dir / LOGO_FILENAME,
        Path.cwd() / LOGO_FILENAME,
    ]
    for path in candidates:
        if path.is_file():
            return path
    return None


class BeeDebloaterApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Android Degoogliser")
        self.root.geometry("1160x780")
        self.root.minsize(940, 640)

        self.check_vars = {}
        self.row_widgets = {}
        self.is_running = False
        self.search_query = ""
        self.active_filter = "All"
        self.console_visible = True
        self.logo_path = resolve_logo_path()
        self.header_logo_img = None
        self.window_icon_img = None
        self._temp_ico_path = None

        self._apply_window_icon()
        self._build_ui()
        self.root.after(150, self._apply_window_icon)
        self.root.after(200, self.check_device_status)

    def _apply_window_icon(self):
        if not self.logo_path:
            return
        try:
            if HAS_PIL:
                base_img = Image.open(self.logo_path).convert("RGBA")
                from PIL import ImageTk
                icon_64 = base_img.resize((64, 64), Image.Resampling.LANCZOS)
                self.window_icon_img = ImageTk.PhotoImage(icon_64)
                self.root.iconphoto(True, self.window_icon_img)

                if self._temp_ico_path is None:
                    tmp_ico = Path(tempfile.gettempdir()) / "android_degoogliser_logo.ico"
                    base_img.save(
                        tmp_ico,
                        format="ICO",
                        sizes=[(16, 16), (32, 32), (48, 48), (64, 64)],
                    )
                    self._temp_ico_path = tmp_ico
                if self._temp_ico_path and self._temp_ico_path.is_file():
                    self.root.wm_iconbitmap(default=str(self._temp_ico_path))
                    self.root.wm_iconbitmap(str(self._temp_ico_path))
            else:
                self.window_icon_img = tk.PhotoImage(file=str(self.logo_path))
                self.root.iconphoto(True, self.window_icon_img)
        except Exception:
            pass

    def _get_header_logo(self, size=34):
        if not self.logo_path:
            return None
        try:
            if HAS_CTK and HAS_PIL:
                pil_img = Image.open(self.logo_path).convert("RGBA")
                self.header_logo_img = ctk.CTkImage(light_image=pil_img, dark_image=pil_img, size=(size, size))
                return self.header_logo_img
            if HAS_PIL:
                from PIL import ImageTk
                pil_img = Image.open(self.logo_path).convert("RGBA").resize((size, size), Image.Resampling.LANCZOS)
                self.header_logo_img = ImageTk.PhotoImage(pil_img)
                return self.header_logo_img
            self.header_logo_img = tk.PhotoImage(file=str(self.logo_path))
            return self.header_logo_img
        except Exception:
            return None

    def _build_ui(self):
        if HAS_CTK:
            self._build_ctk_ui()
        else:
            self._build_fallback_ui()

    def _build_ctk_ui(self):
        self.root.configure(fg_color=THEME["bg"])
        self.root.grid_columnconfigure(1, weight=1)
        self.root.grid_rowconfigure(1, weight=1)

        # ================= TOP HEADER BAR =================
        top_bar = ctk.CTkFrame(
            self.root,
            height=64,
            corner_radius=0,
            fg_color=THEME["panel"],
            border_width=1,
            border_color=THEME["border"],
        )
        top_bar.grid(row=0, column=0, columnspan=2, sticky="ew")
        top_bar.grid_columnconfigure(1, weight=1)

        brand_box = ctk.CTkFrame(top_bar, fg_color="transparent")
        brand_box.grid(row=0, column=0, padx=20, pady=12, sticky="w")

        logo_img = self._get_header_logo(size=34)
        if logo_img is not None:
            ctk.CTkLabel(
                brand_box,
                image=logo_img,
                text="",
            ).pack(side="left", padx=(0, 10))
        else:
            ctk.CTkLabel(
                brand_box,
                text="⬡",
                font=ctk.CTkFont(size=20, weight="bold"),
                text_color=THEME["honey_bright"],
            ).pack(side="left", padx=(0, 6))

        ctk.CTkLabel(
            brand_box,
            text="Android Degoogliser",
            font=ctk.CTkFont(size=17, weight="bold"),
            text_color=THEME["honey_bright"],
        ).pack(side="left")

        # Live selection breakdown chips in header
        chips_frame = ctk.CTkFrame(top_bar, fg_color="transparent")
        chips_frame.grid(row=0, column=1, padx=12, pady=12)

        self.chip_safe = ctk.CTkLabel(
            chips_frame,
            text="Safe: 0",
            font=ctk.CTkFont(size=11, weight="bold"),
            fg_color=RISK_META["safe"]["pill_bg"],
            text_color=RISK_META["safe"]["pill_fg"],
            corner_radius=8,
            padx=10,
            pady=4,
        )
        self.chip_safe.pack(side="left", padx=4)

        self.chip_caution = ctk.CTkLabel(
            chips_frame,
            text="Caution: 0",
            font=ctk.CTkFont(size=11, weight="bold"),
            fg_color=RISK_META["caution"]["pill_bg"],
            text_color=RISK_META["caution"]["pill_fg"],
            corner_radius=8,
            padx=10,
            pady=4,
        )
        self.chip_caution.pack(side="left", padx=4)

        self.chip_critical = ctk.CTkLabel(
            chips_frame,
            text="Critical: 0",
            font=ctk.CTkFont(size=11, weight="bold"),
            fg_color=RISK_META["critical"]["pill_bg"],
            text_color=RISK_META["critical"]["pill_fg"],
            corner_radius=8,
            padx=10,
            pady=4,
        )
        self.chip_critical.pack(side="left", padx=4)

        # Device badge + toggle log
        right_top = ctk.CTkFrame(top_bar, fg_color="transparent")
        right_top.grid(row=0, column=2, padx=20, pady=12, sticky="e")

        self.status_pill = ctk.CTkLabel(
            right_top,
            text="● Checking...",
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color=THEME["elevated"],
            text_color=THEME["subtext"],
            corner_radius=10,
            padx=12,
            pady=6,
        )
        self.status_pill.pack(side="left", padx=(0, 8))

        ctk.CTkButton(
            right_top,
            text="↻ Refresh",
            width=88,
            height=32,
            corner_radius=9,
            fg_color=THEME["honey"],
            hover_color=THEME["honey_hover"],
            text_color="#111216",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self.check_device_status,
        ).pack(side="left", padx=(0, 8))

        self.toggle_log_btn = ctk.CTkButton(
            right_top,
            text="Console: ON",
            width=96,
            height=32,
            corner_radius=9,
            fg_color="transparent",
            hover_color=THEME["elevated"],
            border_width=1,
            border_color=THEME["border"],
            text_color=THEME["subtext"],
            font=ctk.CTkFont(size=11, weight="bold"),
            command=self.toggle_console,
        ).pack(side="left")

        # ================= LEFT SIDEBAR =================
        sidebar = ctk.CTkFrame(
            self.root,
            width=248,
            corner_radius=0,
            fg_color=THEME["panel"],
            border_width=1,
            border_color=THEME["border"],
        )
        sidebar.grid(row=1, column=0, sticky="nsew")
        sidebar.grid_propagate(False)
        sidebar.grid_rowconfigure(8, weight=1)

        ctk.CTkLabel(
            sidebar,
            text="TIER SELECTION",
            font=ctk.CTkFont(size=10, weight="bold"),
            text_color=THEME["honey"],
        ).grid(row=0, column=0, padx=20, pady=(18, 6), sticky="w")

        ctk.CTkButton(
            sidebar,
            text="Safe",
            height=36,
            corner_radius=10,
            fg_color="#15803d",
            hover_color="#166534",
            text_color="#ffffff",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=lambda: self.select_by_tiers({"safe"}),
        ).grid(row=1, column=0, padx=16, pady=3, sticky="ew")

        ctk.CTkButton(
            sidebar,
            text="Safe + Caution",
            height=36,
            corner_radius=10,
            fg_color=THEME["honey"],
            hover_color=THEME["honey_hover"],
            text_color="#111216",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=lambda: self.select_by_tiers({"safe", "caution"}),
        ).grid(row=2, column=0, padx=16, pady=3, sticky="ew")

        ctk.CTkButton(
            sidebar,
            text="Safe + Caution + Critical",
            height=36,
            corner_radius=10,
            fg_color=THEME["danger"],
            hover_color=THEME["danger_hover"],
            text_color="#ffffff",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=lambda: self.select_by_tiers({"safe", "caution", "critical"}),
        ).grid(row=3, column=0, padx=16, pady=3, sticky="ew")

        ctk.CTkLabel(
            sidebar,
            text="OTHER ACTIONS",
            font=ctk.CTkFont(size=10, weight="bold"),
            text_color=THEME["subtext"],
        ).grid(row=4, column=0, padx=20, pady=(14, 6), sticky="w")

        ctk.CTkButton(
            sidebar,
            text="⊞  Select Filtered",
            height=34,
            corner_radius=10,
            fg_color=THEME["elevated"],
            hover_color="#2a2f3d",
            border_width=1,
            border_color=THEME["border"],
            text_color=THEME["text"],
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self.select_visible,
        ).grid(row=5, column=0, padx=16, pady=3, sticky="ew")

        ctk.CTkButton(
            sidebar,
            text="✕  Clear Selection",
            height=34,
            corner_radius=10,
            fg_color="transparent",
            hover_color=THEME["elevated"],
            border_width=1,
            border_color=THEME["border"],
            text_color=THEME["subtext"],
            font=ctk.CTkFont(size=12),
            command=self.clear_selection,
        ).grid(row=6, column=0, padx=16, pady=3, sticky="ew")

        warn_box = ctk.CTkFrame(
            sidebar,
            corner_radius=12,
            fg_color="#1d170e",
            border_width=1,
            border_color="#4a3512",
        )
        warn_box.grid(row=7, column=0, padx=16, pady=(14, 6), sticky="ew")

        ctk.CTkLabel(
            warn_box,
            text="⬡ User 0 ADB Mode",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=THEME["honey_bright"],
        ).pack(anchor="w", padx=12, pady=(8, 2))

        ctk.CTkLabel(
            warn_box,
            text="Removes packages for user 0 without root. Most can be restored via install-existing.",
            font=ctk.CTkFont(size=11),
            text_color="#d6c7ad",
            wraplength=188,
            justify="left",
        ).pack(anchor="w", padx=12, pady=(0, 8))

        counter_card = ctk.CTkFrame(
            sidebar,
            corner_radius=14,
            fg_color=THEME["card"],
            border_width=1,
            border_color=THEME["border"],
        )
        counter_card.grid(row=9, column=0, padx=16, pady=14, sticky="ew")

        self.selected_big_lbl = ctk.CTkLabel(
            counter_card,
            text="0",
            font=ctk.CTkFont(size=28, weight="bold"),
            text_color=THEME["honey_bright"],
        )
        self.selected_big_lbl.pack(anchor="w", padx=14, pady=(10, 0))

        ctk.CTkLabel(
            counter_card,
            text=f"selected out of {len(PACKAGES)} packages",
            font=ctk.CTkFont(size=11),
            text_color=THEME["subtext"],
        ).pack(anchor="w", padx=14, pady=(0, 12))

        # ================= MAIN WORKSPACE =================
        workspace = ctk.CTkFrame(self.root, fg_color="transparent")
        workspace.grid(row=1, column=1, padx=18, pady=16, sticky="nsew")
        workspace.grid_columnconfigure(0, weight=1)
        workspace.grid_rowconfigure(1, weight=1)

        filter_bar = ctk.CTkFrame(
            workspace,
            corner_radius=14,
            fg_color=THEME["panel"],
            border_width=1,
            border_color=THEME["border"],
        )
        filter_bar.grid(row=0, column=0, pady=(0, 12), sticky="ew")
        filter_bar.grid_columnconfigure(0, weight=1)

        self.search_entry = ctk.CTkEntry(
            filter_bar,
            placeholder_text="🔍  Filter by package name (com.google...) or description...",
            height=40,
            corner_radius=10,
            fg_color=THEME["bg"],
            border_color=THEME["border"],
            border_width=1,
            font=ctk.CTkFont(size=12),
        )
        self.search_entry.grid(row=0, column=0, padx=12, pady=10, sticky="ew")
        self.search_entry.bind("<KeyRelease>", self._on_filter_change)

        self.filter_seg = ctk.CTkSegmentedButton(
            filter_bar,
            values=["All", "Safe", "Caution", "Critical"],
            height=38,
            corner_radius=10,
            fg_color=THEME["bg"],
            selected_color=THEME["honey"],
            selected_hover_color=THEME["honey_hover"],
            unselected_color=THEME["bg"],
            unselected_hover_color=THEME["elevated"],
            text_color="#111216",
            text_color_disabled=THEME["subtext"],
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self._on_segment_change,
        )
        self.filter_seg.set("All")
        self.filter_seg.grid(row=0, column=1, padx=(0, 12), pady=10)

        self.scroll_list = ctk.CTkScrollableFrame(
            workspace,
            corner_radius=14,
            fg_color=THEME["panel"],
            border_width=1,
            border_color=THEME["border"],
        )
        self.scroll_list.grid(row=1, column=0, pady=(0, 12), sticky="nsew")
        self.scroll_list.grid_columnconfigure(0, weight=1)

        for idx, (pkg, risk, desc) in enumerate(PACKAGES):
            meta = RISK_META[risk]
            initial_val = risk == "safe"
            var = ctk.BooleanVar(value=initial_val)
            self.check_vars[pkg] = var

            card = ctk.CTkFrame(
                self.scroll_list,
                corner_radius=12,
                fg_color=meta["card_sel"] if initial_val else meta["card_bg"],
                border_width=1,
                border_color=meta["accent"] if initial_val else meta["border"],
            )
            card.grid(row=idx, column=0, padx=6, pady=4, sticky="ew")
            card.grid_columnconfigure(3, weight=1)

            accent_bar = ctk.CTkFrame(
                card,
                width=5,
                corner_radius=3,
                fg_color=meta["accent"],
            )
            accent_bar.grid(row=0, column=0, padx=(6, 8), pady=8, sticky="ns")

            chk = ctk.CTkCheckBox(
                card,
                text="",
                variable=var,
                width=22,
                checkbox_width=20,
                checkbox_height=20,
                corner_radius=6,
                fg_color=meta["accent"],
                hover_color=meta["accent"],
                border_color=meta["accent"],
            )
            chk.grid(row=0, column=1, padx=(0, 10), pady=10)

            badge = ctk.CTkLabel(
                card,
                text=meta["label"],
                width=76,
                height=24,
                corner_radius=7,
                fg_color=meta["pill_bg"],
                text_color=meta["pill_fg"],
                font=ctk.CTkFont(size=10, weight="bold"),
            )
            badge.grid(row=0, column=2, padx=(0, 14), pady=10)

            text_col = ctk.CTkFrame(card, fg_color="transparent")
            text_col.grid(row=0, column=3, padx=(0, 14), pady=8, sticky="ew")
            text_col.grid_columnconfigure(0, weight=1)

            pkg_lbl = ctk.CTkLabel(
                text_col,
                text=pkg,
                font=ctk.CTkFont(family="Consolas", size=12, weight="bold"),
                text_color=THEME["text"],
                anchor="w",
            )
            pkg_lbl.grid(row=0, column=0, sticky="w")

            desc_lbl = ctk.CTkLabel(
                text_col,
                text=desc,
                font=ctk.CTkFont(size=11),
                text_color=THEME["subtext"],
                anchor="w",
            )
            desc_lbl.grid(row=1, column=0, sticky="w")

            for w in (card, text_col, pkg_lbl, desc_lbl):
                w.bind("<Button-1>", lambda _e, p=pkg: self._toggle_package(p))

            var.trace_add("write", lambda *_args, p=pkg: self._on_package_toggled(p))
            self.row_widgets[pkg] = (card, risk, desc.lower())

        self.dock = ctk.CTkFrame(
            workspace,
            corner_radius=14,
            fg_color=THEME["panel"],
            border_width=1,
            border_color=THEME["border"],
        )
        self.dock.grid(row=2, column=0, sticky="ew")
        self.dock.grid_columnconfigure(2, weight=1)

        self.uninstall_btn = ctk.CTkButton(
            self.dock,
            text="Uninstall Selected",
            height=40,
            width=165,
            corner_radius=10,
            fg_color=THEME["danger"],
            hover_color=THEME["danger_hover"],
            text_color="#ffffff",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self.start_uninstall,
        )
        self.uninstall_btn.grid(row=0, column=0, padx=(14, 8), pady=(12, 10))

        self.restore_btn = ctk.CTkButton(
            self.dock,
            text="Restore Selected",
            height=40,
            width=155,
            corner_radius=10,
            fg_color=THEME["honey"],
            hover_color=THEME["honey_hover"],
            text_color="#111216",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self.start_restore,
        )
        self.restore_btn.grid(row=0, column=1, padx=(0, 14), pady=(12, 10))

        self.progress = ctk.CTkProgressBar(
            self.dock,
            height=10,
            corner_radius=5,
            fg_color=THEME["bg"],
            progress_color=THEME["honey"],
        )
        self.progress.grid(row=0, column=2, padx=(0, 10), pady=(12, 10), sticky="ew")
        self.progress.set(0)

        self.progress_pct = ctk.CTkLabel(
            self.dock,
            text="0%",
            width=42,
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=THEME["honey_bright"],
        )
        self.progress_pct.grid(row=0, column=3, padx=(0, 8), pady=(12, 10))

        self.clear_log_btn = ctk.CTkButton(
            self.dock,
            text="Clear",
            width=68,
            height=30,
            corner_radius=8,
            fg_color=THEME["elevated"],
            hover_color="#2a2f3d",
            text_color=THEME["text"],
            font=ctk.CTkFont(size=11),
            command=self.clear_log,
        )
        self.clear_log_btn.grid(row=0, column=4, padx=(0, 14), pady=(12, 10))

        self.log_box = ctk.CTkTextbox(
            self.dock,
            height=110,
            corner_radius=10,
            fg_color=THEME["bg"],
            border_width=1,
            border_color=THEME["border"],
            text_color="#e5e7eb",
            font=ctk.CTkFont(family="Consolas", size=11),
            state="disabled",
        )
        self.log_box.grid(row=1, column=0, columnspan=5, padx=14, pady=(0, 14), sticky="ew")

        self.update_selected_count()

    def _build_fallback_ui(self):
        top = ttk.Frame(self.root)
        top.pack(fill="x", padx=12, pady=8)
        logo_img = self._get_header_logo(size=28)
        if logo_img is not None:
            ttk.Label(top, image=logo_img).pack(side="left", padx=(0, 6))
        self.status_pill = ttk.Label(top, text="Checking device...")
        self.status_pill.pack(side="left")
        ttk.Button(top, text="Refresh", command=self.check_device_status).pack(side="right")

        ctrl = ttk.Frame(self.root)
        ctrl.pack(fill="x", padx=12, pady=4)
        ttk.Button(ctrl, text="Safe", command=lambda: self.select_by_tiers({"safe"})).pack(side="left", padx=2)
        ttk.Button(ctrl, text="Safe + Caution", command=lambda: self.select_by_tiers({"safe", "caution"})).pack(side="left", padx=2)
        ttk.Button(ctrl, text="Safe + Caution + Critical", command=lambda: self.select_by_tiers({"safe", "caution", "critical"})).pack(side="left", padx=2)
        ttk.Button(ctrl, text="Clear", command=self.clear_selection).pack(side="left", padx=2)
        self.selected_big_lbl = ttk.Label(ctrl, text="0")
        self.selected_big_lbl.pack(side="right")

        canvas = tk.Canvas(self.root)
        sb = ttk.Scrollbar(self.root, orient="vertical", command=canvas.yview)
        inner = ttk.Frame(canvas)
        inner.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=inner, anchor="nw")
        canvas.configure(yscrollcommand=sb.set)
        canvas.pack(side="left", fill="both", expand=True, padx=(12, 0))
        sb.pack(side="right", fill="y", padx=(0, 12))

        for pkg, risk, desc in PACKAGES:
            var = tk.BooleanVar(value=(risk == "safe"))
            var.trace_add("write", lambda *args: self.update_selected_count())
            self.check_vars[pkg] = var
            row = ttk.Frame(inner)
            row.pack(fill="x", pady=2)
            ttk.Checkbutton(row, variable=var).pack(side="left")
            ttk.Label(row, text=f"[{risk.upper()}]", width=10).pack(side="left")
            ttk.Label(row, text=pkg, width=42).pack(side="left")
            ttk.Label(row, text=desc).pack(side="left")
            self.row_widgets[pkg] = (row, risk, desc.lower())

        act = ttk.Frame(self.root)
        act.pack(fill="x", padx=12, pady=8)
        self.uninstall_btn = ttk.Button(act, text="Uninstall Selected", command=self.start_uninstall)
        self.uninstall_btn.pack(side="left", padx=4)
        self.restore_btn = ttk.Button(act, text="Restore Selected", command=self.start_restore)
        self.restore_btn.pack(side="left", padx=4)
        self.progress = ttk.Progressbar(act, mode="determinate", length=200)
        self.progress.pack(side="right")

        self.log_box = tk.Text(self.root, height=6, state="disabled")
        self.log_box.pack(fill="x", padx=12, pady=(0, 12))
        self.update_selected_count()

    def _toggle_package(self, pkg):
        if pkg in self.check_vars:
            self.check_vars[pkg].set(not self.check_vars[pkg].get())

    def _on_package_toggled(self, pkg):
        if HAS_CTK and pkg in self.row_widgets:
            card, risk, _ = self.row_widgets[pkg]
            meta = RISK_META[risk]
            checked = self.check_vars[pkg].get()
            card.configure(
                fg_color=meta["card_sel"] if checked else meta["card_bg"],
                border_color=meta["accent"] if checked else meta["border"],
            )
        self.update_selected_count()

    def toggle_console(self):
        if not HAS_CTK:
            return
        self.console_visible = not self.console_visible
        if self.console_visible:
            self.log_box.grid()
            self.clear_log_btn.grid()
            self.toggle_log_btn.configure(text="Console: ON", text_color=THEME["text"])
        else:
            self.log_box.grid_remove()
            self.clear_log_btn.grid_remove()
            self.toggle_log_btn.configure(text="Console: OFF", text_color=THEME["subtext"])

    def _on_segment_change(self, value):
        self.active_filter = value
        self._on_filter_change()

    def _on_filter_change(self, _event=None):
        self.search_query = self.search_entry.get().strip().lower()
        tier_filter = self.active_filter.lower()
        visible_idx = 0
        for pkg, _, _ in PACKAGES:
            widget, risk, desc_l = self.row_widgets[pkg]
            matches_search = (
                not self.search_query
                or self.search_query in pkg.lower()
                or self.search_query in desc_l
            )
            matches_tier = (tier_filter == "all") or (risk == tier_filter)
            if matches_search and matches_tier:
                widget.grid(row=visible_idx, column=0, padx=6, pady=4, sticky="ew")
                visible_idx += 1
            else:
                widget.grid_remove()

    def log(self, message):
        self.log_box.configure(state="normal")
        self.log_box.insert("end", message + "\n")
        self.log_box.see("end")
        self.log_box.configure(state="disabled")

    def clear_log(self):
        self.log_box.configure(state="normal")
        self.log_box.delete("1.0", "end")
        self.log_box.configure(state="disabled")

    def update_selected_count(self):
        risk_map = {pkg: risk for pkg, risk, _ in PACKAGES}
        selected_pkgs = [pkg for pkg, v in self.check_vars.items() if v.get()]
        total_sel = len(selected_pkgs)

        if HAS_CTK:
            self.selected_big_lbl.configure(text=str(total_sel))
            s_cnt = sum(1 for p in selected_pkgs if risk_map[p] == "safe")
            c_cnt = sum(1 for p in selected_pkgs if risk_map[p] == "caution")
            cr_cnt = sum(1 for p in selected_pkgs if risk_map[p] == "critical")
            self.chip_safe.configure(text=f"Safe: {s_cnt}")
            self.chip_caution.configure(text=f"Caution: {c_cnt}")
            self.chip_critical.configure(text=f"Critical: {cr_cnt}")
        else:
            self.selected_big_lbl.configure(text=f"{total_sel} selected")

    def select_by_tiers(self, allowed_tiers):
        for pkg, (_, risk, _) in self.row_widgets.items():
            self.check_vars[pkg].set(risk in allowed_tiers)

    def select_visible(self):
        tier_filter = self.active_filter.lower()
        for pkg, (_, risk, desc_l) in self.row_widgets.items():
            matches_search = (
                not self.search_query
                or self.search_query in pkg.lower()
                or self.search_query in desc_l
            )
            matches_tier = (tier_filter == "all") or (risk == tier_filter)
            if matches_search and matches_tier:
                self.check_vars[pkg].set(True)

    def clear_selection(self):
        for var in self.check_vars.values():
            var.set(False)

    def _run_adb(self, args, timeout=15):
        if not shutil.which("adb"):
            return False, "ADB not found in PATH."
        try:
            res = subprocess.run(["adb"] + args, capture_output=True, text=True, timeout=timeout)
            out = (res.stdout or "").strip()
            err = (res.stderr or "").strip()
            combined = "\n".join(x for x in [out, err] if x)
            return res.returncode == 0, combined
        except subprocess.TimeoutExpired:
            return False, "ADB command timed out."
        except Exception as exc:
            return False, str(exc)

    def check_device_status(self):
        def worker():
            ok, output = self._run_adb(["devices"])
            self.root.after(0, lambda: self._apply_device_status(ok, output))

        threading.Thread(target=worker, daemon=True).start()

    def _apply_device_status(self, ok, output):
        if not ok:
            self.status_pill.configure(text="● ADB Error")
            if HAS_CTK:
                self.status_pill.configure(
                    fg_color=RISK_META["critical"]["pill_bg"],
                    text_color=RISK_META["critical"]["pill_fg"],
                )
            self.log(f"[ERROR] {output}")
            return

        lines = [ln.strip() for ln in output.splitlines()[1:] if ln.strip()]
        ready = [ln.split()[0] for ln in lines if ln.endswith("\tdevice") or ln.endswith(" device")]

        if ready:
            devs = ", ".join(ready)
            self.status_pill.configure(text=f"● {devs}")
            if HAS_CTK:
                self.status_pill.configure(
                    fg_color=RISK_META["safe"]["pill_bg"],
                    text_color=RISK_META["safe"]["pill_fg"],
                )
            self.log(f"[INFO] Ready: {devs}")
        else:
            self.status_pill.configure(text="● No Device")
            if HAS_CTK:
                self.status_pill.configure(
                    fg_color=RISK_META["caution"]["pill_bg"],
                    text_color=RISK_META["caution"]["pill_fg"],
                )
            self.log("[WARN] No authorized device found.")

    def _set_busy(self, busy):
        self.is_running = busy
        state = "disabled" if busy else "normal"
        self.uninstall_btn.configure(state=state)
        self.restore_btn.configure(state=state)

    def start_uninstall(self):
        if self.is_running:
            return

        selected = [pkg for pkg, var in self.check_vars.items() if var.get()]
        if not selected:
            messagebox.showinfo("No Selection", "Select at least one package first.")
            return

        risk_map = {pkg: risk for pkg, risk, _ in PACKAGES}
        critical_count = sum(1 for pkg in selected if risk_map[pkg] == "critical")

        msg = f"Uninstall {len(selected)} package(s) for user 0?"
        if critical_count:
            msg += (
                f"\n\nWARNING: {critical_count} CRITICAL package(s) selected.\n"
                "Removing them may break system features or cause boot issues."
            )

        if not messagebox.askyesno("Confirm", msg):
            return

        self._run_batch(
            packages=selected,
            action_name="Uninstall",
            cmd_builder=lambda pkg: ["shell", "pm", "uninstall", "--user", "0", pkg],
            success_token="Success",
        )

    def start_restore(self):
        if self.is_running:
            return

        selected = [pkg for pkg, var in self.check_vars.items() if var.get()]
        if not selected:
            messagebox.showinfo("No Selection", "Select at least one package first.")
            return

        self._run_batch(
            packages=selected,
            action_name="Restore",
            cmd_builder=lambda pkg: ["shell", "cmd", "package", "install-existing", "--user", "0", pkg],
            success_token="installed for user 0",
        )

    def _run_batch(self, packages, action_name, cmd_builder, success_token):
        self._set_busy(True)
        total = len(packages)
        if HAS_CTK:
            self.progress.set(0)
            self.progress_pct.configure(text="0%")
        else:
            self.progress["maximum"] = total
            self.progress["value"] = 0

        self.log(f"--- {action_name} started ({total}) ---")

        def worker():
            for idx, pkg in enumerate(packages, start=1):
                ok, out = self._run_adb(cmd_builder(pkg))
                is_ok = ok and (success_token.lower() in out.lower())
                tag = "OK" if is_ok else "SKIP/ERR"
                detail = out.replace("\n", " | ") if out else ("Done" if ok else "Error")
                self.root.after(0, lambda p=pkg, t=tag, d=detail, i=idx: self._on_item_done(p, t, d, i, total))

            self.root.after(0, lambda: self._on_batch_done(action_name))

        threading.Thread(target=worker, daemon=True).start()

    def _on_item_done(self, pkg, tag, detail, idx, total):
        ratio = idx / total
        if HAS_CTK:
            self.progress.set(ratio)
            self.progress_pct.configure(text=f"{int(ratio * 100)}%")
        else:
            self.progress["value"] = idx
        self.log(f"[{tag}] {pkg} -> {detail}")

    def _on_batch_done(self, action_name):
        self._set_busy(False)
        self.log(f"--- {action_name} completed ---")
        messagebox.showinfo("Done", f"{action_name} finished.")


def main():
    if HAS_CTK:
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        root = ctk.CTk()
    else:
        root = tk.Tk()

    BeeDebloaterApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
