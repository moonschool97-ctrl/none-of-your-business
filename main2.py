# Add any additional automation steps as needed

import pyautogui
import time
import subprocess
import os
import pygetwindow as gw

# Get the current working directory (where your script and .exe are located)
current_directory = os.path.dirname(os.path.abspath(__file__))

# Construct the full path to the .exe file
exe_path = os.path.join(current_directory, 'OddsGridApp.exe')

# Launch the OddsGridApp.exe
subprocess.Popen(exe_path)

# Wait for the application to open
time.sleep(1)  # Adjust this delay as needed based on the application load time

# Bring the application window to the foreground
window = gw.getWindowsWithTitle('Hand Odds App')[0]
window.activate()
time.sleep(1)  # Brief pause to ensure the window is active

pyautogui.press('tab')

# Type 'As Ks' in the first field (assuming it's focused by default)
pyautogui.write('2d 3d')

# Press 'Tab' to move to the next field
pyautogui.press('tab')

# Type 'Ts Qs 2d' in the next field
pyautogui.write('4d 5d 6d')