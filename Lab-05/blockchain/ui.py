import tkinter as tk
from datetime import datetime
from tkinter import messagebox, ttk
from tkinter.scrolledtext import ScrolledText

from blockchain import Blockchain


class BlockchainUI(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Lab 05 - Blockchain")
        self.geometry("760x560")
        self.blockchain = Blockchain()

        frame = ttk.Frame(self, padding=12)
        frame.pack(fill="both", expand=True)

        form = ttk.LabelFrame(frame, text="Thêm giao dịch", padding=8)
        form.pack(fill="x")
        self.entries = []
        for label, width in (("Người gửi:", 16), ("Người nhận:", 16), ("Số tiền:", 10)):
            ttk.Label(form, text=label).pack(side="left")
            entry = ttk.Entry(form, width=width)
            entry.pack(side="left", padx=(4, 10))
            entry.bind("<Return>", self.add_transaction)
            self.entries.append(entry)
        ttk.Button(form, text="Thêm", command=self.add_transaction).pack(side="left")

        ttk.Label(frame, text="Giao dịch đang chờ:").pack(anchor="w", pady=(8, 2))
        self.pending = tk.Listbox(frame, height=5)
        self.pending.pack(fill="x")

        buttons = ttk.Frame(frame)
        buttons.pack(fill="x", pady=8)
        ttk.Button(buttons, text="Đào khối mới", command=self.mine_block).pack(side="left")
        ttk.Button(buttons, text="Kiểm tra tính hợp lệ", command=self.check_chain).pack(side="left", padx=6)

        self.chain_box = ScrolledText(frame, state="disabled", wrap="word")
        self.chain_box.pack(fill="both", expand=True)
        self.refresh()

    @staticmethod
    def describe(tx):
        return f"{tx['sender']} -> {tx['receiver']}: {tx['amount']}"

    def add_transaction(self, event=None):
        sender, receiver, amount = (entry.get().strip() for entry in self.entries)
        if not sender or not receiver:
            messagebox.showwarning("Thiếu dữ liệu", "Hãy nhập người gửi và người nhận.")
            return
        try:
            amount = int(amount)
            if amount <= 0:
                raise ValueError
        except ValueError:
            messagebox.showwarning("Sai dữ liệu", "Số tiền phải là số nguyên lớn hơn 0.")
            return
        self.blockchain.add_transaction(sender, receiver, amount)
        for entry in self.entries:
            entry.delete(0, "end")
        self.entries[0].focus()
        self.refresh()

    def mine_block(self):
        previous_block = self.blockchain.get_previous_block()
        proof = self.blockchain.proof_of_work(previous_block.proof)
        # Phần thưởng cho người đào, giống test_blockchain.py
        self.blockchain.add_transaction("Genesis", "Miner", 1)
        self.blockchain.create_block(proof, previous_block.hash)
        self.refresh()

    def check_chain(self):
        valid = self.blockchain.is_chain_valid(self.blockchain.chain)
        messagebox.showinfo("Kết quả", f"Is Blockchain Valid: {valid}")

    def refresh(self):
        self.pending.delete(0, "end")
        for tx in self.blockchain.current_transactions:
            self.pending.insert("end", self.describe(tx))

        lines = []
        for block in self.blockchain.chain:
            lines.append(f"Block #{block.index}")
            lines.append(f"Timestamp: {datetime.fromtimestamp(block.timestamp):%Y-%m-%d %H:%M:%S}")
            lines.append("Transactions:" if block.transactions else "Transactions: (rỗng)")
            lines.extend(f"    {self.describe(tx)}" for tx in block.transactions)
            lines.append(f"Proof: {block.proof}")
            lines.append(f"Previous Hash: {block.previous_hash}")
            lines.append(f"Hash: {block.hash}")
            lines.append("-" * 40)
        self.chain_box.config(state="normal")
        self.chain_box.delete("1.0", "end")
        self.chain_box.insert("1.0", "\n".join(lines))
        self.chain_box.config(state="disabled")
        self.chain_box.see("end")


if __name__ == "__main__":
    BlockchainUI().mainloop()