# FL Organise (`fl_organise.py`)

A zero-dependency Python CLI utility that sorts loose FL Studio (`.flp`) project files and matching audio exports (`.mp3`, `.wav`) into structured project folders—using a quarantine directory and non-destructive move rules so ambiguous files are never silently overwritten.

## Why I Built It

Music production folders accumulate ungrouped `.flp` files, bounces, and scratch recordings quickly. Manual cleanup is tedious and error-prone, so I wrote this script to automate folder creation, stem/key-aware export matching, and fallback date-based audio routing while keeping human review in the loop.

## Features

- **Interactive target verification:** Prompts for a directory path, confirms it exists, and asks for explicit `Y/N` confirmation before touching files.
- **Root-level project scaffolding:** Scans top-level `*.flp` files, creates a matching folder per project stem, and moves each project file safely.
- **Key-preserving name matching:** Normalizes punctuation for comparison while preserving `#` (so keys like `F#` are not collapsed into `F`), matching exact stems first before falling back to cleaned names.
- **Date-based audio fallback:** Attempts to pair remaining root `.mp3`/`.wav` files by comparing audio creation time (`st_ctime`) against project modification time (`st_mtime`), copying metadata with `shutil.copy2` into `<Project>/Audio/` before removing the root copy.
- **Safe moves & quarantine (`Manual-Review`):** Never overwrites existing files; collisions and ambiguous multi-project matches are routed to `Manual-Review` for inspection.

## Tech Stack

- **Language:** Python 3 (Standard Library only: `pathlib`, `shutil`, `string`, `datetime`)

## Usage

1. Clone or download the repository containing `fl_organise.py`.
2. Run the script from your terminal:

   ```bash
   python fl_organise.py
   ```

3. Enter the target FL Studio projects directory and confirm with `Y`.

### Resulting Folder Structure

```text
Projects/
├── Track Name/
│   ├── Track Name.flp
│   ├── Track Name.wav
│   └── Audio/
│       └── scratch_take.mp3
└── Manual-Review/
    └── ambiguous_bounce.mp3
```

## How It Works

| Stage | Function | Behavior |
| :--- | :--- | :--- |
| 1. Target check | `dir_finder()` | Validates directory existence and user confirmation. |
| 2. Inventory | `dir_scan()` | Prints root-level `.flp` filenames and total count. |
| 3. Folder setup | `mk_dir()` | Creates `<stem>/` folders and moves `.flp` files via `safe_move()`. |
| 4. Export routing | `file_move()` | Matches `.mp3`/`.wav` files to project folders (exact stem, then `clean_name()`); sends multi-matches to `Manual-Review`. |
| 5. Audio fallback | `copy_audio()` | Matches remaining audio by date to a single modified `.flp`, copies into `Audio/`, and deletes the root copy; otherwise quarantines. |

## Caveats & Limitations

- **No dry-run / preview mode:** Confirming `Y` after `dir_finder()` immediately treats the chosen path as the root directory and executes moves and deletions with no preview step. Test on a copy or back up important sessions first.
- **Platform timestamp behavior:** `copy_audio()` compares `st_ctime` against `st_mtime`, which behaves differently across Windows and Unix-like filesystems.
- **Execution model:** Top-level calls run immediately on execution without a `main()` / `if __name__ == "__main__":` guard.

## Future Improvements

- Add a dry-run preview (printing planned moves, copies, and quarantines before applying changes) plus `--dry-run` and `--path` CLI flags via `argparse`.
- Wrap execution in `if __name__ == "__main__":` and extract an OOP/config layer for easier unit testing.
- Log all moves and quarantine reasons to a timestamped JSON/CSV report.