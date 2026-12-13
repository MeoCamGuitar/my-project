# Điểm chạy các lệnh quản trị Django như migration và kiểm thử.
import os, sys
from django.core.management import execute_from_command_line

def main():
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
    execute_from_command_line(sys.argv)

if __name__ == '__main__':
    main()
