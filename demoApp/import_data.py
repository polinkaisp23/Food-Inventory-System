"""Импорт подготовленных листов Столовая.xlsx в новую SQLite БД."""
import argparse
import sqlite3
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

BASE_DIR = Path(__file__).resolve().parent
PROJECT_DIR = BASE_DIR.parent
NAMESPACE = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
REL = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
TABLES = (
    "roles", "users", "categories", "units", "products", "dishes",
    "dish_orders", "order_items", "purchase_statuses", "purchase_requests",
)


def read_workbook(path):
    """Читает простые листы импорта, в том числе сохранённые в Excel."""
    with zipfile.ZipFile(path) as book:
        workbook = ET.fromstring(book.read("xl/workbook.xml"))
        relationships = ET.fromstring(book.read("xl/_rels/workbook.xml.rels"))
        targets = {item.attrib["Id"]: item.attrib["Target"] for item in relationships}
        strings = []
        if "xl/sharedStrings.xml" in book.namelist():
            shared = ET.fromstring(book.read("xl/sharedStrings.xml"))
            strings = [
                "".join(t.text or "" for t in item.iter(NAMESPACE + "t"))
                for item in shared
            ]
        result = {}
        for sheet in workbook.iter(NAMESPACE + "sheet"):
            target = targets[sheet.attrib[REL + "id"]]
            target = target.lstrip("/") if target.startswith("/") else "xl/" + target
            xml = ET.fromstring(book.read(target))
            rows = []
            for row in xml.iter(NAMESPACE + "row"):
                values = {}
                for cell in row.iter(NAMESPACE + "c"):
                    letters = "".join(c for c in cell.attrib["r"] if c.isalpha())
                    column = 0
                    for letter in letters:
                        column = column * 26 + ord(letter) - ord("A") + 1
                    value = cell.findtext(NAMESPACE + "v")
                    cell_type = cell.attrib.get("t")
                    if cell_type == "s" and value is not None:
                        value = strings[int(value)]
                    elif cell_type == "inlineStr":
                        value = "".join(t.text or "" for t in cell.iter(NAMESPACE + "t"))
                    elif value is not None and cell_type not in ("str", "e"):
                        value = float(value) if "." in value else int(value)
                    values[column - 1] = value
                if values:
                    rows.append(values)
            if rows:
                headings = [rows[0].get(i) for i in range(max(rows[0]) + 1)]
                records = [[row.get(i) for i in range(len(headings))] for row in rows[1:]]
                result[sheet.attrib["name"]] = (headings, records)
        return result


def import_database(workbook_path, db_path):
    """Создаёт новую БД. Существующую БД нельзя перезаписать случайно."""
    sheets = read_workbook(workbook_path)
    for table in TABLES:
        if table not in sheets:
            raise ValueError(f"В книге отсутствует лист {table}")
    db_path = Path(db_path)
    with db_path.open("xb"):
        pass
    try:
        with sqlite3.connect(db_path) as connection:
            connection.executescript((BASE_DIR / "schema.sql").read_text(encoding="utf-8"))
            connection.execute("PRAGMA foreign_keys = ON")
            for table in TABLES:
                columns, rows = sheets[table]
                expected = [r[1] for r in connection.execute(f"PRAGMA table_info({table})")]
                if columns != expected:
                    raise ValueError(f"Неверные столбцы на листе {table}: {columns}")
                names = ", ".join(expected)
                placeholders = ", ".join("?" for _ in expected)
                connection.executemany(f"INSERT INTO {table} ({names}) VALUES ({placeholders})", rows)
            if connection.execute("PRAGMA foreign_key_check").fetchall():
                raise ValueError("Нарушена ссылочная целостность")
            if connection.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
                raise ValueError("Проверка целостности БД завершилась ошибкой")
    except Exception:
        db_path.unlink(missing_ok=True)
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workbook", type=Path, default=PROJECT_DIR / "Столовая.xlsx")
    parser.add_argument("--output", type=Path, default=BASE_DIR / "food_imported.db")
    args = parser.parse_args()
    import_database(args.workbook, args.output)
    print(f"База данных создана: {args.output}")


if __name__ == "__main__":
    main()
