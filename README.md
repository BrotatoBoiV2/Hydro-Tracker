# Hydro Tracker

***NOTE:*** This project is in active development!

A lightweight utility for viewing Hydro Ottawa electricity
usage. It provides quick, simple data retrieval without the
manual logins and slow load times that the official app
suffers from.

## Architecture

The entire program works off of modulated services that
work in tandem to acheive a simple electricity usage
experience.

The following are a list of modules within:
* **Hydro Daemon:** A background service that obtains an
updated record of the current usage.
* **Hydro Tracker:** The main program that allows viewing
the information that was obtained by the daemon.
* **SecurePass:** A local privacy module designed to allow
saving a password in file without risking sensitive
credentials.

---

## Installation & Quickstart

**1. Clone the repo and enter the directory.**
```bash
git clone https://github.com/BrotatoBoiV2/Hydro-Tracker
# You can also find it on CodeBerg.
# git clone https://codeberg.org/BrotatoBoi/Hydro-Tracker
cd Hydro-Tracker
```

**2. Install the program and launch it.**
```bash
./install.sh # This will take some time...
# Not: The securepass server is currently required for use.
# This can be executed in a seperate terminal.
securepass-server

# Back in original terminal.
hydro-tracker
```

**3. Add to PATH. (If needed)**

**NOTE:** If running the binaries do not work, you may need
to update your PATH by running the following command:
```bash
# Replace with your active rc file.
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc
source ~/.bashrc
```
This will ensure your PATH always includes your local
binary path.
