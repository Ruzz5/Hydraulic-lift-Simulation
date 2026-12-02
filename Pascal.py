import tkinter as tk
from tkinter import ttk


BG = "#111820"
PANEL = "#1B2631"
TEXT = "#E0E7EC"
MUTED = "#9AA8B2"
ACCENT = "#91B3A5"
OIL = "#568B91"
GREEN = "#89B6A2"
ORANGE = "#C89A76"
INK = "#CBD5DB"
LINE = "#34424E"


class HydraulicLiftSimulation:
    MAX_LIFT_PX = 85

    def __init__(self, root):
        self.root = root
        self.root.title("The Little Lift Shop")
        self.root.geometry("1040x850")
        self.root.minsize(920, 780)
        self.root.configure(bg=BG)

        self.input_force = tk.DoubleVar(value=500)
        self.small_area = tk.DoubleVar(value=0.01)
        self.large_area = tk.DoubleVar(value=0.10)
        self.load_mass = tk.DoubleVar(value=400)
        self.cargo_options = [
            ("ENGINE", 400),
            ("PIANO", 750),
            ("MOTOR", 1200),
            ("TINY HOUSE", 2400),
        ]
        self.cargo_index = 0

        self.lift_px = 0
        self.pump_steps = 0
        self.animating = False
        self._last_canvas_size = (0, 0)

        self._configure_styles()
        self._build_ui()
        self.canvas.bind("<Configure>", self._on_canvas_resize)
        self.canvas.bind("<space>", self._pump_from_keyboard)
        self.canvas.bind("<Return>", self._pump_from_keyboard)
        self.root.bind("<space>", self._pump_from_keyboard)
        self.root.bind("<Return>", self._pump_from_keyboard)
        self._update_simulation()

    def _configure_styles(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "TScale",
            background=PANEL,
            troughcolor="#34424E",
            sliderthickness=18,
        )
        style.configure(
            "TButton",
            font=("Segoe UI", 9, "bold"),
            padding=(10, 8),
            borderwidth=0,
        )
        style.configure(
            "Accent.TButton",
            background=ACCENT,
            foreground="#101820",
        )
        style.map(
            "Accent.TButton",
            background=[("active", "#A5C3B6"), ("disabled", "#46535E")],
        )
        style.configure(
            "Secondary.TButton",
            background="#2A3742",
            foreground=TEXT,
        )
        style.map(
            "Secondary.TButton",
            background=[("active", "#364550")],
        )
        style.configure(
            "Cargo.TButton",
            background="#2A3742",
            foreground=TEXT,
            font=("Segoe UI", 8, "bold"),
            padding=(6, 6),
        )
        style.configure(
            "SelectedCargo.TButton",
            background=ACCENT,
            foreground="#101820",
            font=("Segoe UI", 8, "bold"),
            padding=(6, 6),
        )
        style.map(
            "Cargo.TButton",
            background=[("active", "#364550")],
        )

    def _build_ui(self):
        header = tk.Frame(self.root, bg=BG)
        header.pack(fill="x", padx=24, pady=(18, 12))

        tk.Label(
            header,
            text="HYDRAULIC LIFT",
            bg=BG,
            fg=TEXT,
            font=("Segoe UI", 22, "bold"),
        ).pack(anchor="w")
        tk.Label(
            header,
            text="Pascal's principle, in motion.",
            bg=BG,
            fg=MUTED,
            font=("Segoe UI", 10),
        ).pack(anchor="w", pady=(2, 0))

        main = tk.Frame(self.root, bg=BG)
        main.pack(fill="both", expand=True, padx=26, pady=(0, 22))
        main.columnconfigure(0, weight=6)
        main.columnconfigure(1, weight=4)
        main.rowconfigure(0, weight=1)

        diagram_panel = tk.Frame(main, bg=PANEL, highlightthickness=1,
                                 highlightbackground=LINE)
        diagram_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 14))
        diagram_panel.rowconfigure(1, weight=1)
        diagram_panel.columnconfigure(0, weight=1)

        tk.Label(
            diagram_panel,
            text="LIFT SYSTEM",
            bg=PANEL,
            fg=INK,
            font=("Segoe UI", 9, "bold"),
        ).grid(row=0, column=0, sticky="w", padx=18, pady=(15, 4))

        self.canvas = tk.Canvas(
            diagram_panel,
            bg="#151F28",
            highlightthickness=0,
            width=570,
            height=440,
            cursor="crosshair",
            takefocus=True,
        )
        self.canvas.grid(row=1, column=0, sticky="nsew", padx=8, pady=(0, 8))

        controls = tk.Frame(main, bg=PANEL, highlightthickness=1,
                            highlightbackground=LINE)
        controls.grid(row=0, column=1, sticky="nsew")
        controls.columnconfigure(0, weight=1)

        tk.Label(
            controls,
            text="SIMULATION CONTROLS",
            bg=PANEL,
            fg=INK,
            font=("Segoe UI", 9, "bold"),
        ).grid(row=0, column=0, sticky="w", padx=18, pady=(15, 8))

        self.force_label = self._add_slider(
            controls, 1, "Your push", self.input_force, 0, 1000, "N"
        )
        self.small_area_label = self._add_slider(
            controls, 3, "Small piston", self.small_area, 0.001, 0.05, "m²"
        )
        self.large_area_label = self._add_slider(
            controls, 5, "Big piston", self.large_area, 0.01, 0.5, "m²"
        )
        self.mass_label = self._add_slider(
            controls, 7, "How heavy?", self.load_mass, 0, 10000, "kg"
        )

        cargo_row = tk.Frame(controls, bg=PANEL)
        cargo_row.grid(row=9, column=0, sticky="ew", padx=18, pady=(3, 8))
        tk.Label(
            cargo_row,
            text="CARGO LOAD",
            bg=PANEL,
            fg=MUTED,
            font=("Segoe UI", 8, "bold"),
        ).pack(anchor="w", pady=(0, 5))
        cargo_buttons = tk.Frame(cargo_row, bg=PANEL)
        cargo_buttons.pack(fill="x")
        self.cargo_buttons = []
        for index, (name, _mass) in enumerate(self.cargo_options):
            cargo_buttons.columnconfigure(index, weight=1)
            button = ttk.Button(
                cargo_buttons,
                text=name,
                style="Cargo.TButton",
                command=lambda selected=index: self._select_cargo(selected),
            )
            button.grid(row=0, column=index, sticky="ew", padx=(0, 4))
            self.cargo_buttons.append(button)
        self._mark_selected_cargo()

        ttk.Separator(controls).grid(
            row=10, column=0, sticky="ew", padx=18, pady=(4, 10)
        )

        tk.Label(
            controls,
            text="LIVE RESULTS",
            bg=PANEL,
            fg=MUTED,
            font=("Segoe UI", 9, "bold"),
        ).grid(row=11, column=0, sticky="w", padx=18, pady=(0, 6))

        self.result_vars = {}
        for row, key, title in (
            (12, "pressure", "Pressure in the oil"),
            (13, "output_force", "Lift's push"),
            (14, "advantage", "Force boost"),
            (15, "load_weight", "Cargo's weight"),
        ):
            line = tk.Frame(controls, bg=PANEL)
            line.grid(row=row, column=0, sticky="ew", padx=18, pady=3)
            line.columnconfigure(0, weight=1)
            tk.Label(
                line, text=title, bg=PANEL, fg=TEXT, font=("Segoe UI", 9)
            ).grid(row=0, column=0, sticky="w")
            value = tk.StringVar()
            self.result_vars[key] = value
            tk.Label(
                line,
                textvariable=value,
                bg=PANEL,
                fg=ACCENT,
                font=("Segoe UI", 9, "bold"),
            ).grid(row=0, column=1, sticky="e")

        self.status_label = tk.Label(
            controls,
            text="",
            bg=PANEL,
            fg=GREEN,
            font=("Segoe UI", 9, "bold"),
            wraplength=310,
            justify="left",
        )
        self.status_label.grid(row=16, column=0, sticky="w", padx=18, pady=(7, 2))

        buttons = tk.Frame(controls, bg=PANEL)
        buttons.grid(row=17, column=0, sticky="ew", padx=18, pady=(6, 6))
        buttons.columnconfigure((0, 1), weight=1)
        self.lift_button = ttk.Button(
            buttons,
            text="Pump lift",
            style="Accent.TButton",
            command=self._pump,
        )
        self.lift_button.grid(row=0, column=0, sticky="ew", padx=(0, 5))
        ttk.Button(
            buttons,
            text="Reset",
            style="Secondary.TButton",
            command=self._reset,
        ).grid(row=0, column=1, sticky="ew", padx=(5, 0))

        tk.Label(
            controls,
            text="Pressure transfers equally through the fluid.",
            bg=PANEL,
            fg=MUTED,
            font=("Segoe UI", 8, "italic"),
        ).grid(row=18, column=0, sticky="w", padx=18, pady=(1, 12))

        graph_panel = tk.Frame(
            self.root, bg=PANEL, highlightthickness=1, highlightbackground=LINE
        )
        graph_panel.pack(fill="x", padx=26, pady=(0, 18))
        graph_panel.columnconfigure(0, weight=1)
        tk.Label(
            graph_panel,
            text="FORCE RESPONSE  /  output force vs. input force",
            bg=PANEL,
            fg=INK,
            font=("Segoe UI", 9, "bold"),
        ).grid(row=0, column=0, sticky="w", padx=16, pady=(10, 2))
        self.graph_canvas = tk.Canvas(
            graph_panel,
            height=130,
            bg="#151F28",
            highlightthickness=0,
        )
        self.graph_canvas.grid(row=1, column=0, sticky="ew", padx=8, pady=(0, 8))
        self.graph_canvas.bind("<Configure>", self._on_graph_resize)

    def _add_slider(self, parent, row, title, variable, minimum, maximum, unit):
        label = tk.Label(
            parent,
            text="",
            bg=PANEL,
            fg=TEXT,
            font=("Segoe UI", 9),
        )
        label.grid(row=row, column=0, sticky="ew", padx=18, pady=(5, 0))
        scale = ttk.Scale(
            parent,
            from_=minimum,
            to=maximum,
            variable=variable,
            command=lambda _value: self._update_simulation(),
        )
        scale.grid(row=row + 1, column=0, sticky="ew", padx=18, pady=(0, 4))
        variable.trace_add("write", lambda *_args: self._update_simulation())

        def update_label(*_args):
            value = variable.get()
            if unit in ("m²",):
                formatted = f"{value:.3f}"
            elif unit == "N":
                formatted = f"{value:.0f}"
            else:
                formatted = f"{value:.0f}"
            label.configure(text=f"{title}     {formatted} {unit}")

        variable.trace_add("write", update_label)
        update_label()
        return label

    def _update_simulation(self):
        if not hasattr(self, "result_vars"):
            return

        force = self.input_force.get()
        area_in = max(self.small_area.get(), 0.0001)
        area_out = max(self.large_area.get(), 0.0001)
        mass = self.load_mass.get()
        pressure = force / area_in
        output_force = pressure * area_out
        load_weight = mass * 9.81
        advantage = area_out / area_in

        self.result_vars["pressure"].set(f"{pressure:,.0f} Pa")
        self.result_vars["output_force"].set(f"{output_force:,.0f} N")
        self.result_vars["advantage"].set(f"{advantage:.2f}×")
        self.result_vars["load_weight"].set(f"{load_weight:,.0f} N")

        if output_force >= load_weight:
            self.status_label.configure(
                text="Ready to lift — output force meets or exceeds load weight.",
                fg=GREEN,
            )
        else:
            self.status_label.configure(
                text="This one's too heavy. Try a bigger push or a lighter cargo.",
                fg=ORANGE,
            )

        self._draw_system()
        self._draw_graph()

    def _draw_system(self):
        canvas = self.canvas
        canvas.delete("all")
        width = max(canvas.winfo_width(), 500)
        ground_y = 382
        floor_y = 395
        input_x = int(width * 0.25)
        output_x = int(width * 0.70)
        canvas.create_text(
            input_x, 52, text="THE LITTLE PUSH", fill=MUTED, font=("Segoe UI", 9, "bold")
        )
        canvas.create_text(
            output_x, 52, text="THE BIG PAYOFF", fill=MUTED, font=("Segoe UI", 9, "bold")
        )
        canvas.create_text(
            width / 2, 24, text="HYDRAULIC LIFT  /  LIVE SIMULATION",
            fill=ACCENT, font=("Segoe UI", 9, "bold")
        )
        canvas.create_line(36, 68, width - 36, 68, fill=LINE, width=1)

        # Connected fluid chambers
        canvas.create_rectangle(
            input_x - 37, 279, input_x + 37, ground_y,
            outline="#586773", width=2, fill="#202C36"
        )
        canvas.create_rectangle(
            output_x - 57, 245, output_x + 57, ground_y,
            outline="#586773", width=2, fill="#202C36"
        )
        canvas.create_rectangle(
            input_x - 34, 324, input_x + 34, ground_y - 3,
            outline="", fill=OIL
        )
        canvas.create_rectangle(
            output_x - 54, 300, output_x + 54, ground_y - 3,
            outline="", fill=OIL
        )
        canvas.create_rectangle(
            input_x + 24, 350, output_x - 24, 368,
            outline="", fill=OIL
        )
        canvas.create_rectangle(
            input_x + 24, 350, input_x + 42, 368,
            outline="", fill=OIL
        )
        canvas.create_rectangle(
            output_x - 42, 350, output_x - 24, 368,
            outline="", fill=OIL
        )

        # Input piston and hand force indicator
        piston_y = 309
        if self.animating and getattr(self, "input_pressing", False):
            piston_y += 16
        canvas.create_rectangle(
            input_x - 42, piston_y, input_x + 42, piston_y + 15,
            fill="#758D86", outline="#CBD5DB", width=2,
            tags=("pump_target",)
        )
        canvas.create_rectangle(
            input_x - 7, 195, input_x + 7, piston_y,
            fill="#687985", outline="", tags=("pump_target",)
        )
        canvas.create_line(
            input_x, 105, input_x, 166, fill=ACCENT, width=3,
            arrow=tk.LAST, tags=("pump_target",)
        )
        canvas.create_text(
            input_x, 88, text=f"{self.input_force.get():.0f} N",
            fill=ACCENT, font=("Segoe UI", 10, "bold"),
            tags=("pump_target",)
        )

        # Output piston, platform, and load
        piston_top = 285 - self.lift_px
        canvas.create_rectangle(
            output_x - 51, piston_top, output_x + 51, piston_top + 15,
            fill="#758D86", outline="#CBD5DB", width=2
        )
        canvas.create_rectangle(
            output_x - 7, piston_top - 67, output_x + 7, piston_top,
            fill="#687985", outline=""
        )
        platform_y = piston_top - 69
        canvas.create_rectangle(
            output_x - 94, platform_y - 8, output_x + 94, platform_y,
            fill="#758D86", outline="#CBD5DB", width=2
        )
        cargo_name = self.cargo_options[self.cargo_index][0]
        self._draw_cargo(canvas, cargo_name, output_x, platform_y - 8)

        canvas.create_line(
            38, floor_y, width - 38, floor_y, fill=INK, width=2
        )
        canvas.create_text(
            input_x, 417, text="SMALL PISTON", fill=MUTED,
            font=("Segoe UI", 8, "bold")
        )
        canvas.create_text(
            output_x, 417, text="LARGE PISTON", fill=MUTED,
            font=("Segoe UI", 8, "bold")
        )
        canvas.create_text(
            width / 2,
            434,
            text=f"JOB: {self.cargo_options[self.cargo_index][0]}   /   PUMPS: {self.pump_steps}",
            fill=ACCENT,
            font=("Segoe UI", 9, "bold"),
        )
        canvas.create_text(
            width / 2, 454,
            text="Click handle to pump  /  click the object to swap cargo",
            fill=MUTED, font=("Segoe UI", 9, "italic")
        )
        canvas.tag_bind("pump_target", "<Button-1>", self._pump_from_canvas)
        canvas.tag_bind(
            "pump_target",
            "<Enter>",
            lambda _event: canvas.configure(cursor="hand2"),
        )
        canvas.tag_bind(
            "pump_target",
            "<Leave>",
            lambda _event: canvas.configure(cursor="crosshair"),
        )
        canvas.tag_bind("cargo_target", "<Button-1>", self._next_cargo)
        canvas.tag_bind(
            "cargo_target",
            "<Enter>",
            lambda _event: canvas.configure(cursor="hand2"),
        )
        canvas.tag_bind(
            "cargo_target",
            "<Leave>",
            lambda _event: canvas.configure(cursor="crosshair"),
        )

    def _draw_cargo(self, canvas, name, center_x, bottom):
        def rectangle(x1, y1, x2, y2, **options):
            canvas.create_rectangle(
                x1, y1, x2, y2, tags=("cargo_target",), **options
            )

        def line(*points, **options):
            canvas.create_line(*points, tags=("cargo_target",), **options)

        def oval(x1, y1, x2, y2, **options):
            canvas.create_oval(
                x1, y1, x2, y2, tags=("cargo_target",), **options
            )

        mass = f"{self.load_mass.get():,.0f} kg"
        if name == "ENGINE":
            rectangle(
                center_x - 48, bottom - 42, center_x + 48, bottom - 9,
                fill="#465B59", outline=INK, width=2
            )
            rectangle(
                center_x - 31, bottom - 55, center_x + 28, bottom - 42,
                fill="#7D8170", outline=INK, width=2
            )
            rectangle(
                center_x - 39, bottom - 9, center_x - 31, bottom,
                fill="#394A49", outline=INK
            )
            rectangle(
                center_x + 31, bottom - 9, center_x + 39, bottom,
                fill="#394A49", outline=INK
            )
            line(
                center_x + 28, bottom - 48, center_x + 47, bottom - 61,
                center_x + 52, bottom - 61, fill=INK, width=4
            )
            oval(
                center_x - 10, bottom - 35, center_x + 12, bottom - 13,
                fill="#9E6858", outline=INK, width=2
            )
            canvas.create_text(
                center_x, bottom - 48, text=mass, fill=INK,
                font=("Segoe UI", 7, "bold"), tags=("cargo_target",)
            )

        elif name == "PIANO":
            rectangle(
                center_x - 43, bottom - 54, center_x + 43, bottom - 8,
                fill="#35414A", outline=INK, width=2
            )
            rectangle(
                center_x - 36, bottom - 59, center_x + 38, bottom - 52,
                fill="#35414A", outline=INK, width=2
            )
            rectangle(
                center_x - 35, bottom - 34, center_x + 35, bottom - 22,
                fill="#C5D0D2", outline=INK
            )
            for key_x in range(-27, 31, 10):
                line(
                    center_x + key_x, bottom - 34,
                    center_x + key_x, bottom - 22,
                    fill=INK, width=1
                )
            for key_x in (-22, -2, 18):
                rectangle(
                    center_x + key_x, bottom - 34,
                    center_x + key_x + 5, bottom - 28,
                    fill=INK, outline=INK
                )
            rectangle(
                center_x - 34, bottom - 8, center_x - 27, bottom,
                fill="#35414A", outline=INK
            )
            rectangle(
                center_x + 27, bottom - 8, center_x + 34, bottom,
                fill="#35414A", outline=INK
            )
            canvas.create_text(
                center_x, bottom - 44, text=mass, fill=TEXT,
                font=("Segoe UI", 7, "bold"), tags=("cargo_target",)
            )

        elif name == "MOTOR":
            oval(
                center_x - 49, bottom - 46, center_x - 23, bottom - 10,
                fill="#566E6B", outline=INK, width=2
            )
            rectangle(
                center_x - 37, bottom - 46, center_x + 36, bottom - 10,
                fill="#748D80", outline=INK, width=2
            )
            oval(
                center_x + 23, bottom - 46, center_x + 49, bottom - 10,
                fill="#566E6B", outline=INK, width=2
            )
            line(
                center_x + 48, bottom - 28, center_x + 60, bottom - 28,
                fill="#566E6B", width=5
            )
            rectangle(
                center_x - 25, bottom - 53, center_x + 23, bottom - 46,
                fill="#9B9A7F", outline=INK, width=1
            )
            line(
                center_x - 20, bottom - 10, center_x - 28, bottom,
                fill=INK, width=3
            )
            line(
                center_x + 20, bottom - 10, center_x + 28, bottom,
                fill=INK, width=3
            )
            canvas.create_text(
                center_x, bottom - 29, text=mass, fill=INK,
                font=("Segoe UI", 7, "bold"), tags=("cargo_target",)
            )

        else:
            canvas.create_polygon(
                center_x - 57, bottom - 42,
                center_x, bottom - 61,
                center_x + 57, bottom - 42,
                fill="#9E6858", outline=INK, width=2,
                tags=("cargo_target",)
            )
            rectangle(
                center_x - 47, bottom - 43, center_x + 47, bottom - 2,
                fill="#8F8061", outline=INK, width=2
            )
            rectangle(
                center_x - 36, bottom - 34, center_x - 17, bottom - 21,
                fill="#789798", outline=INK, width=2
            )
            rectangle(
                center_x + 17, bottom - 34, center_x + 36, bottom - 21,
                fill="#789798", outline=INK, width=2
            )
            rectangle(
                center_x - 8, bottom - 23, center_x + 9, bottom - 2,
                fill="#705B4E", outline=INK, width=1
            )
            canvas.create_text(
                center_x, bottom - 49, text=mass, fill=TEXT,
                font=("Segoe UI", 7, "bold"), tags=("cargo_target",)
            )

    def _on_canvas_resize(self, event):
        size = (event.width, event.height)
        if size != self._last_canvas_size:
            self._last_canvas_size = size
            self._draw_system()

    def _on_graph_resize(self, _event):
        self._draw_graph()

    def _draw_graph(self):
        if not hasattr(self, "graph_canvas"):
            return

        canvas = self.graph_canvas
        canvas.delete("all")
        width = max(canvas.winfo_width(), 360)
        height = max(canvas.winfo_height(), 110)
        left, right, top, bottom = 58, width - 18, 12, height - 26
        plot_width = right - left
        plot_height = bottom - top
        max_input = 1000
        ratio = max(self.large_area.get(), 0.0001) / max(
            self.small_area.get(), 0.0001
        )
        max_output = max(max_input * ratio, self.load_mass.get() * 9.81, 1000) * 1.12

        for step in range(5):
            y = bottom - plot_height * step / 4
            value = max_output * step / 4
            canvas.create_line(left, y, right, y, fill=LINE, dash=(2, 4))
            canvas.create_text(
                left - 7, y, text=f"{value:,.0f}", fill=MUTED,
                anchor="e", font=("Segoe UI", 7)
            )

        for step in range(5):
            x = left + plot_width * step / 4
            canvas.create_line(x, top, x, bottom, fill=LINE, dash=(2, 4))
            canvas.create_text(
                x, bottom + 12, text=f"{max_input * step / 4:.0f}",
                fill=MUTED, font=("Segoe UI", 7)
            )

        canvas.create_line(left, top, left, bottom, fill=INK, width=1)
        canvas.create_line(left, bottom, right, bottom, fill=INK, width=1)
        canvas.create_text(
            7, top + plot_height / 2, text="N",
            fill=MUTED, anchor="w", font=("Segoe UI", 8, "bold")
        )
        canvas.create_text(
            right, height - 5, text="INPUT FORCE (N)",
            fill=MUTED, anchor="e", font=("Segoe UI", 7, "bold")
        )

        line_y = bottom - min(self.load_mass.get() * 9.81, max_output) / max_output * plot_height
        canvas.create_line(
            left, line_y, right, line_y,
            fill=ORANGE, width=2, dash=(6, 4)
        )
        canvas.create_text(
            right - 4, line_y - 7, text="LOAD", fill=ORANGE,
            anchor="e", font=("Segoe UI", 7, "bold")
        )

        current_output = (
            self.input_force.get()
            / max(self.small_area.get(), 0.0001)
            * max(self.large_area.get(), 0.0001)
        )
        curve_y = bottom - min(max_input * ratio, max_output) / max_output * plot_height
        canvas.create_line(
            left, bottom, right, curve_y,
            fill=OIL, width=3, smooth=True
        )
        point_x = left + self.input_force.get() / max_input * plot_width
        point_y = bottom - min(current_output, max_output) / max_output * plot_height
        canvas.create_oval(
            point_x - 5, point_y - 5, point_x + 5, point_y + 5,
            fill=ACCENT, outline=PANEL, width=2
        )

    def _pump_from_canvas(self, _event):
        self.canvas.focus_set()
        self._pump()
        return "break"

    def _pump_from_keyboard(self, _event):
        self._pump()
        return "break"

    def _select_cargo(self, index):
        self.cargo_index = index
        self.load_mass.set(self.cargo_options[index][1])
        self._mark_selected_cargo()

    def _next_cargo(self, _event):
        next_index = (self.cargo_index + 1) % len(self.cargo_options)
        self._select_cargo(next_index)
        return "break"

    def _mark_selected_cargo(self):
        for index, button in enumerate(self.cargo_buttons):
            button.configure(
                style=(
                    "SelectedCargo.TButton"
                    if index == self.cargo_index
                    else "Cargo.TButton"
                )
            )

    def _pump(self):
        if self.animating:
            return

        output_force = (
            self.input_force.get()
            / max(self.small_area.get(), 0.0001)
            * max(self.large_area.get(), 0.0001)
        )
        if output_force < self.load_mass.get() * 9.81:
            self.status_label.configure(
                text="No lift yet! Add some muscle or pick a lighter load.",
                fg=ORANGE,
            )
            return

        if self.lift_px >= self.MAX_LIFT_PX:
            self.status_label.configure(
                text="All the way up! Swap the cargo or start a fresh job.",
                fg=ORANGE,
            )
            return

        self.animating = True
        self.input_pressing = True
        self.lift_start = self.lift_px
        self.lift_increment = min(
            50 * self.small_area.get() / max(self.large_area.get(), 0.0001),
            self.MAX_LIFT_PX - self.lift_px,
        )
        self.lift_button.state(["disabled"])
        self._animate_pump(0)

    def _animate_pump(self, frame):
        if frame < 8:
            self.input_pressing = True
            self._draw_system()
            self.root.after(25, lambda: self._animate_pump(frame + 1))
            return

        if frame < 16:
            self.input_pressing = False
            progress = (frame - 7) / 9
            self.lift_px = self.lift_start + self.lift_increment * progress
            self._draw_system()
            self.root.after(25, lambda: self._animate_pump(frame + 1))
            return

        self.lift_px = self.lift_start + self.lift_increment
        self.pump_steps += 1
        self.animating = False
        self.input_pressing = False
        self.lift_button.state(["!disabled"])
        self._update_simulation()
        self.status_label.configure(
            text=f"Nice! That's {self.pump_steps} pump"
            f"{'s' if self.pump_steps != 1 else ''}. Keep going!",
            fg=GREEN,
        )

    def _reset(self):
        if self.animating:
            return
        self.lift_px = 0
        self.pump_steps = 0
        self._update_simulation()


if __name__ == "__main__":
    app = tk.Tk()
    simulation = HydraulicLiftSimulation(app)
    app.mainloop()
