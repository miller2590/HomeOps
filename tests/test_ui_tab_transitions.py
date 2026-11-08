import asyncio
from pathlib import Path

from nicegui import ui
from nicegui.testing import user_simulation

from services.database_manager_service import DatabaseManager
from services.maintenance_service import MaintenanceService
from ui import build_home_page


TAB_ORDER = ["Dashboard", "Maintenance Tasks", "History"]


async def _load_page_components(tmp_path: Path) -> tuple[ui.tab_panels, list[ui.tab]]:
    service = MaintenanceService(DatabaseManager(db_path=tmp_path / "homeops_ui_test.db"))

    def root() -> None:
        build_home_page(service)

    async with user_simulation(root) as user:
        await user.open("/")
        tab_panels = next(iter(user.find(kind=ui.tab_panels).elements))
        tabs = sorted(user.find(kind=ui.tab).elements, key=lambda tab: tab.id)
        return tab_panels, tabs


def _transition_for_move(
    panel_order: list[str],
    transitions: dict[str, str],
    from_tab: str,
    to_tab: str,
) -> str:
    from_index = panel_order.index(from_tab)
    to_index = panel_order.index(to_tab)
    return transitions["next"] if to_index > from_index else transitions["prev"]


def test_home_tabs_and_panels_share_expected_order(tmp_path: Path) -> None:
    tab_panels, tabs = asyncio.run(_load_page_components(tmp_path))

    tab_order = [tab.props["name"] for tab in tabs]
    panel_order = [
        panel.props["name"]
        for panel in tab_panels.default_slot.children
        if isinstance(panel, ui.tab_panel)
    ]

    assert tab_order == TAB_ORDER
    assert panel_order == TAB_ORDER


def test_tab_transition_directions_match_navigation_requirements(tmp_path: Path) -> None:
    tab_panels, _ = asyncio.run(_load_page_components(tmp_path))
    transitions = {
        "prev": tab_panels.props["transition-prev"],
        "next": tab_panels.props["transition-next"],
    }
    panel_order = [
        panel.props["name"]
        for panel in tab_panels.default_slot.children
        if isinstance(panel, ui.tab_panel)
    ]

    expected = {
        ("Dashboard", "Maintenance Tasks"): "slide-right",
        ("Dashboard", "History"): "slide-right",
        ("History", "Maintenance Tasks"): "slide-left",
        ("History", "Dashboard"): "slide-left",
        ("Maintenance Tasks", "History"): "slide-right",
        ("Maintenance Tasks", "Dashboard"): "slide-left",
    }

    for (from_tab, to_tab), expected_transition in expected.items():
        actual_transition = _transition_for_move(
            panel_order=panel_order,
            transitions=transitions,
            from_tab=from_tab,
            to_tab=to_tab,
        )
        assert actual_transition == expected_transition
