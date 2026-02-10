# 🍴 Gourmet QR - Hotel & Restaurant Management MVP

A production-ready QR-based food ordering system built with Python and Streamlit.

## ✨ Features
- **Customer Side**: Access via QR code (URL query param `?table=X`), browse menu, and place orders.
- **Admin Side**: Secure dashboard to manage menu items (upload images, set prices) and track incoming orders in real-time.
- **SQLite Integration**: Robust local database for menu and order storage.
- **Google Authentication**: Role-based access for Admin users.

## 🚀 Getting Started

### 1. Prerequisites
- Python 3.8+
- [Google Cloud Console](https://console.cloud.google.com/) project for OAuth 2.0.

### 2. Setup
```bash
# Create virtual environment
python -m venv venv

# Activate venv
# Windows:
.\venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Google OAuth Configuration
1. Go to Google Cloud Console.
2. Create or select a project.
3. Configure **OAuth consent screen** (External).
4. Create **OAuth 2.0 Client ID** (Web application).
5. Add `http://localhost:8501` to **Authorized redirect URIs**.
6. Create `.streamlit/secrets.toml` with your credentials:

```toml
client_id = "your-google-client-id.apps.googleusercontent.com"
client_secret = "your-client-secret"
redirect_uri = "http://localhost:8501"
cookie_name = "restaurant_admin"
cookie_key = "some_random_secret_string"
cookie_expiry_days = 30
```

### 4. Run the App
```bash
streamlit run app.py
```

## 📱 Usage
- **Customer**: Open `http://localhost:8501/?table=5` (replace 5 with any table number).
- **Admin**: Open `http://localhost:8501`, go to the sidebar, and select **Admin Panel**.

## 🛠 Tech Stack
- **Framework**: Streamlit
- **Database**: SQLite3
- **Logic**: Python
- **Styling**: Vanilla CSS (Embedded in Streamlit)
