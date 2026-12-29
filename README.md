# FL Organiser

A command-line tool that tidies a messy FL Studio folder. It puts each `.flp` in its own project folder, along with the `.wav` and `.mp3` exports that match its name.

You see the full plan before anything moves. If you say no, nothing changes.

> **Back up your folder first.** Moving audio can break other projects that use it as a sample. There is no undo. Ensure all your flps and audio files are in one folder before use

## Example

Before:

```
My Beats/
    Face!.flp
    Face!.wav
    Face!!!!.wav
    untitled.wav
```

After:

```
My Beats/
    Face!/
        Face!.flp
        Face!.wav
        Face!!!!.wav
    untitled.wav
```

## Requirements

- Python 3.9 or newer
- No other packages

## How to use it

1. Close FL Studio, so none of your files are in use.
2. Open a terminal in the folder that contains `fl_organise.py`.
3. Run:

   ```
   python fl_organise.py
   ```

4. Enter the path to your FL Studio folder, without quotes, and confirm it.
5. Check the plan, then type `y` to move the files. Any other answer cancels.

The plan looks like this:

```
Face!/
  Face!.flp
  Face!.wav
  Face!!!!.wav
Proceed with these moves? (Y/N)
```

## How it sorts

| File | What happens |
|---|---|
| `.flp` | Moves into a folder with the same name |
| Audio with the same name as a project | Moves into that project's folder |
| Audio that only differs by punctuation, such as `Face!!!!.wav` and `Face!.flp` | Moves into that project's folder |
| Audio that could belong to more than one project | Moves to `Manual-Review` |
| A file whose name is already taken in the project folder | Moves to `Manual-Review` |
| A file whose name is also taken in `Manual-Review` | Stays where it is |
| Audio that matches no project | Stays where it is |

- Files are never renamed or overwritten.
- `#` is not ignored, because `Pad F` and `Pad F#` are different keys.
- If one file can't be moved, the tool reports it and carries on with the rest.

## Limits

- It only sorts files directly inside the folder you choose, not files in subfolders.
- It only handles `.flp`, `.wav` and `.mp3`.
- It matches by name only. It doesn't check which samples a project uses.
- An existing folder only counts as a project if it has the same name as the `.flp` inside it.

## Planned

- Check each project for missing samples and write a note listing them.
