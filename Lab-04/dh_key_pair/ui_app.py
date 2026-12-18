import threading
import tkinter as tk
from tkinter import scrolledtext, messagebox
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import dh


class Lab02UI:
    def __init__(self, root):
        self.root = root
        self.root.title("Lab 04 - Câu 02: Diffie-Hellman Key Pair UI")
        self.server_public_key = None

        btns = tk.Frame(root, padx=8, pady=8)
        btns.pack(fill=tk.X)

        self.gen_btn = tk.Button(btns, text="1. Generate Server DH Key (2048)", command=self.gen_server_async)
        self.gen_btn.pack(side=tk.LEFT, padx=4)

        tk.Button(btns, text="2. Load PEM & Derive Shared Secret", command=self.derive_client).pack(side=tk.LEFT, padx=4)

        self.output = scrolledtext.ScrolledText(root, width=76, height=22)
        self.output.pack(padx=8, pady=4, fill=tk.BOTH, expand=True)

    def log(self, text):
        self.output.insert(tk.END, text + "\n")
        self.output.see(tk.END)

    def gen_server_async(self):
        self.gen_btn.config(state=tk.DISABLED)
        self.log("[Server] Generating 2048-bit DH parameters (may take a few seconds)...")
        threading.Thread(target=self._gen_server_worker, daemon=True).start()

    def _gen_server_worker(self):
        try:
            params = dh.generate_parameters(generator=2, key_size=2048)
            private_key = params.generate_private_key()
            public_key = private_key.public_key()
            pem = public_key.public_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PublicFormat.SubjectPublicKeyInfo,
            )
            with open("server_public_key.pem", "wb") as f:
                f.write(pem)
            self.root.after(0, lambda: self.log("[Server] Saved server_public_key.pem\n" + pem.decode()))
        except Exception as exc:
            self.root.after(0, lambda: messagebox.showerror("DH Error", str(exc)))
        finally:
            self.root.after(0, lambda: self.gen_btn.config(state=tk.NORMAL))

    def derive_client(self):
        try:
            with open("server_public_key.pem", "rb") as f:
                server_pub = serialization.load_pem_public_key(f.read())
            params = server_pub.parameters()
            client_priv = params.generate_private_key()
            shared_secret = client_priv.exchange(server_pub)
            self.log(f"[Client] Shared Secret (hex): {shared_secret.hex()}\n")
        except Exception as exc:
            messagebox.showerror("Client Error", str(exc))


if __name__ == "__main__":
    root = tk.Tk()
    Lab02UI(root)
    root.mainloop()