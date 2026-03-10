import tkinter as tk
from tkinter import ttk, filedialog, scrolledtext, messagebox
import threading
import os

try:
    import whisper
except ImportError:
    whisper = None


class AudioTranscriberApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Audio to Text Transcriber — Whisper")
        self.root.geometry("700x600")
        self.root.resizable(True, True)

        self.model = None
        self.selected_file = tk.StringVar()
        self.selected_model = tk.StringVar(value="base")
        self.is_transcribing = False

        self._build_ui()
        self._check_whisper()

    def _check_whisper(self):
        if whisper is None:
            messagebox.showerror(
                "Missing Dependency",
                "openai-whisper is not installed.\n\nRun:\n  pip install openai-whisper",
            )
            self.transcribe_btn.config(state="disabled")

    def _build_ui(self):
        # ── Title ──────────────────────────────────────────────────────────
        title = tk.Label(
            self.root,
            text="Audio to Text Transcriber",
            font=("Helvetica", 18, "bold"),
            pady=10,
        )
        title.pack(fill="x")

        # ── File selection ─────────────────────────────────────────────────
        file_frame = ttk.LabelFrame(self.root, text="Audio File", padding=10)
        file_frame.pack(fill="x", padx=15, pady=(0, 8))

        file_entry = ttk.Entry(file_frame, textvariable=self.selected_file, state="readonly")
        file_entry.pack(side="left", fill="x", expand=True, padx=(0, 8))

        browse_btn = ttk.Button(file_frame, text="Browse…", command=self._browse_file)
        browse_btn.pack(side="right")

        # ── Model selection ────────────────────────────────────────────────
        model_frame = ttk.LabelFrame(self.root, text="Whisper Model", padding=10)
        model_frame.pack(fill="x", padx=15, pady=(0, 8))

        models = ["tiny", "base", "small", "medium", "large"]
        descriptions = {
            "tiny":   "Fastest, least accurate (~39 MB)",
            "base":   "Fast, decent accuracy (~74 MB)",
            "small":  "Balanced speed & accuracy (~244 MB)",
            "medium": "High accuracy, slower (~769 MB)",
            "large":  "Best accuracy, slowest (~1.5 GB)",
        }

        for model_name in models:
            row = ttk.Frame(model_frame)
            row.pack(fill="x", pady=1)
            rb = ttk.Radiobutton(
                row,
                text=model_name.capitalize(),
                variable=self.selected_model,
                value=model_name,
                width=10,
            )
            rb.pack(side="left")
            ttk.Label(row, text=descriptions[model_name], foreground="gray").pack(side="left")

        # ── Controls ───────────────────────────────────────────────────────
        ctrl_frame = ttk.Frame(self.root)
        ctrl_frame.pack(fill="x", padx=15, pady=(0, 8))

        self.transcribe_btn = ttk.Button(
            ctrl_frame, text="Transcribe", command=self._start_transcription, width=16
        )
        self.transcribe_btn.pack(side="left")

        self.clear_btn = ttk.Button(ctrl_frame, text="Clear", command=self._clear, width=10)
        self.clear_btn.pack(side="left", padx=8)

        self.save_btn = ttk.Button(ctrl_frame, text="Save Text…", command=self._save_text, width=12)
        self.save_btn.pack(side="left")

        # ── Progress bar ───────────────────────────────────────────────────
        self.progress = ttk.Progressbar(self.root, mode="indeterminate")
        self.progress.pack(fill="x", padx=15, pady=(0, 4))

        # ── Status label ───────────────────────────────────────────────────
        self.status_var = tk.StringVar(value="Ready. Select an audio file to begin.")
        status_label = ttk.Label(self.root, textvariable=self.status_var, foreground="gray")
        status_label.pack(anchor="w", padx=15)

        # ── Output text area ───────────────────────────────────────────────
        output_frame = ttk.LabelFrame(self.root, text="Transcription", padding=10)
        output_frame.pack(fill="both", expand=True, padx=15, pady=(8, 15))

        self.output_text = scrolledtext.ScrolledText(
            output_frame, wrap=tk.WORD, font=("Helvetica", 11), state="disabled"
        )
        self.output_text.pack(fill="both", expand=True)

    # ── Actions ────────────────────────────────────────────────────────────

    def _browse_file(self):
        filetypes = [
            ("Audio files", "*.mp3 *.wav *.m4a *.ogg *.flac *.aac *.wma *.mp4 *.mkv *.webm"),
            ("All files", "*.*"),
        ]
        path = filedialog.askopenfilename(title="Select Audio File", filetypes=filetypes)
        if path:
            self.selected_file.set(path)
            self._set_status(f"File selected: {os.path.basename(path)}")

    def _start_transcription(self):
        if self.is_transcribing:
            return

        path = self.selected_file.get()
        if not path:
            messagebox.showwarning("No File", "Please select an audio file first.")
            return
        if not os.path.isfile(path):
            messagebox.showerror("File Not Found", f"Cannot find:\n{path}")
            return

        self.is_transcribing = True
        self.transcribe_btn.config(state="disabled")
        self.save_btn.config(state="disabled")
        self.progress.start(10)
        self._set_status("Loading model…")
        self._set_output("")

        thread = threading.Thread(target=self._transcribe_worker, args=(path,), daemon=True)
        thread.start()

    def _transcribe_worker(self, path):
        try:
            model_name = self.selected_model.get()
            self._set_status(f"Loading '{model_name}' model (first run may download weights)…")

            self.model = whisper.load_model(model_name)

            self._set_status("Transcribing… please wait.")
            result = self.model.transcribe(path, fp16=False)
            text = result.get("text", "").strip()

            self.root.after(0, self._transcription_done, text)
        except Exception as exc:
            self.root.after(0, self._transcription_error, str(exc))

    def _transcription_done(self, text):
        self._set_output(text if text else "(No speech detected)")
        self._set_status("Transcription complete.")
        self._finish()

    def _transcription_error(self, msg):
        messagebox.showerror("Transcription Error", msg)
        self._set_status("Error during transcription.")
        self._finish()

    def _finish(self):
        self.progress.stop()
        self.is_transcribing = False
        self.transcribe_btn.config(state="normal")
        self.save_btn.config(state="normal")

    def _clear(self):
        self.selected_file.set("")
        self._set_output("")
        self._set_status("Cleared. Select an audio file to begin.")

    def _save_text(self):
        text = self.output_text.get("1.0", tk.END).strip()
        if not text:
            messagebox.showinfo("Nothing to Save", "The transcription output is empty.")
            return
        path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
            title="Save Transcription",
        )
        if path:
            with open(path, "w", encoding="utf-8") as f:
                f.write(text)
            self._set_status(f"Saved to {path}")

    # ── Helpers ────────────────────────────────────────────────────────────

    def _set_status(self, msg):
        self.status_var.set(msg)

    def _set_output(self, text):
        self.output_text.config(state="normal")
        self.output_text.delete("1.0", tk.END)
        if text:
            self.output_text.insert(tk.END, text)
        self.output_text.config(state="disabled")


def main():
    root = tk.Tk()
    app = AudioTranscriberApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
