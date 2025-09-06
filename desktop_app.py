#!/usr/bin/env python3
"""
Victory Rehabilitation Centre - Desktop Application
Main application entry point
"""
import sys
from PyQt5.QtWidgets import QApplication, QMainWindow, QStackedWidget
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QIcon
from gui.login_window import LoginWindow
from gui.main_window import MainWindow
from database.db_manager import DatabaseManager
class VRCApplication(QApplication):
    def __init__(self, argv):
        super().__init__(argv)
        
        # Set application properties
        self.setApplicationName("Victory Rehabilitation Centre")
        self.setApplicationVersion("1.0")
        self.setOrganizationName("Victory Rehabilitation Centre")
        
        # Initialize database
        self.db_manager = DatabaseManager()
        
        # Create main widget stack
        self.widget_stack = QStackedWidget()
        
        # Create windows
        self.login_window = LoginWindow(self.db_manager)
        self.main_window = None
        
        # Setup connections
        self.login_window.login_successful.connect(self.show_main_window)
        
        # Show login window
        self.widget_stack.addWidget(self.login_window)
        self.widget_stack.show()
    
    def show_main_window(self, user):
        """Show main application window after successful login"""
        if self.main_window:
            self.widget_stack.removeWidget(self.main_window)
        
        self.main_window = MainWindow(self.db_manager, user)
        self.main_window.logout_requested.connect(self.show_login_window)
        
        self.widget_stack.addWidget(self.main_window)
        self.widget_stack.setCurrentWidget(self.main_window)
    
    def show_login_window(self):
        """Return to login window"""
        self.widget_stack.setCurrentWidget(self.login_window)
        self.login_window.clear_form()
def main():
    app = VRCApplication(sys.argv)
    
    # Set application style
    app.setStyle('Fusion')
    
    # Apply custom stylesheet
    with open('styles/application.qss', 'r') as f:
        app.setStyleSheet(f.read())
    
    sys.exit(app.exec_())
if __name__ == '__main__':
    main()
