import queue
import socket
import ssl
import threading
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk
from tkinter.scrolledtext import ScrolledText

SERVER_ADDRESS = ("localhost", 12345)
CERT_DIR = Path(__file__).parent / "certificates"


class ServerUI(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Lab 05 - SSL Server")
        self.geometry("560x400")

        self.server_socket = None
        self.clients = []
        self.lock = threading.Lock()
        # Các luồng không được sửa giao diện trực tiếp nên gửi log qua queue
        self.log_queue = queue.Queue()

        frame = ttk.Frame(self, padding=12)
        frame.pack(fill="both", expand=True)

        top = ttk.Frame(frame)
        top.pack(fill="x", pady=(0, 8))
        self.start_button = ttk.Button(top, text="Khởi động", command=self.start_server)
        self.start_button.pack(side="left")
        self.stop_button = ttk.Button(top, text="Dừng", command=self.stop_server, state="disabled")
        self.stop_button.pack(side="left", padx=6)
        self.status = ttk.Label(top, text="Server đang tắt")
        self.status.pack(side="left", padx=6)

        self.log_box = ScrolledText(frame, state="disabled", wrap="word")
        self.log_box.pack(fill="both", expand=True)

        self.protocol("WM_DELETE_WINDOW", self.on_close)
        self.after(100, self.update_ui)

    def update_ui(self):
        while not self.log_queue.empty():
            self.log_box.config(state="normal")
            self.log_box.insert("end", self.log_queue.get() + "\n")
            self.log_box.config(state="disabled")
            self.log_box.see("end")
        if self.server_socket:
            self.status.config(text=f"Đang chạy - {len(self.clients)} client")
        self.after(100, self.update_ui)

    def start_server(self):
        try:
            context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
            context.load_cert_chain(CERT_DIR / "server-cert.crt", CERT_DIR / "server-key.key")
        except OSError as e:
            messagebox.showerror("Lỗi chứng chỉ", f"Hãy chạy make-cert.bat trong folder certificates trước.\n\n{e}")
            return

        server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            server_socket.bind(SERVER_ADDRESS)
            server_socket.listen(5)
        except OSError as e:
            server_socket.close()
            messagebox.showerror("Lỗi", f"Không mở được cổng {SERVER_ADDRESS[1]}. Có server khác đang chạy?\n\n{e}")
            return

        self.server_socket = server_socket
        self.start_button.config(state="disabled")
        self.stop_button.config(state="normal")
        self.log_queue.put("Server đang chờ kết nối...")
        threading.Thread(target=self.accept_clients, args=(server_socket, context), daemon=True).start()

    def accept_clients(self, server_socket, context):
        while True:
            try:
                client_socket, address = server_socket.accept()
            except OSError:  # Server đã dừng
                return
            threading.Thread(target=self.handle_client, args=(server_socket, context, client_socket, address), daemon=True).start()

    def handle_client(self, server_socket, context, client_socket, address):
        try:
            client_socket.settimeout(10)
            ssl_socket = context.wrap_socket(client_socket, server_side=True)
            ssl_socket.settimeout(None)
        except OSError as e:
            self.log_queue.put(f"Lỗi kết nối SSL từ {address}: {e}")
            client_socket.close()
            return

        with self.lock:
            if self.server_socket is not server_socket:  # Server vừa dừng
                ssl_socket.close()
                return
            self.clients.append(ssl_socket)
        self.log_queue.put(f"Đã kết nối với: {address}")

        try:
            # Mỗi tin nhắn nằm trên một dòng
            with ssl_socket.makefile("r", encoding="utf-8", errors="replace") as reader:
                for line in reader:
                    self.log_queue.put(f"Nhận từ {address[1]}: {line.rstrip()}")
                    self.broadcast(line, ssl_socket)
        except (OSError, ValueError):
            pass
        finally:
            with self.lock:
                if ssl_socket in self.clients:
                    self.clients.remove(ssl_socket)
            ssl_socket.close()
            self.log_queue.put(f"Đã ngắt kết nối: {address}")

    def broadcast(self, line, sender):
        # Gửi dữ liệu đến tất cả các client khác
        with self.lock:
            for client in self.clients:
                if client is not sender:
                    try:
                        client.sendall(line.encode("utf-8"))
                    except OSError:
                        pass  # Luồng của client đó sẽ tự dọn dẹp

    def stop_server(self):
        if not self.server_socket:
            return
        with self.lock:
            server_socket, self.server_socket = self.server_socket, None
            clients = list(self.clients)
        for sock in [server_socket] + clients:
            try:
                sock.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass
        server_socket.close()
        self.start_button.config(state="normal")
        self.stop_button.config(state="disabled")
        self.status.config(text="Server đang tắt")
        self.log_queue.put("Server đã dừng.")

    def on_close(self):
        self.stop_server()
        self.destroy()


if __name__ == "__main__":
    ServerUI().mainloop()