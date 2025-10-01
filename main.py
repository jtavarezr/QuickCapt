import sys
from PyQt6.QtWidgets import QApplication
from ui.main_window import MainWindow

def main():
    """Main function to initialize and run the application."""
    app = QApplication(sys.argv)
    
    win = MainWindow()
    win.setWindowTitle('Licecap Clone - Capture Frame')
    win.resize(500, 400)
    win.show()
    
    sys.exit(app.exec())

if __name__ == '__main__':
    main()
