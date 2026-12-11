import math
import tkinter as tk
from tkinter import ttk


BG = "#0B1220"
PANEL = "#111C2E"
TEXT = "#F1F5F9"
MUTED = "#94A3B8"
ACCENT = "#38BDF8"
OIL = "#0E7490"
GREEN = "#34D399"
ORANGE = "#FBBF24"
LINE = "#26364A"


class HydraulicLiftSimulation:
    MAX_LIFT_PX = 100

    def __init__(self, root):
        self.root = root
        self.root.title("Pascal Lab | Hydraulic Lift")
        self.root.geometry("1180x760")
        self.root.minsize(1000, 700)
        self.root.configure(bg=BG)

        self.input_force = tk.DoubleVar(value=100)
        self.small_area = tk.DoubleVar(value=0.01)
        self.large_area = tk.DoubleVar(value=0.10)
        self.load_mass = tk.DoubleVar(value=500)

        self.lift_px = 0
        self.pump_steps = 0
        self.animating = False
        self.animation_phase = 0
        self.auto_run = tk.BooleanVar(value=False)
        self.auto_speed = tk.DoubleVar(value=1.0)
        self.auto_after_id = None

        self._configure_styles()
        self._build_ui()
        self._update_simulation()
        self.root.after(70, self._animate_scene)

    def _configure_styles(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "TScale",
            background=PANEL,
            troughcolor="#26364A",
            sliderthickness=18,
        )
        style.configure(
            "TButton",
            font=("Segoe UI", 10, "bold"),
            padding=(12, 10),
            borderwidth=0,
        )
        style.configure(
            "Accent.TButton",
            background=ACCENT,
            foreground="#082032",
        )
        style.map(
            "Accent.TButton",
            background=[("active", "#7DD3FC"), ("disabled", "#334155")],
        )
        style.configure(
            "Secondary.TButton",
            background="#26364A",
            foreground=TEXT,
        )
        style.map(
            "Secondary.TButton",
            background=[("active", "#34465E")],
        )
        style.configure(
            "TSpinbox",
            font=("Segoe UI", 9),
            fieldbackground="#0E1828",
            foreground=TEXT,
            arrowcolor=ACCENT,
            padding=(5, 4),
        )
        style.configure(
            "Auto.TCheckbutton",
            background=PANEL,
            foreground=TEXT,
            font=("Segoe UI", 9, "bold"),
        )
        style.map(
            "Auto.TCheckbutton",
            foreground=[("disabled", MUTED), ("active", TEXT)],
        )

    def _build_ui(self):
        header = tk.Frame(self.root, bg=BG)
        header.pack(fill="x", padx=28, pady=(22, 16))
        header.columnconfigure(0, weight=1)

        title_block = tk.Frame(header, bg=BG)
        title_block.grid(row=0, column=0, sticky="w")
        tk.Label(
            title_block,
            text="PASCAL",
            bg=BG,
            fg=ACCENT,
            font=("Segoe UI", 10, "bold"),
        ).pack(anchor="w")
        tk.Label(
            title_block,
            text="Hydraulic lift",
            bg=BG,
            fg=TEXT,
            font=("Segoe UI", 24, "bold"),
        ).pack(anchor="w", pady=(1, 0))
        tk.Label(
            title_block,
            text="Explore how pressure transfers through a confined fluid.",
            bg=BG,
            fg=MUTED,
            font=("Segoe UI", 10),
        ).pack(anchor="w", pady=(2, 0))
        tk.Label(
            header,
            text="●  LIVE SIMULATION",
            bg="#102A36",
            fg=GREEN,
            font=("Segoe UI", 9, "bold"),
            padx=14,
            pady=9,
        ).grid(row=0, column=1, sticky="e", padx=(12, 0))

        main = tk.Frame(self.root, bg=BG)
        main.pack(fill="both", expand=True, padx=28, pady=(0, 24))
        main.columnconfigure(0, weight=6)
        main.columnconfigure(1, weight=4)
        main.rowconfigure(0, weight=1)

        diagram_panel = tk.Frame(main, bg=PANEL, highlightthickness=1,
                                 highlightbackground=LINE)
        diagram_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 12))
        diagram_panel.rowconfigure(1, weight=1)
        diagram_panel.columnconfigure(0, weight=1)

        tk.Label(
            diagram_panel,
            text="LIFT SYSTEM",
            bg=PANEL,
            fg=TEXT,
            font=("Segoe UI", 9, "bold"),
        ).grid(row=0, column=0, sticky="w", padx=20, pady=(16, 5))

        tk.Label(
            diagram_panel,
            text="Pascal's principle, in motion",
            bg=PANEL,
            fg=MUTED,
            font=("Segoe UI", 9),
        ).grid(row=0, column=0, sticky="e", padx=20, pady=(16, 5))

        self.canvas = tk.Canvas(
            diagram_panel,
            bg="#0E1828",
            highlightthickness=0,
            width=680,
            height=480,
        )
        self.canvas.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))

        controls = tk.Frame(main, bg=PANEL, highlightthickness=1,
                            highlightbackground=LINE)
        controls.grid(row=0, column=1, sticky="nsew")
        controls.columnconfigure(0, weight=1)

        tk.Label(
            controls,
            text="ENGINEERING CONTROLS",
            bg=PANEL,
            fg=TEXT,
            font=("Segoe UI", 9, "bold"),
        ).grid(row=0, column=0, sticky="w", padx=20, pady=(16, 8))

        self.force_label = self._add_slider(
            controls, 1, "Input force", self.input_force, 0, 1000, "N"
        )
        self.small_area_label = self._add_slider(
            controls, 3, "Input piston area", self.small_area, 0.001, 0.05, "m²"
        )
        self.large_area_label = self._add_slider(
            controls, 5, "Output piston area", self.large_area, 0.01, 0.5, "m²"
        )
        self.mass_label = self._add_slider(
            controls, 7, "Load mass", self.load_mass, 0, 10000, "kg"
        )

        ttk.Separator(controls).grid(
            row=9, column=0, sticky="ew", padx=20, pady=(4, 12)
        )

        tk.Label(
            controls,
            text="LIVE RESULTS",
            bg=PANEL,
            fg=MUTED,
            font=("Segoe UI", 9, "bold"),
        ).grid(row=10, column=0, sticky="w", padx=20, pady=(0, 8))

        self.result_vars = {}
        for row, key, title in (
            (11, "pressure", "Fluid pressure"),
            (12, "output_force", "Output force"),
            (13, "advantage", "Mechanical advantage"),
            (14, "load_weight", "Load weight"),
        ):
            line = tk.Frame(controls, bg=PANEL)
            line.grid(row=row, column=0, sticky="ew", padx=20, pady=4)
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
                font=("Segoe UI", 10, "bold"),
            ).grid(row=0, column=1, sticky="e")

        self.status_label = tk.Label(
            controls,
            text="",
            bg=PANEL,
            fg=GREEN,
            font=("Segoe UI", 9, "bold"),
            wraplength=330,
            justify="left",
        )
        self.status_label.grid(row=15, column=0, sticky="w", padx=20, pady=(10, 4))

        buttons = tk.Frame(controls, bg=PANEL)
        buttons.grid(row=16, column=0, sticky="ew", padx=20, pady=(10, 10))
        buttons.columnconfigure((0, 1), weight=1)
        self.lift_button = ttk.Button(
            buttons,
            text="Pump / Lift",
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

        automation = tk.Frame(controls, bg=PANEL)
        automation.grid(row=17, column=0, sticky="ew", padx=20, pady=(2, 4))
        ttk.Checkbutton(
            automation,
            text="AUTO PUMP",
            variable=self.auto_run,
            command=self._toggle_auto,
            style="Auto.TCheckbutton",
        ).pack(side="left")
        tk.Label(
            automation,
            text="SPEED",
            bg=PANEL,
            fg=MUTED,
            font=("Segoe UI", 8, "bold"),
        ).pack(side="left", padx=(12, 4))
        self.speed_scale = ttk.Scale(
            automation,
            from_=0.5,
            to=2.0,
            variable=self.auto_speed,
            command=self._update_speed_label,
            length=90,
        )
        self.speed_scale.pack(side="left", fill="x", expand=True)
        self.speed_label = tk.Label(
            automation,
            text="1.0×",
            bg=PANEL,
            fg=ACCENT,
            font=("Segoe UI", 9, "bold"),
            width=4,
        )
        self.speed_label.pack(side="left", padx=(5, 0))

        tk.Label(
            controls,
            text="Pascal's principle: F₁ / A₁ = F₂ / A₂",
            bg=PANEL,
            fg=MUTED,
            font=("Segoe UI", 9, "italic"),
        ).grid(row=18, column=0, sticky="w", padx=20, pady=(4, 12))

    def _add_slider(self, parent, row, title, variable, minimum, maximum, unit):
        value_text = tk.StringVar(
            value=self._format_control_value(variable.get(), unit)
        )

        def update_entry(*_args):
            value_text.set(self._format_control_value(variable.get(), unit))

        def commit_entry(_event=None):
            try:
                value = float(value_text.get())
            except ValueError:
                self.status_label.configure(
                    text=f"Enter a valid number for {title.lower()}.",
                    fg=ORANGE,
                )
                update_entry()
                return "break"

            if not minimum <= value <= maximum:
                self.status_label.configure(
                    text=f"{title} must be between {minimum:g} and {maximum:g} {unit}.",
                    fg=ORANGE,
                )
                update_entry()
                return "break"

            variable.set(value)
            update_entry()
            return "break"

        heading = tk.Frame(parent, bg=PANEL)
        heading.grid(row=row, column=0, sticky="ew", padx=20, pady=(7, 0))
        heading.columnconfigure(0, weight=1)
        label = tk.Label(
            heading,
            text=title,
            bg=PANEL,
            fg=TEXT,
            font=("Segoe UI", 10),
        )
        label.grid(row=0, column=0, sticky="w")
        input_frame = tk.Frame(heading, bg=PANEL)
        input_frame.grid(row=0, column=1, sticky="e")
        increment = 0.001 if unit == "m²" else (10 if unit == "kg" else 1)
        value_entry = ttk.Spinbox(
            input_frame,
            textvariable=value_text,
            from_=minimum,
            to=maximum,
            increment=increment,
            format="%.3f" if unit == "m²" else "%.0f",
            width=8,
            command=commit_entry,
        )
        value_entry.pack(side="left")
        tk.Label(
            input_frame,
            text=unit,
            bg=PANEL,
            fg=MUTED,
            font=("Segoe UI", 9),
            width=4,
            anchor="e",
        ).pack(side="left", padx=(5, 0))
        value_entry.bind("<Return>", commit_entry)
        value_entry.bind("<FocusOut>", commit_entry)
        variable.trace_add("write", update_entry)

        scale = ttk.Scale(
            parent,
            from_=minimum,
            to=maximum,
            variable=variable,
            command=lambda _value: self._update_simulation(),
        )
        scale.grid(row=row + 1, column=0, sticky="ew", padx=20, pady=(1, 5))
        variable.trace_add("write", lambda *_args: self._update_simulation())
        return label

    @staticmethod
    def _format_control_value(value, unit):
        return f"{value:.3f}" if unit == "m²" else f"{value:.0f}"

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
                text="Not enough force for this load. Increase input force or output area.",
                fg=ORANGE,
            )

        self._draw_system()

    def _draw_system(self):
        canvas = self.canvas
        canvas.delete("all")
        width = max(canvas.winfo_width(), 560)
        height = max(canvas.winfo_height(), 460)
        input_x = int(width * 0.25)
        output_x = int(width * 0.70)
        phase = self.animation_phase * 0.12

        canvas.create_rectangle(
            0, 0, width, height, fill="#0E1828", outline=""
        )

        for x in range(32, width, 48):
            canvas.create_line(x, 82, x, 398, fill="#142338")
        for y in range(96, 398, 48):
            canvas.create_line(32, y, width - 32, y, fill="#142338")

        canvas.create_text(
            width / 2, 27, text="PASCAL LAB   /   LIVE HYDRAULIC SYSTEM",
            fill=ACCENT, font=("Segoe UI", 9, "bold")
        )
        canvas.create_text(
            input_x, 53, text="INPUT  /  FORCE", fill=MUTED,
            font=("Segoe UI", 9, "bold")
        )
        canvas.create_text(
            output_x, 53, text="OUTPUT  /  LOAD", fill=MUTED,
            font=("Segoe UI", 9, "bold")
        )
        canvas.create_line(36, 72, width - 36, 72, fill=LINE, width=1)

        for offset in range(-height, width, 38):
            canvas.create_line(
                offset, 398, offset + 84, height, fill="#17283C"
            )
            canvas.create_line(
                offset, height, offset + 84, 398, fill="#17283C"
            )

        self._draw_prism(
            canvas, input_x - 42, 345, output_x - 52, 374, 14, -8,
            "#123C50", "#1B5268", "#0D2C3D", "#31677D"
        )
        canvas.create_rectangle(
            input_x + 22, 351, output_x - 56, 371,
            fill=OIL, outline=""
        )
        canvas.create_polygon(
            input_x + 22, 351,
            output_x - 56, 351,
            output_x - 42, 343,
            input_x + 36, 343,
            fill="#1B8AA8", outline=""
        )

        self._draw_prism(
            canvas, input_x - 44, 278, input_x + 44, 374, 16, -9,
            "#152B3D", "#25465C", "#0E2232", "#59758C"
        )
        self._draw_prism(
            canvas, output_x - 64, 243, output_x + 64, 374, 18, -10,
            "#152B3D", "#25465C", "#0E2232", "#59758C"
        )

        input_level = 324 + math.sin(phase) * 2
        output_level = 296 + math.sin(phase + 0.8) * 2
        canvas.create_rectangle(
            input_x - 40, input_level, input_x + 40, 371,
            fill=OIL, outline=""
        )
        canvas.create_rectangle(
            output_x - 59, output_level, output_x + 59, 371,
            fill=OIL, outline=""
        )
        for x_center, level, half_width in (
            (input_x, input_level, 39),
            (output_x, output_level, 58),
        ):
            wave = []
            for point in range(17):
                x = x_center - half_width + point * half_width / 8
                y = level + math.sin(phase + point * 0.55) * 2
                wave.extend((x, y))
            canvas.create_line(
                *wave, fill="#72D7E8", width=2, smooth=True
            )

        flow_length = max(output_x - input_x - 90, 1)
        for particle in range(9):
            particle_x = input_x + 48 + (
                self.animation_phase * 2.4 + particle * 31
            ) % flow_length
            particle_y = 357 + math.sin(phase + particle * 1.4) * 5
            radius = 2 + particle % 2
            canvas.create_oval(
                particle_x - radius, particle_y - radius,
                particle_x + radius, particle_y + radius,
                fill="#A5F3FC", outline=""
            )
            if particle % 3 == 0:
                canvas.create_line(
                    particle_x - 11, particle_y,
                    particle_x - 5, particle_y,
                    fill="#67E8F9", width=2
                )

        piston_y = 308 + math.sin(phase * 2) * 1.5
        if self.animating and getattr(self, "input_pressing", False):
            piston_y += 16
        self._draw_prism(
            canvas, input_x - 7, 196, input_x + 7, piston_y, 8, -5,
            "#A9BDCA", "#D8E5EC", "#738B9A", "#DBE7ED"
        )
        self._draw_prism(
            canvas, input_x - 45, piston_y, input_x + 45, piston_y + 16,
            10, -6, "#B6C7D1", "#F1F7FA", "#71899A", "#F8FAFC"
        )
        self._draw_prism(
            canvas, output_x - 8, 197 - self.lift_px,
            output_x + 8, 305 - self.lift_px, 6, -4,
            "#91A8B6", "#D9E5EB", "#627C8B", "#D9E5EB"
        )
        piston_top = 305 - self.lift_px
        self._draw_prism(
            canvas, output_x - 58, piston_top, output_x + 58, piston_top + 17,
            12, -7, "#AFC0C9", "#F1F7FA", "#71899A", "#F8FAFC"
        )

        arrow_y = 119 + math.sin(phase * 1.5) * 4
        canvas.create_line(
            input_x, arrow_y, input_x, 170,
            fill=ACCENT, width=3, arrow=tk.LAST
        )
        canvas.create_text(
            input_x, 98, text=f"{self.input_force.get():.0f} N",
            fill="#7DD3FC", font=("Segoe UI", 10, "bold")
        )

        platform_y = piston_top - 69
        self._draw_prism(
            canvas, output_x - 96, platform_y - 9, output_x + 96, platform_y,
            16, -9, "#91A7B4", "#E6F0F4", "#5F7787", "#F8FAFC"
        )
        crate_bottom = platform_y - 9
        crate_top = crate_bottom - 54
        bob = math.sin(phase * 1.6) * (1 if self.animating else 2)
        crate_top += bob
        crate_bottom += bob
        self._draw_prism(
            canvas, output_x - 48, crate_top, output_x + 48, crate_bottom,
            18, -11, "#C47A17", "#FCD34D", "#8F4E12", "#FDE68A"
        )
        canvas.create_line(
            output_x - 33, crate_top + 12,
            output_x + 30, crate_top + 12,
            fill="#FFE7A3", width=2
        )
        canvas.create_text(
            output_x, crate_top + 30,
            text=f"{self.load_mass.get():.0f} kg",
            fill="#172033", font=("Segoe UI", 10, "bold")
        )

        canvas.create_line(38, 397, width - 38, 397, fill="#688198", width=2)
        for x in (input_x, output_x):
            canvas.create_oval(
                x - 5, 392, x + 5, 402, fill=ACCENT, outline="#CFFAFE"
            )
        canvas.create_text(
            input_x, 419, text="SMALL PISTON", fill=MUTED,
            font=("Segoe UI", 8, "bold")
        )
        canvas.create_text(
            output_x, 419, text="LARGE PISTON", fill=MUTED,
            font=("Segoe UI", 8, "bold")
        )

        lift_percent = round(self.lift_px / self.MAX_LIFT_PX * 100)
        canvas.create_text(
            width / 2, 449,
            text=f"STROKES  {self.pump_steps}    /    LIFT  {lift_percent}%",
            fill=ACCENT, font=("Segoe UI", 9, "bold")
        )

    @staticmethod
    def _draw_prism(canvas, x1, y1, x2, y2, depth_x, depth_y,
                    front, top, side, outline):
        canvas.create_polygon(
            x1, y1, x2, y1, x2 + depth_x, y1 + depth_y,
            x1 + depth_x, y1 + depth_y,
            fill=top, outline=outline, width=1,
        )
        canvas.create_polygon(
            x2, y1, x2 + depth_x, y1 + depth_y,
            x2 + depth_x, y2 + depth_y, x2, y2,
            fill=side, outline=outline, width=1,
        )
        canvas.create_rectangle(
            x1, y1, x2, y2, fill=front, outline=outline, width=2
        )

    def _animate_scene(self):
        self.animation_phase += 1
        self._draw_system()
        self.root.after(70, self._animate_scene)

    def _update_speed_label(self, _value):
        self.speed_label.configure(text=f"{self.auto_speed.get():.1f}×")

    def _toggle_auto(self):
        if self.auto_run.get():
            self.status_label.configure(
                text="Automatic pumping started. Use the speed control to adjust cadence.",
                fg=GREEN,
            )
            self._auto_pump()
            return

        if self.auto_after_id is not None:
            self.root.after_cancel(self.auto_after_id)
            self.auto_after_id = None
        self.status_label.configure(text="Automatic pumping paused.", fg=MUTED)

    def _auto_pump(self):
        self.auto_after_id = None
        if not self.auto_run.get() or self.animating:
            return
        self._pump()

    def _pump(self):
        if self.animating:
            return
        if self.auto_after_id is not None:
            self.root.after_cancel(self.auto_after_id)
            self.auto_after_id = None

        output_force = (
            self.input_force.get()
            / max(self.small_area.get(), 0.0001)
            * max(self.large_area.get(), 0.0001)
        )
        if output_force < self.load_mass.get() * 9.81:
            self.auto_run.set(False)
            self.status_label.configure(
                text="Lift blocked: increase force or piston area to move this load.",
                fg=ORANGE,
            )
            return

        if self.lift_px >= self.MAX_LIFT_PX:
            self.auto_run.set(False)
            self.status_label.configure(
                text="Maximum lift reached. Press Reset to lower the platform.",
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
            eased_progress = progress * progress * (3 - 2 * progress)
            self.lift_px = self.lift_start + self.lift_increment * eased_progress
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
            text=f"Lifted one stroke. Total strokes: {self.pump_steps}.",
            fg=GREEN,
        )
        if self.auto_run.get():
            delay = int(600 / max(self.auto_speed.get(), 0.5))
            self.auto_after_id = self.root.after(delay, self._auto_pump)

    def _reset(self):
        if self.animating:
            return
        self.auto_run.set(False)
        if self.auto_after_id is not None:
            self.root.after_cancel(self.auto_after_id)
            self.auto_after_id = None
        self.lift_px = 0
        self.pump_steps = 0
        self._update_simulation()


if __name__ == "__main__":
    app = tk.Tk()
    simulation = HydraulicLiftSimulation(app)
    app.mainloop()
