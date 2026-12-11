# Hydro Tracker

***NOTE:*** This project is in active development!

A simple tool for tracking hydro usage gathered from the
hydro ottawa dashboard. Using a dual-system to obtain and
display the usage data. This allows for quick and simple
hydro usage viewing.

---

## Installation & Quickstart

**1. Clone the repo and enter the directory.**
```bash
git clone https://github.com/BrotatoBoiV2/Hydro-Tracker
# You can also find it on CodeBerg.
# git clone https://codeberg.org/BrotatoBoi/Hydro-Tracker
cd Hydro-Tracker
```

**2. Create a virtual environment & install dependencies.**
```bash
python -m venv .hydro.venv
source .hydro.venv/bin/activate

# Install dependencies.
pip install -r requirements.txt
```

**3. Install the program and launch it.**
```bash
./install.sh # This will take some time...
# Not: The securepass server is currently required for use.
# This can be executed in a seperate terminal.
securepass-server

# Back in original terminal.
hydro-tracker
```

**NOTE:** If running the binaries do not work, you may need
to update your PATH by running the following command:
```bash
# Replace with your active rc file.
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc
source ~/.bashrc
```
This will ensure your PATH always includes your local
binary path.
