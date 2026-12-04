"""Persistent item discoveries and the collection index screen."""

import json
from pathlib import Path
import textwrap

import arcade

from fungeon_loot import ARMOR, ITEMS, RARITY_COLORS, WEAPONS


INDEX_PATH = Path.home() / ".fungeon" / "discovered_items.json"
BACKGROUND = (24, 28, 42)
PANEL = (48, 56, 78)
TEXT = (240, 244, 255)
MUTED = (180, 190, 210)
LOCKED = (112, 120, 135)
ACCENT = (100, 220, 170)
ROWS_PER_PAGE = 13
RARITY_ORDER = (
    "common",
    "uncommon",
    "rare",
    "epic",
    "legendary",
    "mythic",
)


def item_catalog():
    """Return all discoverable gear and consumables grouped by item type."""
    catalog = []
    for category, items in (
        ("WEAPONS", WEAPONS),
        ("ARMOR", ARMOR),
        ("CONSUMABLES", ITEMS),
    ):
        catalog.extend(
            (category, name, definition)
            for name, definition in sorted(items.items())
        )
    rarity_order = {rarity: index for index, rarity in enumerate(RARITY_ORDER)}
    return tuple(
        sorted(
            catalog,
            key=lambda entry: (
                rarity_order[entry[2]["rarity"]],
                entry[1].casefold(),
            ),
        )
    )


def discovered_items():
    """Load the player's persistent set of item names."""
    if not INDEX_PATH.exists():
        return set()
    data = json.loads(INDEX_PATH.read_text(encoding="utf-8"))
    if (
        not isinstance(data, list)
        or not all(isinstance(item, str) for item in data)
    ):
        raise ValueError(f"{INDEX_PATH}: item index must contain a list of names")
    valid_names = {name for _, name, _ in item_catalog()}
    return set(data) & valid_names


def record_discovery(item_name):
    """Persist an acquired catalog item, leaving unknown items unrecorded."""
    record_discoveries((item_name,))


def record_discoveries(item_names):
    """Persist multiple acquired catalog items in one update."""
    valid_names = {name for _, name, _ in item_catalog()}
    new_names = set(item_names)
    unknown_names = new_names - valid_names
    if unknown_names:
        names = ", ".join(sorted(unknown_names))
        raise ValueError(f"Unknown index items: {names}")
    discoveries = discovered_items()
    if new_names <= discoveries:
        return
    discoveries.update(new_names)
    INDEX_PATH.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = INDEX_PATH.with_suffix(".tmp")
    temporary_path.write_text(
        json.dumps(sorted(discoveries), indent=2) + "\n",
        encoding="utf-8",
    )
    temporary_path.replace(INDEX_PATH)


def item_details(category, name, definition):
    """Format the useful stats and abilities for an unlocked item."""
    if category == "WEAPONS":
        lines = [
            f"Rarity: {definition['rarity'].title()}",
            f"Damage: {definition['damage']}",
            f"Range: {definition['range']}",
            f"Cooldown: {definition['cooldown']:.2f}s",
            f"Attack: {definition['attack_type'].title()}",
        ]
        if definition["width"]:
            lines.append(f"Attack width: {definition['width']}")
        if definition["arc_angle"]:
            lines.append(f"Attack arc: {definition['arc_angle']} degrees")
        ability = definition.get("ability")
        if ability:
            lines.extend(
                [
                    f"Ability: {ability['name']}",
                    ability["description"],
                    f"Cooldown: {ability['cooldown']}s",
                ]
            )
        return lines
    if category == "ARMOR":
        lines = [
            f"Rarity: {definition['rarity'].title()}",
            f"Slot: {definition['armor_type'].title()}",
            f"Max health: +{definition['health_bonus']}",
            f"Passive: {definition['effect'].replace('_', ' ').title()}",
        ]
        if definition["effect"] != "none":
            unit = (
                " health/sec"
                if definition["effect"] == "health_regeneration"
                else "%"
                if definition["effect"] in {
                    "damage",
                    "movement",
                    "lifesteal",
                    "dodge",
                    "damage_reduction",
                }
                else ""
            )
            lines.append(f"Passive value: {definition['value']}{unit}")
        ability = definition.get("ability")
        if ability:
            lines.extend(
                [
                    f"Ability: {ability['name']}",
                    ability["description"],
                    f"Cooldown: {ability['cooldown']}s",
                ]
            )
        return lines
    return [
        f"Rarity: {definition['rarity'].title()}",
        definition["description"],
        f"Effect: {definition['effect'].replace('_', ' ').title()}",
        f"Value: {definition['value']}",
        f"Radius: {definition['radius']}",
        f"Duration: {definition['duration']}s",
    ]


class ItemIndexView(arcade.View):
    """Browse unlocked and locked catalog entries with keyboard or mouse."""

    def __init__(self, return_view):
        super().__init__()
        self.return_view = return_view
        self.selected_category = "ALL"
        self.selected_index = 0
        self.scroll_offset = 0
        self.discovered = discovered_items()

    @property
    def entries(self):
        catalog = item_catalog()
        if self.selected_category == "ALL":
            return catalog
        return tuple(
            entry for entry in catalog if entry[0] == self.selected_category
        )

    def on_show_view(self):
        self.window.background_color = BACKGROUND
        self.discovered = discovered_items()

    def on_draw(self):
        self.clear()
        width, height = self.window.width, self.window.height
        entries = self.entries
        if entries:
            self.selected_index = min(self.selected_index, len(entries) - 1)
        self.scroll_offset = max(
            0,
            min(self.scroll_offset, max(0, len(entries) - ROWS_PER_PAGE)),
        )

        arcade.draw_text(
            "ITEM INDEX",
            28,
            height - 42,
            TEXT,
            font_size=30,
            bold=True,
        )
        arcade.draw_text(
            f"Discovered: {len(self.discovered)} / {len(item_catalog())}",
            width - 28,
            height - 38,
            ACCENT,
            font_size=13,
            anchor_x="right",
        )

        categories = ("ALL", "WEAPONS", "ARMOR", "CONSUMABLES")
        tab_width = (width - 56) / len(categories)
        for index, category in enumerate(categories):
            x = 28 + index * tab_width
            selected = self.selected_category == category
            arcade.draw_rect_filled(
                arcade.XYWH(x + tab_width / 2, height - 78, tab_width - 5, 28),
                PANEL if selected else BACKGROUND,
            )
            arcade.draw_rect_outline(
                arcade.XYWH(x + tab_width / 2, height - 78, tab_width - 5, 28),
                ACCENT if selected else LOCKED,
                border_width=1,
            )
            arcade.draw_text(
                category,
                x + tab_width / 2,
                height - 83,
                ACCENT if selected else MUTED,
                font_size=11,
                bold=selected,
                anchor_x="center",
            )

        list_left = 28
        list_width = width * 0.43
        detail_left = list_left + list_width + 22
        arcade.draw_rect_filled(
            arcade.XYWH(list_left + list_width / 2, height / 2 - 25, list_width, height - 148),
            PANEL,
        )
        arcade.draw_rect_filled(
            arcade.XYWH(
                detail_left + (width - detail_left - 28) / 2,
                height / 2 - 25,
                width - detail_left - 28,
                height - 148,
            ),
            PANEL,
        )

        for row in range(ROWS_PER_PAGE):
            entry_index = self.scroll_offset + row
            if entry_index >= len(entries):
                break
            category, name, definition = entries[entry_index]
            y = height - 137 - row * 30
            is_selected = entry_index == self.selected_index
            unlocked = name in self.discovered
            color = (
                RARITY_COLORS[definition["rarity"]]
                if unlocked
                else LOCKED
            )
            if is_selected:
                arcade.draw_rect_filled(
                    arcade.XYWH(list_left + list_width / 2, y + 7, list_width - 12, 27),
                    (67, 78, 100),
                )
            arcade.draw_text(
                name.title(),
                list_left + 12,
                y,
                color,
                font_size=12,
                bold=is_selected,
            )
            arcade.draw_text(
                "FOUND" if unlocked else "LOCKED",
                list_left + list_width - 12,
                y,
                MUTED if unlocked else LOCKED,
                font_size=9,
                anchor_x="right",
            )

        if entries:
            self.draw_selected_detail(
                entries[self.selected_index],
                detail_left,
                width - 28,
                height,
            )
        arcade.draw_text(
            "Up / Down or mouse wheel: browse   |   1-4: filter   |   Esc: main menu",
            width / 2,
            18,
            MUTED,
            font_size=11,
            anchor_x="center",
        )

    def draw_selected_detail(self, entry, left, right, height):
        category, name, definition = entry
        unlocked = name in self.discovered
        color = RARITY_COLORS[definition["rarity"]] if unlocked else LOCKED
        arcade.draw_text(
            category.rstrip("S").title(),
            left + 18,
            height - 132,
            MUTED,
            font_size=11,
        )
        arcade.draw_text(
            name.title() if unlocked else "LOCKED",
            left + 18,
            height - 164,
            color,
            font_size=21,
            bold=True,
        )
        if not unlocked:
            arcade.draw_text(
                "Obtain this item during a run to reveal its details.",
                left + 18,
                height - 202,
                LOCKED,
                font_size=12,
                multiline=True,
                width=right - left - 36,
            )
            return

        lines = item_details(category, name, definition)
        y = height - 202
        for line in lines:
            for wrapped_line in textwrap.wrap(line, width=48) or [""]:
                arcade.draw_text(
                    wrapped_line,
                    left + 18,
                    y,
                    TEXT,
                    font_size=12,
                )
                y -= 23

    def on_key_press(self, key, modifiers):
        if key == arcade.key.ESCAPE:
            self.window.show_view(self.return_view)
        elif key in (arcade.key.UP, arcade.key.W):
            self.select_entry(self.selected_index - 1)
        elif key in (arcade.key.DOWN, arcade.key.S):
            self.select_entry(self.selected_index + 1)
        elif key in (arcade.key.KEY_1, arcade.key.KEY_2, arcade.key.KEY_3, arcade.key.KEY_4):
            category_index = key - arcade.key.KEY_1
            self.select_category(
                ("ALL", "WEAPONS", "ARMOR", "CONSUMABLES")[category_index]
            )

    def on_mouse_scroll(self, x, y, scroll_x, scroll_y):
        self.select_entry(self.selected_index - int(scroll_y))

    def on_mouse_press(self, x, y, button, modifiers):
        if button != arcade.MOUSE_BUTTON_LEFT:
            return
        height, width = self.window.height, self.window.width
        tab_width = (width - 56) / 4
        if height - 96 <= y <= height - 60 and x >= 28:
            category_index = min(3, int((x - 28) / tab_width))
            self.select_category(
                ("ALL", "WEAPONS", "ARMOR", "CONSUMABLES")[category_index]
            )
            return
        row = round((height - 137 - y) / 30)
        if 0 <= row < ROWS_PER_PAGE:
            self.select_entry(self.scroll_offset + row)

    def select_category(self, category):
        self.selected_category = category
        self.selected_index = 0
        self.scroll_offset = 0

    def select_entry(self, index):
        entries = self.entries
        if not entries:
            return
        self.selected_index = max(0, min(len(entries) - 1, index))
        if self.selected_index < self.scroll_offset:
            self.scroll_offset = self.selected_index
        elif self.selected_index >= self.scroll_offset + ROWS_PER_PAGE:
            self.scroll_offset = self.selected_index - ROWS_PER_PAGE + 1
