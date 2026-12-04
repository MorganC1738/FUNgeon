import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

import arcade

import fungeon_index
from fungeon_index import (
    ItemIndexView,
    item_catalog,
    item_details,
    record_discoveries,
    record_discovery,
)
from fungeon_loot import ARMOR, ITEMS, WEAPONS
from fungeon_loot import GroundItem
from fungeon_main import GameView, MenuView


class ItemIndexTests(unittest.TestCase):
    def setUp(self):
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.index_path = Path(self.temporary_directory.name) / "index.json"
        self.path_patcher = patch.object(fungeon_index, "INDEX_PATH", self.index_path)
        self.path_patcher.start()

    def tearDown(self):
        self.path_patcher.stop()
        self.temporary_directory.cleanup()

    def test_discoveries_persist_without_duplicates_and_ignore_removed_catalog_entries(self):
        self.assertEqual(fungeon_index.discovered_items(), set())

        record_discovery("training sword")
        record_discovery("training sword")
        self.assertEqual(
            json.loads(self.index_path.read_text(encoding="utf-8")),
            ["training sword"],
        )

        self.index_path.write_text(
            json.dumps(["training sword", "no longer in catalog"]),
            encoding="utf-8",
        )
        self.assertEqual(fungeon_index.discovered_items(), {"training sword"})

    def test_bulk_discovery_records_all_granted_items(self):
        record_discoveries({"training sword", "glasswing rapier"})

        self.assertEqual(
            fungeon_index.discovered_items(),
            {"training sword", "glasswing rapier"},
        )

    def test_catalog_includes_weapons_armor_and_consumables(self):
        entries = item_catalog()
        self.assertEqual(
            sum(category == "WEAPONS" for category, _, _ in entries),
            len(WEAPONS),
        )
        self.assertEqual(
            sum(category == "ARMOR" for category, _, _ in entries),
            len(ARMOR),
        )
        self.assertEqual(
            sum(category == "CONSUMABLES" for category, _, _ in entries),
            len(ITEMS),
        )

    def test_catalog_is_ordered_by_rarity_then_alphabetically(self):
        entries = item_catalog()
        rarity_order = {
            rarity: index
            for index, rarity in enumerate(fungeon_index.RARITY_ORDER)
        }

        self.assertEqual(
            list(entries),
            sorted(
                entries,
                key=lambda entry: (
                    rarity_order[entry[2]["rarity"]],
                    entry[1].casefold(),
                ),
            ),
        )

    def test_selected_unlocked_item_shows_name_stats_and_ability(self):
        lines = item_details(
            "WEAPONS",
            "glasswing rapier",
            WEAPONS["glasswing rapier"],
        )
        self.assertIn("Damage: 34", lines)
        self.assertIn("Ability: Prismatic Lunge", lines)
        self.assertIn("Freeze enemies in a long arc", lines)

    def test_index_navigation_filter_scroll_and_return(self):
        return_view = object()
        view = ItemIndexView.__new__(ItemIndexView)
        view.return_view = return_view
        view.selected_category = "ALL"
        view.selected_index = 0
        view.scroll_offset = 0
        view.discovered = set()
        view.window = Mock()
        view.on_key_press(arcade.key.DOWN, 0)
        self.assertEqual(view.selected_index, 1)

        view.on_key_press(arcade.key.KEY_3, 0)
        self.assertEqual(view.selected_category, "ARMOR")
        self.assertEqual(view.selected_index, 0)
        view.on_mouse_scroll(100, 100, 0, -1)
        self.assertEqual(view.selected_index, 1)

        view.on_key_press(arcade.key.ESCAPE, 0)
        view.window.show_view.assert_called_once_with(return_view)

    def test_locked_items_are_labeled_and_drawn_in_muted_color(self):
        view = ItemIndexView.__new__(ItemIndexView)
        view.return_view = object()
        view.selected_category = "ALL"
        view.selected_index = 0
        view.scroll_offset = 0
        view.discovered = set()
        view.window = SimpleNamespace(width=800, height=600)
        calls = []

        with (
            patch.object(view, "clear"),
            patch("arcade.draw_text") as draw_text,
            patch("arcade.draw_rect_filled"),
            patch("arcade.draw_rect_outline"),
        ):
            draw_text.side_effect = lambda *args, **kwargs: calls.append(
                (args, kwargs)
            )
            view.on_draw()

        rendered = [args[0][0] for args in calls if args[0]]
        first_item_name = item_catalog()[0][1].title()
        self.assertIn(first_item_name, rendered)
        self.assertIn("LOCKED", rendered)
        locked_call = next(
            args
            for args, _ in calls
            if args and args[0] == first_item_name
        )
        self.assertEqual(locked_call[3], fungeon_index.LOCKED)
        self.assertIn("LOCKED", rendered)

    def test_main_menu_opens_the_index_and_explains_controls(self):
        menu = MenuView.__new__(MenuView)
        menu.showing_controls = False
        menu.level = object()
        menu.window = SimpleNamespace(
            width=800,
            height=600,
            show_view=Mock(),
        )

        with patch("fungeon_main.ItemIndexView") as index_view:
            menu.on_key_press(arcade.key.I, 0)

        index_view.assert_called_once_with(menu)
        menu.window.show_view.assert_called_once_with(index_view.return_value)

        with (
            patch.object(menu, "clear"),
            patch("arcade.draw_text") as draw_text,
            patch("arcade.draw_rect_filled"),
            patch("arcade.draw_rect_outline"),
        ):
            menu.on_draw()
        labels = [call.args[0] for call in draw_text.call_args_list]
        self.assertIn("ITEM INDEX", labels)
        self.assertTrue(any("I: Index" in label for label in labels))

    def test_picking_up_an_item_records_its_discovery(self):
        view = GameView.__new__(GameView)
        view.dev_console = SimpleNamespace(is_open=False)
        view.inventory_open = False
        view.inventory = {}
        view.player_x = 100
        view.player_y = 100
        view.show_status_message = Mock()
        item = GroundItem("thorn hook", 1, "common", 100, 100)
        view.ground_items = [item]
        with (
            patch.object(view, "closest_loot_in_range", return_value=item),
            patch("fungeon_main.record_discovery") as record,
        ):
            view.on_key_press(arcade.key.E, 0)

        record.assert_called_once_with("thorn hook")
        self.assertIn("thorn hook", view.inventory)

    def test_starting_weapon_is_recorded_when_a_run_starts(self):
        view = MenuView.__new__(MenuView)
        view.level = object()
        view.window = Mock()

        with (
            patch("fungeon_main.record_discovery") as record,
            patch("fungeon_main.GameView") as game_view,
        ):
            view.start_game()

        record.assert_called_once_with("training sword")
        view.window.show_view.assert_called_once_with(game_view.return_value)


if __name__ == "__main__":
    unittest.main()
