from pathlib import Path

LOG_FILE = Path("~/.hydro/program.log").expanduser()

def log_to_file(message):
    if isinstance(message, str):
        with open(LOG_FILE, "a") as file:
            file.write(message)

