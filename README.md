# gmaps-mymaps-cli

A Python CLI that converts Google Maps Saved list CSV exports (from Google Takeout) into import-ready files for Google My Maps, with places auto-classified into category layers with custom icons.

## Install

```bash
cd gmaps_mymaps_cli
python -m venv .venv
source .venv/bin/activate
pip install -e .
```

## Usage

```bash
gmaps-mymaps build \
  --input "./maps/Nihon drop.csv" \
  --output-dir ./out \
  --config ./config.example.json
```

## Input

Google Takeout CSV with columns: `Title, Note, URL, Tags, Comment`

## Output

- `all_places.csv` — combined CSV with category tags
- `{category}.csv` — one CSV per category (import each as a My Maps layer)
- `{name}.kml` — KML with folders per category and custom icons

## Config (`config.example.json`)

Each category has:
- `keywords` — list of strings matched against title, note, and tags for classification
- `icon` — KML icon URL for map styling

```json
{
  "default_category": "sightseeing",
  "categories": {
    "food": {
      "keywords": ["ramen", "sushi", "cafe", "restaurant", ...],
      "icon": "https://maps.google.com/mapfiles/kml/shapes/dining.png"
    }
  }
}
```

## My Maps workflow

1. Create a new My Map at [mymaps.google.com](https://mymaps.google.com)
2. Import each `{category}.csv` as a separate layer
3. My Maps will geocode the places by title automatically
