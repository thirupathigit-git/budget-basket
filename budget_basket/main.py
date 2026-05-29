"""
Budget Basket - E-Commerce Price Comparison & Tracker
Author: Budget Basket Team
Description: A desktop application to compare product prices across e-commerce
             platforms (Amazon, Flipkart, Croma), track price history, and
             notify users when target prices are reached.
"""

import tkinter as tk
from src.app import BudgetBasketApp


def main():
    root = tk.Tk()
    root.title("Budget Basket - Smart Price Tracker")
    root.geometry("1100x680")
    root.minsize(900, 600)
    app = BudgetBasketApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
