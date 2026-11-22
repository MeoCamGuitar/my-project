import tkinter as tk

from cafetlu.repositories.menu_repository import list_menu_items

def app():
    root = tk.Tk()
    root.title("CafeTLU")
    root.geometry("720x420")
    root.resizable(False, False)
    root.mainloop()
