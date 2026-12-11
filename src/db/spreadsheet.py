"""Import a CSV or Excel workbook into a temporary read-only SQLite source."""

import csv
from io import BytesIO, StringIO
from pathlib import Path
import re
import sqlite3
from contextlib import closing
from tempfile import TemporaryDirectory

import pandas as pd
from sqlalchemy.pool import NullPool

from src.db.sqlite import SQLiteConnector


def _unique_name(label: object, fallback: str, used: set[str]) -> str:
    """Create a SQL identifier with a case-insensitively unique name."""
    base = re.sub(r"\W+", "_", str(label).strip()).strip("_") or fallback
    if base[0].isdigit() or base.casefold().startswith("sqlite_"):
        base = f"{fallback}_{base}"
    name = base
    suffix = 2
    while name.casefold() in used:
        name = f"{base}_{suffix}"
        suffix += 1
    used.add(name.casefold())
    return name


def _read_csv(content: bytes) -> pd.DataFrame:
    text = content.decode("utf-8-sig")
    # Validate shape before Pandas can interpret extra fields as an implicit index.
    rows = csv.reader(StringIO(text, newline=""), strict=True)
    header = next(
        (row for row in rows if len(row) > 1 or (row and row[0].strip())),
        None,
    )
    if header is None:
        raise ValueError("The CSV needs a header row.")
    if any(len(row) > len(header) for row in rows):
        raise ValueError("A CSV row has more fields than its header.")
    return pd.read_csv(StringIO(text), keep_default_na=False, na_values=[""])


class SpreadsheetConnector(SQLiteConnector):
    """Own the SQLite file for one uploaded spreadsheet and one session."""

    def __init__(self):
        super().__init__()
        self._directory = None

    def import_file(self, filename: str, content: bytes) -> tuple[bool, str]:
        """Build the database completely before exposing it through SQLiteConnector."""
        self.disconnect()
        directory = None
        try:
            directory = TemporaryDirectory(prefix="sqlgpt-")
            db_path = Path(directory.name) / "spreadsheet.db"
            with closing(sqlite3.connect(db_path)) as connection:
                extension = Path(filename).suffix.lower()
                if extension == ".csv":
                    self._write_table(connection, Path(filename).stem, _read_csv(content), set())
                elif extension == ".xlsx":
                    used_tables: set[str] = set()
                    with pd.ExcelFile(BytesIO(content), engine="openpyxl") as workbook:
                        for sheet in workbook.sheet_names:
                            frame = workbook.parse(sheet, keep_default_na=False, na_values=[""])
                            if len(frame.columns):
                                self._write_table(connection, sheet, frame, used_tables)
                else:
                    raise ValueError("Choose a .csv or .xlsx file.")

            success, message = super().connect(str(db_path), poolclass=NullPool)
            if not success or not self.schema_info:
                raise ValueError(message if not success else "The file has no tables with headers.")
            self._directory = directory
            return True, message
        except Exception as error:
            self.disconnect()
            if directory is not None:
                directory.cleanup()
            return False, f"Could not import {filename}: {error}"

    @staticmethod
    def _write_table(connection, label, frame, used_tables):
        table_name = _unique_name(label, "table", used_tables)
        used_columns: set[str] = set()
        frame.columns = [_unique_name(col, "column", used_columns) for col in frame.columns]
        frame.to_sql(table_name, connection, if_exists="fail", index=False)

    def get_sample_data(self, table_name: str, limit: int = 3) -> str:
        # Quote table names even when they coincide with a SQL keyword.
        quoted_name = '"' + table_name.replace('"', '""') + '"'
        return super().get_sample_data(quoted_name, limit)

    def disconnect(self) -> None:
        super().disconnect()
        if self._directory is not None:
            self._directory.cleanup()
            self._directory = None
