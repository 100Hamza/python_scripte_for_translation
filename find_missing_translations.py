"""
Flutter Translation Checker — v2
=================================
3 output files will generate

in  my case i'm translating from en to it

  1. missing_in_it.json      — some thing found in en.json but missing in the it.json
  2. missing_in_both.json    — foud .tr() with string but not found in both of the .json files
  3. needs_tr.json           — Strings found in the dart but without having .tr() with them

Usage:
  python find_missing_translations.py
"""

import json, os, re
from pathlib import Path

# ──────────────────────────────────────────────────
# ⚙️  SETTINGS — Just need to set the below 3 lines accordinly
# ──────────────────────────────────────────────────

EN_JSON   = "assets/translation/en.json"   # English (base)
IT_JSON   = "assets/translation/it.json"   # Italian (target)
LIB_ROOT  = "lib"                     # Flutter source folder

# ──────────────────────────────────────────────────
# Helpers
# ──────────────────────────────────────────────────

def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def save_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"  💾  Saved: {path}  ({len(data)} keys)")

def get_dart_files(root):
    files = list(Path(root).rglob("*.dart"))
    files = [f for f in files if ".dart_tool" not in str(f)
                               and "generated" not in str(f).lower()]
    return files

# ──────────────────────────────────────────────────
# Regex patterns
# ──────────────────────────────────────────────────

# 'Login'.tr()  or  "Login".tr()
# Single and double quotes are separated for the sack of the accuracy
TR_SINGLE = re.compile(r"'([^']+)'\s*\.tr\(\)")
TR_DOUBLE = re.compile(r'"([^"]+)"\s*\.tr\(\)')

# Hardcoded UI strings without .tr()
HARDCODED_PATTERNS = [
    re.compile(r"Text\(\s*'([^']{2,})'"),
    re.compile(r'Text\(\s*"([^"]{2,})"'),
    re.compile(r"hintText:\s*'([^']{2,})'"),
    re.compile(r'hintText:\s*"([^"]{2,})"'),
    re.compile(r"labelText:\s*'([^']{2,})'"),
    re.compile(r'labelText:\s*"([^"]{2,})"'),
    re.compile(r"label:\s*'([^']{2,})'"),
    re.compile(r'label:\s*"([^"]{2,})"'),
    re.compile(r"title:\s*'([^']{2,})'"),
    re.compile(r'title:\s*"([^"]{2,})"'),
    re.compile(r"tooltip:\s*'([^']{2,})'"),
    re.compile(r'tooltip:\s*"([^"]{2,})"'),
    re.compile(r"helper[Tt]ext:\s*'([^']{2,})'"),
    re.compile(r'helper[Tt]ext:\s*"([^"]{2,})"'),
    re.compile(r"errorText:\s*'([^']{2,})'"),
    re.compile(r'errorText:\s*"([^"]{2,})"'),
    re.compile(r"SnackBar\(.*?content:\s*Text\(\s*'([^']{2,})'"),
    re.compile(r'SnackBar\(.*?content:\s*Text\(\s*"([^"]{2,})"'),
]

IGNORE_PREFIXES = ("#", "http", "/", "assets/", "fonts/", "lib/", "packages/")
IGNORE_EXACT    = {"", " ", ".", ",", ":", "-", "_", "null", "true", "false"}

def should_ignore(s):
    s = s.strip()
    if s in IGNORE_EXACT:
        return True
    if len(s) < 2:
        return True
    if any(s.startswith(p) for p in IGNORE_PREFIXES):
        return True
    # Pure snake_case or camelCase identifiers ignore
    if re.fullmatch(r'[a-z][a-zA-Z0-9_]*', s):
        return True
    # just digits/symbols
    if re.fullmatch(r'[\d\s\W]+', s):
        return True
    return False


# ──────────────────────────────────────────────────
# PART 1 — what's missing in it.json
# ──────────────────────────────────────────────────

def find_missing_in_it():
    print("\n" + "="*52)
    print("  PART 1: en.json vs it.json")
    print("="*52)

    en = load_json(EN_JSON)
    it = load_json(IT_JSON)

    missing = {k: k for k in en if k not in it}

    print(f"  en.json : {len(en)} keys")
    print(f"  it.json : {len(it)} keys")
    print(f"  Missing in it.json: {len(missing)}")

    if missing:
        save_json("missing_in_it.json", missing)
        print("  →these needs to be translated and add it in the  it.json\n")
    else:
        print("  ✅ it.json is complete!\n")

    return set(en.keys()), set(it.keys())


# ──────────────────────────────────────────────────
# PART 2 — .tr() wali strings jo DONO JSON mein nahi
# ──────────────────────────────────────────────────

def find_missing_in_both_jsons(en_keys, it_keys):
    print("="*52)
    print("  PART 2: .tr() Strings that are missing in both files")
    print("="*52)

    dart_files = get_dart_files(LIB_ROOT)
    print(f"  Scanning {len(dart_files)} dart files...")

    found = {}   # key -> list of "file:line"

    for dart_file in dart_files:
        try:
            lines = dart_file.read_text(encoding="utf-8").splitlines()
        except Exception:
            continue

        for line_no, line in enumerate(lines, start=1):
            for pattern in [TR_SINGLE, TR_DOUBLE]:
                for m in pattern.finditer(line):
                    key = m.group(1).strip()
                    if should_ignore(key):
                        continue
                    loc = f"{dart_file}:{line_no}"
                    found.setdefault(key, []).append(loc)

    missing_both = {k: k for k in found if k not in en_keys and k not in it_keys}

    print(f"  .tr() strings found in code : {len(found)}")
    print(f"  Missing in BOTH JSONs       : {len(missing_both)}")

    if missing_both:
        save_json("missing_in_both.json", missing_both)
        print("\n  Locations:")
        for key, locs in sorted(missing_both.items()):
            print(f"    \"{key}\"")
            for loc in locs[:2]:
                print(f"      → {loc}")
        print()
    else:
        print("  ✅ all .tr() strings in the JSON!\n")

    return found


# ──────────────────────────────────────────────────
# PART 3 — Hardcoded strings without .tr() in the dart files
# ──────────────────────────────────────────────────

def find_needs_tr(tr_keys_in_code):
    print("="*52)
    print("  PART 3: Hardcoded without — .tr()")
    print("="*52)

    dart_files = get_dart_files(LIB_ROOT)
    needs_tr   = {}

    for dart_file in dart_files:
        try:
            lines = dart_file.read_text(encoding="utf-8").splitlines()
        except Exception:
            continue

        for line_no, line in enumerate(lines, start=1):
            if ".tr()" in line:
                continue
            stripped = line.strip()
            if stripped.startswith("//") or stripped.startswith("*"):
                continue

            for pattern in HARDCODED_PATTERNS:
                for m in pattern.finditer(line):
                    text = m.group(1).strip()
                    if should_ignore(text):
                        continue
                    if text in tr_keys_in_code:
                        continue
                    loc = f"{dart_file}:{line_no}"
                    needs_tr.setdefault(text, []).append(loc)

    print(f"  Strings without .tr(): {len(needs_tr)}")

    if needs_tr:
        clean = {k: k for k in sorted(needs_tr)}
        save_json("needs_tr.json", clean)
        print("\n  Locations:")
        for text, locs in sorted(needs_tr.items()):
            print(f"    \"{text}\"")
            for loc in locs[:2]:
                print(f"      → {loc}")
        print()
        print("  → Goto to the dart files and add .tr() and then add it in the both files\n")
    else:
        print("All String have .tr() \n")


# ──────────────────────────────────────────────────
# PART 4 — Every String and their dart file path
# ──────────────────────────────────────────────────

def build_all_strings_map():
    """
    Saari strings (with .tr() AND hardcoded) collect karo.
    Ek string ek file mein ho to:  "paths": "lib/screens/login.dart"
    Ek string kai files mein ho to: "paths": ["lib/a.dart", "lib/b.dart"]

    Output format:
    {
      "Login": {
        "paths": "lib/screens/login_screen.dart",
        "type": "tr()"
      },
      "Welcome": {
        "paths": ["lib/screens/home.dart", "lib/widgets/header.dart"],
        "type": "hardcoded"
      }
    }
    """
    print("="*52)
    print("  PART 4: Har String aur Uska File Path")
    print("="*52)

    dart_files = get_dart_files(LIB_ROOT)
    all_map    = {}   # string -> { paths: set, type: str }

    for dart_file in dart_files:
        try:
            lines = dart_file.read_text(encoding="utf-8").splitlines()
        except Exception:
            continue

        rel_path = str(dart_file)

        for line_no, line in enumerate(lines, start=1):
            stripped = line.strip()
            if stripped.startswith("//") or stripped.startswith("*"):
                continue

            # .tr() wali strings
            if ".tr()" in line:
                for pattern in [TR_SINGLE, TR_DOUBLE]:
                    for m in pattern.finditer(line):
                        key = m.group(1).strip()
                        if should_ignore(key):
                            continue
                        if key not in all_map:
                            all_map[key] = {"paths": set(), "type": "tr()"}
                        all_map[key]["paths"].add(rel_path)

            # Hardcoded strings (no .tr())
            else:
                for pattern in HARDCODED_PATTERNS:
                    for m in pattern.finditer(line):
                        text = m.group(1).strip()
                        if should_ignore(text):
                            continue
                        if text not in all_map:
                            all_map[text] = {"paths": set(), "type": "hardcoded"}
                        all_map[text]["paths"].add(rel_path)

    # Sets ko sorted lists mein convert karo
    output = {}
    for key in sorted(all_map.keys()):
        entry = all_map[key]
        paths = sorted(entry["paths"])
        output[key] = {
            # ek file ho to string, multiple ho to list
            "paths": paths[0] if len(paths) == 1 else paths,
            "type":  entry["type"]
        }

    print(f"  Total unique strings found: {len(output)}")
    save_json("all_strings_with_paths.json", output)
    print()


# ──────────────────────────────────────────────────
# MAIN
# ──────────────────────────────────────────────────

if __name__ == "__main__":
    print("\n🔍  Flutter Translation Checker v2")
    print(f"    EN : {EN_JSON}")
    print(f"    IT : {IT_JSON}")
    print(f"    LIB: {LIB_ROOT}\n")

    en_keys, it_keys = find_missing_in_it()
    tr_found          = find_missing_in_both_jsons(en_keys, it_keys)
    find_needs_tr(tr_found)
    build_all_strings_map()

    print("="*52)
    print("  ✅  Done! Check these output files:")
    print("      📄 missing_in_it.json          — add it in the it.json(translated)")
    print("      📄 missing_in_both.json        —add it in both files (translated)")
    print("      📄 needs_tr.json               — add .tr() in the dart then add it in the json")
    print("      📄 all_strings_with_paths.json — every string + their dart file path")
    print("="*52 + "\n")
