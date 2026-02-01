import os
import shutil
import re
from tkinter import Tk, filedialog

"""
Media Organizer Automation Tool
--------------------------------------------------
Author: Mohammad
Version: 1.2.0 (Stable)
Description: 
    A robust automation script to organize media files into 'Movies' and 'TV Series' directories.
    Features intelligent filtering to ignore gameplay recordings, system files, and game installation directories.
"""

# --- Configuration & Safety Protocols ---

# Minimum file size to process (in MB).
# Prevents moving trailers, sample files, or small system clips.
MIN_SIZE_MB = 150

# Supported video extensions
VIDEO_EXTENSIONS = ('.mkv', '.mp4', '.avi', '.mov', '.wmv', '.flv')

# Directory Blacklist (Case Insensitive)
# The script will completely skip these directories to protect game files and system folders.
BLACKLIST_DIRS = [
    'steam', 'common', 'program files', 'windows', 'appdata',
    'game', 'games', 'riot games', 'epic games', 'ubisoft',
    'install', 'setup', 'bin', 'obj', 'lib', 'venv', '.git',
    'node_modules', 'android'
]


def select_directory(title):
    """Opens a GUI dialog to select a folder."""
    root = Tk()
    root.withdraw()
    root.attributes('-topmost', True)
    path = filedialog.askdirectory(title=title)
    root.destroy()
    return path


def is_safe_path(path):
    """Checks if the directory path contains blacklisted keywords."""
    path_lower = path.lower()
    for bad_word in BLACKLIST_DIRS:
        if bad_word in path_lower:
            return False
    return True


def get_file_size_mb(file_path):
    """Returns file size in Megabytes."""
    return os.path.getsize(file_path) / (1024 * 1024)


def is_gameplay_or_recording(filename):
    """
    Detects if a file is a screen recording, gameplay footage, or render output
    based on common naming patterns (e.g., dates, timestamps, DVR).
    """
    patterns = [
        r"\d{4}[.-]\d{2}[.-]\d{2}",  # Date format (YYYY.MM.DD)
        r"\d{2}[.-]\d{2}[.-]\d{2}[.-]\d{2}",  # Timestamp format
        r"DVR",  # Digital Video Recorder tags
        r"Replay",  # Instant Replay files
        r"ShadowPlay",  # Nvidia ShadowPlay
        r"^output_",  # Render outputs
        r"Recording",  # Generic recording
        r"Desktop",  # Desktop captures
        r"Clip",  # Short clips
    ]

    for pattern in patterns:
        if re.search(pattern, filename, re.IGNORECASE):
            return True
    return False


def organize_media():
    print("--- Media Organizer Automation (v1.2) ---")
    print("Initializing safety protocols...")

    source_dir = select_directory("Select Source Directory (Messy Folder)")
    if not source_dir:
        print("Operation cancelled: No source directory selected.")
        return

    base_target = select_directory("Select Destination Directory (Archive Root)")
    if not base_target:
        print("Operation cancelled: No destination directory selected.")
        return

    movies_dir = os.path.join(base_target, "Movies")
    series_dir = os.path.join(base_target, "TV Series")

    os.makedirs(movies_dir, exist_ok=True)
    os.makedirs(series_dir, exist_ok=True)

    # Regex to detect Series Name, Season, and Episode (Supports S01E01 and 1x01 formats)
    series_pattern = re.compile(r"(.*)[sS](\d+)[eE](\d+)|(.*)(\d+)x(\d+)")

    stats = {
        "moved": 0,
        "skipped_size": 0,
        "skipped_unsafe": 0,
        "skipped_gameplay": 0,
        "errors": 0
    }

    print(f"\nScanning: {source_dir} ...")

    # Recursive scan (os.walk)
    for root, dirs, files in os.walk(source_dir):

        # 1. Path Safety Check
        if not is_safe_path(root):
            # Clear subdirectories list to prevent recursion into unsafe folders
            dirs[:] = []
            stats["skipped_unsafe"] += 1
            continue

        for filename in files:
            # 2. Extension Check
            if not filename.lower().endswith(VIDEO_EXTENSIONS):
                continue

            file_path = os.path.join(root, filename)

            # 3. File Size Check
            try:
                if get_file_size_mb(file_path) < MIN_SIZE_MB:
                    stats["skipped_size"] += 1
                    continue
            except OSError:
                stats["errors"] += 1
                continue

                # 4. Content Logic
            match = series_pattern.search(filename)

            try:
                if match:
                    # --- IS SERIES ---
                    if match.group(1):
                        series_name = match.group(1).replace('.', ' ').replace('_', ' ').strip().title()
                        season_num = match.group(2).zfill(2)
                    else:
                        series_name = match.group(4).replace('.', ' ').replace('_', ' ').strip().title()
                        season_num = match.group(5).zfill(2)

                    target_folder = os.path.join(series_dir, series_name, f"Season {season_num}")
                    os.makedirs(target_folder, exist_ok=True)

                    target_path = os.path.join(target_folder, filename)

                    if not os.path.exists(target_path):
                        shutil.move(file_path, target_path)
                        print(f"✅ [SERIES] {series_name} S{season_num} -> {filename}")
                        stats["moved"] += 1
                    else:
                        print(f"⚠️ [DUPLICATE] Skipped: {filename}")

                else:
                    # --- IS MOVIE ---

                    # 5. Gameplay/Recording Protection
                    if is_gameplay_or_recording(filename):
                        print(f"🎮 [GAMEPLAY] Skipped: {filename}")
                        stats["skipped_gameplay"] += 1
                        continue

                    target_path = os.path.join(movies_dir, filename)
                    if not os.path.exists(target_path):
                        shutil.move(file_path, target_path)
                        print(f"🎬 [MOVIE] {filename}")
                        stats["moved"] += 1
                    else:
                        print(f"⚠️ [DUPLICATE] Skipped: {filename}")

            except Exception as e:
                print(f"❌ Error processing {filename}: {e}")
                stats["errors"] += 1

    print(f"\n" + "=" * 40)
    print(f"   COMPLETED")
    print(f"=" * 40)
    print(f"✅ Files Organized:       {stats['moved']}")
    print(f"🎮 Gameplay Ignored:      {stats['skipped_gameplay']}")
    print(f"🐜 Small Files Ignored:   {stats['skipped_size']}")
    print(f"⛔ Unsafe Dirs Skipped:   {stats['skipped_unsafe']}")
    print(f"❌ Errors:                {stats['errors']}")
    print(f"=" * 40)
    input("\nPress Enter to exit...")


if __name__ == "__main__":
    organize_media()