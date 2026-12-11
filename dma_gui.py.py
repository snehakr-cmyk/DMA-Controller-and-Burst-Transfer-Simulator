import queue
import re
import subprocess
import sys
import threading
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk


PROJECT_FOLDER = Path(__file__).resolve().parent
MAIN_SCRIPT = PROJECT_FOLDER / "main.py"
ARCHITECTURE_IMAGE = (
    PROJECT_FOLDER / "Diagrams" / "DMA Controller Hardware Architecture.png"
)
SOURCE_DATA = [11, 22, 33, 44, 55, 66, 77, 88, 99, 100]
STATES = ("IDLE", "SETUP", "REQUEST_BUS", "TRANSFER", "INTERRUPT", "COMPLETE")

BACKGROUND = "#f3f6fb"
NAVY = "#102a43"
BLUE = "#2878b5"
GREEN = "#23845b"
RED = "#bf3b45"
MUTED = "#62758a"


class DMAVisualizer:
    def __init__(self, root):
        self.root = root
        self.root.title("DMA Controller and Burst Transfer Simulator")
        self.root.geometry("1280x900")
        self.root.minsize(1050, 720)
        self.root.configure(bg=BACKGROUND)

        self.events = queue.Queue()
        self.state_labels = {}
        self.ram_cells = []
        self.source_cells = []
        self.integrity_value = tk.StringVar(value="Not run")
        self.pio_value = tk.StringVar(value="—")
        self.dma_value = tk.StringVar(value="—")
        self.improvement_value = tk.StringVar(value="—")
        self.bursts_value = tk.StringVar(value="—")
        self.status_value = tk.StringVar(value="Ready")

        self._configure_styles()
        self._build_header()
        self._build_tabs()
        self._build_simulator_tab()
        self._build_architecture_tab()

    def _configure_styles(self):
        style = ttk.Style(self.root)
        style.theme_use("clam")
        style.configure("TFrame", background=BACKGROUND)
        style.configure("Card.TFrame", background="#ffffff")
        style.configure(
            "TLabel",
            background=BACKGROUND,
            foreground=NAVY,
            font=("Segoe UI", 10),
        )
        style.configure(
            "Card.TLabel",
            background="#ffffff",
            foreground=NAVY,
            font=("Segoe UI", 10),
        )
        style.configure(
            "Heading.TLabel",
            background=BACKGROUND,
            foreground=NAVY,
            font=("Segoe UI", 17, "bold"),
        )
        style.configure(
            "CardHeading.TLabel",
            background="#ffffff",
            foreground=NAVY,
            font=("Segoe UI", 11, "bold"),
        )
        style.configure(
            "Value.TLabel",
            background="#ffffff",
            foreground=BLUE,
            font=("Segoe UI", 14, "bold"),
        )
        style.configure("State.TLabel", background="#e8eef5", foreground=MUTED)
        style.configure(
            "ActiveState.TLabel", background=BLUE, foreground="#ffffff"
        )
        style.configure(
            "DoneState.TLabel", background="#d9f0e5", foreground=GREEN
        )
        style.configure(
            "TButton", font=("Segoe UI", 10, "bold"), padding=(12, 8)
        )
        style.configure(
            "Run.TButton",
            background=BLUE,
            foreground="#ffffff",
            padding=(16, 10),
        )
        style.map(
            "Run.TButton",
            background=[("disabled", "#aab7c4"), ("active", "#1d6194")],
            foreground=[("disabled", "#ffffff")],
        )
        style.configure(
            "TNotebook", background=BACKGROUND, borderwidth=0
        )
        style.configure(
            "TNotebook.Tab",
            padding=(18, 9),
            font=("Segoe UI", 10, "bold"),
        )
        style.configure(
            "Horizontal.TProgressbar",
            troughcolor="#e3eaf2",
            background=GREEN,
            bordercolor="#e3eaf2",
            lightcolor=GREEN,
            darkcolor=GREEN,
        )

    def _build_header(self):
        header = tk.Frame(self.root, bg=NAVY, padx=22, pady=14)
        header.pack(fill="x")
        tk.Label(
            header,
            text="DMA Controller",
            bg=NAVY,
            fg="#ffffff",
            font=("Segoe UI", 21, "bold"),
        ).pack(side="left")
        tk.Label(
            header,
            text="Burst Transfer Simulator",
            bg=NAVY,
            fg="#c8d8e8",
            font=("Segoe UI", 13),
        ).pack(side="left", padx=(12, 0), pady=(5, 0))

    def _build_tabs(self):
        self.tabs = ttk.Notebook(self.root)
        self.tabs.pack(fill="both", expand=True, padx=16, pady=(12, 6))
        self.simulator_tab = ttk.Frame(self.tabs, padding=14)
        self.architecture_tab = ttk.Frame(self.tabs, padding=14)
        self.tabs.add(self.simulator_tab, text="Simulator")
        self.tabs.add(self.architecture_tab, text="Hardware Architecture")

        footer = tk.Frame(self.root, bg=BACKGROUND, padx=20, pady=4)
        footer.pack(fill="x")
        ttk.Label(footer, textvariable=self.status_value).pack(side="left")
        ttk.Label(
            footer,
            text="Runs the existing main.py simulator",
            foreground=MUTED,
        ).pack(side="right")

    def _build_simulator_tab(self):
        tab = self.simulator_tab
        tab.columnconfigure(0, weight=1)
        tab.columnconfigure(1, weight=1)
        tab.rowconfigure(3, weight=1)

        ttk.Label(
            tab, text="Configure and run a transfer", style="Heading.TLabel"
        ).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 10))

        controls = ttk.Frame(tab, style="Card.TFrame", padding=14)
        controls.grid(row=1, column=0, sticky="nsew", padx=(0, 8))
        metrics = ttk.Frame(tab, style="Card.TFrame", padding=14)
        metrics.grid(row=1, column=1, sticky="nsew", padx=(8, 0))

        ttk.Label(controls, text="Transfer settings", style="CardHeading.TLabel").grid(
            row=0, column=0, columnspan=2, sticky="w", pady=(0, 10)
        )
        ttk.Label(controls, text="Burst size (items)", style="Card.TLabel").grid(
            row=1, column=0, sticky="w", pady=4
        )
        self.burst_input = tk.Spinbox(
            controls, from_=1, to=len(SOURCE_DATA), width=8, font=("Segoe UI", 11)
        )
        self.burst_input.delete(0, "end")
        self.burst_input.insert(0, "3")
        self.burst_input.grid(row=1, column=1, sticky="e", padx=(10, 0), pady=4)

        ttk.Label(controls, text="Transfer count", style="Card.TLabel").grid(
            row=2, column=0, sticky="w", pady=4
        )
        self.count_input = tk.Spinbox(
            controls, from_=0, to=len(SOURCE_DATA), width=8, font=("Segoe UI", 11)
        )
        self.count_input.delete(0, "end")
        self.count_input.insert(0, str(len(SOURCE_DATA)))
        self.count_input.grid(row=2, column=1, sticky="e", padx=(10, 0), pady=4)

        self.run_button = ttk.Button(
            controls,
            text="Run DMA transfer",
            style="Run.TButton",
            command=self.run_transfer,
        )
        self.run_button.grid(
            row=3, column=0, columnspan=2, sticky="ew", pady=(12, 0)
        )

        ttk.Label(metrics, text="Run results", style="CardHeading.TLabel").grid(
            row=0, column=0, columnspan=4, sticky="w", pady=(0, 10)
        )
        metric_items = (
            ("PIO cycles", self.pio_value),
            ("DMA cycles", self.dma_value),
            ("Improvement", self.improvement_value),
            ("Bursts", self.bursts_value),
        )
        for column, (title, variable) in enumerate(metric_items):
            item = ttk.Frame(metrics, style="Card.TFrame")
            item.grid(row=1, column=column, sticky="nsew", padx=4)
            metrics.columnconfigure(column, weight=1)
            ttk.Label(item, text=title, style="Card.TLabel").pack(anchor="w")
            ttk.Label(item, textvariable=variable, style="Value.TLabel").pack(
                anchor="w", pady=(4, 0)
            )
        integrity_row = ttk.Frame(metrics, style="Card.TFrame")
        integrity_row.grid(row=2, column=0, columnspan=4, sticky="w", pady=(12, 0))
        ttk.Label(
            integrity_row, text="SHA-256 evidence integrity: ", style="Card.TLabel"
        ).pack(side="left")
        self.integrity_label = ttk.Label(
            integrity_row, textvariable=self.integrity_value, style="Card.TLabel"
        )
        self.integrity_label.pack(side="left")

        state_frame = ttk.Frame(tab, style="Card.TFrame", padding=12)
        state_frame.grid(
            row=2, column=0, columnspan=2, sticky="ew", pady=(12, 0)
        )
        ttk.Label(
            state_frame, text="Controller state", style="CardHeading.TLabel"
        ).pack(anchor="w", pady=(0, 8))
        state_row = ttk.Frame(state_frame, style="Card.TFrame")
        state_row.pack(fill="x")
        for state in STATES:
            label = ttk.Label(
                state_row,
                text=state.replace("_", " "),
                style="State.TLabel",
                anchor="center",
                padding=(8, 7),
            )
            label.pack(side="left", fill="x", expand=True, padx=3)
            self.state_labels[state] = label

        memory_frame = ttk.Frame(tab, style="Card.TFrame", padding=12)
        memory_frame.grid(
            row=3, column=0, columnspan=2, sticky="nsew", pady=(12, 0)
        )
        memory_frame.columnconfigure(0, weight=1)
        memory_frame.columnconfigure(1, weight=1)
        self._build_memory_row(memory_frame, "I/O source data", SOURCE_DATA, 0)
        self._build_memory_row(
            memory_frame, "Destination RAM", ["—"] * len(SOURCE_DATA), 1
        )
        self.progress = ttk.Progressbar(
            memory_frame,
            mode="determinate",
            maximum=len(SOURCE_DATA),
            style="Horizontal.TProgressbar",
        )
        self.progress.grid(
            row=2, column=0, columnspan=2, sticky="ew", pady=(14, 3)
        )
        self.progress_text = ttk.Label(
            memory_frame, text="0 of 10 items transferred", style="Card.TLabel"
        )
        self.progress_text.grid(row=3, column=0, columnspan=2, sticky="w")

        output_frame = ttk.Frame(tab, style="Card.TFrame", padding=10)
        output_frame.grid(
            row=4, column=0, columnspan=2, sticky="nsew", pady=(12, 0)
        )
        tab.rowconfigure(4, weight=1)
        ttk.Label(output_frame, text="Simulator output", style="CardHeading.TLabel").pack(
            anchor="w", pady=(0, 6)
        )
        output_body = ttk.Frame(output_frame)
        output_body.pack(fill="both", expand=True)
        self.output = tk.Text(
            output_body,
            height=8,
            wrap="word",
            state="disabled",
            bg="#f8fafc",
            fg="#25384a",
            font=("Consolas", 9),
            relief="flat",
            padx=8,
            pady=6,
        )
        scrollbar = ttk.Scrollbar(
            output_body, orient="vertical", command=self.output.yview
        )
        self.output.configure(yscrollcommand=scrollbar.set)
        self.output.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def _build_memory_row(self, parent, title, values, row):
        panel = ttk.Frame(parent, style="Card.TFrame")
        panel.grid(row=row, column=0, columnspan=2, sticky="ew", pady=5)
        panel.columnconfigure(1, weight=1)
        ttk.Label(panel, text=title, style="CardHeading.TLabel", width=18).grid(
            row=0, column=0, sticky="w", padx=(0, 8)
        )
        cells = []
        cells_frame = ttk.Frame(panel, style="Card.TFrame")
        cells_frame.grid(row=0, column=1, sticky="ew")
        for index, value in enumerate(values):
            cell = ttk.Label(
                cells_frame,
                text=str(value),
                anchor="center",
                padding=(3, 8),
                style="Card.TLabel",
            )
            cell.grid(row=0, column=index, sticky="ew", padx=2)
            cells_frame.columnconfigure(index, weight=1)
            cells.append(cell)
        if row == 0:
            self.source_cells = cells
        else:
            self.ram_cells = cells

    def _build_architecture_tab(self):
        tab = self.architecture_tab
        tab.columnconfigure(0, weight=1)
        tab.rowconfigure(1, weight=1)
        ttk.Label(
            tab, text="DMA hardware architecture", style="Heading.TLabel"
        ).grid(row=0, column=0, sticky="w", pady=(0, 10))
        image_frame = ttk.Frame(tab, style="Card.TFrame", padding=12)
        image_frame.grid(row=1, column=0, sticky="nsew")
        image_frame.columnconfigure(0, weight=1)
        image_frame.rowconfigure(0, weight=1)

        if not ARCHITECTURE_IMAGE.is_file():
            ttk.Label(
                image_frame,
                text=f"Architecture image not found:\n{ARCHITECTURE_IMAGE}",
                style="Card.TLabel",
                justify="left",
            ).grid(row=0, column=0, sticky="nw")
            return

        try:
            from PIL import Image, ImageTk

            with Image.open(ARCHITECTURE_IMAGE) as image:
                display_image = image.convert("RGB")
            display_image.thumbnail((1100, 680))
            self.architecture_photo = ImageTk.PhotoImage(
                display_image, master=self.root
            )
        except ImportError:
            ttk.Label(
                image_frame,
                text="Displaying this PNG requires Pillow. Install it with:\n"
                "python -m pip install Pillow",
                style="Card.TLabel",
                justify="left",
            ).grid(row=0, column=0, sticky="nw")
            return
        except (OSError, tk.TclError) as error:
            ttk.Label(
                image_frame,
                text=f"Could not load the architecture image:\n{error}",
                style="Card.TLabel",
                justify="left",
            ).grid(row=0, column=0, sticky="nw")
            return

        ttk.Label(
            image_frame,
            image=self.architecture_photo,
            style="Card.TLabel",
        ).grid(row=0, column=0, sticky="n")

    def run_transfer(self):
        try:
            burst_size = int(self.burst_input.get())
            transfer_count = int(self.count_input.get())
        except ValueError:
            messagebox.showerror("Invalid settings", "Enter whole numbers for both settings.")
            return

        if not 1 <= burst_size <= len(SOURCE_DATA):
            messagebox.showerror(
                "Invalid burst size",
                f"Burst size must be from 1 to {len(SOURCE_DATA)}.",
            )
            return
        if not 0 <= transfer_count <= len(SOURCE_DATA):
            messagebox.showerror(
                "Invalid transfer count",
                f"Transfer count must be from 0 to {len(SOURCE_DATA)}.",
            )
            return
        if not MAIN_SCRIPT.is_file():
            messagebox.showerror("Simulator not found", f"Could not find:\n{MAIN_SCRIPT}")
            return

        self._reset_view(transfer_count)
        self.run_button.configure(state="disabled")
        self.status_value.set("Running main.py and reading its transfer trace…")
        threading.Thread(
            target=self._run_simulator,
            args=(burst_size, transfer_count),
            daemon=True,
        ).start()
        self.root.after(70, self._show_next_event)

    def _reset_view(self, transfer_count):
        self.output.configure(state="normal")
        self.output.delete("1.0", "end")
        self.output.configure(state="disabled")
        self.progress.configure(maximum=max(transfer_count, 1), value=0)
        self.progress_text.configure(
            text=f"0 of {transfer_count} items transferred"
        )
        self.pio_value.set("—")
        self.dma_value.set("—")
        self.improvement_value.set("—")
        self.bursts_value.set("—")
        self.integrity_value.set("Pending")
        self.integrity_label.configure(foreground=NAVY)
        for cell in self.ram_cells:
            cell.configure(text="—", background="#f3f6fb")
        for label in self.state_labels.values():
            label.configure(style="State.TLabel")
        self._set_state("IDLE")

    def _run_simulator(self, burst_size, transfer_count):
        try:
            process = subprocess.Popen(
                [sys.executable, "-u", str(MAIN_SCRIPT)],
                cwd=str(PROJECT_FOLDER),
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                encoding="utf-8",
                errors="replace",
                bufsize=1,
            )
            process.stdin.write(f"{burst_size}\n{transfer_count}\n")
            process.stdin.close()
            for line in process.stdout:
                self.events.put(("line", line.rstrip("\r\n")))
            return_code = process.wait()
            self.events.put(("done", return_code))
        except OSError as error:
            self.events.put(("error", str(error)))

    def _show_next_event(self):
        try:
            event, value = self.events.get_nowait()
        except queue.Empty:
            self.root.after(60, self._show_next_event)
            return

        if event == "line":
            self._display_line(value)
            pause = 300 if (
                value.startswith("Current State:")
                or value.startswith("Transferring items:")
            ) else 35
            self.root.after(pause, self._show_next_event)
        elif event == "done":
            self.run_button.configure(state="normal")
            if value == 0:
                if self.integrity_value.get() == "FAIL":
                    self.status_value.set("Transfer finished; evidence integrity check failed.")
                else:
                    self.status_value.set("Simulation finished.")
            else:
                self.status_value.set(f"Simulator exited with code {value}.")
                messagebox.showerror(
                    "Simulator failed",
                    f"main.py exited with code {value}. See simulator output for details.",
                )
        else:
            self.run_button.configure(state="normal")
            self.status_value.set("Could not start the simulator.")
            messagebox.showerror("Could not start simulator", value)

    def _display_line(self, line):
        self.output.configure(state="normal")
        self.output.insert("end", line + "\n")
        self.output.see("end")
        self.output.configure(state="disabled")

        state_match = re.match(r"Current State:\s*(\w+)", line)
        if state_match:
            self._set_state(state_match.group(1))

        transfer_match = re.match(r"Transferring items:\s*(\d+)\s*to\s*(\d+)", line)
        if transfer_match:
            start, end = (int(value) for value in transfer_match.groups())
            for index in range(start - 1, end):
                self.ram_cells[index].configure(
                    text=str(SOURCE_DATA[index]), background="#d9f0e5"
                )
            self.progress.configure(value=end)
            count = int(self.count_input.get())
            self.progress_text.configure(
                text=f"{end} of {count} items transferred"
            )

        if line.startswith("PIO Total Cycles:"):
            self.pio_value.set(line.split(":", 1)[1].strip())
        elif line.startswith("DMA Total Cycles:"):
            self.dma_value.set(line.split(":", 1)[1].strip())
        elif line.startswith("Performance Improvement:"):
            self.improvement_value.set(line.split(":", 1)[1].strip())
        elif line.startswith("Number of Bursts:"):
            self.bursts_value.set(line.split(":", 1)[1].strip())
        elif line.startswith("Evidence Integrity:"):
            result = line.split(":", 1)[1].strip()
            self.integrity_value.set(result)
            color = GREEN if result == "PASS" else RED
            self.integrity_label.configure(foreground=color)

    def _set_state(self, current_state):
        if current_state not in self.state_labels:
            return
        current_index = STATES.index(current_state)
        for index, state in enumerate(STATES):
            style = (
                "ActiveState.TLabel"
                if state == current_state
                else "DoneState.TLabel"
                if index < current_index
                else "State.TLabel"
            )
            self.state_labels[state].configure(style=style)


def main():
    root = tk.Tk()
    DMAVisualizer(root)
    root.mainloop()


if __name__ == "__main__":
    main()
