import hashlib
import tkinter as tk
from tkinter import scrolledtext
from Crypto.Hash import SHA3_256


def left_rotate(value, shift):
    return ((value << shift) | (value >> (32 - shift))) & 0xFFFFFFFF


def md5_custom_lab(message: bytes) -> str:
    a, b, c, d = 0x67452301, 0xEFCDAB89, 0x98BADCFE, 0x10325476
    orig_len = len(message)
    message += b"\x80"
    while len(message) % 64 != 56:
        message += b"\x00"
    message += orig_len.to_bytes(8, "little")

    for i in range(0, len(message), 64):
        block = message[i : i + 64]
        words = [int.from_bytes(block[j : j + 4], "little") for j in range(0, 64, 4)]
        a0, b0, c0, d0 = a, b, c, d
        for j in range(64):
            if j < 16:
                f = (b & c) | ((~b) & d)
                g = j
            elif j < 32:
                f = (d & b) | ((~d) & c)
                g = (5 * j + 1) % 16
            elif j < 48:
                f = b ^ c ^ d
                g = (3 * j + 5) % 16
            else:
                f = c ^ (b | (~d))
                g = (7 * j) % 16
            temp = d
            d = c
            c = b
            b = (b + left_rotate((a + f + 0x5A827999 + words[g]) & 0xFFFFFFFF, 3)) & 0xFFFFFFFF
            a = temp
        a = (a + a0) & 0xFFFFFFFF
        b = (b + b0) & 0xFFFFFFFF
        c = (c + c0) & 0xFFFFFFFF
        d = (d + d0) & 0xFFFFFFFF
    return f"{a:08x}{b:08x}{c:08x}{d:08x}"


class Lab03UI:
    def __init__(self, root):
        self.root = root
        self.root.title("Lab 04 - Câu 03: Hash UI")

        top = tk.Frame(root, padx=8, pady=8)
        top.pack(fill=tk.X)

        tk.Label(top, text="Input text:").pack(side=tk.LEFT)
        self.entry = tk.Entry(top)
        self.entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=6)
        tk.Button(top, text="Compute All", command=self.compute).pack(side=tk.RIGHT)

        self.out = scrolledtext.ScrolledText(root, width=78, height=16)
        self.out.pack(padx=8, pady=4, fill=tk.BOTH, expand=True)

    def compute(self):
        text = self.entry.get()
        raw = text.encode("utf-8")

        md5_lib = hashlib.md5(raw).hexdigest()
        md5_lab = md5_custom_lab(raw)
        sha256_hex = hashlib.sha256(raw).hexdigest()
        sha3_hex = SHA3_256.new(raw).hexdigest()
        blake2_hex = hashlib.blake2b(raw, digest_size=64).hexdigest()

        self.out.delete("1.0", tk.END)
        self.out.insert(
            tk.END,
            f"MD5 (hashlib):   {md5_lib}\n"
            f"MD5 (lab code):  {md5_lab}\n"
            f"SHA-256:         {sha256_hex}\n"
            f"SHA3-256:        {sha3_hex}\n"
            f"BLAKE2b-512:     {blake2_hex}\n",
        )


if __name__ == "__main__":
    root = tk.Tk()
    Lab03UI(root)
    root.mainloop()