import unittest
from unittest.mock import Mock, patch

import arcade

from fungeon_main import (
    HOW_TO_PLAY_CONTROLS,
    HOW_TO_PLAY_STEPS,
    MenuView,
)


class MenuHelpTests(unittest.TestCase):
    def setUp(self):
        self.view = MenuView.__new__(MenuView)
        self.view.showing_controls = False

    def test_help_page_opens_and_closes_from_keyboard(self):
        self.view.on_key_press(arcade.key.H, 0)
        self.assertTrue(self.view.showing_controls)

        self.view.on_key_press(arcade.key.ESCAPE, 0)
        self.assertFalse(self.view.showing_controls)

        self.view.showing_controls = True
        self.view.on_key_press(arcade.key.BACKSPACE, 0)
        self.assertTrue(self.view.showing_controls)
        self.view.on_key_press(arcade.key.H, 0)
        self.assertFalse(self.view.showing_controls)

    def test_escape_quits_from_the_main_menu(self):
        self.view.window = Mock()

        self.view.on_key_press(arcade.key.ESCAPE, 0)

        self.view.window.close.assert_called_once_with()

    def test_help_page_draws_every_control_and_progression_tip(self):
        with (
            patch("arcade.draw_text") as draw_text,
            patch("arcade.draw_rect_filled"),
            patch("arcade.draw_rect_outline"),
        ):
            self.view.draw_how_to_play(400, 300)

        rendered_text = {
            call.args[0]
            for call in draw_text.call_args_list
            if call.args and isinstance(call.args[0], str)
        }
        for binding, description in HOW_TO_PLAY_CONTROLS:
            with self.subTest(binding=binding):
                self.assertIn(binding, rendered_text)
                self.assertIn(description, rendered_text)
        for line in HOW_TO_PLAY_STEPS:
            if line:
                with self.subTest(line=line):
                    self.assertIn(line, rendered_text)
        self.assertNotIn("H", rendered_text)
        self.assertNotIn("Esc", rendered_text)
        self.assertNotIn("Enter / Space", rendered_text)
        self.assertIn("BACK", rendered_text)


if __name__ == "__main__":
    unittest.main()
