English | [中文](README.zh.md)

# City Car Driving 2: Simplified Chinese and Spanish Translation

This repository provides community translation patches that add Simplified Chinese and Spanish to City Car Driving 2. Each patch is a single `.pak` file that registers an additional language with the game. It does not modify or overwrite any of the game's own files, and deleting the file restores the original state.

Each language also includes a small browser-based editor, so the translation can be corrected or improved without any build tools.

The patches were built against City Car Driving 2, Build 126 (revision 222730). A major game update may require the patch to be regenerated; the relevant scripts are in the [tools](tools/) directory.

## Installation

1. Download the `.pak` for your language from the [latest release](https://github.com/sayluca/ccd2-translation-patch/releases/latest):
   - Simplified Chinese: `pakchunk999-Windows_P.pak`
   - Spanish: `pakchunk999es-Windows_P.pak`
2. Copy that `.pak` into the game's `Paks` directory:
   `…\City Car Driving 2.0\CityCarDriving2\Content\Paks\`
   In Steam, this folder can be opened from the game's context menu under Manage, Browse local files.
3. Start the game and select the language under Settings, Language.

To uninstall, delete the `.pak` from the `Paks` directory.

Only one language pack should be installed at a time. Each pack registers its own language with the game; if two are present, only one will be available.

## Editing the translation

The translation can be edited in a web browser, without installing anything. Download the project zip from the [latest release](https://github.com/sayluca/ccd2-translation-patch/releases/latest) (or use Code → Download ZIP), unzip it, then:

1. Open the editor in your language folder (`zh-Hans/翻译编辑器.html` or `es/editor_traduccion.html`).
2. Open the `.csv` file next to it (`翻译表.csv` or `traduccion.csv`).
3. The English source is shown on the left for reference; the translation is edited on the right. Entries can be filtered by category and searched. A row is flagged when a `{variable}` or a plural form no longer matches the source.
4. Click "Generate patch .pak". The browser saves an override `.pak`.
5. Place that `.pak` in the game's `Paks` directory and restart. The override takes precedence over the base pack; deleting it reverts the change.

The `.csv` must not be saved from Excel or WPS, which corrupts the encoding; use the editor instead. The base pack must remain installed, as it provides the fonts and the language option. The override replaces text only.

The editor interface is available in English, Chinese, and Spanish, selectable at the top of the page. If your language is not listed, select English; the browser's built-in page translation then handles the rest.

## Adding another language

The same procedure can be used to add a further language. For Latin-script languages the game's existing fonts are normally sufficient, so the work consists mainly of translating the text, generating the per-language pak constants, adapting the editor, and packing a small base `.pak`. The full procedure is documented in [`tools/MAINTAINER.md`](tools/MAINTAINER.md).

## License and credits

The tools and packaging in this repository are released under the MIT License (see [LICENSE](LICENSE)). The Source Han Sans subset bundled with the Chinese pack is distributed under the SIL Open Font License 1.1 (see `zh-Hans/字体许可-SourceHanSans-OFL.txt`). The translations are provided as-is and may be reused and modified.

This is an unofficial, fan-made project and is not affiliated with the game or its developers. All original game text and trademarks remain the property of their respective owners.
