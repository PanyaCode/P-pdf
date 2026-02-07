import os
import threading
import customtkinter as ctk
from tkinter import filedialog, messagebox

try:
    from tkinterdnd2 import DND_FILES, TkinterDnD
except Exception:
    DND_FILES = None
    TkinterDnD = None

from processors import FileProcessor


APP_TITLE = "Universal PDF & Image Tool"


class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        if TkinterDnD:
            self._dnd = TkinterDnD.TkinterDnD(self)
        else:
            self._dnd = None

        ctk.set_appearance_mode("System")
        ctk.set_default_color_theme("blue")

        self.title(APP_TITLE)
        self.geometry("980x620")
        self.minsize(900, 560)

        self.output_dir = ctk.StringVar(value=os.path.join(os.getcwd(), "output"))
        self.status_text = ctk.StringVar(value="Ready")
        self.progress_val = ctk.DoubleVar(value=0.0)

        self._build_layout()

    def _build_layout(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        container = ctk.CTkFrame(self)
        container.grid(row=0, column=0, sticky="nsew", padx=12, pady=12)
        container.grid_columnconfigure(0, weight=1)
        container.grid_rowconfigure(1, weight=1)

        header = ctk.CTkFrame(container)
        header.grid(row=0, column=0, sticky="ew", padx=10, pady=(10, 6))
        header.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(header, text=APP_TITLE, font=ctk.CTkFont(size=18, weight="bold")).grid(
            row=0, column=0, sticky="w", padx=(10, 12), pady=10
        )

        out_frame = ctk.CTkFrame(header)
        out_frame.grid(row=0, column=1, sticky="ew", padx=(0, 10), pady=10)
        out_frame.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(out_frame, text="Output folder:").grid(row=0, column=0, sticky="w", padx=(10, 8), pady=8)
        self.output_entry = ctk.CTkEntry(out_frame, textvariable=self.output_dir)
        self.output_entry.grid(row=0, column=1, sticky="ew", padx=(0, 8), pady=8)
        ctk.CTkButton(out_frame, text="Browse", width=90, command=self.pick_output_dir).grid(
            row=0, column=2, sticky="e", padx=(0, 10), pady=8
        )

        self.tabs = ctk.CTkTabview(container)
        self.tabs.grid(row=1, column=0, sticky="nsew", padx=10, pady=6)

        self._build_pdf_tab()
        self._build_merge_split_tab()
        self._build_images_tab()
        self._build_word_tab()
        self._build_security_tab()
        self._build_bgremove_tab()

        footer = ctk.CTkFrame(container)
        footer.grid(row=2, column=0, sticky="ew", padx=10, pady=(6, 10))
        footer.grid_columnconfigure(0, weight=1)
        
        self.progress_bar = ctk.CTkProgressBar(footer, variable=self.progress_val)
        self.progress_bar.grid(row=0, column=0, sticky="ew", padx=10, pady=(8, 2))
        
        ctk.CTkLabel(footer, textvariable=self.status_text, anchor="w").grid(
            row=1, column=0, sticky="ew", padx=10, pady=(0, 8)
        )

    def pick_output_dir(self):
        path = filedialog.askdirectory()
        if path:
            self.output_dir.set(path)

    def _ensure_output_dir(self):
        out = self.output_dir.get().strip()
        if not out:
            raise ValueError("Output folder is empty")
        os.makedirs(out, exist_ok=True)
        return out

    def _set_status(self, text: str):
        self.status_text.set(text)

    def _run_in_thread(self, fn, start_status: str):
        def runner():
            try:
                self._set_status(start_status)
                fn()
                self._set_status("Done")
            except Exception as e:
                self._set_status("Error")
                messagebox.showerror("Error", str(e))

        threading.Thread(target=runner, daemon=True).start()

    # ---------------- PDF tab ----------------
    def _build_pdf_tab(self):
        tab = self.tabs.add("PDF")
        tab.grid_columnconfigure(0, weight=1)

        row = ctk.CTkFrame(tab)
        row.grid(row=0, column=0, sticky="ew", padx=12, pady=12)
        row.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(row, text="PDF file:").grid(row=0, column=0, sticky="w", padx=(10, 8), pady=10)
        self.pdf_path = ctk.StringVar()
        ctk.CTkEntry(row, textvariable=self.pdf_path).grid(row=0, column=1, sticky="ew", padx=(0, 8), pady=10)
        ctk.CTkButton(row, text="Browse", width=90, command=self.pick_pdf).grid(
            row=0, column=2, sticky="e", padx=(0, 10), pady=10
        )

        btns = ctk.CTkFrame(tab)
        btns.grid(row=1, column=0, sticky="w", padx=12, pady=(0, 12))

        self.pdf_img_format = ctk.StringVar(value="png")
        ctk.CTkOptionMenu(btns, values=["png", "jpg"], variable=self.pdf_img_format, width=110).grid(
            row=0, column=0, padx=(0, 10), pady=10
        )
        ctk.CTkButton(btns, text="PDF -> Images", command=self.on_pdf_to_images).grid(
            row=0, column=1, padx=(0, 10), pady=10
        )

    def pick_pdf(self):
        path = filedialog.askopenfilename(filetypes=[("PDF", "*.pdf")])
        if path:
            self.pdf_path.set(path)

    def on_pdf_to_images(self):
        pdf_path = self.pdf_path.get().strip()
        if not pdf_path:
            messagebox.showwarning("Missing", "Please select a PDF file")
            return

        def work():
            out = self._ensure_output_dir()
            fmt = self.pdf_img_format.get().strip().lower()
            base = os.path.splitext(os.path.basename(pdf_path))[0]
            target = os.path.join(out, f"{base}_images")
            FileProcessor.pdf_to_images(pdf_path, target, fmt=fmt)

        self._run_in_thread(work, "Converting PDF to images...")

    # ---------------- Images tab ----------------
    def _build_images_tab(self):
        tab = self.tabs.add("Images")
        tab.grid_columnconfigure(0, weight=1)

        row = ctk.CTkFrame(tab)
        row.grid(row=0, column=0, sticky="ew", padx=12, pady=12)
        row.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(row, text="Images:").grid(row=0, column=0, sticky="w", padx=(10, 8), pady=10)
        self.images_paths = []
        self.images_label = ctk.CTkLabel(row, text="No files selected", anchor="w")
        self.images_label.grid(row=0, column=1, sticky="ew", padx=(0, 8), pady=10)
        ctk.CTkButton(row, text="Browse", width=90, command=self.pick_images).grid(
            row=0, column=2, sticky="e", padx=(0, 10), pady=10
        )

        actions = ctk.CTkFrame(tab)
        actions.grid(row=1, column=0, sticky="w", padx=12, pady=(0, 12))

        ctk.CTkButton(actions, text="Images -> PDF", command=self.on_images_to_pdf).grid(
            row=0, column=0, padx=(0, 10), pady=10
        )

        self.img_target_format = ctk.StringVar(value="png")
        ctk.CTkOptionMenu(actions, values=["jpg", "png"], variable=self.img_target_format, width=110).grid(
            row=0, column=1, padx=(0, 10), pady=10
        )
        ctk.CTkButton(actions, text="Convert Images", command=self.on_convert_images).grid(
            row=0, column=2, padx=(0, 10), pady=10
        )

    def pick_images(self):
        paths = filedialog.askopenfilenames(
            filetypes=[("Images", "*.png;*.jpg;*.jpeg;*.webp;*.bmp"), ("All files", "*")]
        )
        if paths:
            self.images_paths = list(paths)
            self.images_label.configure(text=f"{len(self.images_paths)} file(s) selected")

    def on_images_to_pdf(self):
        if not self.images_paths:
            messagebox.showwarning("Missing", "Please select one or more images")
            return

        def work():
            out = self._ensure_output_dir()
            output_pdf = os.path.join(out, "images_to_pdf.pdf")
            FileProcessor.images_to_pdf(self.images_paths, output_pdf)

        self._run_in_thread(work, "Creating PDF from images...")

    def on_convert_images(self):
        if not self.images_paths:
            messagebox.showwarning("Missing", "Please select one or more images")
            return

        target_fmt = self.img_target_format.get().strip().lower()

        def work():
            out = self._ensure_output_dir()
            target_dir = os.path.join(out, f"converted_{target_fmt}")
            os.makedirs(target_dir, exist_ok=True)

            for p in self.images_paths:
                base = os.path.splitext(os.path.basename(p))[0]
                ext = "jpg" if target_fmt in ["jpg", "jpeg"] else target_fmt
                out_path = os.path.join(target_dir, f"{base}.{ext}")
                FileProcessor.convert_image(p, out_path, target_fmt)

        self._run_in_thread(work, "Converting images...")

    # ---------------- Word tab ----------------
    def _build_word_tab(self):
        tab = self.tabs.add("Word")
        tab.grid_columnconfigure(0, weight=1)

        pdf_row = ctk.CTkFrame(tab)
        pdf_row.grid(row=0, column=0, sticky="ew", padx=12, pady=(12, 6))
        pdf_row.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(pdf_row, text="PDF (for PDF -> Word):").grid(row=0, column=0, sticky="w", padx=(10, 8), pady=10)
        self.pdf_for_word = ctk.StringVar()
        ctk.CTkEntry(pdf_row, textvariable=self.pdf_for_word).grid(row=0, column=1, sticky="ew", padx=(0, 8), pady=10)
        ctk.CTkButton(pdf_row, text="Browse", width=90, command=self.pick_pdf_for_word).grid(
            row=0, column=2, sticky="e", padx=(0, 10), pady=10
        )

        docx_row = ctk.CTkFrame(tab)
        docx_row.grid(row=1, column=0, sticky="ew", padx=12, pady=(6, 12))
        docx_row.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(docx_row, text="DOCX (for Word -> PDF):").grid(row=0, column=0, sticky="w", padx=(10, 8), pady=10)
        self.docx_for_pdf = ctk.StringVar()
        ctk.CTkEntry(docx_row, textvariable=self.docx_for_pdf).grid(row=0, column=1, sticky="ew", padx=(0, 8), pady=10)
        ctk.CTkButton(docx_row, text="Browse", width=90, command=self.pick_docx_for_pdf).grid(
            row=0, column=2, sticky="e", padx=(0, 10), pady=10
        )

        actions = ctk.CTkFrame(tab)
        actions.grid(row=2, column=0, sticky="w", padx=12, pady=(0, 12))

        ctk.CTkButton(actions, text="PDF -> Word", command=self.on_pdf_to_word).grid(
            row=0, column=0, padx=(0, 10), pady=10
        )
        ctk.CTkButton(actions, text="Word -> PDF", command=self.on_word_to_pdf).grid(
            row=0, column=1, padx=(0, 10), pady=10
        )

    def pick_pdf_for_word(self):
        path = filedialog.askopenfilename(filetypes=[("PDF", "*.pdf")])
        if path:
            self.pdf_for_word.set(path)

    def pick_docx_for_pdf(self):
        path = filedialog.askopenfilename(filetypes=[("Word", "*.docx")])
        if path:
            self.docx_for_pdf.set(path)

    def on_pdf_to_word(self):
        pdf_path = self.pdf_for_word.get().strip()
        if not pdf_path:
            messagebox.showwarning("Missing", "Please select a PDF file")
            return

        def work():
            out = self._ensure_output_dir()
            base = os.path.splitext(os.path.basename(pdf_path))[0]
            out_docx = os.path.join(out, f"{base}.docx")
            FileProcessor.pdf_to_word(pdf_path, out_docx)

        self._run_in_thread(work, "Converting PDF to Word...")

    def on_word_to_pdf(self):
        docx_path = self.docx_for_pdf.get().strip()
        if not docx_path:
            messagebox.showwarning("Missing", "Please select a DOCX file")
            return

        def work():
            out = self._ensure_output_dir()
            base = os.path.splitext(os.path.basename(docx_path))[0]
            out_pdf = os.path.join(out, f"{base}.pdf")
            FileProcessor.word_to_pdf(docx_path, out_pdf)

        self._run_in_thread(work, "Converting Word to PDF...")

    # ---------------- Security tab ----------------
    def _build_security_tab(self):
        tab = self.tabs.add("Security")
        tab.grid_columnconfigure(0, weight=1)

        row = ctk.CTkFrame(tab)
        row.grid(row=0, column=0, sticky="ew", padx=12, pady=12)
        row.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(row, text="PDF file:").grid(row=0, column=0, sticky="w", padx=(10, 8), pady=10)
        self.sec_pdf_path = ctk.StringVar()
        ctk.CTkEntry(row, textvariable=self.sec_pdf_path).grid(row=0, column=1, sticky="ew", padx=(0, 8), pady=10)
        ctk.CTkButton(row, text="Browse", width=90, command=self.pick_sec_pdf).grid(
            row=0, column=2, sticky="e", padx=(0, 10), pady=10
        )

        pass_row = ctk.CTkFrame(tab)
        pass_row.grid(row=1, column=0, sticky="ew", padx=12, pady=(0, 12))
        pass_row.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(pass_row, text="Password:").grid(row=0, column=0, sticky="w", padx=(10, 8), pady=10)
        self.password = ctk.StringVar()
        ctk.CTkEntry(pass_row, textvariable=self.password, show="*").grid(row=0, column=1, sticky="ew", padx=(0, 8), pady=10)

        actions = ctk.CTkFrame(tab)
        actions.grid(row=2, column=0, sticky="w", padx=12, pady=(0, 12))

        ctk.CTkButton(actions, text="Lock PDF", command=self.on_lock_pdf).grid(
            row=0, column=0, padx=(0, 10), pady=10
        )
        ctk.CTkButton(actions, text="Unlock PDF", command=self.on_unlock_pdf).grid(
            row=0, column=1, padx=(0, 10), pady=10
        )

    def pick_sec_pdf(self):
        path = filedialog.askopenfilename(filetypes=[("PDF", "*.pdf")])
        if path:
            self.sec_pdf_path.set(path)

    def on_lock_pdf(self):
        pdf_path = self.sec_pdf_path.get().strip()
        pw = self.password.get()
        if not pdf_path:
            messagebox.showwarning("Missing", "Please select a PDF file")
            return
        if not pw:
            messagebox.showwarning("Missing", "Please enter a password")
            return

        def work():
            out = self._ensure_output_dir()
            base = os.path.splitext(os.path.basename(pdf_path))[0]
            out_pdf = os.path.join(out, f"{base}_locked.pdf")
            FileProcessor.protect_pdf(pdf_path, out_pdf, pw)

        self._run_in_thread(work, "Locking PDF...")

    def on_unlock_pdf(self):
        pdf_path = self.sec_pdf_path.get().strip()
        pw = self.password.get()
        if not pdf_path:
            messagebox.showwarning("Missing", "Please select a PDF file")
            return
        if not pw:
            messagebox.showwarning("Missing", "Please enter the password")
            return

        def work():
            out = self._ensure_output_dir()
            base = os.path.splitext(os.path.basename(pdf_path))[0]
            out_pdf = os.path.join(out, f"{base}_unlocked.pdf")
            ok = FileProcessor.unlock_pdf(pdf_path, out_pdf, pw)
            if not ok:
                raise ValueError("Wrong password or unable to decrypt this PDF")

        self._run_in_thread(work, "Unlocking PDF...")

    # ---------------- Background removal tab ----------------
    def _build_bgremove_tab(self):
        tab = self.tabs.add("BG Remove")
        tab.grid_columnconfigure(0, weight=1)

        row = ctk.CTkFrame(tab)
        row.grid(row=0, column=0, sticky="ew", padx=12, pady=12)
        row.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(row, text="Image:").grid(row=0, column=0, sticky="w", padx=(10, 8), pady=10)
        self.bg_img_path = ctk.StringVar()
        ctk.CTkEntry(row, textvariable=self.bg_img_path).grid(row=0, column=1, sticky="ew", padx=(0, 8), pady=10)
        ctk.CTkButton(row, text="Browse", width=90, command=self.pick_bg_image).grid(
            row=0, column=2, sticky="e", padx=(0, 10), pady=10
        )

        actions = ctk.CTkFrame(tab)
        actions.grid(row=1, column=0, sticky="w", padx=12, pady=(0, 12))

        ctk.CTkButton(actions, text="Remove Background", command=self.on_remove_bg).grid(
            row=0, column=0, padx=(0, 10), pady=10
        )

    def pick_bg_image(self):
        path = filedialog.askopenfilename(filetypes=[("Images", "*.png;*.jpg;*.jpeg;*.webp;*.bmp"), ("All files", "*")])
        if path:
            self.bg_img_path.set(path)

    def on_remove_bg(self):
        img_path = self.bg_img_path.get().strip()
        if not img_path:
            messagebox.showwarning("Missing", "Please select an image")
            return

        def work():
            out = self._ensure_output_dir()
            base = os.path.splitext(os.path.basename(img_path))[0]
            out_img = os.path.join(out, f"{base}_nobg.png")
            FileProcessor.remove_background(img_path, out_img)

        self._run_in_thread(work, "Removing background...")


if __name__ == "__main__":
    app = App()
    app.mainloop()
