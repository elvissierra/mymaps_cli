from __future__ import annotations

from pathlib import Path
import re

import typer

from .config import load_config
from .io_utils import write_category_csvs, write_combined_csv, write_kml
from .parser import parse_csv

app = typer.Typer(help="Convert Google Maps Saved lists into Google My Maps import files.")


def _slugify(value: str) -> str:
    value = value.strip().lower()
    value = re.sub(r"[^a-z0-9]+", "_", value)
    return value.strip("_") or "map"


@app.command()
def build(
    input: Path = typer.Option(..., exists=True, readable=True, help="Google Takeout CSV file or folder containing CSVs."),
    output_dir: Path = typer.Option("./out", help="Directory for generated CSV/KML files."),
    config: Path = typer.Option(..., exists=True, readable=True, help="JSON config with categories, keywords, and icons."),
) -> None:
    """Parse Google Maps saved-list CSVs, classify places by category, and output per-category CSVs and a KML file."""
    cfg = load_config(config)
    output_dir.mkdir(parents=True, exist_ok=True)

    records = parse_csv(
        input_path=input,
        categories=cfg["categories"],
        default_category=cfg["default_category"],
    )

    if not records:
        typer.echo("No places found. Check your input CSV and config.", err=True)
        raise typer.Exit(code=1)

    write_combined_csv(records, output_dir / "all_places.csv")
    counts = write_category_csvs(records, output_dir)

    name = _slugify(input.stem if input.is_file() else input.name)
    write_kml(records, output_dir / f"{name}.kml")

    typer.echo(f"Processed {len(records)} places into {len(counts)} categories:")
    for cat, n in sorted(counts.items()):
        typer.echo(f"  {cat}: {n} places")
    typer.echo(f"Output: {output_dir}")


if __name__ == "__main__":
    app()
