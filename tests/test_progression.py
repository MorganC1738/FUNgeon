import unittest
from unittest.mock import Mock

from fungeon_enemies import MIN_ENEMY_DAMAGE, BOSS_ATTACKS, Boss, create_enemy
from fungeon_level import DEFAULT_LEVEL_PATH, load_level, next_level_path
from fungeon_loot import ARMOR, CHEST_SPAWN_WEIGHTS, ITEMS, WEAPONS, chest_spawn_weights
from fungeon_main import GameView


class ProgressionTests(unittest.TestCase):
    def test_starting_room_has_only_two_slimes(self):
        starting_level = load_level()

        self.assertEqual(len(starting_level.enemies), 2)
        self.assertTrue(all(
            enemy_type == "slime"
            for enemy_type, _, _ in starting_level.enemies
        ))

    def test_room_selector_keeps_boss_arenas_out_of_normal_pool(self):
        normal_level = load_level(
            next_level_path(load_level().source_path, boss_room=False)
        )
        boss_level = load_level(
            next_level_path(load_level().source_path, boss_room=True)
        )

        self.assertFalse(any(
            enemy_type in BOSS_ATTACKS
            for enemy_type, _, _ in normal_level.enemies
        ))
        self.assertTrue(any(
            isinstance(create_enemy(enemy_type, x, y), Boss)
            for enemy_type, x, y in boss_level.enemies
        ))

    def test_authored_rooms_load_and_harder_content_is_floor_gated(self):
        levels = [
            load_level(path)
            for path in sorted(DEFAULT_LEVEL_PATH.parent.glob("level*.txt"))
        ]
        self.assertGreaterEqual(len(levels), 33)

        floor_one_enemy_types = {
            enemy_type
            for level in levels
            if level.min_floor <= 1
            for enemy_type, _, _ in level.enemies
        }
        self.assertTrue({
            "ember_hound",
            "rune_sentry",
            "crystal_turtle",
            "mire_oracle",
            "riftstalker",
            "cinder_queen",
            "sand_diver",
            "spore_bomber",
            "volt_monk",
            "clockwork_leviathan",
            "thorn_matriarch",
        }.isdisjoint(floor_one_enemy_types))
        floor_two_types = {
            enemy_type
            for level in levels
            if level.min_floor <= 2
            for enemy_type, _, _ in level.enemies
        }
        self.assertIn("ember_hound", floor_two_types)
        floor_three_bosses = {
            enemy_type
            for level in levels
            if level.min_floor <= 3
            for enemy_type, _, _ in level.enemies
            if enemy_type in BOSS_ATTACKS
        }
        self.assertIn("cinder_queen", floor_three_bosses)
        floor_four_types = {
            enemy_type
            for level in levels
            if level.min_floor <= 4
            for enemy_type, _, _ in level.enemies
        }
        self.assertTrue({
            "sand_diver",
            "spore_bomber",
            "clockwork_leviathan",
        }.issubset(floor_four_types))
        floor_six_bosses = {
            enemy_type
            for level in levels
            if level.min_floor <= 6
            for enemy_type, _, _ in level.enemies
            if enemy_type in BOSS_ATTACKS
        }
        self.assertIn("thorn_matriarch", floor_six_bosses)

    def test_new_equipment_and_consumables_are_in_the_catalogs(self):
        self.assertTrue({
            "thorn hook",
            "glasswing rapier",
            "comet glaive",
            "tempest longbow",
            "astral cleaver",
            "sunken pike",
            "undertaker's bell",
            "needle star",
            "last light",
        }.issubset(WEAPONS))
        self.assertTrue({
            "duelist's sash",
            "mirrorweave hood",
            "bastion harness",
            "phoenix mantle",
            "deep-time greaves",
            "duelist's clasp",
            "mirrorplate vest",
            "starwarden mantle",
            "graviton treads",
            "heart of the kiln",
            "wayfarer's hourglass",
        }.issubset(ARMOR))
        self.assertTrue({
            "ironbark tonic",
            "rally horn",
            "briar snare",
            "comet jar",
            "starroot elixir",
            "tether spool",
            "cinder seal",
            "soul lantern",
            "folded map",
        }.issubset(ITEMS))

    def test_only_high_tier_armor_regenerates_slowly(self):
        regeneration = [
            armor
            for armor in ARMOR.values()
            if armor["effect"] == "health_regeneration"
        ]

        self.assertTrue(regeneration)
        self.assertTrue(all(
            armor["rarity"] in ("legendary", "mythic")
            and armor["value"] <= 1.5
            for armor in regeneration
        ))

    def test_enemy_stats_start_low_and_ramp_over_time(self):
        view = GameView.__new__(GameView)
        view.elapsed_time = 0
        starting_health, starting_damage = view.enemy_stat_multipliers()
        view.elapsed_time = 600
        later_health, later_damage = view.enemy_stat_multipliers()
        view.elapsed_time = 100_000
        capped_health, capped_damage = view.enemy_stat_multipliers()

        self.assertLess(starting_health, 1)
        self.assertLess(starting_damage, 1)
        self.assertGreater(later_health, starting_health)
        self.assertGreater(later_damage, starting_damage)
        self.assertEqual(capped_health, 1.5)
        self.assertEqual(capped_damage, 2.0)

        weakened_slime = create_enemy(
            "slime",
            100,
            100,
            health_multiplier=starting_health,
            damage_multiplier=starting_damage,
        )
        self.assertLess(weakened_slime.max_health, 30)
        self.assertEqual(weakened_slime.damage, MIN_ENEMY_DAMAGE)
        starting_damage = weakened_slime.damage
        weakened_slime.apply_damage_multiplier(1.5)
        self.assertGreater(weakened_slime.damage, starting_damage)

        boss = create_enemy(
            "boss",
            100,
            100,
            health_multiplier=0.5,
            damage_multiplier=0.5,
        )
        self.assertEqual(boss.max_health, 675)
        boss._fire_boss_pattern(boss.attack_scripts["phase_one"][0])
        self.assertEqual(
            boss.projectiles[0].damage,
            round(boss.attack_scripts["phase_one"][0]["damage"] * 0.5),
        )

    def test_enemy_hits_never_fall_below_five_after_armor_reduction(self):
        view = GameView.__new__(GameView)
        view.health = 100
        view.shield = 0
        view.armor_slots = {}
        view.show_status_message = Mock()
        view._armor_effect_value = lambda effect: (
            50 if effect == "damage_reduction" else 0
        )

        view.damage_player(4)

        self.assertEqual(view.health, 95)

    def test_chest_rarity_improves_as_rooms_are_cleared(self):
        starting_weights = chest_spawn_weights(0)
        halfway_weights = chest_spawn_weights(5)
        mature_weights = chest_spawn_weights(10)

        self.assertEqual(starting_weights["common"], 1000)
        self.assertTrue(all(
            starting_weights[rarity] == 0
            for rarity in ("uncommon", "rare", "epic", "legendary")
        ))
        self.assertGreater(halfway_weights["uncommon"], 0)
        self.assertGreater(halfway_weights["epic"], 0)
        self.assertEqual(mature_weights, CHEST_SPAWN_WEIGHTS)

    def test_boss_every_five_normal_clears_and_increments_floor_afterward(self):
        view = GameView.__new__(GameView)
        view.level = load_level()
        view.floor = 1
        view.rooms_cleared = 0
        view.normal_rooms_since_boss = 0
        view.elapsed_time = 0
        view.player_slow_timer = 0
        view.ground_items = []
        view.status_messages = []
        view.window = Mock()

        for _ in range(5):
            view.enemies = []
            view.advance_to_next_room()

        self.assertEqual(view.floor, 1)
        self.assertEqual(view.rooms_cleared, 5)
        self.assertEqual(view.normal_rooms_since_boss, 0)
        self.assertTrue(any(isinstance(enemy, Boss) for enemy in view.enemies))

        view.advance_to_next_room()

        self.assertEqual(view.floor, 2)
        self.assertEqual(view.rooms_cleared, 6)
        self.assertFalse(any(isinstance(enemy, Boss) for enemy in view.enemies))


if __name__ == "__main__":
    unittest.main()
