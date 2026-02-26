import sys
import os

# Add project root to sys.path
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QFont
from app.ui.main_window import MainWindow

def main():
    app = QApplication(sys.path)
    
    # Modern font defaults
    font = QFont("Segoe UI", 10)
    app.setFont(font)
    
    # Simple dark mode palette setup (PyQt6 uses Fusion style nicely with dark colors)
    app.setStyle("Fusion")
    
    window = MainWindow()
    window.show()
    
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
