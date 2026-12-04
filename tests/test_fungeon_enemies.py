from contextlib import ExitStack
import unittest
from unittest.mock import patch
from types import SimpleNamespace

from fungeon_enemies import (
    BOSS_ATTACKS,
    ENEMY_TYPES,
    Boss,
    EnemyProjectile,
    create_enemy,
)
from fungeon_obstacles import BlockGrid


class EnemyAbilityTests(unittest.TestCase):
    def test_every_enemy_type_updates(self):
        grid = BlockGrid(800, 600)
        for enemy_type in ENEMY_TYPES:
            with self.subTest(enemy_type=enemy_type):
                enemy = create_enemy(enemy_type, 400, 450)
                for _ in range(60):
                    enemy.update(400, 100, 1 / 60, grid, [enemy])

    def test_every_enemy_type_draws(self):
        drawing_functions = (
            "arcade.draw_circle_filled",
            "arcade.draw_circle_outline",
            "arcade.draw_rect_filled",
            "arcade.draw_rect_outline",
            "arcade.draw_text",
            "arcade.draw_line",
        )
        with ExitStack() as stack:
            for function in drawing_functions:
                stack.enter_context(patch(function))
            for enemy_type in ENEMY_TYPES:
                with self.subTest(enemy_type=enemy_type):
                    create_enemy(enemy_type, 400, 450).draw()

    def test_enemy_attack_states_have_visible_labels(self):
        labels = []
        enemy = create_enemy("slime", 400, 400)
        drawing_functions = (
            "arcade.draw_circle_filled",
            "arcade.draw_circle_outline",
            "arcade.draw_rect_filled",
            "arcade.draw_rect_outline",
            "arcade.draw_text",
            "arcade.draw_line",
        )
        with ExitStack() as stack:
            for function in drawing_functions:
                mocked = stack.enter_context(patch(function))
                if function == "arcade.draw_text":
                    mocked.side_effect = lambda text, *args, **kwargs: labels.append(text)
            enemy.draw()
        self.assertFalse(any("LEAP" in label for label in labels))

        enemy.attack_warning = ("LEAP", 0.4, enemy.damage)
        labels.clear()
        with ExitStack() as stack:
            for function in drawing_functions:
                mocked = stack.enter_context(patch(function))
                if function == "arcade.draw_text":
                    mocked.side_effect = lambda text, *args, **kwargs: labels.append(text)
            enemy.draw()
        self.assertTrue(any("LEAP" in label for label in labels))
        self.assertTrue(any("DMG" in label for label in labels))

    def test_distinct_regular_enemy_abilities(self):
        wall_grid = BlockGrid(800, 600, [(9, 7)])
        bat = create_enemy("bat", 300, 300)
        bat.update(600, 300, 1.0, wall_grid)
        self.assertGreater(bat.center_x, 400)

        slime = create_enemy("slime", 400, 400)
        slime.update(400, 260, 1 / 60, BlockGrid(800, 600))
        self.assertGreater(slime.dash_windup_remaining, 0)

        skeleton = create_enemy("skeleton", 0, 0)
        skeleton.update(100, 0, 1 / 60)
        self.assertEqual(len(skeleton.projectiles), 0)
        self.assertEqual(skeleton.attack_warning[0], "VOLLEY")
        for _ in range(30):
            skeleton.update(100, 0, 1 / 60)
        self.assertEqual(len(skeleton.projectiles), 3)

        assassin = create_enemy("assassin", 300, 200)
        assassin.update(500, 200, 1 / 60)
        self.assertTrue(assassin.backstab_ready)
        self.assertGreater(assassin.center_x, 400)

        golem = create_enemy("golem", 400, 400)
        golem.take_damage(100)
        self.assertEqual(golem.health, 85)
        golem.center_x = 0
        golem.center_y = 0
        self.assertEqual(golem.update(50, 0, 1 / 60), 0)
        self.assertEqual(golem.attack_warning[0], "SHOCKWAVE")
        incoming_damage = 0
        for _ in range(30):
            incoming_damage += golem.update(50, 0, 1 / 60)
        self.assertEqual(incoming_damage, 34)

        spider = create_enemy("spider", 0, 0)
        spider.attack_timer = 1
        spider.projectiles.append(
            EnemyProjectile(
                0,
                0,
                1,
                0,
                100,
                9,
                spider.color,
                slow_duration=1.8,
            )
        )
        self.assertEqual(spider.update(10, 0, 0.1), 9)
        self.assertEqual(spider.player_slow_duration, 1.8)

        berserker = create_enemy("berserker", 0, 0)
        berserker.take_damage(60)
        self.assertTrue(berserker.raging)

        wall_grid = BlockGrid(800, 600, [(9, 7)])
        wraith = create_enemy("wraith", 300, 300)
        wraith.phase_active = True
        wraith.update(600, 300, 1.0, wall_grid)
        self.assertGreater(wraith.center_x, 360)
        wraith.take_damage(50)
        self.assertEqual(wraith.health, wraith.max_health - 20)

    def test_shaman_heals_nearby_allies(self):
        shaman = create_enemy("shaman", 100, 100)
        ally = create_enemy("slime", 120, 100)
        ally.health = 10
        shaman.heal_timer = 0

        shaman.update(700, 500, 1 / 60, allies=[shaman, ally])

        self.assertGreater(ally.health, 10)

    def test_sand_diver_warns_then_burrows_and_strikes_at_its_emergence(self):
        diver = create_enemy("sand_diver", 100, 100)
        grid = BlockGrid(800, 600)

        self.assertEqual(diver.update(120, 100, 0.1, grid), 0)
        self.assertTrue(diver.is_burrowed)
        self.assertEqual(diver.attack_warning[0], "BURROW")

        damage = diver.update(120, 100, 1.2, grid)

        self.assertFalse(diver.is_burrowed)
        self.assertEqual(damage, diver.damage)
        self.assertEqual(diver.attack_warning[0], "ERUPT")

    def test_spore_bomber_fires_a_radial_spore_burst(self):
        bomber = create_enemy("spore_bomber", 100, 100)
        bomber.attack_timer = 0

        bomber.update(250, 100, 1 / 60, BlockGrid(800, 600))

        self.assertEqual(len(bomber.projectiles), 8)
        self.assertTrue(all(projectile.radius == 8 for projectile in bomber.projectiles))


class BossAttackTests(unittest.TestCase):
    def test_unique_boss_patterns_include_turning_spiral_shots(self):
        leviathan = create_enemy("clockwork_leviathan", 400, 450)
        spiral_attack = leviathan.attack_scripts["phase_one"][0]

        leviathan._fire_boss_pattern(spiral_attack)

        self.assertEqual(len(leviathan.projectiles), spiral_attack["count"])
        self.assertEqual(
            len({projectile.turn_rate for projectile in leviathan.projectiles}),
            2,
        )
        self.assertTrue(all(projectile.turn_rate for projectile in leviathan.projectiles))

        matriarch = create_enemy("thorn_matriarch", 400, 450)
        lattice = matriarch.attack_scripts["phase_one"][0]
        self.assertEqual(lattice["pattern"], "lattice")
        self.assertEqual(len(matriarch._attack_angles(lattice)), lattice["count"])

    def test_dead_boss_clears_attack_effects_and_draws_nothing(self):
        boss = create_enemy("boss", 400, 450)
        boss.current_attack = BOSS_ATTACKS["boss"]["phase_one"][0]
        boss.current_attack_timer = 0.5
        boss.projectiles.append(
            EnemyProjectile(400, 450, 1, 0, 100, 10, boss.color)
        )
        boss.attack_warning = ("ATTACK", 0.5, 10)
        boss.phase_active = True
        boss.dash_windup_remaining = 0.5

        boss.take_damage(boss.max_health * 3)

        self.assertFalse(boss.is_alive)
        self.assertIsNone(boss.current_attack)
        self.assertEqual(boss.current_attack_timer, 0)
        self.assertEqual(boss.projectiles, [])
        self.assertIsNone(boss.attack_warning)
        self.assertFalse(boss.phase_active)
        self.assertEqual(boss.dash_windup_remaining, 0)

        with (
            patch("arcade.draw_circle_filled") as draw_circle,
            patch("arcade.draw_circle_outline") as draw_outline,
            patch("arcade.draw_rect_filled") as draw_rect,
            patch("arcade.draw_rect_outline") as draw_rect_outline,
            patch("arcade.draw_text") as draw_text,
            patch("arcade.draw_line") as draw_line,
        ):
            boss.draw()

        draw_circle.assert_not_called()
        draw_outline.assert_not_called()
        draw_rect.assert_not_called()
        draw_rect_outline.assert_not_called()
        draw_text.assert_not_called()
        draw_line.assert_not_called()

    def test_boss_telegraph_names_pattern_and_damage(self):
        boss = create_enemy("boss", 400, 450)
        boss.update(400, 80, 1.0, BlockGrid(800, 600), [boss])
        labels = []
        drawing_functions = (
            "arcade.draw_circle_filled",
            "arcade.draw_circle_outline",
            "arcade.draw_rect_filled",
            "arcade.draw_rect_outline",
            "arcade.draw_text",
            "arcade.draw_line",
        )
        with ExitStack() as stack:
            for function in drawing_functions:
                mocked = stack.enter_context(patch(function))
                if function == "arcade.draw_text":
                    mocked.side_effect = lambda text, *args, **kwargs: labels.append(text)
            boss.draw()
        self.assertTrue(any("WARNING:" in label for label in labels))
        self.assertTrue(any("SHOTS" in label and "DAMAGE" in label for label in labels))

    def test_boss_scripts_telegraph_fire_and_enrage(self):
        grid = BlockGrid(800, 600)
        for boss_type, script in BOSS_ATTACKS.items():
            with self.subTest(boss_type=boss_type):
                boss = create_enemy(boss_type, 400, 450)
                self.assertIsInstance(boss, Boss)
                self.assertGreaterEqual(boss.max_health, 1300)
                for phase in ("phase_one", "phase_two"):
                    self.assertTrue(script[phase])
                    for attack in script[phase]:
                        self.assertTrue(
                            {
                                "name",
                                "pattern",
                                "windup",
                                "cooldown",
                                "count",
                                "speed",
                                "damage",
                            }.issubset(attack)
                        )

                boss.update(400, 80, 1.0, grid, [boss])
                self.assertIsNotNone(boss.current_attack)
                for _ in range(70):
                    boss.update(400, 80, 1 / 60, grid, [boss])
                self.assertTrue(boss.projectiles)

                boss.take_damage(int(boss.max_health * 0.51) + 1)
                boss.update(400, 80, 1 / 60, grid, [boss])
                self.assertTrue(boss.second_phase)


if __name__ == "__main__":
    unittest.main()
