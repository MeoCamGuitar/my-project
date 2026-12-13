# Điểm khởi chạy ứng dụng Tkinter bằng python -m desktop.
from .app import CafeApp


def main():
    app = CafeApp()
    app.mainloop()


if __name__ == '__main__':
    main()
