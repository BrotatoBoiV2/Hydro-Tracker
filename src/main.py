#!../.hydro.venv/bin/python
from datetime import datetime
import json
from pathlib import Path
import sys
import subprocess as sp
import getpass

from textual import on
from textual import work
from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.containers import Container, Horizontal
from textual.widgets import ContentSwitcher, Footer, Header, Static, Input, Button, Label
from textual_timepiece.pickers import TimePicker
from whenever import Time

from data_handler import BASE_DIR, obtain_data, clean_data
from password_client import PasswordClient, LocalCryptograph, ClientHash
from utils import log_to_file

LOCAL_HASH  = ClientHash().client_hash
PASS_CLIENT = PasswordClient()
CRYPTOGRAPH = LocalCryptograph()
SYSTEMD_PATH = Path("~/.config/systemd/user").expanduser()


class TrackerApp(App):
    CSS = """
    Screen {
        align: center middle;
    }

    #tracker-menu {
        color: magenta;
        width: 70;
        height: 30;
        border: round red;
        padding: 1 2;
        background: black;
    }

    #tracker-footer {
        height: 10;
        content-align: left middle;
        text-style: bold;
        color: magenta;
        border-top: dashed lime;
    }

    #menu-switcher {
        width: 70;
        height: 30;
        border: round red;
        padding: 1 2;
        background: black;
    }

    Horizontal Static {
        width: auto;
    }

    Input {
        margin-left: 10;
        width: 40;
    }
    
    TimePicker {
        margin-left: 10;
        width: 40;
    }
    
    Horizontal {
        height: 3;
        margin-bottom: 1;
    }

    #save-btn {
        width: 5;
        background: magenta;
        margin-left: 25;
    }
    """
    BINDINGS = [
        Binding("left", "prev_record", "Previous Record"),
        Binding("right", "next_record", "Next Record"),
        Binding("ctrl+s", "toggle_settings", "Toggle Settings"),
        Binding("ctrl+l", "toggle_logs", "Toggle Logs"),
        Binding("ctrl+u", "update_data", "Update Hydro Data"),
    ]
    AUTO_FOCUS = None

    def __init__(self, exec_file):
        super().__init__()

        self.bill_file = Path("~/.hydro/current_bill.json").expanduser()
        self.get_information()
        self.record_list = list(self.records.items())
        self.record_count = len(self.record_list)
        self.current_record_index = max(0, self.record_count - 1)
        self.config_file = BASE_DIR / "config.json"
        self.log_file = BASE_DIR / "program.log"
        self.config = self._get_config()
        self.menu = "tracker"
        self.loading_msg = "Loading..."
        self.execution_file = exec_file

    def _get_config(self) -> dict:
        if self.config_file.is_file():
            try:
                with open(self.config_file, "r") as file:
                    return json.load(file)
            except json.JSONDecodeError:
                return {}

        return {}

    def _reload_records(self) -> None:
        self.get_information()
        self.record_list = list(self.records.items())
        self.record_count = len(self.record_list)

        if self.record_count == 0:
            self.current_record_index = 0
        elif self.current_record_index >= self.record_count:
            self.current_record_index = self.record_count - 1

        self.update_record_view()

    def create_daemon(self, time, exec_file):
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
            # systemctl --user list-timers

        except sp.CalledProcessError as e:
            log_to_file("Systemd error: {e.stderr}")

    @on(Button.Pressed, "#save-btn")
    def save_config(self) -> None:
        login_email = self.query_one("#login-email").value
        login_password = self.query_one("#login-password").value
        refresh_time = self.query_one("#refresh-time").value
        api_address = self.query_one("#api-address").value
        
        self._save_config_worker(login_email, login_password, refresh_time)

    @on(Button.Pressed, "#refresh-address")
    def refresh_address(self) -> None:
        api_input = self.query_one("#api-address", Input)
        api_input.value = PASS_CLIENT.onion

    @work(thread=True, exclusive=True)
    def _save_config_worker(self, login_email: str, login_password: str, refresh_time: str) -> None:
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
        
    def compose(self) -> ComposeResult:
        yield Header()

        with ContentSwitcher(initial=self.menu, id="menu-switcher"):
            with Container(id="tracker"):
                yield Static(id="tracker-header")
                yield Static(id="tracker-content")
                yield Static(id="tracker-footer")

            with Container(id="settings"):
                email = self.config.get("Login_Email", "")
                refresh_time = self.config.get("Refresh_Time", "00:00:00")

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

    def get_information(self):
        with open(self.bill_file, "r") as file:
            data = json.load(file)

        self.records = data["Records"]
        self.cost = data["Current_Cost"]
        self.usage = data["Current_Usage"]

    def on_mount(self) -> None:
        self.update_record_view()
        self._load_saved_password()

    @work(thread=True, exclusive=True)
    def _load_saved_password(self) -> None:
        loading_msg = self.query_one("#loading-message", Static)
        self.call_from_thread(loading_msg.update, "Loading password...")

        enc_password = self.config.get("Login_Password", "")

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
        password_input = self.query_one("#login-password", Input)

        if not password_input.has_focus:
            password_input.value = password

    def update_record_view(self) -> None:
        header = self.query_one("#tracker-header", Static)
        content = self.query_one("#tracker-content", Static)
        footer = self.query_one("#tracker-footer", Static)

        if self.record_count == 0:
            content.update("There are no records found for this billing period!")
            footer.update("Empty 0/0")
            return

        record_date, record_value = self.record_list[self.current_record_index]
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
            f"\t\t\tRecord {self.current_record_index + 1} of {self.record_count}\n\n\n"
            f"\t\t\tCurrent Data\nCost: ${self.cost}\t\t\t\t\tUsage: {self.usage}kWh"
        )

    def update_log_view(self):
        log_area = self.query_one("#log-area", Static)

        with open(self.log_file, "r") as file:
            lines = file.readlines()

        content = '\n'.join(lines)
        log_area.update(content)

    def action_next_record(self) -> None:
        if self.current_record_index < self.record_count - 1:
            self.current_record_index += 1
            self.update_record_view()

    def action_prev_record(self) -> None:
         if self.current_record_index > 0:
            self.current_record_index -= 1
            self.update_record_view()

    def action_toggle_settings(self) -> None:
        switcher = self.query_one("#menu-switcher")
        last_menu = switcher.current
        switcher.current = "settings" if switcher.current != "settings" else "tracker"
        self.menu = switcher.current

        if self.menu == "tracker":
            self.set_focus(None)
        else:
            self.query_one("#login-email", Input).focus()

    def action_toggle_logs(self) -> None:
        switcher = self.query_one("#menu-switcher")
        last_menu = switcher.current
        switcher.current = "logs" if switcher.current != "logs" else "tracker"
        self.menu = switcher.current

        if self.menu == "tracker":
            self.set_focus(None)
        else:
            self.query_one("#login-email", Input).focus()

        self.update_log_view()

    @work(thread=True, exclusive=True)
    def action_update_data(self) -> None:
        self.call_from_thread(self.notify, "Updating Hydro data in background...")
        try:
            obtain_data(PASS_CLIENT, CRYPTOGRAPH, LOCAL_HASH)
            clean_data()
        except Exception as e:
            log_to_file(f"Update error: {e}\n")
            self.call_from_thread(self.notify, "Update failed; check logs.", severity="error")
            return

        self.call_from_thread(self._reload_records)
        self.call_from_thread(self.notify, "Hydro records updated.")

    
    def _update_data(self):
        obtain_data(PASS_CLIENT, CRYPTOGRAPH, LOCAL_HASH)
        clean_data()

    def run_update_data(self):
        self._update_data()

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == "--update":
        obtain_data(PASS_CLIENT, CRYPTOGRAPH, LOCAL_HASH)
        clean_data()
        # sys.exit(0)

    TrackerApp(sys.argv[0]).run()
