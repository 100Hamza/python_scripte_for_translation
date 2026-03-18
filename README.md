**1) find_missing_translations.py**

This script helps Flutter developers manage translations across multiple language files.
It scans your entire Flutter project and produces clean, ready-to-use output files.

What it does:

1. Compares your base language file (en.json) with your target language file (it.json)
   and finds every key that is present in English but missing in Italian.

2. Scans all dart files in your lib folder and finds strings that have .tr() applied
   in the code but are not added to either JSON file yet.

3. Scans all dart files and finds hardcoded strings inside Text(), hintText, labelText,
   title, and similar widgets that do not have .tr() applied at all.

4. Builds a complete map of every string found in your codebase along with the exact
   dart file path where it appears. If the same string appears in multiple files,
   all paths are listed.

5. Detects strings that contain dynamic values like ${profileModel.price} or
   ${filters['status']} and automatically converts them to the correct namedArgs
   format used by easy_localization. It also generates ready-to-paste JSON snippets
   for both language files.

Output files produced:
  - missing_in_it.json            keys present in en.json but missing in it.json
  - missing_in_both.json          strings with .tr() in code but missing in both JSON files
  - needs_tr.json                 hardcoded strings that still need .tr() added
  - all_strings_with_paths.json   every string with its dart file path
  - interpolated_strings.json     dynamic strings with full conversion detail and dart usage
  - interpolated_en_snippet.json  ready to paste into en.json
  - interpolated_it_snippet.json  ready to paste into it.json after translating


  2) auto_add_tr.py

This script automatically adds .tr() to strings inside your Flutter dart files
based on the keys in any translation JSON file you provide.

What it does:

1. Takes your JSON translation file as input (en.json or any language file).

2. Scans all dart files inside your lib folder and checks every line for strings
   that match a key in your JSON file.

3. If a matching string is found without .tr(), the script adds .tr() to it automatically.
   If .tr() is already present, the line is left unchanged.

4. Skips import statements, export statements, and comment lines so nothing
   breaks in your project.

Safety features:

  Dry Run mode is enabled by default. The script will show you exactly what it plans
  to change before touching any file. You can review the full report and only switch
  to live mode when you are confident.

  Before modifying any file in live mode, the script creates a full backup of every
  dart file it touches inside a folder called _tr_backup. If anything goes wrong,
  you can run the script with --restore and every file will be returned to its
  original state instantly.

  A detailed report is saved to tr_added_report.json after every run showing which
  strings were updated and in which files.

Usage:
  python auto_add_tr.py               runs with default JSON path in dry run mode
  python auto_add_tr.py en.json       use a custom JSON file
  python auto_add_tr.py --restore     undo all changes and restore original files
