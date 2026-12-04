"""Arcade views and the main gameplay loop for FUNgeon."""

import math
import random

import arcade
from pyglet.window import key as pyglet_key

from dev_control import DevConsole
from fungeon_UI import FungeonUI
from fungeon_enemies import MIN_ENEMY_DAMAGE, Boss, create_enemy
from fungeon_index import ItemIndexView, record_discoveries, record_discovery
from fungeon_loot import (
    ARMOR,
    CHEST_HEIGHT,
    GroundItem,
    ITEMS,
    LOOT_ITEM_RADIUS,
    Chest,
    WEAPONS,
    spawn_loot,
)
from fungeon_level import Level, load_level, next_level_path
from fungeon_obstacles import BlockGrid


SCREEN_TITLE = "FUNgeon"

BACKGROUND = (24, 28, 42)
PANEL = (48, 56, 78)
ACCENT = (100, 220, 170)
TEXT = (240, 244, 255)
PLAYER_COLOR = (255, 190, 80)
PLAYER_SPEED = 260
CHEST_INTERACTION_RANGE = 90
LOOT_PICKUP_RANGE = 52
SLASH_DURATION = 0.24
DOOR_WIDTH = 110
DOOR_HEIGHT = 14
STATUS_FADE_START = 2.0
STATUS_FADE_END = 3.0
MAX_STATUS_MESSAGES = 5
STATUS_MESSAGE_LINE_HEIGHT = 24
BOMB_FUSE = 1.0
CHAIN_EFFECT_DURATION = 0.45
EXPLOSION_EFFECT_DURATION = 0.28
NORMAL_ROOMS_PER_BOSS = 5
ENEMY_HEALTH_START_MULTIPLIER = 0.65
ENEMY_HEALTH_PER_MINUTE = 0.10
ENEMY_HEALTH_MAX_MULTIPLIER = 1.5
ENEMY_DAMAGE_START_MULTIPLIER = 0.5
ENEMY_DAMAGE_PER_MINUTE = 0.12
ENEMY_DAMAGE_MAX_MULTIPLIER = 2.0

# Keep this guide in sync whenever gameplay controls or progression features change.
HOW_TO_PLAY_CONTROLS = (
    ("WASD / Arrow keys", "Move"),
    ("Left mouse click", "Attack toward cursor; use selected item"),
    ("Q", "Use selected-slot weapon ability"),
    ("E", "Open a nearby chest or pick up nearby loot"),
    ("1 / 2", "Select equipment slot"),
    ("3 / 4 / 5", "Use mask / belt / boots ability"),
    ("Tab", "Open or close inventory"),
    ("Click inventory item", "Select it; click a slot box to equip"),
    ("Click occupied slot", "Unequip when no inventory item is selected"),
    ("Mouse wheel (inventory)", "Scroll through your item list"),
    ("P", "Open the developer console; type help for test commands"),
    ("F", "Spawn a chest at your position"),
)

HOW_TO_PLAY_STEPS = (
    "- Open chests and collect dropped gear with E.",
    "- Equip gear in your inventory; use abilities.",
    "- Defeat every enemy to open the exit.",
    "- Enter the exit to continue to a new room.",
    "- Every 5 normal rooms leads to a boss.",
    "- Beat a boss to start a new floor.",
    "- New enemy groups unlock on later floors.",
    "- Enemies grow stronger; chests improve over time.",
)


class TimedBomb:
    """A dropped bomb with a visible blast radius and a one-second fuse."""

    def __init__(self, x, y, radius, damage):
        self.center_x = x
        self.center_y = y
        self.radius = radius
        self.damage = damage
        self.fuse_remaining = BOMB_FUSE

    def update(self, delta_time):
        self.fuse_remaining -= delta_time
        return self.fuse_remaining <= 0

    def draw(self):
        arcade.draw_circle_filled(
            self.center_x,
            self.center_y,
            7,
            (35, 38, 48),
        )
        arcade.draw_circle_outline(
            self.center_x,
            self.center_y,
            7,
            (255, 125, 70),
            border_width=2,
        )
        # Show the exact damage area while the bomb is armed.
        arcade.draw_circle_filled(
            self.center_x,
            self.center_y,
            self.radius,
            (255, 90, 45, 28),
        )
        arcade.draw_circle_outline(
            self.center_x,
            self.center_y,
            self.radius,
            (255, 135, 75, 190),
            border_width=3,
        )


class ExplosionEffect:
    """Brief expanding-looking ring marking where a bomb detonated."""

    def __init__(self, x, y, radius):
        self.center_x = x
        self.center_y = y
        self.radius = radius
        self.remaining = EXPLOSION_EFFECT_DURATION

    def draw(self):
        arcade.draw_circle_outline(
            self.center_x,
            self.center_y,
            self.radius,
            (255, 205, 95, 220),
            border_width=5,
        )


class MenuView(arcade.View):
    """Start screen that keeps the selected level for the new run."""

    def __init__(self, level: Level | None = None):
        super().__init__()
        self.level = level if level is not None else load_level()
        self.showing_controls = False

    def on_show_view(self):
        self.window.background_color = BACKGROUND

    def on_draw(self):
        self.clear()
        center_x = self.window.width / 2
        center_y = self.window.height / 2

        if self.showing_controls:
            self.draw_how_to_play(center_x, center_y)
            return

        arcade.draw_text(
            "FUNgeon",
            center_x,
            center_y + 115,
            TEXT,
            font_size=54,
            bold=True,
            anchor_x="center",
        )
        self.draw_menu_button(
            center_x,
            center_y - 5,
            250,
            58,
            "START GAME",
            ACCENT,
        )
        arcade.draw_text(
            "HOW TO PLAY",
            center_x,
            center_y - 86,
            TEXT,
            font_size=18,
            bold=True,
            anchor_x="center",
        )
        arcade.draw_text(
            "ITEM INDEX",
            center_x,
            center_y - 119,
            ACCENT,
            font_size=16,
            bold=True,
            anchor_x="center",
        )
        arcade.draw_text(
            "ENTER / SPACE: Start  |  H: Help  |  I: Index  |  ESC: Quit",
            center_x,
            center_y - 165,
            (180, 190, 210),
            font_size=14,
            anchor_x="center",
        )
        arcade.draw_text(
            "Browse the index with UP / DOWN or the mouse wheel; ESC returns.",
            center_x,
            center_y - 187,
            (180, 190, 210),
            font_size=10,
            anchor_x="center",
        )

    def draw_menu_button(self, x, y, width, height, label, color):
        arcade.draw_rect_filled(arcade.XYWH(x, y, width, height), PANEL)
        arcade.draw_rect_outline(
            arcade.XYWH(x, y, width, height),
            color,
            border_width=2,
        )
        arcade.draw_text(
            label,
            x,
            y - 11,
            color,
            font_size=21,
            bold=True,
            anchor_x="center",
        )

    def draw_how_to_play(self, center_x, center_y):
        arcade.draw_text(
            "HOW TO PLAY",
            center_x,
            center_y + 225,
            TEXT,
            font_size=34,
            bold=True,
            anchor_x="center",
        )

        left_x = center_x - 350
        right_x = center_x + 20
        arcade.draw_text(
            "CONTROLS",
            left_x,
            center_y + 170,
            ACCENT,
            font_size=19,
            bold=True,
        )
        arcade.draw_text(
            "PROGRESSION",
            right_x,
            center_y + 170,
            ACCENT,
            font_size=19,
            bold=True,
        )

        for index, (binding, description) in enumerate(HOW_TO_PLAY_CONTROLS):
            y = center_y + 132 - index * 22
            arcade.draw_text(
                binding,
                left_x,
                y,
                TEXT,
                font_size=12,
                bold=True,
            )
            arcade.draw_text(
                description,
                left_x,
                y - 13,
                (180, 190, 210),
                font_size=10,
            )

        for index, text in enumerate(HOW_TO_PLAY_STEPS):
            arcade.draw_text(
                text,
                right_x,
                center_y + 132 - index * 32,
                TEXT if text else (180, 190, 210),
                font_size=11,
            )

        self.draw_menu_button(
            center_x,
            center_y - 245,
            190,
            42,
            "BACK",
            ACCENT,
        )

    def start_game(self):
        record_discovery("training sword")
        self.window.show_view(GameView(self.level))

    def on_key_press(self, key, modifiers):
        if self.showing_controls:
            if key in (arcade.key.ESCAPE, arcade.key.H):
                self.showing_controls = False
        elif key == arcade.key.H:
            self.showing_controls = True
        elif key == arcade.key.I:
            self.window.show_view(ItemIndexView(self))
        elif key in (arcade.key.ENTER, arcade.key.SPACE):
            self.start_game()
        elif key == arcade.key.ESCAPE:
            self.window.close()

    def on_mouse_press(self, x, y, button, modifiers):
        if button != arcade.MOUSE_BUTTON_LEFT:
            return

        center_x = self.window.width / 2
        center_y = self.window.height / 2
        if self.showing_controls:
            inside_back = (
                center_x - 95 <= x <= center_x + 95
                and center_y - 266 <= y <= center_y - 224
            )
            if inside_back:
                self.showing_controls = False
            return

        start_button = (
            center_x - 125 <= x <= center_x + 125
            and center_y - 34 <= y <= center_y + 24
        )
        controls_button = (
            center_x - 125 <= x <= center_x + 125
            and center_y - 105 <= y <= center_y - 67
        )
        index_button = (
            center_x - 125 <= x <= center_x + 125
            and center_y - 138 <= y <= center_y - 100
        )
        if start_button:
            self.start_game()
        elif controls_button:
            self.showing_controls = True
        elif index_button:
            self.window.show_view(ItemIndexView(self))


class GameOverView(arcade.View):
    """End screen with restart and return-to-menu controls."""

    def __init__(self, level: Level):
        super().__init__()
        self.level = level

    def on_show_view(self):
        self.window.background_color = BACKGROUND

    def on_draw(self):
        self.clear()
        center_x = self.window.width / 2
        center_y = self.window.height / 2
        arcade.draw_text(
            "GAME OVER",
            center_x,
            center_y + 55,
            (240, 95, 105),
            font_size=48,
            bold=True,
            anchor_x="center",
        )
        arcade.draw_text(
            "Press ENTER to try again",
            center_x,
            center_y - 10,
            TEXT,
            font_size=20,
            anchor_x="center",
        )
        arcade.draw_text(
            "Press ESC to return to the menu",
            center_x,
            center_y - 50,
            TEXT,
            font_size=16,
            anchor_x="center",
        )

    def on_key_press(self, key, modifiers):
        if key in (arcade.key.ENTER, arcade.key.SPACE):
            self.window.show_view(GameView(load_level()))
        elif key == arcade.key.ESCAPE:
            self.window.show_view(MenuView(self.level))


class GameView(arcade.View):
    """Owns the current room state and connects input, game logic, and drawing."""

    def __init__(self, level: Level | None = None):
        super().__init__()
        self.level = level if level is not None else load_level()
        self.floor = 1
        self.rooms_cleared = 0
        self.normal_rooms_since_boss = 0
        self.elapsed_time = 0.0
        # Instantiate room entities from the parsed level spawn records.
        self.block_grid = BlockGrid(
            self.level.width,
            self.level.height,
            self.level.blocks,
        )
        self.player_x, self.player_y = self.level.player_start
        self.keyboard_state = pyglet_key.KeyStateHandler()
        self.chests = [
            Chest(x, y, rooms_cleared=self.rooms_cleared)
            for x, y in self.level.chests
        ]
        self.ground_items = []
        self.status_messages: list[tuple[str, float]] = []
        self.base_max_health = 100
        self.health = 100
        self.max_health = 100
        self.shield = 0
        self.player_slow_timer = 0
        self.damage_boost = 0
        self.damage_boost_timer = 0
        self.movement_boost = 0
        self.movement_boost_timer = 0
        self.active_bombs: list[TimedBomb] = []
        self.explosion_effects: list[ExplosionEffect] = []
        self.chain_lightning_effects: list[
            tuple[float, float, float, float, float]
        ] = []
        self.score = 0
        self.ui = FungeonUI()
        self.dev_console = DevConsole()
        self.inventory: dict[str, tuple[int, str]] = {
            "training sword": (
                1,
                WEAPONS["training sword"]["rarity"],
            )
        }
        self.inventory_open = False
        self.inventory_menu_item = None
        self.inventory_scroll_offset = 0
        self.slot_items: dict[int, str] = {1: "training sword"}
        self.armor_slots: dict[str, str] = {}
        self.weapon_ability_cooldowns: dict[str, float] = {}
        self.armor_ability_cooldowns: dict[str, float] = {}
        self.weapon_ability_effects: list[tuple[float, float, float, float]] = []
        self.enemies = self.create_room_enemies()
        self.slash_angle = 0
        self.slash_elapsed = SLASH_DURATION
        self.slash_type = "slash"
        self.slash_width = 0
        self.slash_arc_angle = 76
        self.attack_cooldown_remaining = 0
        self.slash_range = WEAPONS["training sword"]["range"]

    def on_show_view(self):
        self.window.background_color = BACKGROUND
        self.window.push_handlers(self.keyboard_state)

    def on_hide_view(self):
        self.keyboard_state.on_deactivate()
        self.window.remove_handlers(self.keyboard_state)

    def on_draw(self):
        # Draw the room and entities first, then HUD prompts and overlays.
        self.clear()
        self.block_grid.draw()
        arcade.draw_rect_filled(
            arcade.XYWH(self.window.width / 2, 36, self.window.width, 72),
            PANEL,
        )
        arcade.draw_text(
            "Move: WASD / arrows   Menu: ESC",
            20,
            24,
            TEXT,
            font_size=16,
        )
        arcade.draw_text(
            f"Floor: {self.floor}",
            20,
            self.window.height - 32,
            TEXT,
            font_size=18,
            bold=True,
        )
        arcade.draw_text(
            f"Score: {self.score}",
            20,
            self.window.height - 56,
            TEXT,
            font_size=14,
        )
        for chest in self.chests:
            chest.draw()
        for item in self.ground_items:
            item.draw()
        for enemy in self.enemies:
            enemy.draw()
        for bomb in self.active_bombs:
            bomb.draw()
        for effect in self.explosion_effects:
            effect.draw()
        for x, y, radius, remaining in self.weapon_ability_effects:
            alpha = round(220 * min(1, remaining / 0.5))
            arcade.draw_circle_filled(
                x,
                y,
                radius,
                (105, 205, 255, max(0, alpha // 5)),
            )
            arcade.draw_circle_outline(
                x,
                y,
                radius,
                (145, 225, 255, alpha),
                border_width=5,
            )
        self.draw_chain_lightning()
        for boss in self.enemies:
            if isinstance(boss, Boss) and boss.is_alive:
                boss.draw_health_bar(self.window.width, self.window.height)
        if self.room_is_cleared:
            self.draw_exit_door()
        arcade.draw_circle_filled(self.player_x, self.player_y, 22, PLAYER_COLOR)
        arcade.draw_circle_filled(self.player_x, self.player_y, 8, ACCENT)
        if self.player_slow_timer > 0:
            arcade.draw_circle_outline(
                self.player_x,
                self.player_y,
                29,
                (105, 220, 230),
                border_width=3,
            )
        self.draw_slash()
        self.ui.draw(
            self.window.width,
            self.window.height,
            self.health,
            self.max_health,
            self.inventory,
            self.slot_items,
        )
        selected_weapon = self.slot_items.get(self.ui.selected_slot)
        weapon_ability = (
            WEAPONS.get(selected_weapon, {}).get("ability")
            if selected_weapon in WEAPONS
            else None
        )
        armor_abilities = []
        for armor_type, key_name in (
            ("mask", "3"),
            ("belt", "4"),
            ("boots", "5"),
        ):
            armor_name, armor_ability = self._equipped_armor_ability(armor_type)
            if armor_ability:
                armor_abilities.append(
                    (
                        key_name,
                        armor_ability["name"],
                        getattr(self, "armor_ability_cooldowns", {}).get(
                            armor_name,
                            0,
                        ),
                    )
                )
        self.ui.draw_active_effects(
            self.window.width,
            self.shield,
            self.damage_boost,
            self.damage_boost_timer,
            self.movement_boost,
            self.movement_boost_timer,
            weapon_ability["name"] if weapon_ability else None,
            self.weapon_ability_cooldowns.get(selected_weapon, 0),
            armor_abilities=armor_abilities,
        )

        nearest_item = self.closest_loot_in_range()
        if nearest_item is not None:
            arcade.draw_text(
                f"Press E to pick up {nearest_item.item}",
                nearest_item.center_x,
                nearest_item.center_y + LOOT_ITEM_RADIUS + 10,
                ACCENT,
                font_size=16,
                bold=True,
                anchor_x="center",
            )
        else:
            nearby_chest = self.closest_chest_in_range()
            if nearby_chest is not None and not nearby_chest.is_open:
                arcade.draw_text(
                    f"Press E to open {nearby_chest.rarity} chest",
                    nearby_chest.center_x,
                    nearby_chest.center_y + CHEST_HEIGHT + 22,
                    TEXT,
                    font_size=16,
                    bold=True,
                    anchor_x="center",
                )
        for index, (message, elapsed) in enumerate(self.status_messages):
            if elapsed <= STATUS_FADE_START:
                status_alpha = 255
            else:
                fade_progress = (
                    (elapsed - STATUS_FADE_START)
                    / (STATUS_FADE_END - STATUS_FADE_START)
                )
                status_alpha = round(255 * (1 - fade_progress))
            arcade.draw_text(
                message,
                self.window.width / 2,
                96
                + (len(self.status_messages) - 1 - index)
                * STATUS_MESSAGE_LINE_HEIGHT,
                (*ACCENT, status_alpha),
                font_size=16,
                anchor_x="center",
            )
        if self.room_is_cleared and self.is_player_at_exit:
            arcade.draw_text(
                "Entering next room...",
                self.window.width / 2,
                self.window.height - 105,
                ACCENT,
                font_size=16,
                bold=True,
                anchor_x="center",
            )
        if self.inventory_open:
            self.ui.draw_inventory(
                self.window.width,
                self.window.height,
                self.inventory,
                self.slot_items,
                self.inventory_menu_item,
                self.inventory_scroll_offset,
                self.armor_slots,
            )
        if self.dev_console.is_open:
            self.dev_console.draw(self.window.width, self.window.height)

    def closest_chest_in_range(self):
        """Find the nearest chest the player can currently interact with."""
        # Track the winner in one pass instead of allocating and rescanning a list.
        nearest_chest = None
        interaction_range_squared = CHEST_INTERACTION_RANGE**2
        nearest_distance_squared = interaction_range_squared
        for chest in self.chests:
            distance_squared = (
                (self.player_x - chest.center_x) ** 2
                + (self.player_y - chest.center_y) ** 2
            )
            if distance_squared <= interaction_range_squared and (
                nearest_chest is None
                or distance_squared < nearest_distance_squared
            ):
                nearest_chest = chest
                nearest_distance_squared = distance_squared
        return nearest_chest

    @property
    def room_is_cleared(self):
        # An empty enemy list also counts as a cleared room.
        return all(not enemy.is_alive for enemy in self.enemies)

    @property
    def is_player_at_exit(self):
        return (
            abs(self.player_x - self.window.width / 2)
            <= DOOR_WIDTH / 2 + 22
            and self.player_y >= self.window.height - DOOR_HEIGHT - 22
        )

    def draw_exit_door(self):
        door_center_x = self.window.width / 2
        door_center_y = self.window.height - DOOR_HEIGHT / 2
        arcade.draw_rect_filled(
            arcade.XYWH(door_center_x, door_center_y, DOOR_WIDTH, DOOR_HEIGHT),
            (18, 22, 32),
        )
        arcade.draw_rect_outline(
            arcade.XYWH(door_center_x, door_center_y, DOOR_WIDTH, DOOR_HEIGHT),
            ACCENT,
            border_width=3,
        )
        arcade.draw_text(
            "EXIT - WALK INTO THE GLOW",
            door_center_x,
            self.window.height - DOOR_HEIGHT - 24,
            ACCENT,
            font_size=12,
            bold=True,
            anchor_x="center",
        )

    def advance_to_next_room(self):
        # Five normal room clears unlock a boss; beating one advances the floor.
        boss_room = any(isinstance(enemy, Boss) for enemy in self.enemies)
        if boss_room:
            self.floor += 1
            self.normal_rooms_since_boss = 0
            next_is_boss = False
        else:
            self.normal_rooms_since_boss += 1
            next_is_boss = (
                self.normal_rooms_since_boss >= NORMAL_ROOMS_PER_BOSS
            )
            if next_is_boss:
                self.normal_rooms_since_boss = 0
        self.rooms_cleared += 1

        # Replace room entities but retain player health, score, and equipment.
        next_path = next_level_path(
            self.level.source_path,
            boss_room=next_is_boss,
            floor=self.floor,
        )
        self.level = load_level(next_path)
        self.block_grid = BlockGrid(
            self.level.width,
            self.level.height,
            self.level.blocks,
        )
        self.player_x, self.player_y = self.level.player_start
        self.player_slow_timer = 0
        self.chests = [
            Chest(x, y, rooms_cleared=self.rooms_cleared)
            for x, y in self.level.chests
        ]
        self.enemies = self.create_room_enemies()
        self.ground_items.clear()
        self.show_status_message(
            f"Floor {self.floor}!" if boss_room else "A new room!"
        )
        self.window.set_size(self.level.width, self.level.height)

    def enemy_stat_multipliers(self):
        """Scale enemy health and damage with active run time, with safe caps."""
        elapsed_minutes = max(0, self.elapsed_time) / 60
        return (
            min(
                ENEMY_HEALTH_MAX_MULTIPLIER,
                ENEMY_HEALTH_START_MULTIPLIER
                + ENEMY_HEALTH_PER_MINUTE * elapsed_minutes,
            ),
            min(
                ENEMY_DAMAGE_MAX_MULTIPLIER,
                ENEMY_DAMAGE_START_MULTIPLIER
                + ENEMY_DAMAGE_PER_MINUTE * elapsed_minutes,
            ),
        )

    def create_room_enemies(self):
        health_multiplier, damage_multiplier = self.enemy_stat_multipliers()
        return [
            create_enemy(
                enemy_type,
                x,
                y,
                health_multiplier=health_multiplier,
                damage_multiplier=damage_multiplier,
            )
            for enemy_type, x, y in self.level.enemies
        ]

    def show_status_message(self, message):
        # Keep only recent action feedback; each entry fades independently.
        self.status_messages.append((message, 0.0))
        self.status_messages = self.status_messages[-MAX_STATUS_MESSAGES:]

    def closest_loot_in_range(self):
        """Return only the nearest floor item when it is close enough to pick up."""
        # Combine the range check and nearest-item search into one pass.
        closest_item = None
        pickup_range_squared = LOOT_PICKUP_RANGE**2
        closest_distance_squared = pickup_range_squared
        for item in self.ground_items:
            distance_squared = (
                (self.player_x - item.center_x) ** 2
                + (self.player_y - item.center_y) ** 2
            )
            if distance_squared <= pickup_range_squared and (
                closest_item is None or distance_squared < closest_distance_squared
            ):
                closest_item = item
                closest_distance_squared = distance_squared
        return closest_item

    def _recalculate_armor_stats(self):
        """Rebuild maximum health and other armor-derived stats."""
        armor_slots = getattr(self, "armor_slots", {})
        old_max_health = getattr(self, "max_health", 100)
        health_bonus = sum(
            ARMOR[item_name]["health_bonus"]
            for item_name in armor_slots.values()
            if item_name in ARMOR
        )
        base_max_health = getattr(self, "base_max_health", 100)
        self.max_health = base_max_health + health_bonus
        if hasattr(self, "health"):
            if self.max_health >= old_max_health:
                self.health = min(self.max_health, self.health + (self.max_health - old_max_health))
            else:
                self.health = min(self.health, self.max_health)

    def _armor_effect_value(self, effect):
        total = 0.0
        for item_name in getattr(self, "armor_slots", {}).values():
            armor = ARMOR.get(item_name)
            if armor and armor["effect"] == effect:
                total += armor["value"]
        return total

    def _armor_damage_multiplier(self):
        damage = self._armor_effect_value("damage")
        if any(ARMOR.get(name, {}).get("effect") == "voidmask" for name in getattr(self, "armor_slots", {}).values()):
            damage += 25
        return 1 + damage / 100

    def _armor_movement_multiplier(self):
        movement = self._armor_effect_value("movement")
        if any(ARMOR.get(name, {}).get("effect") == "chronoboots" for name in getattr(self, "armor_slots", {}).values()):
            movement += 50
        return 1 + movement / 100

    def _armor_lifesteal_percent(self):
        lifesteal = self._armor_effect_value("lifesteal")
        if any(ARMOR.get(name, {}).get("effect") == "voidmask" for name in getattr(self, "armor_slots", {}).values()):
            lifesteal += 10
        return lifesteal

    def damage_player(self, amount):
        if random.random() * 100 < self._armor_effect_value("dodge"):
            self.show_status_message("Dodged!")
            return
        if any(ARMOR.get(name, {}).get("effect") == "chronoboots" for name in getattr(self, "armor_slots", {}).values()):
            dodge = 20
            if random.random() * 100 < dodge:
                self.show_status_message("Dodged!")
                return
        if amount <= 0:
            return
        damage_reduction = min(50, self._armor_effect_value("damage_reduction"))
        remaining_damage = max(
            MIN_ENEMY_DAMAGE,
            round(amount * (1 - damage_reduction / 100)),
        )
        absorbed = min(self.shield, remaining_damage)
        self.shield -= absorbed
        self.health = max(0, self.health - (remaining_damage - absorbed))

    def heal_player(self, amount):
        self.health = min(self.max_health, self.health + max(0, amount))

    def damage_enemy(self, enemy, amount):
        """Apply damage and award kill points consistently for attacks and items."""
        was_alive = enemy.is_alive
        enemy.take_damage(amount)
        lifesteal = self._armor_lifesteal_percent()
        if lifesteal > 0:
            self.heal_player(amount * lifesteal / 100)
        if was_alive and not enemy.is_alive:
            self.score += enemy.points

    def _phase_exchange(self, radius, stun_duration):
        targets = [
            enemy
            for enemy in self.enemies
            if enemy.is_alive
            and math.hypot(
                enemy.center_x - self.player_x,
                enemy.center_y - self.player_y,
            ) <= radius
        ]
        if not targets:
            self.show_status_message("No enemy is close enough to exchange with.")
            return False
        target = min(
            targets,
            key=lambda enemy: math.hypot(
                enemy.center_x - self.player_x,
                enemy.center_y - self.player_y,
            ),
        )
        player_position = (self.player_x, self.player_y)
        target_position = (target.center_x, target.center_y)
        self.player_x, self.player_y = self._nearest_walkable_position(
            target_position[0],
            target_position[1],
            22,
        )
        target.center_x, target.center_y = player_position
        target._path = ()
        target._path_target = None
        target.apply_stun(stun_duration)
        self.chain_lightning_effects.append(
            (
                target_position[0],
                target_position[1],
                player_position[0],
                player_position[1],
                CHAIN_EFFECT_DURATION,
            )
        )
        return True

    def _soul_siphon(self, radius, damage):
        targets = [
            enemy
            for enemy in self.enemies
            if enemy.is_alive
            and math.hypot(
                enemy.center_x - self.player_x,
                enemy.center_y - self.player_y,
            ) <= radius
        ]
        if not targets:
            self.show_status_message("No enemy is close enough to siphon.")
            return False
        target = min(
            targets,
            key=lambda enemy: math.hypot(
                enemy.center_x - self.player_x,
                enemy.center_y - self.player_y,
            ),
        )
        health_before = target.health
        self.damage_enemy(target, damage)
        self.heal_player((health_before - target.health) * 0.6)
        self.chain_lightning_effects.append(
            (
                target.center_x,
                target.center_y,
                self.player_x,
                self.player_y,
                CHAIN_EFFECT_DURATION,
            )
        )
        return True

    def _piercing_line(self, length, width, damage):
        direction_x = math.cos(self.slash_angle)
        direction_y = math.sin(self.slash_angle)
        targets = []
        for enemy in self.enemies:
            if not enemy.is_alive:
                continue
            offset_x = enemy.center_x - self.player_x
            offset_y = enemy.center_y - self.player_y
            forward = offset_x * direction_x + offset_y * direction_y
            side = abs(offset_x * -direction_y + offset_y * direction_x)
            if -enemy.size <= forward <= length + enemy.size and side <= width + enemy.size:
                targets.append((forward, enemy))
        for _, enemy in sorted(targets, key=lambda target: target[0]):
            self.damage_enemy(enemy, damage)
            self.chain_lightning_effects.append(
                (
                    self.player_x,
                    self.player_y,
                    enemy.center_x,
                    enemy.center_y,
                    CHAIN_EFFECT_DURATION,
                )
            )
        return bool(targets)

    def _parry_burst(self, shield, radius):
        self.shield += shield
        for enemy in self.enemies:
            if not enemy.is_alive:
                continue
            offset_x = enemy.center_x - self.player_x
            offset_y = enemy.center_y - self.player_y
            distance = math.hypot(offset_x, offset_y)
            if distance > radius:
                continue
            self.damage_enemy(enemy, max(1, round(shield * 0.45)))
            enemy.apply_stun(0.45)
            if distance:
                push = min(90, radius - distance + 36)
                enemy.center_x, enemy.center_y = self.block_grid.move_circle(
                    enemy.center_x,
                    enemy.center_y,
                    offset_x / distance * push,
                    offset_y / distance * push,
                    enemy.size,
                )
        self.explosion_effects.append(
            ExplosionEffect(self.player_x, self.player_y, radius)
        )

    def use_inventory_item(self, item_name):
        """Consume one utility item and apply its configured effect."""
        if item_name not in ITEMS:
            return False
        if item_name not in self.inventory:
            return False
        amount, _ = self.inventory[item_name]
        item = ITEMS[item_name]
        effect = item["effect"]
        if effect == "heal" and self.health == self.max_health:
            self.show_status_message("Health is already full.")
            return False

        if effect == "heal":
            self.heal_player(item["value"])
        elif effect == "blast":
            self.active_bombs.append(
                TimedBomb(
                    self.player_x,
                    self.player_y,
                    item["radius"],
                    item["value"],
                )
            )
        elif effect == "stun":
            self._stun_enemies_in_radius(item["radius"], item["duration"])
        elif effect == "shield":
            self.shield += item["value"]
        elif effect == "chain":
            targets = sorted(
                (
                    enemy
                    for enemy in self.enemies
                    if enemy.is_alive
                    and math.hypot(
                        enemy.center_x - self.player_x,
                        enemy.center_y - self.player_y,
                    ) <= item["radius"]
                ),
                key=lambda enemy: math.hypot(
                    enemy.center_x - self.player_x,
                    enemy.center_y - self.player_y,
                ),
            )
            for enemy in targets[:3]:
                self.damage_enemy(enemy, item["value"])
                self.chain_lightning_effects.append(
                    (
                        self.player_x,
                        self.player_y,
                        enemy.center_x,
                        enemy.center_y,
                        CHAIN_EFFECT_DURATION,
                    )
                )
        elif effect == "damage_boost":
            self.damage_boost = item["value"] / 100
            self.damage_boost_timer = max(
                self.damage_boost_timer,
                item["duration"],
            )
        elif effect == "speed_boost":
            self.movement_boost = item["value"] / 100
            self.movement_boost_timer = max(
                self.movement_boost_timer,
                item["duration"],
            )
        elif effect == "frost":
            self._stun_enemies_in_radius(
                item["radius"],
                item["duration"],
                item["value"],
            )
        elif effect == "phoenix":
            self.heal_player(item["value"])
            self.shield += 25
        elif effect == "guardian":
            self.heal_player(35)
            self.shield += item["value"]
        elif effect == "time_stop":
            self._stun_enemies_in_radius(item["radius"], item["duration"])
        elif effect == "void_blast":
            self.active_bombs.append(
                TimedBomb(
                    self.player_x,
                    self.player_y,
                    item["radius"],
                    item["value"],
                )
            )
        elif effect == "phase_exchange":
            if not self._phase_exchange(item["radius"], item["duration"]):
                return False
        elif effect == "parry_burst":
            self._parry_burst(item["value"], item["radius"])
        elif effect == "soul_siphon":
            if not self._soul_siphon(item["radius"], item["value"]):
                return False

        if amount <= 1:
            del self.inventory[item_name]
            self.slot_items = {
                slot: equipped_item
                for slot, equipped_item in self.slot_items.items()
                if equipped_item != item_name
            }
        else:
            self.inventory[item_name] = (amount - 1, self.inventory[item_name][1])
        if effect in ("blast", "void_blast"):
            self.show_status_message(
                f"{item_name.title()} dropped; detonates in one second!"
            )
        else:
            self.show_status_message(f"Used {item_name}.")
        return True

    def draw_chain_lightning(self):
        """Render bright zig-zag links from the player to each struck enemy."""
        for start_x, start_y, end_x, end_y, remaining in self.chain_lightning_effects:
            progress = max(0, min(1, remaining / CHAIN_EFFECT_DURATION))
            alpha = round(255 * progress)
            delta_x = end_x - start_x
            delta_y = end_y - start_y
            length = math.hypot(delta_x, delta_y)
            if length == 0:
                continue
            perpendicular_x = -delta_y / length
            perpendicular_y = delta_x / length
            points = [(start_x, start_y)]
            for index in range(1, 7):
                fraction = index / 7
                offset = 7 if index % 2 else -7
                points.append(
                    (
                        start_x + delta_x * fraction + perpendicular_x * offset,
                        start_y + delta_y * fraction + perpendicular_y * offset,
                    )
                )
            points.append((end_x, end_y))
            for (x1, y1), (x2, y2) in zip(points, points[1:]):
                arcade.draw_line(
                    x1,
                    y1,
                    x2,
                    y2,
                    (55, 190, 255, alpha),
                    line_width=9,
                )
                arcade.draw_line(
                    x1,
                    y1,
                    x2,
                    y2,
                    (230, 250, 255, alpha),
                    line_width=3,
                )

    def update_item_effects(self, delta_time):
        """Advance delayed bomb, explosion, and chain-lightning visuals."""
        # Age existing explosion rings before adding new detonations this frame.
        remaining_explosions = []
        for effect in self.explosion_effects:
            effect.remaining -= delta_time
            if effect.remaining > 0:
                remaining_explosions.append(effect)
        self.explosion_effects = remaining_explosions

        active_bombs = []
        for bomb in self.active_bombs:
            if bomb.update(delta_time):
                self._damage_enemies_in_radius(
                    bomb.radius,
                    bomb.damage,
                    bomb.center_x,
                    bomb.center_y,
                )
                self.explosion_effects.append(
                    ExplosionEffect(bomb.center_x, bomb.center_y, bomb.radius)
                )
            else:
                active_bombs.append(bomb)
        self.active_bombs = active_bombs

        self.chain_lightning_effects = [
            (start_x, start_y, end_x, end_y, remaining - delta_time)
            for start_x, start_y, end_x, end_y, remaining
            in self.chain_lightning_effects
            if remaining - delta_time > 0
        ]
        self.weapon_ability_effects = [
            (x, y, radius, remaining - delta_time)
            for x, y, radius, remaining in self.weapon_ability_effects
            if remaining - delta_time > 0
        ]

    def _damage_enemies_in_radius(self, radius, damage, center_x=None, center_y=None):
        center_x = self.player_x if center_x is None else center_x
        center_y = self.player_y if center_y is None else center_y
        for enemy in self.enemies:
            if enemy.is_alive and math.hypot(
                enemy.center_x - center_x,
                enemy.center_y - center_y,
            ) <= radius + enemy.size:
                self.damage_enemy(enemy, damage)

    def _stun_enemies_in_radius(self, radius, duration, damage=0):
        for enemy in self.enemies:
            if enemy.is_alive and math.hypot(
                enemy.center_x - self.player_x,
                enemy.center_y - self.player_y,
            ) <= radius + enemy.size:
                if damage:
                    self.damage_enemy(enemy, damage)
                enemy.apply_stun(duration)

    def draw_slash(self):
        if self.slash_elapsed >= SLASH_DURATION:
            return

        progress = self.slash_elapsed / SLASH_DURATION
        direction_x = math.cos(self.slash_angle)
        direction_y = math.sin(self.slash_angle)
        palettes = {
            "slash": ((255, 225, 125), (255, 245, 205, 55)),
            "stab": ((105, 225, 255), (105, 225, 255, 45)),
            "slam": ((255, 130, 75), (255, 130, 75, 58)),
            "spin": ((195, 135, 255), (195, 135, 255, 45)),
        }
        color, fill_color = palettes[self.slash_type]
        alpha = max(60, round(255 * (1 - progress)))
        color = (*color, alpha)

        if self.slash_type == "slash":
            sweep = math.radians(self.slash_arc_angle)
            arc_half_width = math.radians(6 + 5 * (1 - progress))
            arc_center = self.slash_angle - sweep / 2 + sweep * progress
            for layer, width in ((1.0, 9), (0.82, 3)):
                arcade.draw_arc_outline(
                    self.player_x,
                    self.player_y,
                    self.slash_range * 2 * layer,
                    self.slash_range * 2 * layer,
                    color,
                    math.degrees(arc_center - arc_half_width),
                    math.degrees(arc_center + arc_half_width),
                    border_width=width,
                )
        elif self.slash_type == "stab":
            tip_x = self.player_x + direction_x * self.slash_range
            tip_y = self.player_y + direction_y * self.slash_range
            side_x = -direction_y * self.slash_width / 2
            side_y = direction_x * self.slash_width / 2
            arcade.draw_line(
                self.player_x,
                self.player_y,
                tip_x,
                tip_y,
                fill_color,
                line_width=max(8, self.slash_width),
            )
            arcade.draw_line(
                self.player_x,
                self.player_y,
                tip_x,
                tip_y,
                color,
                line_width=6,
            )
            arcade.draw_line(
                tip_x - side_x,
                tip_y - side_y,
                tip_x + side_x,
                tip_y + side_y,
                color,
                line_width=7,
            )
            arcade.draw_circle_filled(tip_x, tip_y, 6, color)
        elif self.slash_type == "slam":
            side_x = -direction_y * self.slash_width / 2
            side_y = direction_x * self.slash_width / 2
            points = [
                (self.player_x + side_x, self.player_y + side_y),
                (
                    self.player_x + direction_x * self.slash_range + side_x,
                    self.player_y + direction_y * self.slash_range + side_y,
                ),
                (
                    self.player_x + direction_x * self.slash_range - side_x,
                    self.player_y + direction_y * self.slash_range - side_y,
                ),
                (self.player_x - side_x, self.player_y - side_y),
            ]
            arcade.draw_polygon_filled(points, fill_color)
            arcade.draw_polygon_outline(points, color, line_width=6)
            impact_x = self.player_x + direction_x * self.slash_range
            impact_y = self.player_y + direction_y * self.slash_range
            arcade.draw_circle_outline(
                impact_x,
                impact_y,
                17 + 10 * progress,
                color,
                border_width=4,
            )
        elif self.slash_type == "spin":
            radius = self.slash_range * (0.88 + 0.12 * progress)
            for layer, width in ((1.0, 8), (0.78, 3)):
                arcade.draw_circle_outline(
                    self.player_x,
                    self.player_y,
                    radius * layer,
                    color,
                    border_width=width,
                )
            for index in range(4):
                angle = self.slash_angle + math.tau * index / 4
                arcade.draw_circle_filled(
                    self.player_x + math.cos(angle) * radius,
                    self.player_y + math.sin(angle) * radius,
                    5,
                    color,
                )

    def attack(self, mouse_x, mouse_y):
        # The selected slot determines attack stats; empty slots cannot attack.
        weapon_name = self.slot_items.get(self.ui.selected_slot)
        if weapon_name is None or self.attack_cooldown_remaining > 0:
            return

        weapon = WEAPONS[weapon_name]
        # Use the cursor's direction relative to the player as the attack's center.
        self.slash_angle = math.atan2(
            mouse_y - self.player_y,
            mouse_x - self.player_x,
        )
        self.slash_range = weapon["range"]
        self.slash_type = weapon["attack_type"]
        self.slash_width = weapon["width"]
        self.slash_arc_angle = weapon["arc_angle"]
        self.slash_elapsed = 0
        self.attack_cooldown_remaining = weapon["cooldown"]

        # The aim is shared by every enemy hit in this single attack.
        direction_x = math.cos(self.slash_angle)
        direction_y = math.sin(self.slash_angle)
        for enemy in self.enemies:
            if not enemy.is_alive:
                continue

            # Test each weapon against the shape and reach of its attack type.
            offset_x = enemy.center_x - self.player_x
            offset_y = enemy.center_y - self.player_y
            distance = math.hypot(offset_x, offset_y)
            forward_distance = offset_x * direction_x + offset_y * direction_y
            signed_side_distance = offset_x * -direction_y + offset_y * direction_x
            side_distance = abs(signed_side_distance)

            if weapon["attack_type"] == "spin":
                hits = distance <= weapon["range"] + enemy.size
            elif weapon["attack_type"] == "slash":
                enemy_angle = math.atan2(offset_y, offset_x)
                angle_difference = math.atan2(
                    math.sin(enemy_angle - self.slash_angle),
                    math.cos(enemy_angle - self.slash_angle),
                )
                hits = (
                    distance <= weapon["range"] + enemy.size
                    and abs(angle_difference)
                    <= math.radians(weapon["arc_angle"] / 2)
                )
            elif weapon["attack_type"] == "stab":
                hits = (
                    -enemy.size <= forward_distance <= weapon["range"] + enemy.size
                    and side_distance <= weapon["width"] / 2 + enemy.size
                )
            else:
                # Treat the target as a circle against the slam's actual box.
                closest_forward = max(0, min(weapon["range"], forward_distance))
                closest_side = max(
                    -weapon["width"] / 2,
                    min(weapon["width"] / 2, signed_side_distance),
                )
                hits = math.hypot(
                    forward_distance - closest_forward,
                    signed_side_distance - closest_side,
                ) <= enemy.size

            if hits:
                self.damage_enemy(
                    enemy,
                    round(weapon["damage"] * (1 + self.damage_boost) * self._armor_damage_multiplier()),
                )

    def _equipped_armor_ability(self, armor_type):
        item_name = getattr(self, "armor_slots", {}).get(armor_type)
        armor = ARMOR.get(item_name) if item_name else None
        if armor:
            return item_name, armor.get("ability")
        return None, None

    def _nearest_walkable_position(self, x, y, radius=22):
        """Clamp a teleport position and return the nearest point outside solid walls."""
        x = max(radius, min(self.window.width - radius, x))
        y = max(58 + radius, min(self.window.height - radius, y))
        if not self.block_grid.collides_circle(x, y, radius):
            return x, y

        candidates = []
        step = 8
        for offset_x in range(-240, 241, step):
            for offset_y in range(-240, 241, step):
                candidate_x = max(radius, min(self.window.width - radius, x + offset_x))
                candidate_y = max(58 + radius, min(self.window.height - radius, y + offset_y))
                if self.block_grid.collides_circle(candidate_x, candidate_y, radius):
                    continue
                distance = math.hypot(candidate_x - x, candidate_y - y)
                candidates.append((distance, candidate_x, candidate_y))
        if candidates:
            _, candidate_x, candidate_y = min(candidates)
            return candidate_x, candidate_y
        return max(radius, min(self.window.width - radius, self.player_x)), max(58 + radius, min(self.window.height - radius, self.player_y))

    def _armor_movement_direction(self):
        keyboard = getattr(self, "keyboard_state", None)
        if keyboard is None:
            return 0, 0
        try:
            return (
                int(keyboard[arcade.key.RIGHT] or keyboard[arcade.key.D])
                - int(keyboard[arcade.key.LEFT] or keyboard[arcade.key.A]),
                int(keyboard[arcade.key.UP] or keyboard[arcade.key.W])
                - int(keyboard[arcade.key.DOWN] or keyboard[arcade.key.S]),
            )
        except (KeyError, AttributeError, TypeError):
            return 0, 0

    def activate_armor_ability(self, armor_type):
        """Activate the ability on the selected armor type's dedicated key."""
        armor_name, ability = self._equipped_armor_ability(armor_type)
        if not armor_name or not ability:
            self.show_status_message(f"No {armor_type} ability is equipped.")
            return False
        cooldowns = getattr(self, "armor_ability_cooldowns", {})
        cooldown = cooldowns.get(armor_name, 0)
        if cooldown > 0:
            self.show_status_message(f"{ability['name']} ready in {cooldown:.1f}s.")
            return False

        effect = ability["effect"]
        if effect == "flicker":
            horizontal, vertical = self._armor_movement_direction()
            if horizontal or vertical:
                length = math.hypot(horizontal, vertical)
                direction_x, direction_y = horizontal / length, vertical / length
            else:
                direction_x = math.cos(getattr(self, "slash_angle", 0))
                direction_y = math.sin(getattr(self, "slash_angle", 0))
            target_x = self.player_x + direction_x * ability["value"]
            target_y = self.player_y + direction_y * ability["value"]
            self.player_x, self.player_y = self._nearest_walkable_position(target_x, target_y, ability["radius"])
            self.weapon_ability_effects.append((self.player_x, self.player_y, ability["radius"] * 3, 0.35))
        elif effect in ("heal_pulse", "revive_guard", "world_guard"):
            if effect == "world_guard":
                self.shield = max(self.shield, ability["value"])
            elif effect == "revive_guard":
                self.heal_player(ability["value"])
                self.shield = max(self.shield, 80)
            else:
                self.heal_player(ability["value"])
        elif effect == "shield":
            self.shield = max(self.shield, ability["value"])
        elif effect == "speed_surge":
            self.movement_boost = ability["value"] / 100
            self.movement_boost_timer = ability["duration"]
        elif effect == "damage_surge":
            self.damage_boost = ability["value"] / 100
            self.damage_boost_timer = ability["duration"]
        elif effect == "nova":
            self._damage_enemies_in_radius(ability["radius"], ability["value"])
        elif effect in ("gravity_pull", "event_horizon"):
            for enemy in self.enemies:
                if not enemy.is_alive:
                    continue
                offset_x = self.player_x - enemy.center_x
                offset_y = self.player_y - enemy.center_y
                distance = math.hypot(offset_x, offset_y)
                if distance <= ability["radius"]:
                    if distance:
                        enemy.center_x, enemy.center_y = self.block_grid.move_circle(enemy.center_x, enemy.center_y, offset_x * 0.35, offset_y * 0.35, enemy.size)
                    enemy.apply_stun(ability["duration"])
                    if effect == "event_horizon":
                        self.damage_enemy(enemy, ability["value"])
        elif effect == "thunderstep":
            horizontal, vertical = self._armor_movement_direction()
            if horizontal or vertical:
                length = math.hypot(horizontal, vertical)
                dx, dy = horizontal / length * 220, vertical / length * 220
            else:
                dx, dy = math.cos(getattr(self, "slash_angle", 0)) * 220, math.sin(getattr(self, "slash_angle", 0)) * 220
            self.player_x, self.player_y = self._nearest_walkable_position(self.player_x + dx, self.player_y + dy, 22)
            self._damage_enemies_in_radius(ability["radius"], ability["value"])
        elif effect == "drain":
            for enemy in self.enemies:
                if enemy.is_alive and math.hypot(enemy.center_x - self.player_x, enemy.center_y - self.player_y) <= ability["radius"]:
                    self.damage_enemy(enemy, ability["value"])
                    self.heal_player(ability["value"] // 2)
        elif effect == "void_nova":
            for enemy in self.enemies:
                if enemy.is_alive and math.hypot(enemy.center_x - self.player_x, enemy.center_y - self.player_y) <= ability["radius"]:
                    self.damage_enemy(enemy, ability["value"])
                    enemy.apply_stun(ability["duration"])
        elif effect == "phase_exchange":
            if not self._phase_exchange(
                ability["radius"],
                ability["duration"],
            ):
                return False
        elif effect == "parry_burst":
            self._parry_burst(ability["value"], ability["radius"])
        else:
            raise ValueError(f"Unknown armor ability effect: {effect}")

        cooldowns[armor_name] = ability["cooldown"]
        self.armor_ability_cooldowns = cooldowns
        return True

    def activate_weapon_ability(self):
        """Activate Q only for the weapon held in the currently selected slot."""
        weapon_name = self.slot_items.get(self.ui.selected_slot)
        if weapon_name not in WEAPONS or weapon_name not in self.inventory:
            self.show_status_message("Equip a weapon to use its ability.")
            return False

        ability = WEAPONS[weapon_name].get("ability")
        if ability is None:
            self.show_status_message("This weapon has no special ability.")
            return False

        cooldown = self.weapon_ability_cooldowns.get(weapon_name, 0)
        if cooldown > 0:
            self.show_status_message(
                f"{ability['name']} ready in {cooldown:.1f}s."
            )
            return False

        effect = ability["effect"]
        if effect == "frost_wave":
            self._stun_enemies_in_radius(
                ability["radius"],
                ability["duration"],
                ability["value"],
            )
            self.weapon_ability_effects.append(
                (
                    self.player_x,
                    self.player_y,
                    ability["radius"],
                    0.5,
                )
            )
        elif effect == "nova":
            self._damage_enemies_in_radius(
                ability["radius"],
                ability["value"],
            )
            self.explosion_effects.append(
                ExplosionEffect(
                    self.player_x,
                    self.player_y,
                    ability["radius"],
                )
            )
        elif effect == "chain_surge":
            targets = sorted(
                (
                    enemy
                    for enemy in self.enemies
                    if enemy.is_alive
                    and math.hypot(
                        enemy.center_x - self.player_x,
                        enemy.center_y - self.player_y,
                    ) <= ability["radius"]
                ),
                key=lambda enemy: math.hypot(
                    enemy.center_x - self.player_x,
                    enemy.center_y - self.player_y,
                ),
            )
            previous_x, previous_y = self.player_x, self.player_y
            for enemy in targets[: ability.get("count", 4)]:
                self.damage_enemy(enemy, ability["value"])
                self.chain_lightning_effects.append(
                    (
                        previous_x,
                        previous_y,
                        enemy.center_x,
                        enemy.center_y,
                        CHAIN_EFFECT_DURATION,
                    )
                )
                previous_x, previous_y = enemy.center_x, enemy.center_y
        elif effect == "quake":
            self._damage_enemies_in_radius(
                ability["radius"],
                ability["value"],
            )
            for enemy in self.enemies:
                if not enemy.is_alive:
                    continue
                offset_x = enemy.center_x - self.player_x
                offset_y = enemy.center_y - self.player_y
                distance = math.hypot(offset_x, offset_y)
                if distance == 0 or distance > ability["radius"] + enemy.size:
                    continue
                knockback = 75
                move_x = offset_x / distance * knockback
                move_y = offset_y / distance * knockback
                if self.block_grid.blocked_cells:
                    enemy.center_x, enemy.center_y = self.block_grid.move_circle(
                        enemy.center_x,
                        enemy.center_y,
                        move_x,
                        move_y,
                        enemy.size,
                    )
                else:
                    enemy.center_x = max(
                        enemy.size,
                        min(self.window.width - enemy.size, enemy.center_x + move_x),
                    )
                    enemy.center_y = max(
                        enemy.size,
                        min(self.window.height - enemy.size, enemy.center_y + move_y),
                    )
            self.explosion_effects.append(
                ExplosionEffect(
                    self.player_x,
                    self.player_y,
                    ability["radius"],
                )
            )
        elif effect == "piercing_line":
            self._piercing_line(
                ability["radius"],
                ability.get("width", 28),
                ability["value"],
            )
        elif effect == "soul_siphon":
            if not self._soul_siphon(ability["radius"], ability["value"]):
                return False
        else:
            raise ValueError(f"Unknown weapon ability effect: {effect}")

        self.weapon_ability_cooldowns[weapon_name] = ability["cooldown"]
        return True

    def on_update(self, delta_time):
        # Pause simulation while either modal overlay is open.
        if self.inventory_open or self.dev_console.is_open:
            return
        self.status_messages = [
            (message, elapsed + delta_time)
            for message, elapsed in self.status_messages
            if elapsed + delta_time < STATUS_FADE_END
        ]
        if self.health <= 0:
            self.window.show_view(GameOverView(self.level))
            return
        self.elapsed_time += max(0, delta_time)
        self.update_item_effects(delta_time)
        regeneration = self._armor_effect_value("health_regeneration")
        if regeneration > 0:
            self.heal_player(regeneration * delta_time)

        if self.room_is_cleared and self.is_player_at_exit:
            self.advance_to_next_room()
            return

        self.slash_elapsed = min(
            SLASH_DURATION,
            self.slash_elapsed + delta_time,
        )
        self.damage_boost_timer = max(0, self.damage_boost_timer - delta_time)
        if self.damage_boost_timer == 0:
            self.damage_boost = 0
        self.movement_boost_timer = max(
            0,
            self.movement_boost_timer - delta_time,
        )
        if self.movement_boost_timer == 0:
            self.movement_boost = 0
        self.weapon_ability_cooldowns = {
            weapon: max(0, remaining - delta_time)
            for weapon, remaining in self.weapon_ability_cooldowns.items()
            if remaining > delta_time
        }
        self.armor_ability_cooldowns = {
            armor: max(0, remaining - delta_time)
            for armor, remaining in getattr(self, "armor_ability_cooldowns", {}).items()
            if remaining > delta_time
        }
        self.attack_cooldown_remaining = max(
            0,
            self.attack_cooldown_remaining - delta_time,
        )
        horizontal, vertical = self._movement_direction()

        length = math.hypot(horizontal, vertical)
        self.player_slow_timer = max(0, self.player_slow_timer - delta_time)
        if length:
            # Normalize diagonal movement so it is not faster than straight movement.
            movement_speed = PLAYER_SPEED * (
                0.55 if self.player_slow_timer > 0 else 1
            ) * (1 + self.movement_boost) * self._armor_movement_multiplier()

            movement_x = horizontal / length * movement_speed * delta_time
            movement_y = vertical / length * movement_speed * delta_time
            if self.block_grid.blocked_cells:
                self.player_x, self.player_y = self.block_grid.move_circle(
                    self.player_x,
                    self.player_y,
                    movement_x,
                    movement_y,
                    22,
                )
            else:
                self.player_x += movement_x
                self.player_y += movement_y

        # Keep the player within the room, clear of the HUD strip.
        self.player_x = max(22, min(self.window.width - 22, self.player_x))
        self.player_y = max(58, min(self.window.height - 22, self.player_y))

        _, damage_multiplier = self.enemy_stat_multipliers()
        for enemy in self.enemies:
            enemy.apply_damage_multiplier(damage_multiplier)
            # Enemy.update returns damage only when an attack cooldown completes.
            incoming_damage = enemy.update(
                self.player_x,
                self.player_y,
                delta_time,
                self.block_grid,
                self.enemies,
            )
            if incoming_damage:
                self.damage_player(incoming_damage)
            self.player_slow_timer = max(
                self.player_slow_timer,
                enemy.player_slow_duration,
            )

        if self.health <= 0:
            self.window.show_view(GameOverView(self.level))

    def _movement_direction(self):
        """Read current physical key state so missed release events cannot stick."""
        horizontal = int(
            self.keyboard_state[arcade.key.RIGHT]
            or self.keyboard_state[arcade.key.D]
        ) - int(
            self.keyboard_state[arcade.key.LEFT]
            or self.keyboard_state[arcade.key.A]
        )
        vertical = int(
            self.keyboard_state[arcade.key.UP]
            or self.keyboard_state[arcade.key.W]
        ) - int(
            self.keyboard_state[arcade.key.DOWN]
            or self.keyboard_state[arcade.key.S]
        )
        return horizontal, vertical

    def on_key_press(self, key, modifiers):
        if self.dev_console.is_open:
            if key == arcade.key.ESCAPE:
                self.dev_console.try_close()
            elif key == arcade.key.ENTER:
                result = self.dev_console.submit()
                if result.give_all:
                    self.inventory = {
                        item_name: (999, definition["rarity"])
                        for item_name, definition in (*WEAPONS.items(), *ITEMS.items(), *ARMOR.items())
                    }
                    record_discoveries(self.inventory)
                elif result.item is not None:
                    if result.item in WEAPONS:
                        rarity = WEAPONS[result.item]["rarity"]
                    elif result.item in ARMOR:
                        rarity = ARMOR[result.item]["rarity"]
                    else:
                        rarity = ITEMS[result.item]["rarity"]
                    self.ground_items.append(
                        GroundItem(
                            result.item,
                            result.amount,
                            rarity,
                            self.player_x,
                            self.player_y,
                        )
                    )
            elif key == arcade.key.BACKSPACE:
                self.dev_console.backspace()
            return
        if key == arcade.key.P:
            self.inventory_open = False
            self.inventory_menu_item = None
            self.dev_console.toggle()
            return
        # Inventory input takes priority so gameplay controls do not fire behind it.
        if key == arcade.key.TAB:
            self.inventory_open = not self.inventory_open
            self.inventory_menu_item = None
        elif self.inventory_open and key == arcade.key.ESCAPE:
            self.window.show_view(MenuView(self.level))
        elif self.inventory_open:
            return
        elif key == arcade.key.ESCAPE:
            self.window.show_view(MenuView(self.level))
        elif key == arcade.key.KEY_1:
            self.ui.select_slot(1)
        elif key == arcade.key.KEY_2:
            self.ui.select_slot(2)
        elif key == arcade.key.KEY_3:
            self.activate_armor_ability("mask")
        elif key == arcade.key.KEY_4:
            self.activate_armor_ability("belt")
        elif key == arcade.key.KEY_5:
            self.activate_armor_ability("boots")
        elif key == arcade.key.F:
            self.chests.append(
                Chest(
                    self.player_x,
                    self.player_y,
                    rooms_cleared=self.rooms_cleared,
                )
            )
            self.show_status_message("Chest spawned!")
        elif key == arcade.key.E:
            # Prefer nearby floor loot; otherwise open the closest unopened chest.
            nearest_item = self.closest_loot_in_range()
            if nearest_item is not None:
                self.ground_items.remove(nearest_item)
                previous_amount, rarity = self.inventory.get(
                    nearest_item.item,
                    (0, nearest_item.rarity),
                )
                self.inventory[nearest_item.item] = (
                    previous_amount + nearest_item.amount,
                    rarity,
                )
                record_discovery(nearest_item.item)
                self.show_status_message(
                    f"Picked up {nearest_item.amount} {nearest_item.item} "
                    f"({nearest_item.rarity})"
                )
            else:
                nearby_chest = self.closest_chest_in_range()
                if nearby_chest is not None and not nearby_chest.is_open:
                    loot = nearby_chest.open()
                    self.ground_items.extend(
                        spawn_loot(
                            nearby_chest.center_x,
                            nearby_chest.center_y,
                            loot,
                        )
                    )
                    if loot:
                        item_count = sum(
                            drop["quantity"] for drop in loot.values()
                        )
                        self.show_status_message(
                            f"{nearby_chest.rarity.title()} chest dropped "
                            f"{item_count} item(s)!"
                        )
                    else:
                        self.show_status_message("The chest was empty.")
        elif key == arcade.key.Q:
            self.activate_weapon_ability()

    def on_text(self, text):
        if self.dev_console.is_open:
            self.dev_console.add_text(text)

    def on_mouse_press(self, x, y, button, modifiers):
        if button != arcade.MOUSE_BUTTON_LEFT:
            return
        if self.dev_console.is_open:
            return

        if self.inventory_open:
            slot = self.ui.equipment_slot_at(
                x,
                y,
                self.window.width,
                self.window.height,
            )
            if slot is not None:
                self._handle_inventory_slot_click(slot)
                return

            clicked_item = self.ui.inventory_item_at(
                x,
                y,
                self.window.width,
                self.window.height,
                self.inventory,
                self.inventory_scroll_offset,
            )
            self.inventory_menu_item = (
                None if clicked_item == self.inventory_menu_item else clicked_item
            )
            return

        equipped_item = self.slot_items.get(self.ui.selected_slot)
        if equipped_item in ITEMS:
            self.use_inventory_item(equipped_item)
        else:
            self.attack(x, y)

    def _handle_inventory_slot_click(self, slot):
        armor_slots = getattr(self, "armor_slots", None)
        if armor_slots is None:
            armor_slots = {}
            self.armor_slots = armor_slots

        if isinstance(slot, str):
            if self.inventory_menu_item in self.inventory:
                item_name = self.inventory_menu_item
                armor = ARMOR.get(item_name)
                if armor is None:
                    self.show_status_message("Armor can only be equipped to an armor slot")
                    self.inventory_menu_item = None
                elif armor["armor_type"] != slot:
                    self.show_status_message(f"{item_name} belongs in the {armor['armor_type']} slot")
                    self.inventory_menu_item = None
                else:
                    if armor_slots.get(slot) == item_name:
                        armor_slots.pop(slot)
                        self.show_status_message(f"{item_name} unequipped")
                    else:
                        armor_slots[slot] = item_name
                        self.show_status_message(f"{item_name} equipped in {slot} slot")
                    self.inventory_menu_item = None
                    self._recalculate_armor_stats()
            elif slot in armor_slots:
                item_name = armor_slots.pop(slot)
                self._recalculate_armor_stats()
                self.show_status_message(f"{item_name} unequipped")
            return

        if self.inventory_menu_item in ARMOR:
            self.show_status_message("Armor cannot be equipped to the hotbar")
            self.inventory_menu_item = None
            return

        if self.inventory_menu_item in self.inventory:
            item_name = self.inventory_menu_item
            current_slot = next(
                (
                    equipped_slot
                    for equipped_slot, equipped_item in self.slot_items.items()
                    if equipped_item == item_name
                ),
                None,
            )
            if current_slot == slot:
                self.slot_items.pop(slot)
                self.show_status_message(f"{item_name} unequipped")
            else:
                displaced_item = self.slot_items.get(slot)
                if current_slot is not None:
                    if displaced_item is None:
                        self.slot_items.pop(current_slot)
                    else:
                        self.slot_items[current_slot] = displaced_item
                self.slot_items[slot] = item_name
                self.show_status_message(f"{item_name} equipped in slot {slot}")
            self.inventory_menu_item = None
        elif slot in self.slot_items:
            item_name = self.slot_items.pop(slot)
            self.show_status_message(f"{item_name} unequipped")

    def on_mouse_scroll(self, x, y, scroll_x, scroll_y):
        if (
            not self.inventory_open
            or x > self.window.width * 0.56
            or scroll_y == 0
        ):
            return
        max_offset = self.ui.inventory_scroll_limit(
            self.window.width,
            self.window.height,
            self.inventory,
        )
        self.inventory_scroll_offset = max(
            0,
            min(max_offset, self.inventory_scroll_offset - int(scroll_y)),
        )


def main():
    # Load dimensions before creating the window, then show the level-aware menu.
    level = load_level()
    window = arcade.Window(level.width, level.height, SCREEN_TITLE)
    window.show_view(MenuView(level))
    arcade.run()


if __name__ == "__main__":
    main()
