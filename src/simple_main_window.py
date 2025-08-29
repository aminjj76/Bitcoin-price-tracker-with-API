"""
Bitcoin Price Tracker - Simple Version
This is the main window of our Bitcoin price tracking app.

This file shows how to:
1. Create a simple GUI with PyQt5
2. Connect to an API to get Bitcoin prices
3. Display the data in a nice way
4. Handle user interactions

Perfect for beginners learning about APIs and GUI programming!
"""

import sys
import json
import os
from datetime import datetime
from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QPushButton, QComboBox, QMessageBox, QMenuBar,
    QMenu, QAction, QStatusBar, QGroupBox, QGridLayout,
    QFrame, QCheckBox, QDialog, QFormLayout, QDoubleSpinBox
)
from PyQt5.QtCore import QTimer, Qt, pyqtSignal, QThread
from PyQt5.QtGui import QFont, QPalette, QColor

# Import our custom classes
from .api_client import BitcoinAPIClient
from .simple_price_alert import SimpleAlertManager


class PriceUpdateThread(QThread):
    """
    This class runs in the background to get Bitcoin prices from the internet.
    Think of it like a worker that keeps checking the price every 30 seconds.
    """
    
    # These are like signals that tell the main window when something happens
    price_updated = pyqtSignal(dict)  # When we get new price data
    error_occurred = pyqtSignal(str)  # When something goes wrong
    
    def __init__(self, api_client, currency="usd"):
        """
        Set up our price checking worker.
        
        api_client: The object that talks to the Bitcoin website
        currency: What money type we want (usd, irr, etc.)
        """
        super().__init__()
        self.api_client = api_client
        self.currency = currency
        self.running = True  # Keep running until we stop
        
    def run(self):
        """
        This is the main work loop - it runs continuously.
        Every 30 seconds, it asks the API for the latest Bitcoin price.
        """
        while self.running:
            try:
                # Step 1: Get the current Bitcoin price
                price_data = self.api_client.get_current_price(self.currency)
                
                if price_data:
                    # Step 2: Get percentage changes for different time periods
                    percentage_changes = self.api_client.get_percentage_changes(self.currency)
                    if percentage_changes:
                        price_data['percentage_changes'] = percentage_changes
                    
                    # Step 3: Send the data back to the main window
                    self.price_updated.emit(price_data)
                else:
                    # If we couldn't get the price, tell the main window
                    self.error_occurred.emit("Couldn't get price data from the internet")
                    
            except Exception as e:
                # If anything goes wrong, tell the main window
                self.error_occurred.emit(f"Error: {str(e)}")
            
            # Wait 30 seconds before checking again
            self.msleep(30000)
    
    def stop(self):
        """Stop the worker from running."""
        self.running = False


class AddAlertDialog(QDialog):
    """
    This is a popup window that lets users set up price alerts.
    It's like a form where they can enter the price they want to be notified about.
    """
    
    alert_added = pyqtSignal(object)  # Signal when user adds an alert
    
    def __init__(self, current_price, currency="usd", parent=None):
        """
        Create the alert setup window.
        
        current_price: The current Bitcoin price
        currency: What money type we're using
        parent: The main window
        """
        super().__init__(parent)
        self.current_price = current_price
        self.currency = currency
        self.setup_ui()
        
    def setup_ui(self):
        """Create the user interface for the alert dialog."""
        self.setWindowTitle("Set Up Price Alert")
        self.setFixedSize(400, 300)
        self.setModal(True)  # User must close this window before using the main window
        
        # Create the main layout
        layout = QVBoxLayout()
        
        # Show current price
        current_price_group = QGroupBox("Current Bitcoin Price")
        current_layout = QFormLayout()
        
        self.current_price_label = QLabel(f"{self.current_price:,.2f} {self.currency.upper()}")
        self.current_price_label.setFont(QFont("Arial", 16, QFont.Bold))
        self.current_price_label.setStyleSheet("color: #28a745; font-size: 18px;")
        current_layout.addRow("Bitcoin Price:", self.current_price_label)
        
        current_price_group.setLayout(current_layout)
        layout.addWidget(current_price_group)
        
        # Alert settings
        alert_group = QGroupBox("Alert Settings")
        alert_layout = QFormLayout()
        
        # Let user enter target price
        self.price_spinbox = QDoubleSpinBox()
        self.price_spinbox.setRange(0, 1000000)
        self.price_spinbox.setValue(self.current_price)
        self.price_spinbox.setDecimals(2)
        self.price_spinbox.setSuffix(f" {self.currency.upper()}")
        alert_layout.addRow("Target Price:", self.price_spinbox)
        
        # Let user choose above or below
        self.condition_combo = QComboBox()
        self.condition_combo.addItems(["Above", "Below"])
        alert_layout.addRow("Condition:", self.condition_combo)
        
        # Let user choose currency
        self.currency_combo = QComboBox()
        self.currency_combo.addItems(["USD", "IRR", "EUR", "GBP", "JPY"])
        self.currency_combo.setCurrentText(self.currency.upper())
        alert_layout.addRow("Currency:", self.currency_combo)
        
        alert_group.setLayout(alert_layout)
        layout.addWidget(alert_group)
        
        # Buttons at the bottom
        button_layout = QHBoxLayout()
        
        self.cancel_button = QPushButton("Cancel")
        self.cancel_button.clicked.connect(self.reject)
        
        self.add_button = QPushButton("Add Alert")
        self.add_button.clicked.connect(self.add_alert)
        self.add_button.setDefault(True)
        
        button_layout.addWidget(self.cancel_button)
        button_layout.addWidget(self.add_button)
        
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
        
    def add_alert(self):
        """When user clicks 'Add Alert', create the alert."""
        try:
            # Get the values from the form
            target_price = self.price_spinbox.value()
            condition = self.condition_combo.currentText().lower()
            currency = self.currency_combo.currentText().lower()
            
            # Make sure the price is valid
            if target_price <= 0:
                QMessageBox.warning(self, "Invalid Price", "Please enter a valid target price.")
                return
            
            # Create the alert object
            from .simple_price_alert import SimplePriceAlert
            alert = SimplePriceAlert(target_price, condition, currency)
            
            # Tell the main window about the new alert
            self.alert_added.emit(alert)
            self.accept()
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to add alert: {str(e)}")


class MainWindow(QMainWindow):
    """
    This is the main window of our Bitcoin Price Tracker app.
    It shows the current Bitcoin price and lets users set up alerts.
    """
    
    def __init__(self):
        """
        Set up the main window when the app starts.
        """
        super().__init__()
        
        # Create our API client (this talks to the Bitcoin website)
        self.api_client = BitcoinAPIClient()
        
        # Create our alert manager (this keeps track of user's alerts)
        self.alert_manager = SimpleAlertManager()
        
        # Store current data
        self.current_price_data = None
        self.current_currency = "usd"
        self.is_dark_theme = True  # Start with dark theme
        self.price_update_thread = None
        
        # Set up the user interface
        self.setup_ui()
        self.setup_menu()
        self.setup_status_bar()
        
        # Load saved settings and start getting prices
        self.load_settings()
        self.apply_theme(self.is_dark_theme)
        self.start_price_updates()
        
    def setup_ui(self):
        """
        Create the main user interface.
        This is what users see when they open the app.
        """
        self.setWindowTitle("Bitcoin Price Tracker ")
        self.setMinimumSize(800, 600)
        
        # Create the main widget and layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QVBoxLayout(central_widget)
        main_layout.setSpacing(15)
        main_layout.setContentsMargins(20, 20, 20, 20)
        
        # Add the different parts of our interface
        self.setup_top_controls(main_layout)
        self.setup_price_display(main_layout)
        self.setup_percentage_changes(main_layout)
        
    def setup_top_controls(self, parent_layout):
        """
        Create the top control bar with currency selector and buttons.
        """
        controls_frame = QFrame()
        controls_frame.setFrameStyle(QFrame.StyledPanel)
        controls_layout = QHBoxLayout(controls_frame)
        
        # App title
        title_label = QLabel("Bitcoin Price Tracker")
        title_label.setFont(QFont("Arial", 18, QFont.Bold))
        title_label.setStyleSheet("color: #007bff; margin-right: 20px;")
        
        # Currency selector
        currency_label = QLabel("Currency:")
        self.currency_combo = QComboBox()
        self.currency_combo.addItems(["USD", "IRR", "EUR", "GBP", "JPY", "CAD", "AUD", "CHF", "CNY"])
        self.currency_combo.setCurrentText("USD")
        self.currency_combo.currentTextChanged.connect(self.on_currency_changed)
        
        # Dark theme toggle
        self.theme_checkbox = QCheckBox("Dark Theme")
        self.theme_checkbox.setChecked(self.is_dark_theme)
        self.theme_checkbox.toggled.connect(self.on_theme_toggled)
        
        # Alert buttons
        self.add_alert_button = QPushButton("➕ Add Alert")
        self.add_alert_button.clicked.connect(self.show_add_alert_dialog)
        
        self.manage_alerts_button = QPushButton("⚙️ Manage Alerts")
        self.manage_alerts_button.clicked.connect(self.show_manage_alerts_dialog)
        
        # Add everything to the layout
        controls_layout.addWidget(title_label)
        controls_layout.addStretch()
        controls_layout.addWidget(currency_label)
        controls_layout.addWidget(self.currency_combo)
        controls_layout.addWidget(self.theme_checkbox)
        controls_layout.addWidget(self.add_alert_button)
        controls_layout.addWidget(self.manage_alerts_button)
        
        parent_layout.addWidget(controls_frame)
        
    def setup_price_display(self, parent_layout):
        """
        Create the main area that shows the current Bitcoin price.
        """
        price_group = QGroupBox("Current Bitcoin Price")
        price_group_layout = QGridLayout(price_group)
        
        # Main price display (big and prominent)
        self.price_label = QLabel("Loading...")
        self.price_label.setFont(QFont("Arial", 32, QFont.Bold))
        self.price_label.setAlignment(Qt.AlignCenter)
        self.price_label.setStyleSheet("""
            color: #28a745;
            background-color: #f8f9fa;
            border: 3px solid #dee2e6;
            border-radius: 10px;
            padding: 20px;
            margin: 10px;
        """)
        price_group_layout.addWidget(self.price_label, 0, 0, 1, 2)
        
        # 24-hour change
        self.change_24h_label = QLabel("24h Change: --")
        self.change_24h_label.setFont(QFont("Arial", 14, QFont.Bold))
        price_group_layout.addWidget(self.change_24h_label, 1, 0)
        
        # 24-hour volume
        self.volume_24h_label = QLabel("24h Volume: --")
        self.volume_24h_label.setFont(QFont("Arial", 14))
        price_group_layout.addWidget(self.volume_24h_label, 1, 1)
        
        # Market cap
        self.market_cap_label = QLabel("Market Cap: --")
        self.market_cap_label.setFont(QFont("Arial", 14))
        price_group_layout.addWidget(self.market_cap_label, 2, 0)
        
        # Last updated time
        self.last_updated_label = QLabel("Last Updated: --")
        self.last_updated_label.setFont(QFont("Arial", 12))
        price_group_layout.addWidget(self.last_updated_label, 2, 1)
        
        parent_layout.addWidget(price_group)
        
    def setup_percentage_changes(self, parent_layout):
        """
        Create the area that shows price changes over different time periods.
        """
        changes_group = QGroupBox("Price Changes Over Time")
        changes_layout = QGridLayout(changes_group)
        
        # Create labels for different time periods
        self.week_change_label = QLabel("1 Week: --")
        self.month_change_label = QLabel("1 Month: --")
        self.two_months_change_label = QLabel("2 Months: --")
        self.three_months_change_label = QLabel("3 Months: --")
        self.six_months_change_label = QLabel("6 Months: --")
        self.year_change_label = QLabel("1 Year: --")
        
        # Style all the labels
        change_labels = [
            self.week_change_label, self.month_change_label, self.two_months_change_label,
            self.three_months_change_label, self.six_months_change_label, self.year_change_label
        ]
        
        for label in change_labels:
            label.setFont(QFont("Arial", 12, QFont.Bold))
            label.setAlignment(Qt.AlignCenter)
            label.setStyleSheet("""
                background-color: #f8f9fa;
                border: 2px solid #dee2e6;
                border-radius: 8px;
                padding: 12px;
                margin: 5px;
            """)
        
        # Add labels to the grid
        changes_layout.addWidget(self.week_change_label, 0, 0)
        changes_layout.addWidget(self.month_change_label, 0, 1)
        changes_layout.addWidget(self.two_months_change_label, 0, 2)
        changes_layout.addWidget(self.three_months_change_label, 1, 0)
        changes_layout.addWidget(self.six_months_change_label, 1, 1)
        changes_layout.addWidget(self.year_change_label, 1, 2)
        
        parent_layout.addWidget(changes_group)
        
    def setup_menu(self):
        """
        Create the menu bar at the top of the window.
        """
        menubar = self.menuBar()
        
        # File menu
        file_menu = menubar.addMenu("File")
        
        exit_action = QAction("Exit", self)
        exit_action.setShortcut("Ctrl+Q")
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # Settings menu
        settings_menu = menubar.addMenu("Settings")
        
        theme_action = QAction("Toggle Theme", self)
        theme_action.setShortcut("Ctrl+T")
        theme_action.triggered.connect(self.toggle_theme)
        settings_menu.addAction(theme_action)
        
        # Help menu
        help_menu = menubar.addMenu("Help")
        
        about_action = QAction("About", self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)
        
    def setup_status_bar(self):
        """
        Create the status bar at the bottom of the window.
        """
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Ready")
        
    def start_price_updates(self):
        """
        Start the background thread that gets Bitcoin prices.
        """
        # Stop any existing thread
        if self.price_update_thread:
            self.price_update_thread.stop()
            self.price_update_thread.wait()
        
        # Create and start a new thread
        self.price_update_thread = PriceUpdateThread(self.api_client, self.current_currency)
        self.price_update_thread.price_updated.connect(self.on_price_updated)
        self.price_update_thread.error_occurred.connect(self.on_price_error)
        self.price_update_thread.start()
        
    def on_price_updated(self, price_data):
        """
        This is called when we get new price data from the API.
        """
        self.current_price_data = price_data
        self.update_price_display(price_data)
        
        # Check if any alerts should go off
        self.alert_manager.check_alerts(price_data['price'], self.current_currency)
        
    def on_price_error(self, error_message):
        """
        This is called when there's an error getting price data.
        """
        self.status_bar.showMessage(f"Error: {error_message}")
        self.price_label.setText("Error")
        
    def update_price_display(self, price_data):
        """
        Update the display with new price data.
        """
        currency_upper = self.current_currency.upper()
        
        # Update the main price display
        price = price_data.get('price', 0)
        self.price_label.setText(f"{price:,.2f} {currency_upper}")
        
        # Update 24-hour change with color coding
        change_24h = price_data.get('change_24h', 0)
        change_text = f"24h Change: {change_24h:+.2f}%"
        
        if change_24h > 0:
            self.change_24h_label.setStyleSheet("color: green; font-weight: bold;")
        elif change_24h < 0:
            self.change_24h_label.setStyleSheet("color: red; font-weight: bold;")
        else:
            self.change_24h_label.setStyleSheet("")
            
        self.change_24h_label.setText(change_text)
        
        # Update other information
        volume_24h = price_data.get('volume_24h', 0)
        self.volume_24h_label.setText(f"24h Volume: {volume_24h:,.0f} {currency_upper}")
        
        market_cap = price_data.get('market_cap', 0)
        self.market_cap_label.setText(f"Market Cap: {market_cap:,.0f} {currency_upper}")
        
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.last_updated_label.setText(f"Last Updated: {timestamp}")
        
        # Update percentage changes
        percentage_changes = price_data.get('percentage_changes', {})
        if percentage_changes:
            self.update_percentage_changes(percentage_changes)
        
        self.status_bar.showMessage("Price updated successfully")
        
    def update_percentage_changes(self, changes):
        """
        Update the percentage change displays with color coding.
        """
        # Helper function to style labels based on value
        def style_change_label(label, value):
            if value > 0:
                label.setStyleSheet("color: green; font-weight: bold;")
            elif value < 0:
                label.setStyleSheet("color: red; font-weight: bold;")
            else:
                label.setStyleSheet("")
        
        # Update each time period
        week_change = changes.get('1_week', 0)
        self.week_change_label.setText(f"1 Week: {week_change:+.2f}%")
        style_change_label(self.week_change_label, week_change)
        
        month_change = changes.get('1_month', 0)
        self.month_change_label.setText(f"1 Month: {month_change:+.2f}%")
        style_change_label(self.month_change_label, month_change)
        
        two_months_change = changes.get('2_months', 0)
        self.two_months_change_label.setText(f"2 Months: {two_months_change:+.2f}%")
        style_change_label(self.two_months_change_label, two_months_change)
        
        three_months_change = changes.get('3_months', 0)
        self.three_months_change_label.setText(f"3 Months: {three_months_change:+.2f}%")
        style_change_label(self.three_months_change_label, three_months_change)
        
        six_months_change = changes.get('6_months', 0)
        self.six_months_change_label.setText(f"6 Months: {six_months_change:+.2f}%")
        style_change_label(self.six_months_change_label, six_months_change)
        
        year_change = changes.get('1_year', 0)
        self.year_change_label.setText(f"1 Year: {year_change:+.2f}%")
        style_change_label(self.year_change_label, year_change)
        
    def on_currency_changed(self, currency):
        """
        Called when user changes the currency.
        """
        self.current_currency = currency.lower()
        self.start_price_updates()
        
    def show_add_alert_dialog(self):
        """
        Show the dialog for adding a new price alert.
        """
        if not self.current_price_data:
            QMessageBox.warning(self, "No Data", "Please wait for price data to load.")
            return
            
        dialog = AddAlertDialog(
            self.current_price_data['price'], 
            self.current_currency, 
            self
        )
        dialog.alert_added.connect(self.on_alert_added)
        
        if dialog.exec_() == AddAlertDialog.Accepted:
            QMessageBox.information(self, "Success", "Alert added successfully!")
            
    def on_alert_added(self, alert):
        """
        Called when user adds a new alert.
        """
        try:
            self.alert_manager.add_alert(alert.target_price, alert.condition, alert.currency)
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to add alert: {str(e)}")
            
    def show_manage_alerts_dialog(self):
        """
        Show the dialog for managing existing alerts.
        """
        # For now, just show a simple message
        alert_count = len(self.alert_manager.get_alerts())
        QMessageBox.information(self, "Manage Alerts", 
                              f"You have {alert_count} active alerts.\n\n"
                              "This feature will be improved in future versions!")
        
    def on_theme_toggled(self, is_dark):
        """
        Called when user toggles the dark theme checkbox.
        """
        self.is_dark_theme = is_dark
        self.apply_theme(is_dark)
        self.save_settings()
        
    def apply_theme(self, is_dark):
        """
        Apply dark or light theme to the application.
        """
        if is_dark:
            # Dark theme colors
            palette = QPalette()
            palette.setColor(QPalette.Window, QColor(53, 53, 53))
            palette.setColor(QPalette.WindowText, QColor(255, 255, 255))
            palette.setColor(QPalette.Base, QColor(25, 25, 25))
            palette.setColor(QPalette.Text, QColor(255, 255, 255))
            palette.setColor(QPalette.Button, QColor(53, 53, 53))
            palette.setColor(QPalette.ButtonText, QColor(255, 255, 255))
            self.setPalette(palette)
            print("Dark theme applied!")
        else:
            # Light theme (default system colors)
            self.setPalette(self.style().standardPalette())
            print("Light theme applied!")
        
    def toggle_theme(self):
        """
        Toggle between light and dark themes.
        """
        self.is_dark_theme = not self.is_dark_theme
        self.theme_checkbox.setChecked(self.is_dark_theme)
        self.apply_theme(self.is_dark_theme)
        self.save_settings()
        
    def show_about(self):
        """
        Show the about dialog.
        """
        QMessageBox.about(
            self,
            "About Bitcoin Price Tracker",
            """
Bitcoin Price Tracker v2.0 - Simple Version

A simple desktop app for tracking Bitcoin prices in real-time.

What this app teaches you:
• How to connect to APIs and get data
• How to create a GUI with PyQt5
• How to handle user interactions
• How to work with threads and signals
• How to save and load settings

Perfect for beginners learning Python and APIs!

Built with Python and PyQt5
Data from CoinGecko API
        """
        )
        
    def load_settings(self):
        """
        Load saved settings from the settings file.
        """
        try:
            if os.path.exists("settings.json"):
                with open("settings.json", "r") as f:
                    settings = json.load(f)
                    self.is_dark_theme = settings.get("dark_theme", True)
                    self.current_currency = settings.get("currency", "usd")
                    self.currency_combo.setCurrentText(self.current_currency.upper())
        except Exception as e:
            print(f"Error loading settings: {e}")
            self.is_dark_theme = True
            
    def save_settings(self):
        """
        Save current settings to the settings file.
        """
        try:
            settings = {
                "dark_theme": self.is_dark_theme,
                "currency": self.current_currency
            }
            with open("settings.json", "w") as f:
                json.dump(settings, f, indent=2)
        except Exception as e:
            print(f"Error saving settings: {e}")
            
    def closeEvent(self, event):
        """
        Called when the user closes the app.
        """
        # Stop the price update thread
        if self.price_update_thread:
            self.price_update_thread.stop()
            self.price_update_thread.wait()
        
        # Save settings
        self.save_settings()
        event.accept() 