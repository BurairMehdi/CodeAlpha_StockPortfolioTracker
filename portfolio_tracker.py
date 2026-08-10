import csv
import tkinter as tk
from tkinter import ttk, messagebox

# 1. Hardcoded dictionary defining stock prices
STOCK_PRICES = {
    "AAPL": 180,
    "TSLA": 250,
    "GOOGL": 140,
    "MSFT": 400,
    "AMZN": 175
}

class PortfolioTrackerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Stock Portfolio Tracker")
        self.root.geometry("550x520")
        self.root.resizable(False, False)

        # Portfolio data: { "AAPL": {"qty": 3, "price": 180, "total": 540} }
        self.portfolio = {}

        self.build_ui()

    def build_ui(self):
        # Header
        title = tk.Label(self.root, text="Stock Portfolio Tracker", font=("Arial", 16, "bold"))
        title.pack(pady=10)

        # Frame 1: Input controls
        input_frame = tk.LabelFrame(self.root, text=" Add Stock to Portfolio ", font=("Arial", 10, "bold"), padx=10, pady=10)
        input_frame.pack(fill="x", padx=15, pady=5)

        tk.Label(input_frame, text="Select Stock:", font=("Arial", 10)).grid(row=0, column=0, padx=5, pady=5, sticky="w")
        
        # Dropdown for available stocks
        self.stock_var = tk.StringVar()
        stock_options = [f"{stock} (${price})" for stock, price in STOCK_PRICES.items()]
        self.stock_dropdown = ttk.Combobox(input_frame, textvariable=self.stock_var, values=stock_options, state="readonly", width=18)
        self.stock_dropdown.grid(row=0, column=1, padx=5, pady=5)
        if stock_options:
            self.stock_dropdown.current(0)

        tk.Label(input_frame, text="Quantity:", font=("Arial", 10)).grid(row=0, column=2, padx=5, pady=5, sticky="w")
        self.qty_entry = tk.Entry(input_frame, width=10)
        self.qty_entry.grid(row=0, column=3, padx=5, pady=5)

        add_btn = tk.Button(input_frame, text="Add / Update", command=self.add_stock, bg="#4CAF50", fg="white", font=("Arial", 9, "bold"))
        add_btn.grid(row=0, column=4, padx=10, pady=5)

        # Frame 2: Portfolio Table (Treeview)
        table_frame = tk.Frame(self.root)
        table_frame.pack(fill="both", expand=True, padx=15, pady=10)

        columns = ("symbol", "qty", "price", "total")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=8)
        self.tree.heading("symbol", text="Stock Symbol")
        self.tree.heading("qty", text="Quantity")
        self.tree.heading("price", text="Price ($)")
        self.tree.heading("total", text="Total Value ($)")

        self.tree.column("symbol", anchor="center", width=100)
        self.tree.column("qty", anchor="center", width=100)
        self.tree.column("price", anchor="center", width=120)
        self.tree.column("total", anchor="center", width=140)

        self.tree.pack(fill="both", expand=True)

        # Total Value Label
        self.total_label = tk.Label(self.root, text="Total Portfolio Value: $0.00", font=("Arial", 12, "bold"), fg="#1E88E5")
        self.total_label.pack(pady=5)

        # Bottom Buttons (Reset & Save)
        btn_frame = tk.Frame(self.root)
        btn_frame.pack(pady=10)

        save_btn = tk.Button(btn_frame, text="Save to CSV", command=self.save_to_csv, bg="#2196F3", fg="white", font=("Arial", 10, "bold"), width=12)
        save_btn.pack(side=tk.LEFT, padx=10)

        reset_btn = tk.Button(btn_frame, text="Reset All", command=self.reset_portfolio, bg="#f44336", fg="white", font=("Arial", 10, "bold"), width=12)
        reset_btn.pack(side=tk.LEFT, padx=10)

    def add_stock(self):
        selected = self.stock_var.get()
        if not selected:
            messagebox.showwarning("Warning", "Please select a stock.")
            return

        symbol = selected.split(" ")[0]
        price = STOCK_PRICES[symbol]

        try:
            qty = int(self.qty_entry.get().strip())
            if qty <= 0:
                messagebox.showerror("Error", "Quantity must be a positive integer.")
                return
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid numeric quantity.")
            return

        # Update or add stock quantity
        if symbol in self.portfolio:
            self.portfolio[symbol]["qty"] += qty
        else:
            self.portfolio[symbol] = {"qty": qty, "price": price}

        self.portfolio[symbol]["total"] = self.portfolio[symbol]["qty"] * price
        
        self.qty_entry.delete(0, tk.END)
        self.update_table()

    def update_table(self):
        # Clear existing rows
        for item in self.tree.get_children():
            self.tree.delete(item)

        grand_total = 0.0

        for symbol, data in self.portfolio.items():
            qty = data["qty"]
            price = data["price"]
            total = data["total"]
            grand_total += total

            self.tree.insert("", tk.END, values=(symbol, qty, f"${price:.2f}", f"${total:.2f}"))

        self.total_label.config(text=f"Total Portfolio Value: ${grand_total:,.2f}")

    def save_to_csv(self):
        if not self.portfolio:
            messagebox.showinfo("Info", "Your portfolio is empty. Add some stocks first!")
            return

        filename = "portfolio_summary.csv"
        try:
            with open(filename, mode="w", newline="") as file:
                writer = csv.writer(file)
                writer.writerow(["Stock Symbol", "Quantity", "Price Per Share ($)", "Total Value ($)"])
                
                grand_total = 0.0
                for symbol, data in self.portfolio.items():
                    writer.writerow([symbol, data["qty"], f"${data['price']:.2f}", f"${data['total']:.2f}"])
                    grand_total += data["total"]

                writer.writerow([])
                writer.writerow(["Total Investment Value", "", "", f"${grand_total:.2f}"])

            messagebox.showinfo("Success", f"Portfolio successfully saved to '{filename}'!")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save file: {e}")

    def reset_portfolio(self):
        if not self.portfolio:
            return
        if messagebox.askyesno("Confirm", "Are you sure you want to clear your portfolio?"):
            self.portfolio.clear()
            self.update_table()


if __name__ == "__main__":
    root = tk.Tk()
    app = PortfolioTrackerGUI(root)
    root.mainloop()