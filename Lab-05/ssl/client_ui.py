import queue
import socket
import ssl
import threading
import tkinter as tk
from tkinter import messagebox, ttk
from tkinter.scrolledtext import ScrolledText

SERVER_ADDRESS = ("localhost", 12345)


class Clientui(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Lab 05 - SSL Client")
        self.geometry("480x400")

        self.ssl_socket = None
        self.events = queue.Queue()

        frame = ttk.Frame(self, padding=12)
        frame.pack(fill="both", expand=True)

        top = ttk.Frame(frame)
        top.pack(fill="x", pady=(0, 8))
        self.connect_button = ttk.Button(top, text="Kết nối", command=self.toggle_connection)
        self.connect_button.pack(side="left")
        self.status = ttk.Label(top, text="Chưa kết nối")
        self.status.pack(side="left", padx=8)

        bottom = ttk.Frame(frame)
        bottom.pack(side="bottom", fill="x", pady=(8, 0))
        self.entry = ttk.Entry(bottom)
        self.entry.pack(side="left", fill="x", expand=True)
        self.entry.bind("<Return>", self.send_message)
        self.send_button = ttk.Button(bottom, text="Gửi", command=self.send_message, state="disabled")
        self.send_button.pack(side="left", padx=(6, 0))

        self.chat_box = ScrolledText(frame, state="disabled", wrap="word")
        self.chat_box.pack(fill="both", expand=True)

        self.protocol("WM_DELETE_WINDOW", self.on_close)
        self.after(100, self.process_events)

    def add_line(self, text):
        self.chat_box.config(state="normal")
        self.chat_box.insert("end", text + "\n")
        self.chat_box.config(state="disabled")
        self.chat_box.see("end")

    def process_events(self):
        while not self.events.empty():
            source, text = self.events.get()
            if text is not None:
                self.add_line(f"Nhận: {text}")
            elif source is self.ssl_socket:
                self.disconnect()
        self.after(100, self.process_events)

    def toggle_connection(self):
        if self.ssl_socket:
            self.disconnect()
        else:
            self.connect()

    def connect(self):
        # Chứng chỉ tự ký nên không xác minh (chỉ dùng cho bài thực hành)
        context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
        context.check_hostname = False
        context.verify_mode = ssl.CERT_NONE
        client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        client_socket.settimeout(5)
        try:
            client_socket.connect(SERVER_ADDRESS)
            self.ssl_socket = context.wrap_socket(client_socket, server_hostname="localhost")
        except OSError as e:
            client_socket.close()
            messagebox.showerror("Lỗi", f"Không kết nối được. Server đã khởi động chưa?\n\n{e}")
            return
        self.ssl_socket.settimeout(None)
        self.connect_button.config(text="Ngắt kết nối")
        self.send_button.config(state="normal")
        self.status.config(text=f"Đã kết nối ({self.ssl_socket.version()})")
        self.entry.focus()
        threading.Thread(target=self.receive_data, args=(self.ssl_socket,), daemon=True).start()

    def receive_data(self, ssl_socket):
        try:
            with ssl_socket.makefile("r", encoding="utf-8", errors="replace") as reader:
                for line in reader:
                    self.events.put((ssl_socket, line.rstrip("\n")))
        except (OSError, ValueError):
            pass
        finally:
            ssl_socket.close()
            self.events.put((ssl_socket, None))

    def send_message(self, event=None):
        message = self.entry.get().strip()
        if not message or not self.ssl_socket:
            return
        try:
            self.ssl_socket.sendall((message + "\n").encode("utf-8"))
        except OSError:
            self.disconnect()
            return
        self.add_line(f"Bạn: {message}")
        self.entry.delete(0, "end")

    def disconnect(self):
        if not self.ssl_socket:
            return
        ssl_socket, self.ssl_socket = self.ssl_socket, None
        try:
            ssl_socket.shutdown(socket.SHUT_RDWR)
        except OSError:
            pass
        self.connect_button.config(text="Kết nối")
        self.send_button.config(state="disabled")
        self.status.config(text="Chưa kết nối")
        self.add_line("Kết nối đã đóng.")

    def on_close(self):
        self.disconnect()
        self.destroy()


if __name__ == "__main__":
    Clientui().mainloop()