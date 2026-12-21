"""
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
           Programmer: Aaron "A.J." Cassell.
              Program Name: Hydro-Tracker.
  Description: A useful tool for viewing electricity usage
               within a Hydro Ottawa account.
                    File: backend.py
                    Date: 2026/12/19
                Version: 0.6.0-2026/12/21
===========================================================

        Copyright (C) 2026 BrotatoBoi.

This program is free software: you can redistribute it
and/or modify it under the terms of the GNU Affero 
General Public License as published by the Free
Software Foundation, either version 3 of the License, or
(at your option) any later version.

This program is distributed in the hope that it will be
useful, but WITHOUT ANY WARRANTY; without even the implied
warranty of MERCHANTABILITY or FITNESS FOR A PARTICULAR
PURPOSE.  See the GNU Affero General Public License for
more details.

You should have received a copy of the GNU Affero General
Public License along with this program.
If not, see <https://www.gnu.org/licenses/>
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
"""


# ~ System imports. ~ #
import json
from pathlib import Path
import subprocess as sp
import getpass

# ~ Third-Party imports. ~ #
from textual import work

# ~ Custom imports. ~ #
from data_handler import BASE_DIR, obtain_data, clean_data
from password_client import PasswordClient, LocalCryptograph, ClientHash
from utils import log_to_file



# ~ Global definitions. ~ #
LOCAL_HASH  = ClientHash().client_hash
PASS_CLIENT = PasswordClient()
CRYPTOGRAPH = LocalCryptograph()
SYSTEMD_PATH = Path("~/.config/systemd/user").expanduser()


class AppBackend:
    def __init__(self, app, exec_file):
        self.app = app
        self.log_file = BASE_DIR / "program.log"
        self.execution_file = exec_file
        self.config_file = BASE_DIR / "config.json"
        self.bill_file = Path("~/.hydro/current_bill.json").expanduser()
        self.config = self._get_config()
        
        

    def _get_config(self) -> dict:
        """

        """

        if self.config_file.is_file():
            try:
                with open(self.config_file, "r") as file:
                    return json.load(file)
            except json.JSONDecodeError:
                return {}

        return {}

    def get_information(self):
        """

        """

        with open(self.bill_file, "r") as file:
            data = json.load(file)

        records = data["Records"]
        cost = data["Current_Cost"]
        usage = data["Current_Usage"]

        return {"Records": records, "Cost": cost, "Usage": usage}

    def create_daemon(self, time: str, exec_file: str) -> None:
        """

        """

        user = getpass.getuser()
        service_content = f"""
[Unit]
Description=Obtains hydro data and cleans it for processing.
After=network.target

[Service]
Type=oneshot
ExecStart={exec_file} --update
        """
        timer_content = f"""
[Unit]
Description=Timer for the Hydro Tracker Daemon caller.

[Timer]
# Schedule configuration
OnCalendar=*-*-* {time}
Persistent=true

[Install]
WantedBy=default.target
        """

        Path(SYSTEMD_PATH).mkdir(parents=True, exist_ok=True)
        sp.run(["loginctl", "show-user", user, "-p", "Linger"])

        with open(f'{SYSTEMD_PATH}/hydro-tracker.service', "w") as file:
            file.write(service_content)
        
        with open(f'{SYSTEMD_PATH}/hydro-tracker.timer', 'w') as file:
            file.write(timer_content)

        try:
            sp.run(["systemctl", "--user", "daemon-reload"], check=True)
            sp.run(["systemctl", "--user", "enable", "--now", "hydro-tracker.timer"], check=True)

        except sp.CalledProcessError as e:
            log_to_file("Systemd error: {e.stderr}")

    @work(thread=True, exclusive=True)
    def _save_config_worker(self, login_email: str, login_password: str, refresh_time: str) -> None:
        """

        """

        safe_pass = CRYPTOGRAPH.encrypt(login_password)
        enc_pass = PASS_CLIENT.send_request("encrypt", safe_pass, LOCAL_HASH)

        if not enc_pass or enc_pass == "ERROR":
            self.call_from_thread(self.notify, "Failed to encrypt password.", severity="error")
            return

        data = {
            "Login_Email": login_email,
            "Login_Password": enc_pass,
            "Refresh_Time": refresh_time
        }

        with open(self.config_file, "w") as file:
            json.dump(data, file, indent=4)

        self.config = self._get_config()
        self.create_daemon(refresh_time, self.execution_file)
        self.call_from_thread(self.notify, "Settings saved.")

    
    @work(thread=True, exclusive=True)
    def action_update_data(self) -> None:
        """

        """

        self.app.call_from_thread(self.app.notify, "Updating Hydro data in background...")
        try:
            obtain_data(PASS_CLIENT, CRYPTOGRAPH, LOCAL_HASH)
            clean_data()
        except Exception as e:
            log_to_file(f"Update error: {e}\n")
            self.app.call_from_thread(self.app.notify, "Update failed; check logs.", severity="error")
            return

        self.app.call_from_thread(self._reload_records)
        self.call_from_thread(self.app.notify, "Hydro records updated.")

    def reload_records(self) -> None:
        """




        """

        self.info = self.get_information()
        records = self.info.get("Records", "")

        self.record_list = list(records.items())
        self.record_count = len(self.record_list)
        self.current_record_index = max(0, self.record_count - 1)

        if self.record_count == 0:
            self.current_record_index = 0
        elif self.current_record_index >= self.record_count:
            self.current_record_index = self.record_count - 1

    def next_record(self):
        if self.current_record_index < self.record_count - 1:
            self.current_record_index += 1
            self.app.update_record_view()

    def prev_record(self):
        if self.current_record_index > 0:
            self.current_record_index -= 1
            self.app.update_record_view()

    def update_log_view(self, log_area) -> None:
        """

        """
        with open(self.log_file, "r") as file:
            lines = file.readlines()

        content = '\n'.join(lines)
        log_area.update(content)
