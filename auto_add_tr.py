"""
Auto .tr() Adder
=================
This script:

Loads your translation JSON file (e.g., en.json).

Scans your Dart files for every key/value pair defined in the JSON.

Automatically appends .tr() to strings where it is currently missing.

Creates a backup of every file before applying any modifications.


Usage:
  python auto_add_tr.py (Default)
 python auto_add_tr.py assets/translations/en.json (Custom JSON path)


  IMPORTANT: This script modifies your source files directly.
Please ensure you commit your changes to Git or verify the backup folder before running it!
"""

import json
import os
import re
import shutil
import sys
from pathlib import Path
from datetime import datetime

# ──────────────────────────────────────────────────
# ⚙️  SETTINGS
# ──────────────────────────────────────────────────

JSON_FILE  = "needs_tr.json"   # ← apna JSON path yahan
LIB_ROOT   = "lib"                            # ← Flutter source folder
BACKUP_DIR = "_tr_backup"                     # ← backup folder name

# Dry run = True  →  sirf batayega, files modify NAHI karega
# Dry run = False →  actually .tr() laga dega
DRY_RUN = True
# DRY_RUN = False

# ──────────────────────────────────────────────────
# Helpers
# ──────────────────────────────────────────────────

def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def get_dart_files(root):
    files = list(Path(root).rglob("*.dart"))
    files = [f for f in files if ".dart_tool" not in str(f)
                               and "generated" not in str(f).lower()]
    return files

def backup_file(dart_file):
    """File ka backup banana before modify"""
    backup_path = Path(BACKUP_DIR) / dart_file
    backup_path.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(dart_file, backup_path)

def restore_all_backups():
    """Agar kuch galat ho jaye — sab restore karo"""
    if not Path(BACKUP_DIR).exists():
        print("Koi backup nahi mila.")
        return
    for backup_file in Path(BACKUP_DIR).rglob("*.dart"):
        rel = backup_file.relative_to(BACKUP_DIR)
        shutil.copy2(backup_file, rel)
        print(f"  Restored: {rel}")
    print("✅ Sab files restore ho gayi!")

# ──────────────────────────────────────────────────
# Core: ek string ko dart line mein replace karo
# ──────────────────────────────────────────────────

def add_tr_to_line(line, string_value):
    """
    Line mein string_value dhundo aur .tr() laga do.

    Cases handle kiye gaye:
      'Login'          →  'Login'.tr()
      "Login"          →  "Login".tr()
      'Login'.tr()     →  unchanged  (already has .tr())
      Text('Login')    →  Text('Login'.tr())
    """
    # Escape special regex characters in the string
    escaped = re.escape(string_value)

    # Pattern 1: single quotes — already has .tr()? skip
    already_single = re.search(
        r"'" + escaped + r"'\s*\.tr\(\)", line
    )
    # Pattern 2: double quotes — already has .tr()? skip
    already_double = re.search(
        r'"' + escaped + r'"\s*\.tr\(\)', line
    )

    if already_single or already_double:
        return line, False   # no change needed

    new_line = line

    # Replace single-quoted version
    new_line = re.sub(
        r"'" + escaped + r"'",
        lambda m: m.group(0) + ".tr()",
        new_line,
        count=1
    )

    # Replace double-quoted version (agar single nahi mili)
    if new_line == line:
        new_line = re.sub(
            r'"' + escaped + r'"',
            lambda m: m.group(0) + ".tr()",
            new_line,
            count=1
        )

    changed = new_line != line
    return new_line, changed

# ──────────────────────────────────────────────────
# Main logic
# ──────────────────────────────────────────────────

def process(json_path, dry_run):
    print("\n" + "="*56)
    print(f"  Auto .tr() Adder — {'DRY RUN (no changes)' if dry_run else '⚡ LIVE MODE'}")
    print("="*56)
    print(f"  JSON : {json_path}")
    print(f"  LIB  : {LIB_ROOT}\n")

    # JSON load karo
    data        = load_json(json_path)
    all_strings = list(data.keys())   # keys use hoti hain translation mein
    print(f"  {len(all_strings)} strings JSON mein hain.\n")

    dart_files = get_dart_files(LIB_ROOT)
    print(f"  {len(dart_files)} dart files scan ho rahi hain...\n")

    # Stats
    total_changes  = 0
    files_modified = []

    # Per-string report
    report = {}   # string → list of "file:line"

    for dart_file in dart_files:
        try:
            original_lines = dart_file.read_text(encoding="utf-8").splitlines(keepends=True)
        except Exception as e:
            print(f"  [SKIP] {dart_file}: {e}")
            continue

        new_lines      = list(original_lines)
        file_changed   = False

        for line_idx, line in enumerate(original_lines):
            stripped = line.strip()

            # Comments skip
            if stripped.startswith("//") or stripped.startswith("*"):
                continue
            # import/export lines skip
            if stripped.startswith("import ") or stripped.startswith("export "):
                continue

            for string_val in all_strings:
                # String is line mein hai?
                if string_val not in line:
                    continue

                new_line, changed = add_tr_to_line(line, string_val)

                if changed:
                    new_lines[line_idx] = new_line
                    line = new_line   # updated line agle strings ke liye
                    file_changed = True
                    total_changes += 1

                    loc = f"{dart_file}:{line_idx + 1}"
                    report.setdefault(string_val, []).append(loc)

        # File write karo (sirf agar kuch badla)
        if file_changed:
            files_modified.append(str(dart_file))
            if not dry_run:
                backup_file(dart_file)
                dart_file.write_text("".join(new_lines), encoding="utf-8")

    # ── Report ──
    print("="*56)
    print(f"  📊 Results:")
    print(f"     Total .tr() added : {total_changes}")
    print(f"     Files affected    : {len(files_modified)}")
    print()

    if report:
        print("  📋 Detail (string → kahan laga):\n")
        for string_val, locs in sorted(report.items()):
            print(f"    \"{string_val}\"")
            for loc in locs:
                print(f"      → {loc}")
        print()

    if files_modified:
        print("  📁 Modified files:")
        for f in files_modified:
            print(f"    {f}")
        print()

    if dry_run:
        print("  ℹ️  DRY RUN tha — koi file modify nahi hui.")
        print("  ✅ Agar sab theek laga toh script mein:")
        print("       DRY_RUN = False")
        print("     kar do aur dobara run karo!\n")
    else:
        print(f"  ✅ Done! Backup saved in: {BACKUP_DIR}/")
        print("  ⚠️  Agar kuch galat laga — restore karne ke liye:")
        print("       python auto_add_tr.py --restore\n")

    # Summary JSON save karo
    summary_path = "tr_added_report.json"
    with open(summary_path, "w", encoding="utf-8") as f:
        json.dump({
            "dry_run":        dry_run,
            "json_used":      json_path,
            "total_changes":  total_changes,
            "files_modified": files_modified,
            "detail":         {k: v for k, v in report.items()}
        }, f, ensure_ascii=False, indent=2)
    print(f"  💾 Report saved: {summary_path}\n")


# ──────────────────────────────────────────────────
# MAIN
# ──────────────────────────────────────────────────

if __name__ == "__main__":
    # Restore mode
    if len(sys.argv) > 1 and sys.argv[1] == "--restore":
        restore_all_backups()
        sys.exit(0)

    # Custom JSON path via argument
    json_path = sys.argv[1] if len(sys.argv) > 1 else JSON_FILE

    if not os.path.exists(json_path):
        print(f"\n❌ JSON file nahi mili: {json_path}")
        print("   JSON_FILE setting ya argument check karo.\n")
        sys.exit(1)

    process(json_path, DRY_RUN)
