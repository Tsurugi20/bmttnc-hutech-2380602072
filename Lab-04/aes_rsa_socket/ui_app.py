import socket
import threading
import tkinter as tk
from tkinter import scrolledtext, messagebox
from Crypto.Cipher import AES, PKCS1_OAEP
from Crypto.PublicKey import RSA
from Crypto.Random import get_random_bytes
from Crypto.Util.Padding import pad, unpad


def encrypt_message(key, message):
    cipher = AES.new(key, AES.MODE_CBC)
    ciphertext = cipher.encrypt(pad(message.encode("utf-8"), AES.block_size))
    return cipher.iv + ciphertext


def decrypt_message(key, encrypted_message):
    iv = encrypted_message[: AES.block_size]
    ciphertext = encrypted_message[AES.block_size :]
    cipher = AES.new(key, AES.MODE_CBC, iv)
    decrypted = unpad(cipher.decrypt(ciphertext), AES.block_size)
    return decrypted.decode("utf-8")


class Lab01UI:
    def __init__(self, root):
        self.root = root
        self.root.title("Lab 04 - Câu 01: AES + RSA Socket UI")
        self.sock = None
        self.aes_key = None
        self.running = False

        top = tk.Frame(root, padx=8, pady=8)
        top.pack(fill=tk.X)

        tk.Label(top, text="Host:").pack(side=tk.LEFT)
        self.host_entry = tk.Entry(top, width=14)
        self.host_entry.insert(0, "localhost")
        self.host_entry.pack(side=tk.LEFT, padx=4)

        tk.Label(top, text="Port:").pack(side=tk.LEFT)
        self.port_entry = tk.Entry(top, width=7)
        self.port_entry.insert(0, "12345")
        self.port_entry.pack(side=tk.LEFT, padx=4)

        self.connect_btn = tk.Button(top, text="Connect", command=self.connect)
        self.connect_btn.pack(side=tk.LEFT, padx=4)

        self.disconnect_btn = tk.Button(top, text="Disconnect", command=self.disconnect, state=tk.DISABLED)
        self.disconnect_btn.pack(side=tk.LEFT)

        self.log = scrolledtext.ScrolledText(root, width=72, height=20, state=tk.DISABLED)
        self.log.pack(padx=8, pady=4, fill=tk.BOTH, expand=True)

        bottom = tk.Frame(root, padx=8, pady=8)
        bottom.pack(fill=tk.X)

        self.msg_entry = tk.Entry(bottom)
        self.msg_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 6))
        self.msg_entry.bind("<Return>", lambda _e: self.send_msg())

        tk.Button(bottom, text="Send", command=self.send_msg).pack(side=tk.RIGHT)

    def append_log(self, text):
        self.root.after(0, self._append_log_ui, text)

    def _append_log_ui(self, text):
        self.log.config(state=tk.NORMAL)
        self.log.insert(tk.END, text + "\n")
        self.log.see(tk.END)
        self.log.config(state=tk.DISABLED)

    def connect(self):
        host = self.host_entry.get().strip()
        port = int(self.port_entry.get().strip())
        try:
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.sock.connect((host, port))

            client_key = RSA.generate(2048)
            server_pub_pem = self.sock.recv(2048)
            RSA.import_key(server_pub_pem)
            self.sock.send(client_key.publickey().export_key(format="PEM"))

            encrypted_aes_key = self.sock.recv(2048)
            cipher_rsa = PKCS1_OAEP.new(client_key)
            self.aes_key = cipher_rsa.decrypt(encrypted_aes_key)

            self.running = True
            self.connect_btn.config(state=tk.DISABLED)
            self.disconnect_btn.config(state=tk.NORMAL)
            self.append_log("[System] Connected and AES session key established.")

            threading.Thread(target=self.recv_loop, daemon=True).start()
        except Exception as exc:
            messagebox.showerror("Connection Error", str(exc))
            self.disconnect()

    def recv_loop(self):
        while self.running:
            try:
                data = self.sock.recv(1024)
                if not data:
                    break
                msg = decrypt_message(self.aes_key, data)
                self.append_log(f"Peer: {msg}")
            except Exception:
                break
        self.root.after(0, self.disconnect)

    def send_msg(self):
        msg = self.msg_entry.get()
        if not msg or not self.sock or not self.aes_key:
            return
        try:
            self.sock.send(encrypt_message(self.aes_key, msg))
            self.append_log(f"Me: {msg}")
            self.msg_entry.delete(0, tk.END)
            if msg == "exit":
                self.disconnect()
        except Exception as exc:
            messagebox.showerror("Send Error", str(exc))

    def disconnect(self):
        self.running = False
        if self.sock:
            try:
                self.sock.close()
            except Exception:
                pass
            self.sock = None
        self.connect_btn.config(state=tk.NORMAL)
        self.disconnect_btn.config(state=tk.DISABLED)
        self.append_log("[System] Disconnected.")


if __name__ == "__main__":
    root = tk.Tk()
    Lab01UI(root)
    root.mainloop()