# Folder Generator

Creates random folders and files with made-up names such as `x_double_Syncstack`
or `temp_Syncdraft_v3_final`, filled with nonsense text.

## Install
Run `Ordnergenerator-Setup-1.1.0.exe` and follow the steps.
Python is **not** required. Uninstall via *Settings → Apps*.

## Use
- Open **Folder Generator** from the Start menu (or the desktop icon).
  Choose a target folder, a base word (e.g. `Sync`), the number of folders and the depth,
  then click "Create folders".
- **Language:** English by default. Switch to German (Deutsch) with the
  *Language* menu at the bottom right; the choice is remembered.
- Without a window: `Ordnergenerator.exe "C:\path\to\target" --word Sync --folders 6 --depth 5 --lang en`
  (`--seed 42` produces the same result every time).

## Safety
- Only **creates new** items; never overwrites or deletes anything.
  If a name already exists, `(2)`, `(3)` … is appended.
