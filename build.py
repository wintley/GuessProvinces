import os
import sys
import subprocess

def print_header():
    print("=" * 40)
    print("Guess Province Game - Build Script")
    print("=" * 40)
    print()

def activate_conda():
    print("[1/4] Activating conda environment 'game'...")
    try:
        if os.name == 'nt':
            subprocess.run(["conda", "activate", "game"], shell=True, check=True)
        else:
            subprocess.run(["source", "conda", "activate", "game"], shell=True, check=True)
        print("Conda environment activated successfully!")
        return True
    except subprocess.CalledProcessError:
        print("Error: Failed to activate conda environment 'game'")
        print("Please create it first: conda create -n game python=3.9")
        return False

def install_dependencies():
    print("\n[2/4] Installing dependencies...")
    try:
        subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"], check=True)
        print("Dependencies installed successfully!")
        return True
    except subprocess.CalledProcessError:
        print("Error: Failed to install dependencies")
        return False

def build_exe():
    print("\n[3/4] Building executable...")
    try:
        subprocess.run([sys.executable, "build_exe.py"], check=True)
        print("Build completed successfully!")
        return True
    except subprocess.CalledProcessError:
        print("Error: Build failed")
        return False

def main():
    print_header()
    
    if not activate_conda():
        input("\nPress Enter to exit...")
        sys.exit(1)
    
    if not install_dependencies():
        input("\nPress Enter to exit...")
        sys.exit(1)
    
    if not build_exe():
        input("\nPress Enter to exit...")
        sys.exit(1)
    
    print("\n[4/4] All done!")
    print()
    print("Executable file location: dist\\GuessProvinceGame.exe")
    print()
    input("Press Enter to exit...")

if __name__ == "__main__":
    main()