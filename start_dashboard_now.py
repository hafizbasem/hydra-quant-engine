#!/usr/bin/env python3
"""
Dashboard Starter with Error Handling
"""
import subprocess
import sys
import time
import webbrowser
import os

def install_package(package):
    """Install a package using pip"""
    print(f"Installing {package}...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", package])

def check_and_install_dependencies():
    """Check and install required packages"""
    required_packages = ['flask', 'flask-cors']
    
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
            print(f"✓ {package} is installed")
        except ImportError:
            print(f"✗ {package} not found, installing...")
            try:
                install_package(package)
            except Exception as e:
                print(f"Failed to install {package}: {e}")
                return False
    return True

def start_dashboard():
    """Start the dashboard server"""
    # Change to project directory
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
    print("\n" + "="*60)
    print("🚀 STARTING HYDRA TRADING BOT DASHBOARD")
    print("="*60)
    
    # Check dependencies
    if not check_and_install_dependencies():
        print("Failed to install dependencies!")
        return
    
    print("\nStarting dashboard server...")
    print("Dashboard URL: http://localhost:5000")
    print("="*60 + "\n")
    
    # Wait a moment
    time.sleep(2)
    
    # Open browser
    print("Opening browser...")
    webbrowser.open('http://localhost:5000')
    
    # Import and run the dashboard
    try:
        # Import here after ensuring flask is installed
        from simple_dashboard import app, socketio
        
        # Run the app using the SocketIO server
        socketio.run(app, host='0.0.0.0', port=5000, debug=False, use_reloader=False)
        
    except Exception as e:
        print(f"\nError starting dashboard: {e}")
        print("\nTrying alternative method...")
        
        # Try running as a subprocess
        subprocess.run([sys.executable, "simple_dashboard.py"])

if __name__ == "__main__":
    try:
        start_dashboard()
    except KeyboardInterrupt:
        print("\n\nDashboard stopped by user")
    except Exception as e:
        print(f"\nError: {e}")
        input("\nPress Enter to exit...") 