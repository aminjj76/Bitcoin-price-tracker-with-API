"""
Bitcoin Price Alert System - Simple Version
This file manages price alerts - notifications when Bitcoin reaches a certain price.

What this teaches you:
1. How to create and manage objects
2. How to save and load data from files
3. How to handle user notifications
4. How to work with dates and times

Perfect for beginners learning about data management!
"""

import json
import os
from datetime import datetime
import winsound


class SimplePriceAlert:
    """
    This class represents a single price alert.
    Think of it like a single alarm that you set for a specific Bitcoin price.
    """
    
    def __init__(self, target_price, condition, currency="usd"):
        """
        Create a new price alert.
        
        target_price: The price you want to be notified about (like $50,000)
        condition: 'above' or 'below' - when do you want to be notified?
        currency: What money type (usd, irr, etc.)
        """
        self.target_price = target_price
        self.condition = condition  # 'above' or 'below'
        self.currency = currency
        self.created_at = datetime.now()  # When this alert was created
        self.triggered = False  # Has this alert already gone off?
        
        # Create a unique ID for this alert (like a serial number)
        self.id = f"{condition}_{target_price}_{currency}_{int(self.created_at.timestamp())}"
    
    def to_dict(self):
        """
        Convert this alert to a dictionary so we can save it to a file.
        """
        return {
            'id': self.id,
            'target_price': self.target_price,
            'condition': self.condition,
            'currency': self.currency,
            'created_at': self.created_at.isoformat(),
            'triggered': self.triggered
        }
    
    @classmethod
    def from_dict(cls, data):
        """
        Create an alert from a dictionary (when loading from file).
        """
        alert = cls(data['target_price'], data['condition'], data['currency'])
        alert.id = data['id']
        alert.created_at = datetime.fromisoformat(data['created_at'])
        alert.triggered = data['triggered']
        return alert
    
    def should_trigger(self, current_price):
        """
        Check if this alert should go off based on the current price.
        
        current_price: The current Bitcoin price
        returns: True if the alert should trigger, False otherwise
        """
        # If this alert has already gone off, don't trigger it again
        if self.triggered:
            return False
            
        # Check if current price meets the condition
        if self.condition == 'above':
            return current_price >= self.target_price  # Price went above target
        elif self.condition == 'below':
            return current_price <= self.target_price  # Price went below target
        
        return False


class SimpleAlertManager:
    """
    This class manages all the price alerts.
    Think of it like a manager that keeps track of all your alarms.
    """
    
    def __init__(self, alerts_file="alerts.json"):
        """
        Set up the alert manager.
        
        alerts_file: The file where we save alerts (so they're not lost when you close the app)
        """
        self.alerts_file = alerts_file
        self.alerts = []  # List of all your alerts
        self.load_alerts()  # Load any saved alerts from the file
    
    def add_alert(self, target_price, condition, currency="usd"):
        """
        Add a new price alert.
        
        target_price: The price you want to be notified about
        condition: 'above' or 'below'
        currency: What money type
        returns: The alert that was created
        """
        alert = SimplePriceAlert(target_price, condition, currency)
        self.alerts.append(alert)  # Add to our list
        self.save_alerts()  # Save to file so it's not lost
        return alert
    
    def remove_alert(self, alert_id):
        """
        Remove an alert by its ID.
        
        alert_id: The unique ID of the alert to remove
        returns: True if removed successfully, False if not found
        """
        for i, alert in enumerate(self.alerts):
            if alert.id == alert_id:
                del self.alerts[i]  # Remove from list
                self.save_alerts()  # Save changes to file
                return True
        return False
    
    def get_alerts(self):
        """
        Get all the alerts.
        
        returns: A copy of all your current alerts
        """
        return self.alerts.copy()
    
    def check_alerts(self, current_price, currency="usd"):
        """
        Check all alerts to see if any should go off.
        
        current_price: The current Bitcoin price
        currency: What money type we're checking
        returns: List of alerts that just went off
        """
        triggered_alerts = []  # Alerts that just went off
        
        # Check each alert
        for alert in self.alerts:
            # Only check alerts for the right currency
            if alert.currency == currency and alert.should_trigger(current_price):
                alert.triggered = True  # Mark as triggered
                triggered_alerts.append(alert)  # Add to triggered list
                self._send_notification(alert, current_price)  # Send notification
        
        # If any alerts went off, save the changes
        if triggered_alerts:
            self.save_alerts()
        
        return triggered_alerts
    
    def _send_notification(self, alert, current_price):
        """
        Send a notification when an alert goes off.
        
        alert: The alert that just went off
        current_price: The current price
        """
        try:
            # Step 1: Play a sound (like an alarm clock)
            self._play_alert_sound()
            
            # Step 2: Print a message to the console
            print(f"\n🚨 BITCOIN PRICE ALERT! 🚨")
            print(f"Bitcoin price is {alert.condition} {alert.target_price} {alert.currency.upper()}")
            print(f"Current price: {current_price:.2f} {alert.currency.upper()}")
            print("=" * 50)
            
        except Exception as e:
            print(f"Notification error: {e}")
    
    def _play_alert_sound(self):
        """
        Play a sound when an alert goes off.
        """
        try:
            # Try to play the Windows system alert sound
            winsound.MessageBeep(winsound.MB_ICONEXCLAMATION)
        except:
            # If that doesn't work, try a simple beep
            try:
                winsound.Beep(1000, 500)  # 1000Hz for 500ms (like a doorbell)
            except:
                pass  # If no sound works, just continue silently
    
    def save_alerts(self):
        """
        Save all alerts to a file so they're not lost when you close the app.
        """
        try:
            # Convert all alerts to a format that can be saved
            alerts_data = [alert.to_dict() for alert in self.alerts]
            
            # Write to file
            with open(self.alerts_file, 'w') as f:
                json.dump(alerts_data, f, indent=2)
        except Exception as e:
            print(f"Error saving alerts: {e}")
    
    def load_alerts(self):
        """
        Load alerts from the file when you start the app.
        """
        try:
            if os.path.exists(self.alerts_file):
                # Read the file
                with open(self.alerts_file, 'r') as f:
                    alerts_data = json.load(f)
                
                # Convert the data back to alert objects
                self.alerts = [SimplePriceAlert.from_dict(data) for data in alerts_data]
        except Exception as e:
            print(f"Error loading alerts: {e}")
            self.alerts = []  # Start with empty list if there's an error
    
    def clear_all_alerts(self):
        """
        Remove all alerts (like clearing all alarms).
        """
        self.alerts.clear()  # Remove all alerts from the list
        self.save_alerts()  # Save the empty list to file 