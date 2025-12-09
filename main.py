# main.py
# Launcher for the Blackjack GUI app.

import tkinter as tk
from gui import BlackjackApp

def main():
    root = tk.Tk()
    root.title("Blackjack - Project 13")
    app = BlackjackApp(root)
    root.resizable(False, False)
    root.mainloop()

if __name__ == "__main__":
    main()
