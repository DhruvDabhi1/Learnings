import time
import os
import ctypes
while True:
    print("Drink water!")
    # os.system('say "Drink water!"')  # For macOS, use 'say' command to speak
    response = ctypes.windll.user32.MessageBoxW(0, "Drink water!", "Health Alert", 64)
    time.sleep(5)  # Remind every hour
    # os.system('msg * "Hello from Python using os.system!"')
