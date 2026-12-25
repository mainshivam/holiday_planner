# Holiday Planner

One page to choose the company holidays from the government lists.

1. Open `/holidays` as a System Manager.
2. Import the govt list and the optional govt list. Use a CSV or XLSX file with the columns `Date` and `Holiday Name`. In a workbook with two sheets, the sheet with "optional" in its title goes to the optional list. You can also click **Paste** and paste cells copied from Excel. Dates need a year, and `02-10-2027` means 2 October.
3. Send each holiday to **Decided** or **Not needed**. In Decided Holidays, a govt holiday starts in Final and an optional one in Optional. Drag it to the other list to change that. Its Govt or Optional tag stays. Use the buttons, or drag rows to any column. Tick several rows to drag them together. A holiday that you drop on a govt list joins that list. **Clear** deletes the holidays in Not needed, and the restore button next to it brings them back. The database stores their status as `Trash`.
4. Download a CSV file from the Final or Optional heading in Decided Holidays. Each file is for the Holidays table of a Holiday List in Frappe HR. Holidays on the same date share one row, because a Holiday List rejects repeated dates.

The Holidays table shows its upload button only when **Allow Bulk Edit** is on. Set it once in Customize Form: Holiday List, field Holidays.

## Development

```sh
cd frontend
yarn install
yarn build
```

Run the tests:

```sh
bench --site holiday-list.localhost run-tests --app holiday_planner
```
