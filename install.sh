# ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
#            Programmer: Aaron "A.J." Cassell.
#               Program Name: Hydro-Tracker.
#   Description: A useful tool for viewing electricity usage
#                within a Hydro Ottawa account.
#                     File: install.sh
#                     Date: 2026/12/16
#                 Version: 0.6.0-2026/12/21
# ===========================================================

#         Copyright (C) 2026 BrotatoBoi.

# This program is free software: you can redistribute it
# and/or modify it under the terms of the GNU Affero 
# General Public License as published by the Free
# Software Foundation, either version 3 of the License, or
# (at your option) any later version.

# This program is distributed in the hope that it will be
# useful, but WITHOUT ANY WARRANTY; without even the implied
# warranty of MERCHANTABILITY or FITNESS FOR A PARTICULAR
# PURPOSE.  See the GNU Affero General Public License for
# more details.

# You should have received a copy of the GNU Affero General
# Public License along with this program.
# If not, see <https://www.gnu.org/licenses/>
# ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~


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
