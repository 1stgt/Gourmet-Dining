import streamlit as st
from streamlit_google_auth import Authenticate

# To use Google Auth, you need to:
# 1. Create a project in Google Cloud Console
# 2. Setup OAuth 2.0 Client ID for Web Application
# 3. Add 'http://localhost:8501' to Authorized Redirect URIs
# 4. Save your client_id and client_secret in .streamlit/secrets.toml
#
# secrets.toml example:
# client_id = "xxx.apps.googleusercontent.com"
# client_secret = "xxx"
# redirect_uri = "http://localhost:8501"
# cookie_name = "google_auth_cookie"
# cookie_key = "some_random_secret_key"
# cookie_expiry_days = 30

def get_authenticator():
    # Attempt to get credentials from secrets
    try:
        if "client_id" in st.secrets:
            authenticator = Authenticate(
                secret_credentials_path=None, # Not using JSON file, using st.secrets
                cookie_name=st.secrets.get("cookie_name", "google_auth"),
                cookie_key=st.secrets.get("cookie_key", "secret_key"),
                cookie_expiry_days=st.secrets.get("cookie_expiry_days", 30),
                client_id=st.secrets["client_id"],
                client_secret=st.secrets["client_secret"],
                redirect_uri=st.secrets["redirect_uri"]
            )
            return authenticator
    except Exception as e:
        # Fallback for local development without secrets
        return None
    return None

def login_admin():
    authenticator = get_authenticator()
    
    if authenticator:
        authenticator.check_authentification()
        authenticator.login()
        if st.session_state.get('connected'):
            return True
        else:
            return False
    else:
        # Simple Mock Login for Demo (when secrets are missing)
        st.warning("Google Auth credentials not found in `.streamlit/secrets.toml`. Using demo login.")
        password = st.sidebar.text_input("Enter Admin Password (demo: admin123)", type="password")
        if password == "admin123":
            st.session_state['connected'] = True
            return True
        return False
