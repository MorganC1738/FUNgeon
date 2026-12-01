from contextlib import ExitStack
import unittest
from unittest.mock import patch

from fungeon_enemies import EnemyProjectile
from fungeon_main import GameView


class CombatUITests(unittest.TestCase):
    def test_player_attack_effects_do_not_display_messages(self):
        drawing_functions = (
            "arcade.draw_arc_outline",
            "arcade.draw_circle_filled",
            "arcade.draw_circle_outline",
            "arcade.draw_line",
            "arcade.draw_polygon_filled",
            "arcade.draw_polygon_outline",
            "arcade.draw_rect_filled",
            "arcade.draw_rect_outline",
            "arcade.draw_text",
        )
        for attack_type in ("slash", "stab", "slam", "spin"):
            with self.subTest(attack_type=attack_type):
                view = GameView.__new__(GameView)
                view.slash_elapsed = 0.05
                view.slash_angle = 0.4
                view.slash_type = attack_type
                view.slash_range = 110
                view.slash_width = 42
                view.slash_arc_angle = 90
                view.player_x = 400
                view.player_y = 300

                with ExitStack() as stack:
                    text_mock = None
                    for function in drawing_functions:
                        mocked = stack.enter_context(patch(function))
                        if function == "arcade.draw_text":
                            text_mock = mocked
                    view.draw_slash()

                text_mock.assert_not_called()

    def test_projectiles_draw_directional_and_distinct_web_cues(self):
        drawing_functions = (
            "arcade.draw_circle_filled",
            "arcade.draw_circle_outline",
            "arcade.draw_line",
        )
        for slow_duration in (0, 1.8):
            with self.subTest(slow_duration=slow_duration):
                projectile = EnemyProjectile(
                    200,
                    200,
                    1,
                    0,
                    200,
                    10,
                    (120, 180, 240),
                    slow_duration=slow_duration,
                )
                with ExitStack() as stack:
                    mocks = {
                        function: stack.enter_context(patch(function))
                        for function in drawing_functions
                    }
                    projectile.draw()
                self.assertGreaterEqual(mocks["arcade.draw_line"].call_count, 1)
                self.assertGreaterEqual(mocks["arcade.draw_circle_outline"].call_count, 1)
                if slow_duration:
                    self.assertGreater(
                        mocks["arcade.draw_line"].call_count,
                        1,
                    )


if __name__ == "__main__":
    unittest.main()
