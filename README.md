# Flutter Translation Helper

Two Python scripts that help Flutter developers manage translations across multiple language files — find what is missing, fix what is broken, and automate the rest.

---

## Requirements

- Python 3.7 or above
- Flutter project using `easy_localization` with JSON translation files

---

## 1) find_missing_translations.py

This script scans your entire Flutter project and tells you exactly what is missing, what is hardcoded, and what still needs `.tr()` — all in one run.

### Setup

Place the script in your Flutter project root — the same folder where `pubspec.yaml` is located.

```
my_flutter_app/
├── pubspec.yaml
├── find_missing_translations.py   ← place here
├── lib/
│   └── ...
└── assets/
    └── translations/
        ├── en.json
        └── it.json
```

Open the script and update these three lines at the top to match your project:

```python
EN_JSON   = "assets/translations/en.json"   # your English (base) JSON
IT_JSON   = "assets/translations/it.json"   # your target language JSON
LIB_ROOT  = "lib"                            # your Flutter source folder
```

### Usage

```bash
cd my_flutter_app
python find_missing_translations.py
```

### What it does

1. Compares your base language file (en.json) with your target language file (it.json) and finds every key that is present in English but missing in Italian.

2. Scans all dart files in your lib folder and finds strings that have `.tr()` applied in the code but are not added to either JSON file yet.

3. Scans all dart files and finds hardcoded strings inside `Text()`, `hintText`, `labelText`, `title`, and similar widgets that do not have `.tr()` applied at all.

4. Builds a complete map of every string found in your codebase along with the exact dart file path where it appears. If the same string appears in multiple files, all paths are listed.



### Output files

After running, these files will appear in your project root:

| File | What it contains |
|------|-----------------|
| `missing_in_it.json` | Keys present in en.json but missing in it.json — translate and paste into it.json |
| `missing_in_both.json` | Strings with `.tr()` in code but missing in both JSON files — add to both |
| `needs_tr.json` | Hardcoded strings that still need `.tr()` added in dart code |
| `all_strings_with_paths.json` | Every string found with its exact dart file path |


---

## 2) auto_add_tr.py

This script automatically adds `.tr()` to matching strings inside your Flutter dart files based on the keys in any translation JSON file you provide.

### Setup

Place the script in your Flutter project root — same folder as `pubspec.yaml`.

```
my_flutter_app/
├── pubspec.yaml
├── auto_add_tr.py   ← place here
├── lib/
│   └── ...
└── assets/
    └── translations/
        └── en.json
```

Open the script and update these lines at the top:

```python
JSON_FILE  = "assets/translations/en.json"   # JSON file to use as reference
LIB_ROOT   = "lib"                            # Flutter source folder
DRY_RUN    = True                             # True = preview only, False = apply changes
```

### Usage

```bash
# Preview what will change — no files are touched
python auto_add_tr.py

# Use a different JSON file
python auto_add_tr.py assets/translations/en.json

# Undo all changes and restore original files
python auto_add_tr.py --restore
```

### What it does

1. Takes your JSON translation file as input (en.json or any language file).
2. Scans all dart files inside your lib folder and checks every line for strings that match a key in your JSON file.
3. If a matching string is found without `.tr()`, the script adds `.tr()` to it automatically. If `.tr()` is already present, the line is left unchanged.
4. Skips import statements, export statements, and comment lines so nothing breaks in your project.

### DRY_RUN mode — always start here

By default `DRY_RUN = True` is set in the script. In this mode the script will scan everything and print a full report of exactly what it plans to change — but it will **not touch any file**.

Once you have reviewed the report and are confident, open the script and change:

```python
DRY_RUN = False
```

Then run again. The script will apply all changes for real.

### Safety features

**Automatic backup** — Before modifying any file, the script saves a full copy of every dart file it touches inside a folder called `_tr_backup`. Your originals are always safe.

**One-command restore** — If anything looks wrong after running in live mode, simply run:

```bash
python auto_add_tr.py --restore
```

Every modified file will be returned to its original state instantly.

**Detailed report** — A file called `tr_added_report.json` is saved after every run. It shows which strings were updated, in which files, and on which lines.

---

## Disclaimer

These scripts are not 100% accurate. Regex-based scanning has its limits and edge cases will exist in every codebase. Based on real usage, they will handle roughly 70% of the manual translation work for you. The remaining cases can be reviewed and fixed manually. The scripts are built to be simple and easy to extend — feel free to fork and improve them to fit your own project.
