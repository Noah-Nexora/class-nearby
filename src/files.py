import base64
import csv
import io
import zipfile
from pathlib import PurePath

from openpyxl import Workbook, load_workbook
from openpyxl.cell import WriteOnlyCell


LECTURES = {'.pdf', '.docx', '.pptx', '.txt', '.odt', '.odp'}
AOS_COVER_BACKGROUND = 'course_fon.png'


def decode(value, maximum):
    if not isinstance(value, str) or len(value) > (maximum + 2) // 3 * 4:
        raise ValueError('File too large')
    return base64.b64decode(value, validate=True)


def safe_name(name):
    if not isinstance(name, str) or not name or len(name) > 200:
        raise ValueError('Invalid file name')
    if any(char in '/\\' or ord(char) < 32 for char in name):
        raise ValueError('Invalid file name')
    return name


def test_rows(name, encoded):
    name = safe_name(name)
    raw = decode(encoded, 4_000_000)
    kind = PurePath(name).suffix.lower()
    if kind == '.xlsx':
        with zipfile.ZipFile(io.BytesIO(raw)) as archive:
            if sum(item.file_size for item in archive.infolist()) > 32_000_000:
                raise ValueError('Workbook too large')
        workbook = load_workbook(io.BytesIO(raw), read_only=True, data_only=True, keep_links=False)
        try:
            rows = list(workbook.active.iter_rows(max_row=502, max_col=11, values_only=True))
        finally:
            workbook.close()
    elif kind == '.csv':
        text = raw.decode('utf-8-sig')
        delimiter = ';' if text.splitlines()[0].count(';') >= text.splitlines()[0].count(',') else ','
        rows = list(csv.reader(io.StringIO(text), delimiter=delimiter))
    else:
        raise ValueError('Unsupported file')
    header = ['question', 'option1', 'option2', 'option3', 'option4', 'correct', 'lang', 'key']
    if not rows or [str(cell or '').strip().lower() for cell in rows[0][:8]] != header:
        raise ValueError('Wrong header')
    rows = [row for row in rows[1:] if any(value is not None and value != '' for value in row)]
    if not rows or len(rows) > 500:
        raise ValueError('Wrong number of rows')
    return rows


def append(sheet, row):
    cells = []
    for value in row:
        cell = WriteOnlyCell(sheet, value=value)
        if isinstance(value, str):
            cell.data_type = 's'
        cells.append(cell)
    sheet.append(cells)


def workbook_bytes(sheets):
    workbook = Workbook(write_only=True)
    for name, headings, rows in sheets:
        sheet = workbook.create_sheet(name)
        sheet.freeze_panes = 'A2'
        append(sheet, headings)
        for row in rows:
            append(sheet, row)
    result = io.BytesIO()
    workbook.save(result)
    return result.getvalue()
