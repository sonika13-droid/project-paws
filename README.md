# Project Paws 🐾

Project Paws is a premium, highly interactive virtual desktop pet application built in Python using PyQt6. It sits directly on top of your windows (translucent, frameless, and click-through on transparent areas) and patrols your screen, responds to interactions, and decays stats in real time.

## Features

- 🌟 **Dynamic Vector Procedural Animation**: Rendered at 60FPS using PyQt6 `QPainter`. Your pet breathes, blinks, waddles, and wags its tail fluidly.
- 👀 **Eye Cursor-Tracking**: The pet's eyes track your mouse cursor in real time as you work.
- 🪐 **Skins**: Switch between **Luna the Cat**, **Rocky the Dog**, and **Bubbles the Slime** on the fly.
- 📉 **Stats Decay & Care**: Manages Hunger (Fullness), Energy, Happiness, and Affection. Stats decay over time, and you must care for your pet by feeding, playing, or petting. Includes **Offline Decay Calculations** (so stats decay reasonably when the app is closed!).
- 🌌 **Glassmorphic HUD Dashboard**: A sleek, dark translucent HUD panel displaying your pet's statistics with custom animated progress bars.
- ⚙️ **Custom Settings**: Rename your pet, select skins, toggle sleep mode, and change size scaling (Small, Medium, Large) from the UI.
- 🪐 **Interactive Physics**: Drag and drop your pet anywhere. Releasing it in mid-air activates gravity, causing it to fall with a satisfying bounce onto your taskbar.
- 🍪 **In-Game Feeding**: Choose "Feed" and watch a cookie fall from the top of the pet's window. The pet runs to catch and eat it!
- 🔔 **System Tray Integration**: Run in the background via a custom-drawn Paw system tray icon with a right-click menu.

---

## Directory Structure

```text
Project Paws
│
├── pet/
│   ├── core/
│   │   ├── pet.py        # Central coordination & loop logic
│   │   ├── brain.py      # AI Behavior state machine
│   │   ├── stats.py      # Stats tracking (Hunger, Energy, Happiness, Affection)
│   │   ├── save.py       # Persistence utilities
│   │   └── animation.py  # Procedural vector drawing engine
│   │
│   ├── ui/
│   │   ├── desktop.py    # Translucent GUI window & physics
│   │   ├── bubble.py     # Floating speech bubble alerts
│   │   └── menu.py       # Context menus & Stats Dashboard HUD
│   │
│   ├── data/
│   │   └── save.json     # Persisted pet stats and settings
│   │
│   └── main.py           # Application Entry Point & Tray Icon
│
├── requirements.txt      # PyPI dependencies
└── README.md             # This document
```

---

## Setup & Running

### 1. Installation
Install the required dependencies using the launcher:
```bash
pip install -r requirements.txt
```

### 2. Launching the App
Run the app using the python launcher:
```bash
python pet/main.py
```
*(If `python` is not found, try `py pet/main.py`)*.

---

## Controls & Interactivity

- **Left-Click & Drag**: Pick up your pet and throw/drag it. Let go to drop it onto your taskbar!
- **Hover Mouse**: Moving your mouse cursor close to the pet will trigger it to look at your cursor.
- **Right-Click**: Opens the interaction context menu:
  - **Feed Cookie 🍪**: Spawns a cookie that falls from the top of the pet's window for it to eat.
  - **Play Laser Tag 🔦**: Plays a chasing game that increases pet happiness.
  - **Put to Sleep / Wake Up 🌙**: Manually toggles sleep. While sleeping, energy recharges, but the pet won't patrol.
  - **Stats Dashboard 📊**: Toggles the translucent glass HUD.
  - **Settings ⚙️**: Rename your pet, select skins (Cat, Dog, Slime), or scale its size.
- **System Tray Icon**: Right-clicking the paw icon in your system tray allows you to Summon the pet back if it goes off-screen, open settings/stats, or exit the application.
