# Media Organizer Automation

A smart, safe, and automated Python script to organize chaotic media libraries. 
Created by **Mohammad**.

## 🚀 Overview

This tool scans a source directory (recursively), identifies video files, and sorts them into a clean hierarchy:
- **Movies** go to `Destination/Movies/`
- **TV Series** go to `Destination/TV Series/{Series Name}/Season {XX}/`

It uses advanced Regex pattern matching to distinguish between movies and shows, and includes safety protocols to prevent damaging game libraries or moving gameplay recordings.

## ✨ Features

- **Recursive Scanning:** Deep scans all subfolders in the source directory.
- **Smart Detection:** Identifies `S01E01` and `1x01` naming conventions.
- **GameGuard Protocol:** Automatically ignores game installation folders (Steam, Epic, Riot, etc.) and system directories.
- **Gameplay Filter:** Distinguishes between actual movies and screen recordings (ShadowPlay, OBS, DVR) to prevent clutter.
- **Size Filtering:** Ignores small files (default < 150MB) to skip trailers and intros.
- **Duplicate Protection:** Prevents overwriting existing files.

## 🛠️ Requirements

- Python 3.x
- No external libraries required (uses `os`, `shutil`, `re`, `tkinter`).

## 💻 Usage

1. Run the script:
   ```bash
   python main.py