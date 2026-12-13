"""GUI launcher for the bundled Windows runtime."""
import ctypes
import os
import runpy
import sys
from pathlib import Path

sys.dont_write_bytecode = True
os.chdir(Path(__file__).resolve().parent)
try:
    ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID('PulseDeck.Windows')
    runpy.run_module('deck', run_name='__main__')
except Exception as error:
    ctypes.windll.user32.MessageBoxW(None, str(error) +
        '\n\nCheck that Pulse is not already running. Direct USB requires adb and an authorized device.',
        'Pulse Deck could not start', 16)
