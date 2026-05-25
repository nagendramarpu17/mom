"""Entry point for development and PyInstaller-packaged executable."""

from app.main import run_server

if __name__ == "__main__":
    run_server(open_browser=True)
