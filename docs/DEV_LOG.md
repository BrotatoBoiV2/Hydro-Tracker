# Hydro Tracker; Developer Logs

**NOTE:** All time is in ***UTC***!

---

## Developers Log

### 2026/10/05

* 16:00
    - Starting to plan out the dual-software program.

* 20:33
    - The architecture was finished (somewhat) and now the
      daemon create fragment is finished.
    - Will begin creating the textual interface for the
      control panel in the hydro daemon.

---

### 2025/10/06

* 07:00
    - A simple template for the daemons application
      interface was created.
    - Stepping away for sleep.

* 17:55
    - Continuing to create the daemon app.

* 06:25
    - The whole day was blown off after having a template
      for a switching menu feature.
    - Updated `.gitignore`, made `fragments/get_data.py` run
      in "headless" mode, and broke the menu switcher trying
      to make the settings menu.

---

### 2026/10/07

* 20:40
    - Finished the base template for the settings page.
    - Next, I need to make the save button save to the
      config file. Also, I want to have the config info
      that is already set preset into the fields.

---

### 2026/10/08

* 18:37
    - Finished having the settings save, as well as
      created a custom secure password cryptographic
      module.
    - Next, I need to have the existing values get
      filled in on the settings page.

* 20:33
    - Existing values get prefilled in the settings.
    - Daemon screen now displays the status and buttons
      to control it.
    - A log screen has been added to the menus.

### 2026/10/09

* 06:20
    - Got the daemon creator working, might need to
      make it call a seperate binary to obtain data.
    - Secure Password binary is only functional on
      this machine. Testing delayed.

* 15:20
    - Trying to figure out how to have the secure pass
      binary secret and unaccessible to anyone but the
      script.

---

### 2026/10/14

* 20:00
    - Trying to get the client to send and receive data from
      the server without causing a timeout.

---

### 2026/10/16

* 16:35
    - Fixed the connection transaction and can simply
      encrypt and decrypt with a custom hash and nonce.

---

### 2026/10/19

* 14:40
    - Finishing up the Secure Password module to allow a
      simple compilation and usage of the program.

---

### 2026/10/24

* 04:00
    - Verified and fixed the server. now the client needs to
      be rewritten for the Hydro Tracker.

---

### 2026/10/28

* 04:55
    - Commented on the server section of the secure password
      module.
    - I need to stress test the API to ensure invalid
      requests do not go through.
    - Also need to rewrite the client into its own section
      for the hydro tracker module.

* 06:50
    - Rewrote the client for the hydro tracker module.
    - Next, I need to add commentation to the client section.

* 17:55
    - Finished adding comments to the password client file.

---

### 2026/10/30

* 15:45
    - Changed hash creation to a more stable value.

---

### 2026/11/09

* 09:10
    - Testing has gone underway, now rate-limiting is being
      introduced and ironed out.

* 09:50
    - The rate-limiting and expiry are now functional.
    - Nonce flooding is an average of: 7/15 on a 3-run
      average. (Could be made better but good for now)

---

### 2026/11/11

* 06:35
    - Beginning to write all of the pieces together.

* 07:12
    - Hydro usage app has been written, now I will have a
      hotkey to swap to the daemon panel.

---

### 2026/11/27

* 07:10
    - Took a day to rewrite the entire architecture as well
      as included a live usage updating functionality.
    - Need to clean the warnings and make updating more
      responsive and have it display progress.

---

### 2026/12/04

* 15:55
    - Included the service daemon creator with the timer.

---

### 2026/12/11

* 02:00
    - Made the installer automatically handle the virtual
      environment and implemented a automatic address saver
      and obtainer within the secure pass API.

---

### 2026/12/16

* 06:05
    - Had API calls shifted to background threads to visually
      speed up the program, and allow to use it while data
      processes.

* 15:44
    - Added a basic menu to the secure password API server
      program.

* 16:07
    - Added the API address in the settings of the Hydro
      Tracker app.
    
---

### 2026/12/19

* 19:00
    - Begining to layout the rewrite to make the codebase
      easier to maintain.

* 20:00
    - Created a separate `.css` file for containing the
      styling code.
    - Seprarated a good portion of the backend code from
      the frontend parts. There still needs to be a good
      amount of work done, but it is a great start!

---

### 2026/12/21

* 18:35
    - File stamped the source files.

---

## Notes

* Securepass server always needs to be running.
* Need to have Tor processes shut down gracefully so there
  are no zombie children causing issues with connections.
* Add messages for notifying background processes.
* I need A LOT of error handling and edge-case checking...

## TO-DO
**[!!!]** Update the README file.

***SecurePass API***
**[!]** Make the menu look better. (Maybe textual)

***Hydro Tracker***
**[!!!!!!]** Verify if the address saves to the file.
**[!!!]** Make the log section more user friendly. (+Scrollable)
**[!!!]** Refactor the code.
**[!!!]** Comment and review/clean code.
