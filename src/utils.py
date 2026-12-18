import sys
import os
from pathlib import Path


LOG_FILE = Path("~/.hydro/program.log").expanduser()


def clear():
    os.system("clear" if sys.platform != "nt" else "cls")


def wait():
    input("Press ENTER to continue...")


def log_to_file(message):
    if isinstance(message, str):
        with open(LOG_FILE, "a") as file:
            file.write(message)

