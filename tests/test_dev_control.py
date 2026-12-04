import unittest
from unittest.mock import Mock

import arcade
from pyglet.window import key as pyglet_key

from dev_control import DevConsole, parse_dev_command
from fungeon_main import GameView
from fungeon_loot import ARMOR, GroundItem, ITEMS, WEAPONS


class DevCommandTests(unittest.TestCase):
    def test_movement_reads_live_key_state_and_clears_on_deactivation(self):
        view = GameView.__new__(GameView)
        view.keyboard_state = pyglet_key.KeyStateHandler()
        view.window = Mock()
        self.assertEqual(view._movement_direction(), (0, 0))

        view.keyboard_state.on_key_press(arcade.key.D, 0)

        self.assertEqual(view._movement_direction(), (1, 0))

        view.on_hide_view()
        self.assertEqual(view._movement_direction(), (0, 0))
        view.window.remove_handlers.assert_called_once_with(view.keyboard_state)

        view.keyboard_state.on_key_press(arcade.key.W, 0)
        view.keyboard_state.on_key_press(arcade.key.A, 0)
        self.assertEqual(view._movement_direction(), (-1, 1))

    def test_spawn_parses_multiword_names_and_amount(self):
        weapon = parse_dev_command("spawn Glacier Fang")
        self.assertEqual(weapon.item, "glacier fang")
        self.assertEqual(weapon.amount, 1)

        consumable = parse_dev_command("  SPAWN  health potion 5 ")
        self.assertEqual(consumable.item, "health potion")
        self.assertEqual(consumable.amount, 5)

    def test_commands_report_help_items_and_invalid_requests(self):
        self.assertIn("spawn <item name>", parse_dev_command("help").message)
        self.assertTrue(parse_dev_command("give all").give_all)
        item_list = parse_dev_command("items").message
        self.assertIn("glacier fang", item_list)
        self.assertIn("health potion", item_list)
        self.assertIsNone(parse_dev_command("spawn not a real item").item)
        self.assertIsNone(parse_dev_command("spawn health potion 100").item)
        self.assertIsNone(parse_dev_command("python something").item)

    def test_items_command_remains_fully_visible_in_console_output(self):
        console = DevConsole()
        console.toggle()
        console.add_text("items")
        console.submit()
        displayed_output = " ".join(console.output_lines)

        for item_name in (*WEAPONS, *ITEMS, *ARMOR):
            with self.subTest(item=item_name):
                self.assertIn(item_name, displayed_output)

    def test_console_edits_and_limits_text(self):
        console = DevConsole()
        console.add_text("ignored")
        self.assertEqual(console.input_buffer, "")

        console.toggle()
        console.add_text("spawn healt")
        console.backspace()
        console.add_text("th potion")
        result = console.submit()
        self.assertEqual(result.item, "health potion")
        self.assertEqual(console.input_buffer, "")
        self.assertTrue(
            any(
                "Spawned 1x health potion." in line
                for line in console.output_lines
            )
        )

    def test_console_cannot_close_with_unsubmitted_input(self):
        console = DevConsole()
        console.toggle()
        console.add_text("help")

        self.assertFalse(console.try_close())
        self.assertTrue(console.is_open)
        self.assertEqual(console.input_buffer, "help")
        self.assertTrue(
            any("before closing" in line for line in console.output_lines)
        )

        console.submit()
        self.assertTrue(console.try_close())
        self.assertFalse(console.is_open)

    def test_game_console_spawns_ground_item_and_pauses_controls(self):
        view = GameView.__new__(GameView)
        view.dev_console = DevConsole()
        view.inventory_open = False
        view.inventory_menu_item = None
        view.ground_items = []
        view.player_x = 240
        view.player_y = 180

        view.on_key_press(arcade.key.P, 0)
        self.assertTrue(view.dev_console.is_open)
        view.on_update(1)
        view.on_text("spawn glacier fang 3")
        view.on_key_press(arcade.key.P, 0)
        self.assertTrue(view.dev_console.is_open)
        view.on_key_press(arcade.key.ESCAPE, 0)
        self.assertTrue(view.dev_console.is_open)
        self.assertEqual(view.dev_console.input_buffer, "spawn glacier fang 3")
        view.on_key_press(arcade.key.ENTER, 0)

        self.assertEqual(len(view.ground_items), 1)
        spawned = view.ground_items[0]
        self.assertIsInstance(spawned, GroundItem)
        self.assertEqual(
            (spawned.item, spawned.amount, spawned.rarity),
            ("glacier fang", 3, WEAPONS["glacier fang"]["rarity"]),
        )
        self.assertEqual((spawned.center_x, spawned.center_y), (240, 180))

        view.on_key_press(arcade.key.ESCAPE, 0)
        self.assertFalse(view.dev_console.is_open)

        view.on_key_press(arcade.key.P, 0)
        self.assertTrue(view.dev_console.is_open)
        view.on_key_press(arcade.key.P, 0)
        self.assertTrue(view.dev_console.is_open)
        view.on_key_press(arcade.key.ESCAPE, 0)
        self.assertFalse(view.dev_console.is_open)

    def test_give_all_command_grants_999_of_every_item(self):
        view = GameView.__new__(GameView)
        view.dev_console = DevConsole()
        view.dev_console.toggle()
        view.dev_console.add_text("give all")
        view.inventory = {}
        view.ground_items = []

        view.on_key_press(arcade.key.ENTER, 0)

        expected_names = set(WEAPONS) | set(ITEMS) | set(ARMOR)
        self.assertEqual(set(view.inventory), expected_names)
        for item_name in expected_names:
            with self.subTest(item=item_name):
                if item_name in WEAPONS:
                    expected_rarity = WEAPONS[item_name]["rarity"]
                elif item_name in ARMOR:
                    expected_rarity = ARMOR[item_name]["rarity"]
                else:
                    expected_rarity = ITEMS[item_name]["rarity"]
                self.assertEqual(view.inventory[item_name], (999, expected_rarity))
        self.assertEqual(view.ground_items, [])


if __name__ == "__main__":
    unittest.main()
