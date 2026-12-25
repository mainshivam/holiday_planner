import csv
import json
from io import StringIO
from itertools import groupby
from typing import Literal

import frappe
from frappe.core.doctype.deleted_document.deleted_document import restore

from holiday_planner.importer import HolidayImporter, read_file, read_pasted

# The decided list that a holiday joins when the user does not choose one.
DECIDED_LISTS = {"Govt": "Final", "Optional": "Final Optional"}


@frappe.whitelist(methods=["GET"])
def get_holidays() -> list[dict]:
	return frappe.get_list(
		"Govt Holiday",
		fields=["name", "holiday_date", "holiday_name", "source", "status"],
		order_by="holiday_date asc, holiday_name asc",
		limit=0,
	)


@frappe.whitelist(methods=["POST"])
def move_holidays(
	names: list[str],
	status: Literal["Undecided", "Decided", "Final", "Final Optional", "Trash"],
	source: Literal["Govt", "Optional"] | None = None,
) -> None:
	"""Without a source, each holiday keeps the tag of the govt list it came from."""
	for name in names:
		holiday = frappe.get_doc("Govt Holiday", name)
		holiday.status = DECIDED_LISTS[holiday.source] if status == "Decided" else status
		holiday.source = source or holiday.source
		holiday.save()


@frappe.whitelist(methods=["POST"])
def clear_trash() -> None:
	for name in frappe.get_list("Govt Holiday", filters={"status": "Trash"}, pluck="name", limit=0):
		frappe.delete_doc("Govt Holiday", name)


@frappe.whitelist(methods=["POST"])
def restore_cleared_holidays() -> int:
	"""Bring back what clear_trash deleted, except holidays that are on a board again."""
	on_board = {
		(row.source, str(row.holiday_date), row.holiday_name)
		for row in frappe.get_list("Govt Holiday", fields=["source", "holiday_date", "holiday_name"], limit=0)
	}
	deleted = frappe.get_list(
		"Deleted Document",
		filters={"deleted_doctype": "Govt Holiday", "restored": 0},
		fields=["name", "data"],
		limit=0,
	)
	restored = 0
	for row in deleted:
		holiday = json.loads(row.data)
		key = (holiday["source"], holiday["holiday_date"], holiday["holiday_name"])
		if holiday["status"] != "Trash" or key in on_board:
			continue
		restore(row.name, alert=False)
		on_board.add(key)
		restored += 1
	return restored


@frappe.whitelist(methods=["POST"])
def import_holidays(file: str, source: Literal["Govt", "Optional"]) -> dict[str, int]:
	"""Import an uploaded File, then delete it because the rows are all we need."""
	file_doc = frappe.get_doc("File", file)
	file_doc.check_permission("read")
	rows = read_file(file_doc.file_name, file_doc.get_content(), source)
	result = HolidayImporter(source, rows).run()
	file_doc.delete()
	return result


@frappe.whitelist(methods=["POST"])
def paste_holidays(text: str, source: Literal["Govt", "Optional"]) -> dict[str, int]:
	return HolidayImporter(source, read_pasted(text)).run()


@frappe.whitelist(methods=["GET"])
def download_holidays(board: Literal["Final", "Final Optional"]) -> None:
	"""CSV for the Holidays table of a Holiday List in Frappe HR."""
	holidays = frappe.get_list(
		"Govt Holiday",
		filters={"status": board},
		fields=["holiday_date", "holiday_name"],
		order_by="holiday_date asc, holiday_name asc",
		limit=0,
	)
	frappe.response.filename = f"{board} Holidays.csv"
	frappe.response.filecontent = to_holiday_list_csv(holidays)
	frappe.response.type = "binary"


def to_holiday_list_csv(holidays: list[dict]) -> bytes:
	output = StringIO()
	writer = csv.writer(output)
	writer.writerow(["Date", "Description"])
	# A Holiday List rejects repeated dates, so holidays on one day share a row.
	for holiday_date, same_day in groupby(holidays, key=lambda row: row.holiday_date):
		names = dict.fromkeys(row.holiday_name for row in same_day)
		writer.writerow([holiday_date.isoformat(), " / ".join(names)])
	return output.getvalue().encode()
