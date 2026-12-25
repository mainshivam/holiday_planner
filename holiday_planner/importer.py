import calendar
import csv
from datetime import date, datetime
from io import BytesIO, StringIO

import frappe
from dateutil import parser
from frappe import _
from openpyxl import load_workbook

PARSE_DEFAULTS = (datetime(2000, 1, 1), datetime(2004, 2, 2))
WEEKDAYS = {name.lower() for name in (*calendar.day_name, *calendar.day_abbr)}


class HolidayImporter:
	"""Adds rows of dates and holiday names to one source list."""

	def __init__(self, source: str, rows: list[tuple]):
		self.source = source
		self.rows = rows

	def run(self) -> dict[str, int]:
		holidays = self.parse()
		known = self.existing_holidays()
		added = 0
		for holiday in holidays:
			if holiday in known:
				continue
			known.add(holiday)
			self.insert(*holiday)
			added += 1
		return {"added": added, "skipped": len(holidays) - added}

	def insert(self, holiday_date: date, holiday_name: str):
		frappe.get_doc(
			doctype="Govt Holiday",
			source=self.source,
			holiday_date=holiday_date,
			holiday_name=holiday_name,
		).insert()

	def existing_holidays(self) -> set[tuple[date, str]]:
		rows = frappe.get_list(
			"Govt Holiday",
			filters={"source": self.source},
			fields=["holiday_date", "holiday_name"],
			limit=0,
		)
		return {(row.holiday_date, row.holiday_name) for row in rows}

	def parse(self) -> list[tuple[date, str]]:
		if not self.rows:
			frappe.throw(_("There are no rows to import"))

		date_column, name_column, first_row = find_columns(self.rows[0])
		holidays = []
		for number, row in enumerate(self.rows[first_row:], start=first_row + 1):
			raw_date = cell(row, date_column)
			name = str(cell(row, name_column) or "").strip()
			if not raw_date and not name:
				continue
			holiday_date = parse_date(raw_date)
			if not holiday_date or not name:
				frappe.throw(_("Row {0} needs a full date and a holiday name").format(number))
			holidays.append((holiday_date, name))
		return holidays


def read_file(filename: str, content: bytes | str, source: str) -> list[tuple]:
	filename = filename.lower()
	if filename.endswith(".csv"):
		return read_text(content.decode("utf-8-sig") if isinstance(content, bytes) else content, ",")
	if filename.endswith(".xlsx"):
		workbook = load_workbook(BytesIO(content), read_only=True, data_only=True)
		return list(pick_sheet(workbook.worksheets, source).iter_rows(values_only=True))
	frappe.throw(_("Use a CSV or XLSX file"))


def read_pasted(text: str) -> list[tuple]:
	"""Excel and Google Sheets copy cells as tab-separated text."""
	return read_text(text.strip("\r\n"), "\t")


def read_text(text: str, delimiter: str) -> list[tuple]:
	return [tuple(row) for row in csv.reader(StringIO(text.lstrip("\ufeff")), delimiter=delimiter)]


def pick_sheet(sheets: list, source: str):
	"""One workbook can hold both lists, with "optional" in the title of one sheet."""
	wants_optional = source == "Optional"
	matches = [sheet for sheet in sheets if ("optional" in sheet.title.lower()) == wants_optional]
	return (matches or sheets)[0]


def find_columns(first: tuple) -> tuple[int, int, int]:
	"""Return the date column, the name column, and the index of the first holiday row."""
	columns = columns_from_values(first)
	if columns:
		return *columns, 0
	return *columns_from_labels(first), 1


def columns_from_values(row: tuple) -> tuple[int, int] | None:
	"""Rows copied without their header start with a holiday."""
	date_column = next((i for i, value in enumerate(row) if parse_date(value)), None)
	if date_column is None:
		return None
	name_column = next(
		(
			i
			for i, value in enumerate(row)
			if i != date_column and isinstance(value, str) and is_holiday_name(value)
		),
		None,
	)
	return None if name_column is None else (date_column, name_column)


def columns_from_labels(header: tuple) -> tuple[int, int]:
	labels = [str(label or "").strip().lower() for label in header]
	date_column = next((i for i, label in enumerate(labels) if "date" in label), None)
	name_column = next(
		(
			i
			for i, label in enumerate(labels)
			if i != date_column and any(word in label for word in ("name", "description", "holiday"))
		),
		None,
	)
	if date_column is None or name_column is None:
		frappe.throw(_("The rows need a Date column and a Holiday Name column"))
	return date_column, name_column


def parse_date(value: str | date | datetime | None) -> date | None:
	if isinstance(value, datetime):
		return value.date()
	if isinstance(value, date):
		return value
	text = str(value or "").strip()
	try:
		return date.fromisoformat(text)
	except ValueError:
		pass
	try:
		# Indian files write 02-10-2027 for 2 October.
		dates = {parser.parse(text, dayfirst=True, default=default).date() for default in PARSE_DEFAULTS}
	except (ValueError, OverflowError):
		return None
	# Two results mean that the text has no day, month or year, such as "22 Jan".
	return dates.pop() if len(dates) == 1 else None


def is_holiday_name(value: str) -> bool:
	"""Skip serial numbers and weekday columns."""
	text = value.strip().lower()
	return bool(text) and not text.rstrip(".").isdigit() and text not in WEEKDAYS


def cell(row: tuple, index: int):
	return row[index] if index < len(row) else None
