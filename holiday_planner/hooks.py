app_name = "holiday_planner"
app_title = "Holiday Planner"
app_publisher = "BWH"
app_description = "Pick final holidays from govt holiday lists"
app_email = "dev@holiday-list.localhost"
app_license = "mit"

# Apps
# ------------------

# required_apps = []

# Each item in the list will be shown as an app in the apps page
# add_to_apps_screen = [
# 	{
# 		"name": "holiday_planner",
# 		"logo": "/assets/holiday_planner/logo.png",
# 		"title": "Holiday Planner",
# 		"route": "/holiday_planner",
# 		"has_permission": "holiday_planner.api.permission.has_app_permission",
# 	}
# ]

# The dock, the rail down the left of the desk, is a document rather than a hook. Author it in
# Manage Dock on a developer-mode site and press Export to App, and it is written to
# `holiday_planner/dock/holiday_planner/holiday_planner.json` for git to carry. An app that ships none has no
# rail: its sidebar gets a switcher in the header instead.
#
# A companion app, one that extends a host app rather than standing on its own, says so with
# `mount_on` on that same record, and its entries are appended to the host's rail. Mounting keeps
# the companion off the apps screen, so it takes precedence over any add_to_apps_screen above.

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
# app_include_css = "/assets/holiday_planner/css/holiday_planner.css"
# app_include_js = "/assets/holiday_planner/js/holiday_planner.js"

# include js, css files in header of web template
# web_include_css = "/assets/holiday_planner/css/holiday_planner.css"
# web_include_js = "/assets/holiday_planner/js/holiday_planner.js"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "holiday_planner/public/scss/website"

# include js, css files in header of web form
# webform_include_js = {"doctype": "public/js/doctype.js"}
# webform_include_css = {"doctype": "public/css/doctype.css"}

# include js in page
# page_js = {"page" : "public/js/file.js"}

# include js in doctype views
# doctype_js = {"doctype" : "public/js/doctype.js"}
# doctype_list_js = {"doctype" : "public/js/doctype_list.js"}
# doctype_kanban_js = {"doctype" : "public/js/doctype_kanban.js"}
# doctype_tree_js = {"doctype" : "public/js/doctype_tree.js"}
# doctype_calendar_js = {"doctype" : "public/js/doctype_calendar.js"}

# Svg Icons
# ------------------
# include app icons in desk
# app_include_icons = "holiday_planner/public/icons.svg"

# Home Pages
# ----------

# application home page (will override Website Settings)
# home_page = "login"

# website user home page (by Role)
# role_home_page = {
# 	"Role": "home_page"
# }

# Generators
# ----------

# automatically create page for each record of this doctype
# website_generators = ["Web Page"]

# automatically load and sync documents of this doctype from downstream apps
# importable_doctypes = [doctype_1]

# Jinja
# ----------

# add methods and filters to jinja environment
# jinja = {
# 	"methods": "holiday_planner.utils.jinja_methods",
# 	"filters": "holiday_planner.utils.jinja_filters"
# }

# Installation
# ------------

# before_install = "holiday_planner.install.before_install"
# after_install = "holiday_planner.install.after_install"

# Uninstallation
# ------------

# before_uninstall = "holiday_planner.uninstall.before_uninstall"
# after_uninstall = "holiday_planner.uninstall.after_uninstall"

# Integration Setup
# ------------------
# To set up dependencies/integrations with other apps
# Name of the app being installed is passed as an argument

# before_app_install = "holiday_planner.utils.before_app_install"
# after_app_install = "holiday_planner.utils.after_app_install"

# Integration Cleanup
# -------------------
# To clean up dependencies/integrations with other apps
# Name of the app being uninstalled is passed as an argument

# before_app_uninstall = "holiday_planner.utils.before_app_uninstall"
# after_app_uninstall = "holiday_planner.utils.after_app_uninstall"

# Build
# ------------------
# To hook into the build process

# after_build = "holiday_planner.build.after_build"

# To hook into the build process of other apps
# The list of apps being built is passed as an argument

# after_app_build = "holiday_planner.build.after_app_build"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "holiday_planner.notifications.get_notification_config"

# Awesome Bar
# -----------
# Extra search results: list of dicts with label, description, route, index.
# route: ["List", "ToDo"], "/desk/docs/some/page", or "https://example.com"
# awesomebar_search = ["holiday_planner.search.awesomebar_results"]

# Permissions
# -----------
# Permissions evaluated in scripted ways

# permission_query_conditions = {
# 	"Event": "frappe.desk.doctype.event.event.get_permission_query_conditions",
# }
#
# has_permission = {
# 	"Event": "frappe.desk.doctype.event.event.has_permission",
# }

# Document Events
# ---------------
# Hook on document methods and events

# doc_events = {
# 	"*": {
# 		"on_update": "method",
# 		"on_cancel": "method",
# 		"on_trash": "method"
# 	}
# }

# Scheduled Tasks
# ---------------

# scheduler_events = {
# 	"all": [
# 		"holiday_planner.tasks.all"
# 	],
# 	"daily": [
# 		"holiday_planner.tasks.daily"
# 	],
# 	"hourly": [
# 		"holiday_planner.tasks.hourly"
# 	],
# 	"weekly": [
# 		"holiday_planner.tasks.weekly"
# 	],
# 	"monthly": [
# 		"holiday_planner.tasks.monthly"
# 	],
# }

# Testing
# -------

# before_tests = "holiday_planner.install.before_tests"

# Extend DocType Class
# ------------------------------
#
# Specify custom mixins to extend the standard doctype controller.
# extend_doctype_class = {
# 	"Task": "holiday_planner.custom.task.CustomTaskMixin"
# }

# Overriding Methods
# ------------------------------
#
# override_whitelisted_methods = {
# 	"frappe.desk.doctype.event.event.get_events": "holiday_planner.event.get_events"
# }
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
# 	"Task": "holiday_planner.task.get_dashboard_data"
# }

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]

# Request Events
# ----------------
# before_request = ["holiday_planner.utils.before_request"]
# after_request = ["holiday_planner.utils.after_request"]

# Job Events
# ----------
# before_job = ["holiday_planner.utils.before_job"]
# after_job = ["holiday_planner.utils.after_job"]

# User Data Protection
# --------------------

# user_data_fields = [
# 	{
# 		"doctype": "{doctype_1}",
# 		"filter_by": "{filter_by}",
# 		"redact_fields": ["{field_1}", "{field_2}"],
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_2}",
# 		"filter_by": "{filter_by}",
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_3}",
# 		"strict": False,
# 	},
# 	{
# 		"doctype": "{doctype_4}"
# 	}
# ]

# Authentication and authorization
# --------------------------------

# auth_hooks = [
# 	"holiday_planner.auth.validate"
# ]

# on_social_login = "holiday_planner.auth.on_social_login"

# Automatically update python controller files with type annotations for this app.
# export_python_type_annotations = True

# default_log_clearing_doctypes = {
# 	"Logging DocType Name": 30  # days to retain logs
# }

# Translation
# ------------
# List of apps whose translatable strings should be excluded from this app's translations.
# ignore_translatable_strings_from = []


add_to_apps_screen = [
	{
		"name": "holiday_planner",
		"logo": "/assets/holiday_planner/frontend/favicon.svg",
		"title": "Holiday Planner",
		"route": "/holidays",
	}
]
