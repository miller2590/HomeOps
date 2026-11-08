from __future__ import annotations

from nicegui import app, ui

from services.maintenance_service import MaintenanceService
from ui.dashboard import DashboardView
from ui.history_view import HistoryView
from ui.tasks_view import TasksView


def build_home_page(service: MaintenanceService) -> None:
    """Render the HomeOps dashboard page content."""
    dark_mode = ui.dark_mode(False)

    def toggle_theme() -> None:
        dark_mode.toggle()
        theme_toggle_button.text = "Light Mode" if dark_mode.value else "Dark Mode"
        theme_toggle_button.update()

    with ui.header(elevated=True).classes("items-center justify-between"):
        with ui.row().classes("items-center gap-3"):
            ui.image("/assets/images/HomeOpsLogo.png").classes("h-10 w-10")
            ui.label("HomeOps").classes("text-h6")
        theme_toggle_button = ui.button("", on_click=toggle_theme).props("flat color=white")
        theme_toggle_button.text = "Dark Mode"

    with ui.column().classes("w-full p-4 gap-4"):
        with ui.tabs().props("inline-label").classes("w-full") as tabs:
            dashboard_tab = ui.tab("Dashboard")
            tasks_tab = ui.tab("Maintenance Tasks")
            history_tab = ui.tab("History")

        with ui.tab_panels(tabs, value=dashboard_tab).props(
            "animated transition-prev=slide-left transition-next=slide-right"
        ).classes("w-full"):
            with ui.tab_panel(dashboard_tab):
                dashboard_view = DashboardView(service)

            def refresh_other_views() -> None:
                dashboard_view.refresh()
                history_view.refresh()

            with ui.tab_panel(tasks_tab):
                TasksView(service, on_data_changed=refresh_other_views)

            with ui.tab_panel(history_tab):
                history_view = HistoryView(service)


def setup_ui(service: MaintenanceService) -> None:
    """Register HomeOps pages and top-level navigation."""
    app.add_static_files("/assets", "assets")

    @ui.page("/")
    def home() -> None:
        build_home_page(service)


__all__ = ["build_home_page", "setup_ui"]
