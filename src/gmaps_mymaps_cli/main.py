from __future__ import annotations

from pathlib import Path
import re

import typer

from .config import load_config
from .io_utils import write_category_csvs, write_combined_csv, write_kml
from .parser import parse_takeout

app = typer.Typer(help="Convert Google Maps Saved lists into Google My Maps import files.")


def _slugify(value: str) -> str:
    value = value.strip().lower()
    value = re.sub(r"[^a-z0-9]+", "_", value)
    return value.strip("_") or "map"


@app.command()
def build(
    input: Path = typer.Option(..., exists=True, readable=True, help="Takeout JSON file or extracted Takeout folder."),
    list_name: str = typer.Option(..., help="Google Maps saved list name to extract."),
    output_dir: Path = typer.Option(..., help="Directory for generated CSV/KML files."),
    config: Path = typer.Option(..., exists=True, readable=True, help="JSON config containing categories and keywords."),
) -> None:
    cfg = load_config(config)
    output_dir.mkdir(parents=True, exist_ok=True)

    records = parse_takeout(
        input_path=input,
        list_name=list_name,
        categories=cfg["categories"],
        default_category=cfg["default_category"],
    )

    if not records:
        raise typer.Exit(code=1)

    write_combined_csv(records, output_dir / "all_places.csv")
    write_category_csvs(records, output_dir)
    write_kml(records, output_dir / f"{_slugify(list_name)}.kml")

    typer.echo(f"Built {len(records)} places for list '{list_name}'.")
    typer.echo(f"Output written to: {output_dir}")


if __name__ == "__main__":
    app()
