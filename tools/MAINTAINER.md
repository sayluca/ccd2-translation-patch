# Maintainer and contributor guide

[中文版](维护说明.md)

This folder contains the toolchain used to build and maintain the patches. It is not needed by players, who only use the `.pak` files and the browser editor. It is used to keep the patches in sync with game updates and to add new languages.

## Repository layout

```
zh-Hans/   Chinese patch (base .pak with fonts, browser editor, CSV)
es/        Spanish patch (base .pak, browser editor, CSV)
tools/     this toolchain
```

## Prerequisites

- Python 3.8 or later. The `fonttools` package is required only for CJK font work (`pip install fonttools`).
- repak (https://github.com/trumank/repak). Place `repak.exe` in `tools/`, or set the `CCD2_REPAK` environment variable to its path, or make `repak` available on `PATH`.
- An installed copy of the game. Point the tools at it through an environment variable:

  ```
  set CCD2_PAKS=C:\Program Files (x86)\Steam\steamapps\common\City Car Driving 2.0\CityCarDriving2\Content\Paks
  ```

The third-party binaries and the Source Han Sans OTFs are not redistributed in this repository. They are listed in `.gitignore` and must be obtained separately.

## Refreshing after a game update

```
python tools/refresh.py --dry    # report what would change, without writing
python tools/refresh.py          # refresh both languages
```

For each language the script reads the current game text, keeps the existing translations, lists any new strings (pre-filled with the English source for translation), re-injects the template into the editor, and rebuilds the base `.pak` in place. The rebuilt files can then be copied into the game's `Paks` directory for testing. If the dry run reports no new strings, the game text has not changed.

## How the in-browser editor produces a valid .pak

The editors contain a small, dependency-free implementation of the Unreal Engine `.locres` and pak version 11 binary formats, written in JavaScript. The pak path-hash index (PHI) and directory index (FDI) are constant for a given culture path, so the editor only computes SHA-1 hashes of the data and does not require repak. `refresh.py` contains the same `build_locres` routine in Python, byte-for-byte equivalent to the JavaScript version, so the two remain consistent.

## Adding a new language

The example below uses Turkish (`tr`). Latin-script languages normally require no font work, because the game's own fonts already cover them. The special letters should be verified first (for Turkish, ş ğ ı İ).

1. Generate the CSV and template:

   ```
   python tools/make_lang_csv.py tr
   ```

   This produces `tr/traduccion.csv` (with the target column pre-filled with English) and `build/tr_template.json`. Translate the target column.

2. Generate the pak constants:

   ```
   python tools/pak_constants.py tr
   ```

   Copy the printed PHI and FDI values.

3. Build the editor. In `tools/editor_src.html`, add an `<option>` for the language to the `uiLang` selector and an `I18N.<code>` block with the interface strings (copy the `en` block and translate it). Then add an entry to `LANGS` in `tools/build_editors.py` (the PHI and FDI from step 2, plus the CSV and .pak names and the default language) and run `python tools/build_editors.py`. The editor interface already offers English, Chinese, and Spanish; your block adds the new language.

4. Build the base pak. The base pak adds the language to the game's `Game.locmeta` (the compiledCultures list) and ships `tr/Game.locres`. Edit the locmeta to include `tr`, then pack the locmeta together with `tr/Game.locres`:

   ```
   repak pack <stage> tr/pakchunk999tr-Windows_P.pak --version V11
   ```

5. For CJK languages only, generate a font subset with `tools/subset_broad.py` and replace the interface `*.ufont` files inside the base pak before packing.

## Notes

Only one language pack can be active at a time. Each base pak adds only its own culture to the locmeta, and when two are installed the alphabetically later pak takes precedence and hides the other. This affects only local testing, since players install a single language. The `.pak` files are committed to the repository directly, without Git LFS.
