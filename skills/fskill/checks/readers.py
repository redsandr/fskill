"""Read source tables while preserving worksheet names and physical row positions."""

import csv
from contextlib import closing, contextmanager
from pathlib import Path
from zipfile import BadZipFile


class DataError(Exception):
    """A source or check cannot be processed as requested."""


def _open_workbook(path):
    try:
        import openpyxl
    except ImportError:
        raise DataError("Reading .xlsx needs openpyxl: pip install openpyxl. Or export the sheet to CSV.")
    try:
        return openpyxl.load_workbook(path, read_only=True, data_only=True)
    except (BadZipFile, openpyxl.utils.exceptions.InvalidFileException) as exc:
        raise DataError(f"Cannot read {path.name} as an Excel workbook. Get a fresh export or use CSV.") from exc


def _dialect(sample):
    try:
        return csv.Sniffer().sniff(sample, delimiters=",;\t|")
    except csv.Error:
        return csv.excel


@contextmanager
def csv_stream(path, sheet):
    path, _ = _source(path)
    _select_sheet(path, [path.stem], sheet)
    for encoding in ("utf-8-sig", "cp1252", "latin-1"):
        with path.open(encoding=encoding, newline="") as stream:
            # A late decoding error must trigger fallback before any row is emitted.
            try:
                sample = stream.read(4096)
                while stream.read(65536):
                    pass
            except UnicodeDecodeError:
                continue
            stream.seek(0)
            lines = (part for line in stream for part in line.splitlines())
            yield csv.reader(lines, _dialect(sample))
            return


def _csv_rows(path):
    with csv_stream(path, None) as rows:
        return list(rows)


def _source(path):
    path = Path(path)
    if not path.exists():
        raise DataError(f"File not found: {path}")
    suffix = path.suffix.lower()
    if suffix in (".xlsx", ".xlsm"):
        return path, True
    if suffix in (".csv", ".tsv", ".txt"):
        return path, False
    raise DataError(f"Unsupported file type: {path.suffix}. Use .xlsx, .xlsm or .csv")


def _sheet_rows(sheet):
    return [list(row) for row in sheet.iter_rows(values_only=True)]


def _select_sheet(path, names, requested):
    if requested is None:
        if len(names) > 1:
            raise DataError(f"{path} has several sheets ({', '.join(names)}). Pick one with --sheet or file::Sheet")
        if not names:
            raise DataError(f"{path} has no worksheets")
        return 0
    for index, name in enumerate(names):
        if name.strip().lower() == requested.strip().lower():
            return index
    raise DataError(f"Sheet '{requested}' not in {path}. Sheets: {', '.join(names)}")


def sheets_of(path):
    """Yield one sheet and its rows at a time, in workbook order."""
    path, excel = _source(path)
    if excel:
        with closing(_open_workbook(path)) as workbook:
            for sheet in workbook.worksheets:
                yield sheet.title, _sheet_rows(sheet)
    else:
        yield path.stem, _csv_rows(path)


def load_rows(path, sheet=None):
    """Resolve the sheet from names before materializing the selected rows."""
    source, excel = _source(path)
    if excel:
        with closing(_open_workbook(source)) as workbook:
            sheets = workbook.worksheets
            index = _select_sheet(path, [ws.title for ws in sheets], sheet)
            selected = sheets[index]
            return selected.title, _sheet_rows(selected)
    _select_sheet(path, [source.stem], sheet)
    return source.stem, _csv_rows(source)
