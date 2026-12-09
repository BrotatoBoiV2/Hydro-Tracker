nuitka --standalone --output-dir=build src/secure_pass/server.py --onefile -o securepass_server
mv build/securepass_server ~/.local/bin/

nuitka --standalone --output-dir=build src/main.py --onefile -o hydro_tracker
mv build/hydro_tracker ~/.local/bin/