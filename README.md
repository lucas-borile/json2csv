# json2csv

I built json2csv in 2021, when I was learning to code and needed to convert some JSON files to CSV at work. This was before the advent of generative AI and the ensuing widespread brain atrophy among programmers.

Years later, I reworked the project because I had absolutely nothing better to do. It’s still a desktop app for converting JSON to CSV locally. Pick a file, preview the first 20 rows in a table, and save the CSV wherever you like.

## Run from source

You need Python 3.10 or newer with Tk support. Run `python -m tkinter` to check whether Tk is available.

```sh
python -m pip install .
python -m json2csv_gui
```

## Convert a file

1. Browse for a JSON file. The app accepts a single object or a non-empty array of objects.
2. If the records are wrapped in a top-level object, enter the exact key containing the array. For example, use `people` for `{"people":[{"name":"João","address":{"city":"São Paulo"}}]}`.
3. Choose a delimiter and the input and output encodings. For example, use `;` and `utf-8-sig` output if your spreadsheet import expects a semicolon and a UTF-8 BOM.
4. Click **Preview** to inspect the first 20 rows in the **Table** or **CSV** tab. Click **Export…** to save all rows.

The example produces the columns `name,address.city` in the default comma format. Nested objects become dotted columns. Literal dots and backslashes in keys are escaped with a backslash. Arrays are stored as JSON text in a cell. Missing and null values become blank cells. The full input is loaded into memory.

CSV preserves input text. When opening files from untrusted sources in a spreadsheet, import fields as text to prevent formula evaluation.

## Develop and build

```sh
python -m pip install -e ".[dev]"
python -m ruff check .
python -m pytest
python -m build
python -m PyInstaller --windowed --name json2csv src/json2csv_gui/__main__.py
```

PyInstaller writes the desktop bundle to `dist/` for the platform running the build. The GitHub Actions workflow builds on Windows, macOS and Linux and uploads artifacts for each platform.
