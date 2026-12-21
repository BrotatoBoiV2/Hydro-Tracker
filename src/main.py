"""
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
           Programmer: Aaron "A.J." Cassell.
              Program Name: Hydro-Tracker.
  Description: A useful tool for viewing electricity usage
               within a Hydro Ottawa account.
                      File: main.py
                    Date: 2026/12/16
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
from datetime import datetime
import json
from pathlib import Path
import sys
import subprocess as sp
import getpass

# ~ Third-Party imports. ~ #
from textual import on
from textual import work
from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.containers import Container, Horizontal
from textual.widgets import ContentSwitcher, Footer, Header, Static, Input, Button, Label
from textual_timepiece.pickers import TimePicker
from whenever import Time

# ~ Custom imports. ~ #
from data_handler import BASE_DIR, obtain_data, clean_data
from utils import log_to_file
from backend import AppBackend, PASS_CLIENT, CRYPTOGRAPH, LOCAL_HASH


class TrackerApp(App):
    """

    """

    CSS_PATH = "style.css"
    BINDINGS = [
        Binding("left", "prev_record", "Previous Record"),
        Binding("right", "next_record", "Next Record"),
        Binding("ctrl+s", "toggle_settings", "Toggle Settings"),
        Binding("ctrl+l", "toggle_logs", "Toggle Logs"),
        Binding("ctrl+u", "update_data", "Update Hydro Data"),
    ]
    AUTO_FOCUS = None

    def __init__(self, exec_file: str) -> None:
        """

        """

        super().__init__()

        self.backend = AppBackend(self, exec_file)
        self.backend.reload_records()
        self.menu = "tracker"
        self.loading_msg = "Loading..."

    @on(Button.Pressed, "#save-btn")
    def save_config(self) -> None:
        """

        """

        login_email = self.query_one("#login-email").value
        login_password = self.query_one("#login-password").value
        refresh_time = f'{self.query_one("#refresh-time").value}'
        api_address = self.query_one("#api-address").value
        
        self._save_config_worker(login_email, login_password, refresh_time)

    @on(Button.Pressed, "#refresh-address")
    def refresh_address(self) -> None:
        """

        """

        api_input = self.query_one("#api-address", Input)
        api_input.value = PASS_CLIENT.onion
        
    def compose(self) -> ComposeResult:
        """

        """

        yield Header()

        with ContentSwitcher(initial=self.menu, id="menu-switcher"):
            with Container(id="tracker"):
                yield Static(id="tracker-header")
                yield Static(id="tracker-content")
                yield Static(id="tracker-footer")

            with Container(id="settings"):
                email = self.backend.config.get("Login_Email", "")
                refresh_time = self.backend.config.get("Refresh_Time", "00:00:00")

                yield Static("Settings", classes="menu-header")
                
                with Horizontal():
                    yield Input(placeholder="API Address", id="api-address", value=PASS_CLIENT.onion)
                    yield Button("Refresh", id="refresh-address", variant="primary")

                with Horizontal():
                    yield Static("Email       : ")
                    yield Input(placeholder="Login Email", id="login-email", value=email)

                with Horizontal():
                    yield Static("Password    : ")
                    yield Input(password=True, placeholder="Login Password", id="login-password", value="")
                
                with Horizontal():
                    yield Static("Update Time : ")
                    yield TimePicker(Time(refresh_time), id="refresh-time")

                yield Static("Loading...", id="loading-message")

                yield Button("Save!", id="save-btn", variant="primary")

            with Container(id="logs"):
                yield Static(id="log-area")

        yield Footer()

    def on_mount(self) -> None:
        """

        """

        self.update_record_view()
        self._load_saved_password()

    @work(thread=True, exclusive=True)
    def _load_saved_password(self) -> None:
        """

        """

        loading_msg = self.query_one("#loading-message", Static)
        self.call_from_thread(loading_msg.update, "Loading password...")

        enc_password = self.backend.config.get("Login_Password", "")

        if not enc_password:
            return

        dec_pass = PASS_CLIENT.send_request("decrypt", enc_password, LOCAL_HASH)

        if not dec_pass or dec_pass == "ERROR":
            self.call_from_thread(self.notify, "Could not decrypt saved password.", severity="warning")
            return

        password = CRYPTOGRAPH.decrypt(dec_pass)
        self.call_from_thread(self._set_password_input, password)

        self.call_from_thread(loading_msg.update, "Loading finished!")

    def _set_password_input(self, password: str) -> None:
        """

        """

        password_input = self.query_one("#login-password", Input)

        if not password_input.has_focus:
            password_input.value = password

    def update_record_view(self) -> None:
        """

        """

        header = self.query_one("#tracker-header", Static)
        content = self.query_one("#tracker-content", Static)
        footer = self.query_one("#tracker-footer", Static)

        if self.backend.record_count == 0:
            content.update("There are no records found for this billing period!")
            footer.update("Empty 0/0")
            return

        record_date, record_value = self.backend.record_list[self.backend.current_record_index]
        day_name = datetime.strptime(record_date, "%Y-%m-%d").strftime("%A")
        header.update(f"\t\t\t[bold yellow]{day_name} | {record_date}[/bold yellow]\n\n")
        
        formatted_content = (
            f"\n\t\t\tTypes of Usage/Cost:\n\n"
            f"Special (Weekend/Holiday)\t\t\t{record_value['Special_Usage']}kWh/${record_value['Special_Cost']}\n"
            f"Medium:\t\t\t\t\t\t{record_value['Medium_Usage']}kWh/${record_value['Medium_Cost']}\n"
            f"High:\t\t\t\t\t\t{record_value['High_Usage']}kWh/${record_value['High_Cost']}\n"
            f"Overnight: \t\t\t\t\t{record_value['Night_Usage']}kWh/${record_value['Night_Cost']}"
            f"\n\t\t\t\t\tTotal:\t{record_value['Total_Usage']}kWh/${record_value['Total_Cost']}"
            f"\n\n\n\t\t\tTemperature Ranges:\n\t\tMin\t\t\t\tMax\n\t\t{record_value['Min_Temp']}\t\t\t\t{record_value['Max_Temp']}\n"
        )
        content.update(formatted_content)

        footer.update(
            f"\t\t\tRecord {self.backend.current_record_index + 1} of {self.backend.record_count}\n\n\n"
            f"\t\t\tCurrent Data\nCost: ${self.backend.info.get("Cost")}\t\t\t\t\tUsage: {self.backend.info.get("Usage")}kWh"
        )

    

    def action_next_record(self) -> None:
        """

        """
        self.backend.next_record()
        
    def action_prev_record(self) -> None:
        """

        """

        self.backend.prev_record()

    def action_toggle_settings(self) -> None:
        """

        """

        switcher = self.query_one("#menu-switcher")
        last_menu = switcher.current
        switcher.current = "settings" if switcher.current != "settings" else "tracker"
        self.menu = switcher.current

        if self.menu == "tracker":
            self.set_focus(None)
        else:
            self.query_one("#login-email", Input).focus()

    def action_toggle_logs(self) -> None:
        """

        """

        switcher = self.query_one("#menu-switcher")
        last_menu = switcher.current
        switcher.current = "logs" if switcher.current != "logs" else "tracker"
        self.menu = switcher.current

        if self.menu == "tracker":
            self.set_focus(None)
        else:
            self.query_one("#login-email", Input).focus()

        self.backend.update_log_view(self.query_one("#log-area", Static))


# ~ Run as the main program. ~ #
if __name__ == '__main__':
    # ~ Check to update data or just run the program. ~ #
    if len(sys.argv) > 1 and sys.argv[1] == "--update": # Maybe change to argparse?
        obtain_data(PASS_CLIENT, CRYPTOGRAPH, LOCAL_HASH)
        clean_data()
        sys.exit(0)
    else:
        TrackerApp(sys.argv[0]).run()
