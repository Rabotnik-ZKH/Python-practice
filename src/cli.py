import argparse
from dataclasses import dataclass
from pathlib import Path

from src.exporter import EXPORTERS

@dataclass(frozen=True)
class CLIArgs:
    students_path: Path
    rooms_path: Path
    output_format: str

class Cli:

    def parse(self) -> CLIArgs:
        parser = argparse.ArgumentParser(
            description="Load rooms and students and export reports"
        )
        parser.add_argument(
            "-s", "--students",
            required=True,
            type=Path,
            help="Path to the students file"
        )
        parser.add_argument(
            "-r", "--rooms",
            required=True,
            type=Path,
            help="Path to the rooms file"
        )
        parser.add_argument(
            "-f", "--format",
            required=True,
            choices=list(EXPORTERS),
            type=str.lower,
            help=f"Output format ({' or '.join(EXPORTERS)})"
        )

        args = parser.parse_args()
        self._validate_files(args.students, args.rooms)

        return CLIArgs(
            students_path=args.students,
            rooms_path=args.rooms,
            output_format=args.format,
        )

    @staticmethod
    def _validate_files(*paths: Path) -> None:
        for path in paths:
            if not path.is_file():
                raise FileNotFoundError(f"File was not found: {path}")