# gmaps-mymaps-cli

A small Python CLI that converts Google Maps Saved list exports into import-ready files for Google My Maps.

## Why this approach

Google Takeout can export your saved places, and Google My Maps can import files such as CSV and KML. This tool sits in the middle: it reads the Takeout export, filters a list by name, classifies places into categories, and writes My Maps-friendly outputs.

## Initial scope (v0.1)

- Read Google Takeout JSON exports from a folder or file path
- Filter to one list name
- Classify places using keyword rules
- Write:
  - one combined CSV
  - one CSV per category
  - one KML file

## Install

```bash
cd gmaps_mymaps_cli
python -m venv .venv
source .venv/bin/activate
pip install -e .
```

## Example

```bash
gmaps-mymaps build \
  --input ./takeout \
  --list-name "Nijon drop" \
  --output-dir ./out \
  --config ./config.example.json
```

## Output

- `all_places.csv`
- `food.csv`
- `sightseeing.csv`
- `hiking.csv`
- `swimming.csv`
- `nijon_drop.kml`

## Notes

- CSV is easiest to inspect and debug.
- KML is more map-native and can preserve folder/category structure more naturally.
- My Maps can import files into layers. A good workflow is one My Map with one layer per category.
