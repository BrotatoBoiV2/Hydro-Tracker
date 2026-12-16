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
nuitka --standalone --output-dir=build src/secure_pass/server.py --onefile -o securepass-server
mv build/securepass-server ~/.local/bin/

# ~ Hydro Tracker Program Binary. ~ #
nuitka --standalone --output-dir=build src/main.py --onefile -o hydro-tracker
mv build/hydro-tracker ~/.local/bin/
