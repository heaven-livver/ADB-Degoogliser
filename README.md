<p align="center">
  <img src="logo.png" alt="Android Degoogliser Logo" width="128" />
</p>

<h1 align="center">Android Degoogliser</h1>

<p align="center">
  Modern, 80bee-inspired ADB desktop GUI for managing, removing, and restoring Google services on Android (user 0).
</p>

---

## Features

* **Risk-Based Package Tiers:** Filter and select packages across **Safe**, **Caution**, and **Critical** categories.
* **Graduated Selection:** Quick buttons for `Safe`, `Safe + Caution`, and `Safe + Caution + Critical`, plus search and segment filtering.
* **Batch ADB Operations:** Uninstall (`pm uninstall --user 0`) and restore (`cmd package install-existing --user 0`) with progress tracking.
* **Live Device Status & Console:** Background ADB device detection, toggleable console log, and clear output.
* **Custom Branding:** Uses `logo.png` for the window/taskbar icon (with temporary `.ico` generation on Windows when Pillow is installed) and top header bar.

## Requirements

* Python 3.10+
* Android Debug Bridge (`adb.exe` on Windows / `adb` on Linux/macOS) installed and added to `PATH`
* Python packages:

```text
customtkinter>=5.2.0
Pillow>=10.0.0
