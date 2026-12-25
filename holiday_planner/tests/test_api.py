from datetime import date, datetime
from io import BytesIO

import frappe
from frappe.tests import IntegrationTestCase
from openpyxl import Workbook

from holiday_planner.api import (
	clear_trash,
	download_holidays,
	get_holidays,
	import_holidays,
	move_holidays,
	paste_holidays,
	restore_cleared_holidays,
)


class TestHolidayPlanner(IntegrationTestCase):
	def setUp(self):
		frappe.db.delete("Govt Holiday")
		frappe.db.delete("Deleted Document", {"deleted_doctype": "Govt Holiday"})

	def upload(self, file_name: str, content: str | bytes) -> str:
		return frappe.get_doc(doctype="File", file_name=file_name, content=content, is_private=1).insert().name

	def import_csv(self, rows: str, source: str = "Govt") -> dict:
		return import_holidays(self.upload("holidays.csv", "Date,Holiday Name\n" + rows), source)

	def test_import_reads_day_first_and_iso_dates(self):
		self.import_csv("02-10-2027,Gandhi Jayanti\n2027-01-02,Two January\n29-Oct-2027,Diwali\n")
		dates = {row.holiday_name: row.holiday_date for row in get_holidays()}
		self.assertEqual(dates["Gandhi Jayanti"], date(2027, 10, 2))
		self.assertEqual(dates["Two January"], date(2027, 1, 2))
		self.assertEqual(dates["Diwali"], date(2027, 10, 29))

	def test_import_again_skips_known_rows_and_keeps_decisions(self):
		self.import_csv("2027-10-29,Diwali\n")
		move_holidays([get_holidays()[0].name], "Final")
		self.assertEqual(self.import_csv("2027-10-29,Diwali\n"), {"added": 0, "skipped": 1})
		self.assertEqual(get_holidays()[0].status, "Final")

	def test_import_picks_the_sheet_for_the_source(self):
		workbook = Workbook()
		workbook.active.title = "Holidays 2027"
		workbook.active.append(["Date", "Holiday Name"])
		workbook.active.append([datetime(2027, 1, 26), "Republic Day"])
		optional = workbook.create_sheet("Optional Holidays 2027")
		optional.append(["Date", "Holiday Name"])
		optional.append([datetime(2027, 1, 1), "New Year"])
		output = BytesIO()
		workbook.save(output)

		for source in ("Govt", "Optional"):
			import_holidays(self.upload("both.xlsx", output.getvalue()), source)
		found = {(row.source, row.holiday_name) for row in get_holidays()}
		self.assertEqual(found, {("Govt", "Republic Day"), ("Optional", "New Year")})

	def test_import_rejects_bad_files(self):
		for content in ("Foo,Bar\n1,2\n", "Date,Holiday Name\nnot a date,Diwali\n", "Date,Holiday Name\n2027-01-01,\n"):
			with self.assertRaises(frappe.ValidationError):
				import_holidays(self.upload("bad.csv", content), "Govt")
		self.assertFalse(get_holidays())

	def test_move_changes_the_source_only_when_given(self):
		self.import_csv("2027-10-29,Diwali\n", "Optional")
		name = get_holidays()[0].name
		move_holidays([name], "Final")
		self.assertEqual(get_holidays()[0].source, "Optional")
		move_holidays([name], "Undecided", "Govt")
		self.assertEqual((get_holidays()[0].source, get_holidays()[0].status), ("Govt", "Undecided"))

	def test_paste_with_and_without_header(self):
		paste_holidays("Date\tHoliday Name\r\n22-Jan-2027\tChherchhera\r\n", "Govt")
		paste_holidays("1\tHoli\tMonday\t22/03/2027\n2\tPola\tTuesday\t31/08/2027\n", "Optional")
		paste_holidays("Friday\t29-10-2027\tDiwali", "Govt")
		found = {(row.source, row.holiday_name, row.holiday_date) for row in get_holidays()}
		self.assertEqual(
			found,
			{
				("Govt", "Chherchhera", date(2027, 1, 22)),
				("Optional", "Holi", date(2027, 3, 22)),
				("Optional", "Pola", date(2027, 8, 31)),
				("Govt", "Diwali", date(2027, 10, 29)),
			},
		)

	def test_paste_rejects_dates_without_a_year(self):
		for text in ("22 Jan\tChherchhera", "Date\tHoliday Name\n22 Jan\tChherchhera", ""):
			with self.assertRaises(frappe.ValidationError):
				paste_holidays(text, "Govt")

	def test_download_has_only_final_holidays_and_one_row_per_date(self):
		self.import_csv("2027-01-15,Pongal\n2027-01-15,Guru Gobind Singh's Birthday\n2027-01-01,New Year\n")
		same_day = [row.name for row in get_holidays() if row.holiday_date == date(2027, 1, 15)]
		move_holidays(same_day, "Final")
		download_holidays("Final")
		self.assertEqual(
			frappe.response.filecontent.decode().splitlines(),
			["Date,Description", "2027-01-15,Guru Gobind Singh's Birthday / Pongal"],
		)

	def test_holidays_swap_decided_lists_and_keep_their_tag(self):
		self.import_csv("2027-10-29,Diwali\n")
		self.import_csv("2027-01-01,New Year\n", "Optional")
		names = {row.holiday_name: row.name for row in get_holidays()}
		move_holidays(list(names.values()), "Decided")
		move_holidays([names["Diwali"]], "Final Optional")
		move_holidays([names["New Year"]], "Final")

		found = {(row.holiday_name, row.status, row.source) for row in get_holidays()}
		self.assertEqual(found, {("Diwali", "Final Optional", "Govt"), ("New Year", "Final", "Optional")})
		download_holidays("Final")
		self.assertIn("New Year", frappe.response.filecontent.decode())

	def test_final_downloads_are_split_by_source(self):
		self.import_csv("2027-10-29,Diwali\n")
		self.import_csv("2027-08-31,Pola\n", "Optional")
		move_holidays([row.name for row in get_holidays()], "Decided")
		for board, expected in (("Final", "2027-10-29,Diwali"), ("Final Optional", "2027-08-31,Pola")):
			download_holidays(board)
			self.assertEqual(
				frappe.response.filecontent.decode().splitlines(), ["Date,Description", expected]
			)

	def test_clear_trash_deletes_only_trash(self):
		self.import_csv("2027-10-29,Diwali\n2027-08-31,Pola\n2027-03-22,Holi\n")
		names = {row.holiday_name: row.name for row in get_holidays()}
		move_holidays([names["Pola"]], "Trash")
		move_holidays([names["Holi"]], "Final")
		clear_trash()
		self.assertEqual({row.holiday_name for row in get_holidays()}, {"Diwali", "Holi"})

	def test_restore_brings_back_cleared_holidays_once(self):
		self.import_csv("2027-10-29,Diwali\n2027-08-31,Pola\n2027-03-22,Holi\n")
		names = {row.holiday_name: row.name for row in get_holidays()}
		move_holidays([names["Diwali"], names["Pola"]], "Trash")
		clear_trash()
		self.import_csv("2027-08-31,Pola\n")

		self.assertEqual(restore_cleared_holidays(), 1)
		self.assertEqual(restore_cleared_holidays(), 0)
		found = sorted((row.holiday_name, row.status) for row in get_holidays())
		self.assertEqual(found, [("Diwali", "Trash"), ("Holi", "Undecided"), ("Pola", "Undecided")])

	def test_restore_ignores_holidays_deleted_from_other_boards(self):
		self.import_csv("2027-10-29,Diwali\n")
		frappe.delete_doc("Govt Holiday", get_holidays()[0].name)
		self.assertEqual(restore_cleared_holidays(), 0)

	def test_user_without_role_is_refused(self):
		self.import_csv("2027-10-29,Diwali\n")
		name = get_holidays()[0].name
		with self.set_user("Guest"), self.assertRaises(frappe.PermissionError):
			move_holidays([name], "Final")
		with self.set_user("Guest"), self.assertRaises(frappe.PermissionError):
			clear_trash()
		with self.set_user("Guest"), self.assertRaises(frappe.PermissionError):
			restore_cleared_holidays()
