"""
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
           Programmer: Aaron "A.J." Cassell.
              Program Name: Hydro-Tracker.
  Description: A useful tool for viewing electricity usage
               within a Hydro Ottawa account.
                     File: utils.py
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


import sys
import os
from pathlib import Path


LOG_FILE = Path("~/.hydro/program.log").expanduser()


def clear():
    os.system("clear" if sys.platform != "nt" else "cls")


def wait():
    input("Press ENTER to continue...")


def log_to_file(message):
    if isinstance(message, str):
        with open(LOG_FILE, "a") as file:
            file.write(message)

