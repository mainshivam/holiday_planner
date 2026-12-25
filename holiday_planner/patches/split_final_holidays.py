import frappe


def execute():
	"""Final held both decided lists before the Optional list got its own status."""
	frappe.db.set_value(
		"Govt Holiday", {"status": "Final", "source": "Optional"}, "status", "Final Optional"
	)
