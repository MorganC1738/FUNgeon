from contextlib import ExitStack
import unittest
from types import SimpleNamespace
from unittest.mock import patch

import arcade

from fungeon_UI import FungeonUI
from fungeon_main import GameView
from fungeon_enemies import create_enemy
from fungeon_obstacles import BlockGrid
from fungeon_loot import (
    ARMOR,
    ARMOR_BY_RARITY,
    ARMOR_BY_TYPE,
    ITEMS,
    ITEMS_BY_RARITY,
    WEAPONS,
    WEAPONS_BY_RARITY,
)


class InventoryLayoutTests(unittest.TestCase):
    def setUp(self):
        self.ui = FungeonUI()
        self.inventory = {
            f"item {index}": (index + 1, "rare")
            for index in range(14)
        }

    def test_inventory_grid_hit_testing_and_scroll(self):
        grid_left, card_width, card_height, row_height, grid_top, _ = (
            self.ui._inventory_grid_metrics(800, 600)
        )
        first_row_y = grid_top - card_height
        self.assertEqual(
            self.ui.inventory_item_at(
                grid_left + card_width / 2,
                first_row_y + card_height / 2,
                800,
                600,
                self.inventory,
            ),
            "item 0",
        )
        self.assertEqual(
            self.ui.inventory_item_at(
                grid_left + card_width + 12 + card_width / 2,
                first_row_y + card_height / 2,
                800,
                600,
                self.inventory,
            ),
            "item 1",
        )
        self.assertEqual(
            self.ui.inventory_scroll_limit(800, 600, self.inventory),
            2,
        )
        self.assertEqual(
            self.ui.inventory_item_at(
                grid_left + card_width / 2,
                first_row_y + card_height / 2,
                800,
                600,
                self.inventory,
                scroll_offset=1,
            ),
            "item 2",
        )

    def test_player_diagram_equipment_slots_are_clickable(self):
        self.assertEqual(self.ui.equipment_slot_at(525, 396, 800, 600), 1)
        self.assertEqual(self.ui.equipment_slot_at(713, 396, 800, 600), 2)
        self.assertEqual(self.ui.equipment_slot_at(620, 258, 800, 600), "belt")
        self.assertIsNone(self.ui.equipment_slot_at(620, 150, 800, 600))

    def test_inventory_overlay_draws_with_items_and_equipment(self):
        draw_functions = (
            "arcade.draw_circle_filled",
            "arcade.draw_circle_outline",
            "arcade.draw_line",
            "arcade.draw_rect_filled",
            "arcade.draw_rect_outline",
            "arcade.draw_text",
        )
        inventory = {
            **{
                name: (1, definition["rarity"])
                for name, definition in list(WEAPONS.items())[:5]
            },
            **{
                name: (2, definition["rarity"])
                for name, definition in list(ITEMS.items())[:5]
            },
        }
        with ExitStack() as stack:
            for function in draw_functions:
                stack.enter_context(patch(function))
            self.ui.draw_inventory(
                800,
                600,
                inventory,
                {1: "training sword"},
                "training sword",
                scroll_offset=1,
            )

    def test_selected_weapon_ability_is_equipment_gated_and_has_cooldown(self):
        view = GameView.__new__(GameView)
        view.ui = FungeonUI()
        view.inventory = {
            "training sword": (1, "common"),
            "glacier fang": (1, "epic"),
        }
        view.slot_items = {1: "training sword", 2: "glacier fang"}
        view.weapon_ability_cooldowns = {}
        view.weapon_ability_effects = []
        view.player_x = 100
        view.player_y = 100

        with patch.object(view, "show_status_message") as status, patch.object(
            view,
            "_stun_enemies_in_radius",
        ) as stun:
            self.assertFalse(view.activate_weapon_ability())
            stun.assert_not_called()
            status.reset_mock()

            view.ui.select_slot(2)
            self.assertTrue(view.activate_weapon_ability())
            stun.assert_called_once_with(170, 1.4, 38)
            self.assertEqual(view.weapon_ability_cooldowns["glacier fang"], 10)
            status.assert_not_called()

            self.assertFalse(view.activate_weapon_ability())
            stun.assert_called_once()

    def test_weapon_ability_requires_weapon_to_remain_in_inventory(self):
        view = GameView.__new__(GameView)
        view.ui = FungeonUI()
        view.ui.select_slot(2)
        view.inventory = {"training sword": (1, "common")}
        view.slot_items = {2: "glacier fang"}
        view.weapon_ability_cooldowns = {}

        with patch.object(view, "show_status_message"), patch.object(
            view,
            "_stun_enemies_in_radius",
        ) as stun:
            self.assertFalse(view.activate_weapon_ability())
        stun.assert_not_called()
        self.assertEqual(view.weapon_ability_cooldowns, {})

    def test_each_weapon_ability_effect_activates(self):
        for weapon_name in (
            "glacier fang",
            "sunflare bow",
            "rift cleaver",
            "worldsplitter",
            "sunken pike",
            "undertaker's bell",
            "needle star",
            "last light",
        ):
            with self.subTest(weapon=weapon_name):
                view = GameView.__new__(GameView)
                view.ui = FungeonUI()
                view.inventory = {weapon_name: (1, WEAPONS[weapon_name]["rarity"])}
                view.slot_items = {1: weapon_name}
                view.weapon_ability_cooldowns = {}
                view.weapon_ability_effects = []
                view.explosion_effects = []
                view.chain_lightning_effects = []
                view.player_x = 100
                view.player_y = 100
                view.enemies = []
                view.block_grid = SimpleNamespace(blocked_cells=[])
                view.window = SimpleNamespace(width=800, height=600)

                with (
                    patch.object(view, "_stun_enemies_in_radius"),
                    patch.object(view, "_damage_enemies_in_radius"),
                    patch.object(view, "_piercing_line"),
                    patch.object(view, "_soul_siphon"),
                ):
                    self.assertTrue(view.activate_weapon_ability())

                self.assertEqual(
                    view.weapon_ability_cooldowns[weapon_name],
                    WEAPONS[weapon_name]["ability"]["cooldown"],
                )

    def test_new_gear_has_valid_rarity_pools_and_ability_details(self):
        for rarity, names in WEAPONS_BY_RARITY.items():
            with self.subTest(kind="weapon", rarity=rarity):
                self.assertTrue(names)
                self.assertTrue(all(WEAPONS[name]["rarity"] == rarity for name in names))
        for rarity, names in ITEMS_BY_RARITY.items():
            with self.subTest(kind="item", rarity=rarity):
                self.assertTrue(names)
                self.assertTrue(all(ITEMS[name]["rarity"] == rarity for name in names))

        description = self.ui._item_description("glacier fang", 1)
        self.assertIn("Q: Glacial Nova", description)
        self.assertIn("Freeze and wound enemies around you", description)

    def test_active_effect_hud_shows_movement_and_weapon_ability_state(self):
        with (
            patch("arcade.draw_rect_filled"),
            patch("arcade.draw_rect_outline"),
            patch("arcade.draw_text") as draw_text,
        ):
            FungeonUI().draw_active_effects(
                800,
                12,
                0,
                0,
                0.4,
                7,
                "Worldquake",
                5,
            )

        labels = [call.args[0] for call in draw_text.call_args_list]
        self.assertIn("SWIFT +40% 7.0s", labels)
        self.assertIn("Q  Worldquake  5.0s", labels)


class InventoryInteractionTests(unittest.TestCase):
    def setUp(self):
        self.view = GameView.__new__(GameView)
        self.view.inventory = {
            "training sword": (1, "common"),
            "rusty dagger": (1, "common"),
        }
        self.view.slot_items = {1: "training sword", 2: "rusty dagger"}
        self.view.inventory_menu_item = "training sword"
        self.view.status_messages = []

    def test_equipping_swaps_the_occupied_slot(self):
        with patch.object(self.view, "show_status_message"):
            self.view._handle_inventory_slot_click(2)

        self.assertEqual(self.view.slot_items, {
            1: "rusty dagger",
            2: "training sword",
        })
        self.assertIsNone(self.view.inventory_menu_item)

    def test_clicking_occupied_slot_without_selection_unequips(self):
        self.view.inventory_menu_item = None
        with patch.object(self.view, "show_status_message"):
            self.view._handle_inventory_slot_click(1)

        self.assertEqual(self.view.slot_items, {2: "rusty dagger"})

    def test_armor_slots_reject_wrong_type_and_hotbar_equip(self):
        self.view.inventory = {"leather mask": (1, "common")}
        self.view.armor_slots = {}
        self.view.base_max_health = 100
        self.view.max_health = 100
        self.view.health = 100
        self.view.inventory_menu_item = "leather mask"

        with patch.object(self.view, "show_status_message"):
            self.view._handle_inventory_slot_click("belt")
        self.assertEqual(self.view.armor_slots, {})

        self.view.inventory_menu_item = "leather mask"
        with patch.object(self.view, "show_status_message"):
            self.view._handle_inventory_slot_click("mask")
        self.assertEqual(self.view.armor_slots, {"mask": "leather mask"})
        self.assertEqual(self.view.max_health, 110)
        self.assertEqual(self.view.health, 110)

        self.view.inventory_menu_item = "leather mask"
        with patch.object(self.view, "show_status_message"):
            self.view._handle_inventory_slot_click(1)
        self.assertNotIn("leather mask", self.view.slot_items.values())

    def test_phase_boots_flicker_teleports_and_has_cooldown(self):
        view = GameView.__new__(GameView)
        view.armor_slots = {"boots": "phase boots"}
        view.armor_ability_cooldowns = {}
        view.inventory = {"phase boots": (1, "rare")}
        view.player_x = 100
        view.player_y = 100
        view.slash_angle = 0
        view.window = SimpleNamespace(width=800, height=600)
        view.block_grid = SimpleNamespace(
            blocked_cells=[],
            collides_circle=lambda x, y, radius: False,
        )
        view.weapon_ability_effects = []

        self.assertTrue(view.activate_armor_ability("boots"))
        self.assertEqual(view.player_x, 320)
        self.assertEqual(view.player_y, 100)
        self.assertEqual(view.armor_ability_cooldowns["phase boots"], 8)

    def test_armor_abilities_have_independent_number_keys(self):
        view = GameView.__new__(GameView)
        view.dev_console = SimpleNamespace(is_open=False)
        view.inventory_open = False
        with patch.object(view, "activate_armor_ability") as activate:
            for key, armor_type in (
                (arcade.key.KEY_3, "mask"),
                (arcade.key.KEY_4, "belt"),
                (arcade.key.KEY_5, "boots"),
            ):
                view.on_key_press(key, 0)
                activate.assert_called_with(armor_type)

    def test_hud_lists_each_armor_ability_with_its_own_key(self):
        with (
            patch("arcade.draw_rect_filled"),
            patch("arcade.draw_rect_outline"),
            patch("arcade.draw_text") as draw_text,
        ):
            FungeonUI().draw_active_effects(
                800,
                0,
                0,
                0,
                armor_abilities=[
                    ("3", "Blood Pulse", 0),
                    ("4", "Fortify", 4),
                    ("5", "Flicker", 0),
                ],
            )
        labels = [call.args[0] for call in draw_text.call_args_list]
        self.assertIn("3  Blood Pulse  READY", labels)
        self.assertIn("4  Fortify  4.0s", labels)
        self.assertIn("5  Flicker  READY", labels)

    def test_armor_catalog_has_three_types_unique_tiers_and_abilities(self):
        for armor_type in ("mask", "belt", "boots"):
            self.assertTrue(ARMOR_BY_TYPE[armor_type])
        for rarity, names in ARMOR_BY_RARITY.items():
            self.assertTrue(names)
            self.assertTrue(all(ARMOR[name]["rarity"] == rarity for name in names))
        self.assertGreater(ARMOR["void halo"]["health_bonus"], ARMOR["leather mask"]["health_bonus"])
        self.assertEqual(ARMOR["phase boots"]["ability"]["name"], "Flicker")
        self.assertEqual(ARMOR["chrono boots"]["ability"]["effect"], "flicker")
        abilities = [armor["ability"]["effect"] for armor in ARMOR.values() if "ability" in armor]
        self.assertGreaterEqual(len(set(abilities)), 8)

    def test_phase_exchange_swaps_positions_and_stuns_the_target(self):
        view = GameView.__new__(GameView)
        view.player_x, view.player_y = 100, 100
        view.window = SimpleNamespace(width=800, height=600)
        view.block_grid = BlockGrid(800, 600)
        view.chain_lightning_effects = []
        target = create_enemy("slime", 180, 100)
        view.enemies = [target]

        self.assertTrue(view._phase_exchange(200, 1.5))

        self.assertEqual((view.player_x, view.player_y), (180, 100))
        self.assertEqual((target.center_x, target.center_y), (100, 100))
        self.assertEqual(target.stunned_timer, 1.5)
        self.assertEqual(
            view.chain_lightning_effects[0][:4],
            (180, 100, 100, 100),
        )

    def test_piercing_line_hits_every_enemy_in_its_path(self):
        view = GameView.__new__(GameView)
        view.player_x, view.player_y = 100, 100
        view.slash_angle = 0
        view.chain_lightning_effects = []
        first = SimpleNamespace(
            is_alive=True, center_x=180, center_y=108, size=12
        )
        second = SimpleNamespace(
            is_alive=True, center_x=250, center_y=92, size=12
        )
        outside = SimpleNamespace(
            is_alive=True, center_x=200, center_y=180, size=12
        )
        view.enemies = [first, second, outside]
        with patch.object(view, "damage_enemy") as damage_enemy:
            self.assertTrue(view._piercing_line(200, 20, 50))

        self.assertEqual(damage_enemy.call_count, 2)
        damage_enemy.assert_any_call(first, 50)
        damage_enemy.assert_any_call(second, 50)

    def test_soul_siphon_damages_its_target_and_restores_health(self):
        view = GameView.__new__(GameView)
        view.player_x, view.player_y = 100, 100
        view.health, view.max_health = 20, 100
        view.armor_slots = {}
        view.score = 0
        view.chain_lightning_effects = []
        target = create_enemy("slime", 130, 100)
        view.enemies = [target]

        self.assertTrue(view._soul_siphon(100, 50))

        self.assertEqual(target.health, max(0, target.max_health - 50))
        self.assertEqual(view.health, 38)

    def test_parry_burst_shields_stuns_and_pushes_nearby_enemies(self):
        view = GameView.__new__(GameView)
        view.player_x, view.player_y = 100, 100
        view.armor_slots = {}
        view.score = 0
        view.shield = 0
        view.block_grid = BlockGrid(800, 600)
        view.explosion_effects = []
        target = create_enemy("slime", 130, 100)
        view.enemies = [target]

        view._parry_burst(50, 140)

        self.assertEqual(view.shield, 50)
        self.assertGreater(target.stunned_timer, 0)
        self.assertGreater(target.center_x, 130)
        self.assertEqual(len(view.explosion_effects), 1)

    def test_new_armor_abilities_dispatch_and_start_cooldowns(self):
        for armor_name, armor_type, effect_name in (
            ("duelist's clasp", "belt", "_phase_exchange"),
            ("mirrorplate vest", "belt", "_parry_burst"),
            ("starwarden mantle", "mask", "_phase_exchange"),
            ("heart of the kiln", "belt", "_parry_burst"),
            ("wayfarer's hourglass", "boots", "_phase_exchange"),
        ):
            with self.subTest(armor=armor_name):
                view = GameView.__new__(GameView)
                view.armor_slots = {armor_type: armor_name}
                view.armor_ability_cooldowns = {}
                with patch.object(view, effect_name) as effect:
                    self.assertTrue(view.activate_armor_ability(armor_type))
                effect.assert_called_once()
                self.assertEqual(
                    view.armor_ability_cooldowns[armor_name],
                    ARMOR[armor_name]["ability"]["cooldown"],
                )

    def test_new_consumables_apply_effects_and_are_consumed(self):
        for item_name, effect_name in (
            ("tether spool", "_phase_exchange"),
            ("cinder seal", "_parry_burst"),
            ("soul lantern", "_soul_siphon"),
            ("folded map", "_phase_exchange"),
        ):
            with self.subTest(item=item_name):
                view = GameView.__new__(GameView)
                view.inventory = {item_name: (1, ITEMS[item_name]["rarity"])}
                view.slot_items = {}
                with (
                    patch.object(view, effect_name),
                    patch.object(view, "show_status_message"),
                ):
                    self.assertTrue(view.use_inventory_item(item_name))
                self.assertNotIn(item_name, view.inventory)

    def test_mouse_wheel_scrolls_only_when_inventory_is_open(self):
        self.view.inventory.update(
            {
                f"item {index}": (1, "common")
                for index in range(14)
            }
        )
        self.view.inventory_open = True
        self.view.inventory_scroll_offset = 0
        self.view.ui = FungeonUI()
        self.view.window = SimpleNamespace(width=800, height=600)
        self.view.on_mouse_scroll(100, 100, 0, -1)
        self.assertEqual(self.view.inventory_scroll_offset, 1)

        self.view.inventory_open = False
        self.view.on_mouse_scroll(100, 100, 0, 1)
        self.assertEqual(self.view.inventory_scroll_offset, 1)


if __name__ == "__main__":
    unittest.main()
