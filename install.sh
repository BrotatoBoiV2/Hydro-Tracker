# ~ Check if not in a virtual environment. ~ #
if [[ -z "$VIRTUAL_ENV" ]]; then
    
    # ~ Create the virtual environment if not found. ~ #
    if [[ ! -d ".hydro.venv" ]]; then
        python -m venv .hydro.venv
    fi
fi

# ~ Activate virtual environment and install requirements ~ #
source .hydro.venv/bin/activate
pip install -r requirements.txt

# ~~~ Compile and install the binaries. ~~~ #
# ~ Secure Password API Server Binary. ~ #
PYTHONPATH=src nuitka --onefile --output-dir=build -o securepass src/secure_pass/server.py
mv build/securepass ~/.local/bin/

# ~ Hydro Tracker Program Binary. ~ #
PYTHONPATH=src nuitka --onefile --include-data-files=src/style.css=style.css --output-dir=build -o hydro-tracker src/main.py
mv build/hydro-tracker ~/.local/bin/
