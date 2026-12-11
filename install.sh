# Check for active environment.
# If none, check for the automated env directory.
# If found, activate it. Otherwise, create it.
# Update requirements.

# ~~~ Compile and install the binaries. ~~~ #
# ~ Secure Password API Server Binary. ~ #
nuitka --standalone --output-dir=build src/secure_pass/server.py --onefile -o securepass_server
mv build/securepass_server ~/.local/bin/

# ~ Hydro Tracker Program Binary. ~ #
nuitka --standalone --output-dir=build src/main.py --onefile -o hydro_tracker
mv build/hydro_tracker ~/.local/bin/
