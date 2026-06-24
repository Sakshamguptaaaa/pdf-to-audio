"""
main.py
Main application entry point using CustomTkinter.
"""
import customtkinter as ctk
from tkinter import filedialog, messagebox
import logging
from pdf_parser import PDFDocument
from tts_engine import TTSEngine

logging.basicConfig(level=logging.INFO)

ctk.set_appearance_mode("Dark")  # Modes: "System" (standard), "Dark", "Light"
ctk.set_default_color_theme("blue")  # Themes: "blue" (standard), "green", "dark-blue"

class PDFReaderApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("PDF Voice Reader - Resume Ready")
        self.geometry("900x600")

        self.pdf_doc = None
        self.tts = TTSEngine()

        # UI Layout
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Sidebar (Settings & Controls)
        self.sidebar_frame = ctk.CTkFrame(self, width=250, corner_radius=0)
        self.sidebar_frame.grid(row=0, column=0, sticky="nsew")
        self.sidebar_frame.grid_rowconfigure(6, weight=1)

        self.logo_label = ctk.CTkLabel(self.sidebar_frame, text="PDF Voice Reader", font=ctk.CTkFont(size=20, weight="bold"))
        self.logo_label.grid(row=0, column=0, padx=20, pady=(20, 10))

        self.open_btn = ctk.CTkButton(self.sidebar_frame, text="Open PDF", command=self.open_pdf)
        self.open_btn.grid(row=1, column=0, padx=20, pady=10)

        # Voice Settings
        self.settings_label = ctk.CTkLabel(self.sidebar_frame, text="Voice Settings", font=ctk.CTkFont(weight="bold"))
        self.settings_label.grid(row=2, column=0, padx=20, pady=(20, 0))

        # Voices Combobox
        self.voice_names = self.tts.get_voices()
        self.voice_var = ctk.StringVar(value=self.voice_names[0] if self.voice_names else "")
        self.voice_menu = ctk.CTkOptionMenu(self.sidebar_frame, values=self.voice_names, variable=self.voice_var)
        self.voice_menu.grid(row=3, column=0, padx=20, pady=10)

        # Rate Slider
        self.rate_label = ctk.CTkLabel(self.sidebar_frame, text="Speed")
        self.rate_label.grid(row=4, column=0, padx=20, pady=(10, 0), sticky="w")
        self.rate_slider = ctk.CTkSlider(self.sidebar_frame, from_=-50, to=50, number_of_steps=100)
        self.rate_slider.set(0)
        self.rate_slider.grid(row=5, column=0, padx=20, pady=(0, 10))

        # Export Button
        self.export_btn = ctk.CTkButton(self.sidebar_frame, text="Export to Audio", command=self.export_audio, fg_color="transparent", border_width=2, text_color=("gray10", "#DCE4EE"))
        self.export_btn.grid(row=7, column=0, padx=20, pady=(10, 20))
        self.export_btn.configure(state="disabled")

        # Main View
        self.main_frame = ctk.CTkFrame(self, corner_radius=10)
        self.main_frame.grid(row=0, column=1, padx=20, pady=20, sticky="nsew")
        self.main_frame.grid_rowconfigure(0, weight=1)
        self.main_frame.grid_columnconfigure(0, weight=1)

        self.text_widget = ctk.CTkTextbox(self.main_frame, font=("Helvetica", 16), wrap="word")
        self.text_widget.grid(row=0, column=0, columnspan=3, padx=10, pady=10, sticky="nsew")

        # Playback Controls
        self.controls_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        self.controls_frame.grid(row=1, column=0, columnspan=3, pady=(0, 10))

        self.prev_btn = ctk.CTkButton(self.controls_frame, text="<< Prev Page", command=self.prev_page, state="disabled", width=100)
        self.prev_btn.pack(side="left", padx=10)

        self.play_btn = ctk.CTkButton(self.controls_frame, text="Play", command=self.play_reading, state="disabled", width=80)
        self.play_btn.pack(side="left", padx=10)

        self.pause_btn = ctk.CTkButton(self.controls_frame, text="Pause", command=self.pause_reading, state="disabled", width=80)
        self.pause_btn.pack(side="left", padx=10)

        self.stop_btn = ctk.CTkButton(self.controls_frame, text="Stop", command=self.stop_reading, state="disabled", width=80)
        self.stop_btn.pack(side="left", padx=10)

        self.next_btn = ctk.CTkButton(self.controls_frame, text="Next Page >>", command=self.next_page, state="disabled", width=100)
        self.next_btn.pack(side="left", padx=10)

        # Status Bar
        self.status_bar = ctk.CTkLabel(self.main_frame, text="Welcome! Open a PDF to begin.", anchor="w")
        self.status_bar.grid(row=2, column=0, columnspan=3, padx=10, pady=(0, 10), sticky="ew")

    def _get_selected_voice_id(self):
        return self.voice_var.get()

    def open_pdf(self):
        file_path = filedialog.askopenfilename(filetypes=[("PDF files", "*.pdf")])
        if file_path:
            try:
                self.pdf_doc = PDFDocument(file_path)
                self.update_ui_for_page()
                
                self.play_btn.configure(state="normal")
                self.export_btn.configure(state="normal")
            except Exception as e:
                self.status_bar.configure(text=f"Error: {str(e)}")

    def update_ui_for_page(self):
        if not self.pdf_doc:
            return
            
        text = self.pdf_doc.get_current_page_text()
        self.text_widget.delete("1.0", "end")
        self.text_widget.insert("end", text)
        
        self.status_bar.configure(text=f"Page {self.pdf_doc.current_page + 1} of {self.pdf_doc.num_pages}")
        
        # Update navigation buttons
        self.prev_btn.configure(state="normal" if self.pdf_doc.current_page > 0 else "disabled")
        self.next_btn.configure(state="normal" if self.pdf_doc.current_page < self.pdf_doc.num_pages - 1 else "disabled")

    def prev_page(self):
        if self.pdf_doc and self.pdf_doc.prev_page():
            self.stop_reading()
            self.update_ui_for_page()

    def next_page(self):
        if self.pdf_doc and self.pdf_doc.next_page():
            self.stop_reading()
            self.update_ui_for_page()

    def play_reading(self):
        content = self.text_widget.get("1.0", "end").strip()
        if content:
            voice_name = self.voice_var.get()
            rate = int(self.rate_slider.get())
            
            self.status_bar.configure(text=f"Generating & Reading Page {self.pdf_doc.current_page + 1}...")
            
            self.play_btn.configure(state="disabled")
            self.pause_btn.configure(state="normal", text="Pause")
            self.stop_btn.configure(state="normal")
            
            self.tts.play(content, voice_name=voice_name, rate=rate, on_complete=self.on_reading_complete)

    def on_reading_complete(self):
        # Must be called thread-safe or safely handled in tkinter
        self.after(0, self._reset_play_controls)

    def _reset_play_controls(self):
        self.status_bar.configure(text=f"Page {self.pdf_doc.current_page + 1} of {self.pdf_doc.num_pages}")
        self.play_btn.configure(state="normal")
        self.pause_btn.configure(state="disabled", text="Pause")
        self.stop_btn.configure(state="disabled")

    def pause_reading(self):
        is_paused = self.tts.pause_resume()
        if is_paused:
            self.pause_btn.configure(text="Resume")
            self.status_bar.configure(text="Paused.")
        else:
            self.pause_btn.configure(text="Pause")
            self.status_bar.configure(text=f"Reading Page {self.pdf_doc.current_page + 1}...")

    def stop_reading(self):
        self.tts.stop()
        self._reset_play_controls()

    def export_audio(self):
        if not self.pdf_doc:
            return
            
        output_path = filedialog.asksaveasfilename(defaultextension=".mp3", filetypes=[("MP3 files", "*.mp3"), ("WAV files", "*.wav")])
        if output_path:
            self.status_bar.configure(text="Exporting audio, please wait...")
            self.update() # Force UI update
            
            content = self.text_widget.get("1.0", "end").strip()
            voice_name = self.voice_var.get()
            rate = int(self.rate_slider.get())
            
            success = self.tts.export_to_audio(content, output_path, voice_name=voice_name, rate=rate)
            
            if success:
                self.status_bar.configure(text="Audio exported successfully!")
                messagebox.showinfo("Success", f"Audio saved to {output_path}")
            else:
                self.status_bar.configure(text="Failed to export audio.")
                messagebox.showerror("Error", "Failed to export audio.")
            
            self.update_ui_for_page()

if __name__ == "__main__":
    app = PDFReaderApp()
    app.mainloop()
