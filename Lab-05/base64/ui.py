import base64
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk

# data.txt luôn nằm cùng folder với file này
DATA_FILE = Path(__file__).parent / "data.txt"


class Base64UI(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Lab 05 - Base64")
        self.geometry("560x420")

        frame = ttk.Frame(self, padding=12)
        frame.pack(fill="both", expand=True)
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(1, weight=1)
        frame.rowconfigure(4, weight=1)

        ttk.Label(frame, text="Thông tin cần mã hóa / giải mã:").grid(row=0, column=0, sticky="w")
        self.input_box = tk.Text(frame, height=6, wrap="char")
        self.input_box.grid(row=1, column=0, sticky="nsew", pady=(4, 8))

        buttons = ttk.Frame(frame)
        buttons.grid(row=2, column=0, sticky="w", pady=(0, 8))
        ttk.Button(buttons, text="Mã hóa", command=self.encrypt).pack(side="left")
        ttk.Button(buttons, text="Giải mã", command=self.decrypt).pack(side="left", padx=6)
        ttk.Button(buttons, text="Giải mã từ data.txt", command=self.decrypt_file).pack(side="left")

        ttk.Label(frame, text="Kết quả:").grid(row=3, column=0, sticky="w")
        self.output_box = tk.Text(frame, height=6, wrap="char", state="disabled")
        self.output_box.grid(row=4, column=0, sticky="nsew", pady=(4, 8))

        self.status = ttk.Label(frame, text="")
        self.status.grid(row=5, column=0, sticky="w")

    def show_result(self, text, status):
        self.output_box.config(state="normal")
        self.output_box.delete("1.0", "end")
        self.output_box.insert("1.0", text)
        self.output_box.config(state="disabled")
        self.status.config(text=status)

    def encrypt(self):
        text = self.input_box.get("1.0", "end-1c")
        if not text:
            messagebox.showwarning("Thiếu dữ liệu", "Hãy nhập thông tin cần mã hóa.")
            return
        encoded = base64.b64encode(text.encode("utf-8")).decode("utf-8")
        try:
            DATA_FILE.write_text(encoded, encoding="utf-8")
        except OSError as e:
            messagebox.showerror("Lỗi", f"Không ghi được data.txt: {e}")
            return
        self.show_result(encoded, "Đã mã hóa và ghi vào tệp data.txt")

    def decrypt(self):
        self.decode_text(self.input_box.get("1.0", "end-1c"), "Đã giải mã")

    def decrypt_file(self):
        try:
            encoded = DATA_FILE.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as e:
            messagebox.showerror("Lỗi", f"Không đọc được data.txt: {e}")
            return
        self.decode_text(encoded, "Đã giải mã từ tệp data.txt")

    def decode_text(self, encoded, status):
        encoded = "".join(encoded.split())
        if not encoded:
            messagebox.showwarning("Thiếu dữ liệu", "Không có chuỗi Base64 để giải mã.")
            return
        try:
            decoded = base64.b64decode(encoded, validate=True).decode("utf-8")
        except ValueError:
            messagebox.showerror("Lỗi", "Chuỗi Base64 không hợp lệ.")
            return
        self.show_result(decoded, status)


if __name__ == "__main__":
    Base64UI().mainloop()