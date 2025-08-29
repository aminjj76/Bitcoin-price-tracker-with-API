# 🚀 Bitcoin Price Tracker

A simple and user-friendly desktop application for tracking Bitcoin prices in real-time with price alert functionality.

## 📋 Table of Contents

- [Features](#features)
- [Installation](#installation)
- [Usage](#usage)
- [Project Structure](#project-structure)
- [Technologies Used](#technologies-used)
- [Learning Objectives](#learning-objectives)
- [Contributing](#contributing)
- [License](#license)

## ✨ Features

### 🔥 Core Features
- **Real-time Price Tracking**: Display current Bitcoin price with automatic updates every 30 seconds
- **Multi-Currency Support**: USD, IRR, EUR, GBP, JPY, CAD, AUD, CHF, CNY
- **Price Change Display**: Price changes over different time periods (1 week, 1 month, 3 months, 6 months, 1 year)
- **Price Alerts**: Set alerts for specific price levels (above or below target price)
- **Dark/Light Theme**: Toggle between dark and light themes
- **Settings Persistence**: Save user preferences in JSON files

### 📊 Displayed Information
- Current Bitcoin price
- 24-hour price change
- 24-hour trading volume
- Market capitalization
- Last update timestamp
- Percentage changes over different time periods

### 🔔 Alert System
- Set price alerts for levels above or below specified thresholds
- Audio notifications when alerts are triggered
- Persistent alert storage in JSON files
- Active alert management

## 🛠️ Installation

### Prerequisites
- Python 3.7 or higher
- pip (Python package manager)

### Installation Steps

1. **Clone the repository**:
```bash
git clone <repository-url>
cd "Bitcoin price tracker with API"
```

2. **Install dependencies**:
```bash
pip install -r requirements.txt
```

3. **Run the application**:
```bash
python main.py
```

### Main Dependencies
- **PyQt5**: For graphical user interface
- **requests**: For API communication

## 🎯 Usage

### Getting Started
1. Launch the application
2. Wait for the current Bitcoin price to load
3. Select your preferred currency from the dropdown menu

### Setting Price Alerts
1. Click the "➕ Add Alert" button
2. Enter your target price
3. Select the condition (above or below)
4. Choose your preferred currency
5. Click "Add Alert"

### Changing Theme
- Use the "Dark Theme" checkbox
- Or use Settings > Toggle Theme from the menu

### Managing Alerts
- Click the "⚙️ Manage Alerts" button
- View your active alerts

## 📁 Project Structure

```
Bitcoin price tracker with API/
├── main.py                 # Main application entry point
├── requirements.txt        # Dependencies list
├── settings.json          # User settings
├── alerts.json            # Saved alerts
└── src/                   # Source code
    ├── __init__.py
    ├── api_client.py      # API client for price data
    ├── simple_main_window.py  # Main application window
    └── simple_price_alert.py  # Alert management system
```

### File Descriptions

#### `main.py`
- Application entry point
- PyQt5 application initialization
- Main window setup

#### `src/api_client.py`
- `BitcoinAPIClient` class for CoinGecko API communication
- Fetch current Bitcoin price
- Calculate percentage changes over different time periods
- Network error handling

#### `src/simple_main_window.py`
- `MainWindow` class for the main user interface
- Display prices and market information
- Dark/light theme management
- `PriceUpdateThread` class for automatic price updates
- `AddAlertDialog` class for alert configuration

#### `src/simple_price_alert.py`
- `SimplePriceAlert` class for price alert definitions
- `SimpleAlertManager` class for alert management
- Save and load alerts from JSON files
- Audio notification system

## 🔧 Technologies Used

### Frontend
- **PyQt5**: GUI framework for creating user interface
- **QThread**: For background operations
- **QTimer**: For automatic updates

### Backend
- **Python 3.7+**: Primary programming language
- **requests**: HTTP library for API communication
- **JSON**: For data storage and retrieval

### API
- **CoinGecko API**: Source for Bitcoin price data
- **Used Endpoints**:
  - `/simple/price`: Get current price
  - `/coins/bitcoin/market_chart`: Get historical data

### Technical Features
- **Multi-threading**: Concurrent UI and data fetching
- **Signal/Slot**: Inter-thread communication
- **Error Handling**: Network and API error management
- **Data Persistence**: Settings and alert storage

## 🎓 Learning Objectives

This project is perfect for learning:

- **GUI Programming** with PyQt5
- **API Integration** and external data fetching
- **Multi-threading** in Python
- **Data Management** and file storage
- **Error Handling** and robust programming
- **User Interface Design** principles

### What You'll Learn
- How to create desktop applications with Python
- Working with external APIs and JSON data
- Managing background tasks with threads
- Building responsive user interfaces
- Implementing data persistence
- Handling network errors gracefully

## 🤝 Contributing

To contribute to this project:

1. Fork the repository
2. Create a new branch for your feature
3. Commit your changes
4. Submit a pull request

### Contribution Guidelines
- Add comprehensive comments to your code
- Use descriptive variable and function names
- Include appropriate tests for new features
- Follow the existing code style

## 📝 License

This project is licensed under the MIT License. See the LICENSE file for details.

## 📞 Support

If you have questions or issues:

- Create an issue on GitHub
- Review the project documentation
- Examine the sample code

## 🔍 API Information

### CoinGecko API
This application uses the CoinGecko API to fetch Bitcoin price data. The API is free to use and doesn't require authentication for basic usage.

### Rate Limits
- Free tier: 10-50 calls per minute
- The application respects these limits with 30-second update intervals

### Data Sources
- Real-time Bitcoin price data
- Historical price information
- Market statistics (volume, market cap)

## 🚀 Future Enhancements

Potential improvements for future versions:

- **Chart Visualization**: Add price charts and graphs
- **Portfolio Tracking**: Track multiple cryptocurrencies
- **Export Features**: Export data to CSV/Excel
- **Advanced Alerts**: Email/SMS notifications
- **Mobile App**: Companion mobile application
- **Database Integration**: Use SQLite for better data management

## ⚠️ Disclaimer

This application is designed for educational and personal use. Please consult with financial professionals before making any investment decisions based on the information provided.

---

**Developer**: This project is designed for teaching programming concepts and API integration.

**Version**: 2.0.0

**Last Updated**: 2024
