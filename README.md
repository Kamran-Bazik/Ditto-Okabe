# Ditto-Okabe

An **unofficial**, unsigned portable build (64-bit Windows) of the clipboard manager
[Ditto](https://github.com/sabrogden/Ditto) by Scott Brogden and contributors. It is not made, checked or endorsed by them.

This repo holds only the recipe: a patch, tests and the workflow. The workflow fetches Ditto at commit
`a80fd3536bc407cac8cce43b5682022282ace983` (2026-09-30, version 3.25.146, newer than the last release 3.25.113) and stops if
the commit differs. Ditto is licensed under the GNU GPL v3; its source is that commit plus `okabe/patch.py` and `okabe/look.py`.

## What is different from upstream

- The leftover "check for updates" setting is off. Look for new versions yourself now and then.
- **Receiving clips from other computers is off by default in every mode.** Upstream turns it off only in portable mode.
- The network password is no longer written to the log.
- SQLite may load Ditto's own ICU extension and then nothing else.
- **Own name and icon colour**, so it can't be mistaken for the official program: the exe is `Ditto-Okabe.exe`, and its
  icon and tray icons are teal (#33D5CA) with dark quote marks. The yellow and red state dots and the themes are unchanged.
- zlib 1.4 is built from its official source (sha256 checked), instead of a prebuilt 1.2.11 package from 2017.

## Portable

The file `portable` beside `Ditto-Okabe.exe` keeps settings (`Ditto.Settings`) and history (`Ditto.db`) in the same folder.
Do not delete that file, and put the folder somewhere you can write to (not `Program Files`).
To update, copy the new files over the old ones; the zip holds neither `Ditto.db` nor `Ditto.Settings`.
Builds before `look1` had `Ditto.exe`; close it, copy the new files in, start `Ditto-Okabe.exe`, and delete the old exe.

## Good to know

- **The clipboard history is not encrypted.** Anyone who can read the folder can read everything you copied.
- Portable mode keeps the last 100 clips by default. Change it in Options > General.
- "Friends" sends clips to other computers. If you use it, set your own password first (the default, `LetMeIn`, is public)
  and stay on a network you trust.
- Every DLL in `Addins\` is loaded with full rights. Add only what you trust.

## Tests in every build

zlib's own test program; then Ditto is started, a text is copied, and the text must be in `Ditto.db` beside the exe, with
nothing in `%APPDATA%\Ditto` and no network port or connection open.
