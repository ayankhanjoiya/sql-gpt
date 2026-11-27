# Main entry point for Streamlit Cloud & local deployments.
# Streamlit Cloud runs the file named in the app settings (this one);
# all real logic lives in app.py so set_page_config is called only once.

from app import main

if __name__ == "__main__":
    main()

