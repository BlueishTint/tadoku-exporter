from pathlib import Path
from typing import Annotated

from typer import Option

from tadoku_exporter.book_data import Level


def export(
    output: Path,
    levels: Annotated[
        list[Level],
        Option("--level", "-l", help="Include this multiple times for multiple levels"),
    ] = Level.all(),
) -> None:
    pass
