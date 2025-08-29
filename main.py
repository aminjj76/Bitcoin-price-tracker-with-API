#!/usr/bin/env python3
"""
Bitcoin Price Tracker - Simple Version
This is the main file that starts our Bitcoin price tracking app.

This file shows beginners how to:
1. Start a PyQt5 application
2. Create the main window
3. Run the app

It's very simple - just a few lines of code!
"""

import sys
from PyQt5.QtWidgets import QApplication
from src.simple_main_window import MainWindow  # Import our main window class

def main():
    """
    This is the main function that starts our app.
    It's like the "entry point" - where everything begins.
    """
    # Step 1: Create the application object
    # This is like starting the engine of our app
    app = QApplication(sys.argv)
    
    # Step 2: Set the app name and version
    app.setApplicationName("Bitcoin Price Tracker (Simple)")
    app.setApplicationVersion("2.0.0")
    
    # Step 3: Create our main window
    # This is what users will see when they open the app
    window = MainWindow()
    window.show()  # Make the window visible
    
    # Step 4: Start the app and keep it running
    # This is like starting the car and keeping it running
    # The app will keep running until the user closes it
    sys.exit(app.exec_())

# This is a special Python trick
# It means "only run the main() function if this file is run directly"
# (not if it's imported from another file)
if __name__ == "__main__":
    main() 