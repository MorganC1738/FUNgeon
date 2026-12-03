"""Drawing and mouse hit-testing for the game HUD and inventory."""

import arcade

# Use the loot module's palette as the single source of rarity colors.
from fungeon_loot import ARMOR, ITEMS, LOOT_COLORS, RARITY_COLORS, WEAPONS


HEALTH_BACKGROUND = (75, 43, 52)
HEALTH_FILL = (220, 65, 78)
SLOT_BACKGROUND = (48, 56, 78)
SLOT_UNSELECTED = (105, 112, 128)
SLOT_SELECTED = (100, 220, 170)
ACCENT_COLOR = SLOT_SELECTED
TEXT_COLOR = (240, 244, 255)


class FungeonUI:
    """Render the health bar, weapon slots, and inventory overlay."""

    def __init__(self):
        self.selected_slot = 1

    def select_slot(self, slot):
        if slot not in (1, 2):
            raise ValueError("Slot must be 1 or 2.")
        self.selected_slot = slot

    def draw(
        self,
        screen_width,
        screen_height,
        health,
        max_health,
        inventory,
        slot_items,
    ):
        self._draw_health_bar(health, max_health)
        self._draw_slots(screen_width, screen_height, inventory, slot_items)

    def draw_active_effects(
        self,
        screen_width,
        shield,
        damage_boost,
        damage_boost_timer,
        movement_boost=0,
        movement_boost_timer=0,
        weapon_ability_name=None,
        weapon_ability_cooldown=0,
        armor_ability_name=None,
        armor_ability_cooldown=0,
        armor_abilities=(),
    ):
        """Show persistent buffs just above the bottom-right equipment slots."""
        active_effects = []
        if shield > 0:
            active_effects.append((f"WARD {shield:g}", (105, 205, 225)))
        if damage_boost > 0 and damage_boost_timer > 0:
            active_effects.append(
                (
                    f"BERSERK +{damage_boost:.0%} {damage_boost_timer:.1f}s",
                    (255, 115, 80),
                )
            )
        if movement_boost > 0 and movement_boost_timer > 0:
            active_effects.append(
                (
                    f"SWIFT +{movement_boost:.0%} {movement_boost_timer:.1f}s",
                    (120, 235, 165),
                )
            )
        if weapon_ability_name:
            ability_state = (
                "READY"
                if weapon_ability_cooldown <= 0
                else f"{weapon_ability_cooldown:.1f}s"
            )
            active_effects.append(
                (
                    f"Q  {weapon_ability_name}  {ability_state}",
                    (190, 145, 255),
                )
            )
        if armor_ability_name:
            ability_state = (
                "READY"
                if armor_ability_cooldown <= 0
                else f"{armor_ability_cooldown:.1f}s"
            )
            active_effects.append(
                (
                    f"ARMOR  {armor_ability_name}  {ability_state}",
                    (255, 190, 110),
                )
            )
        for key_name, ability_name, cooldown in armor_abilities:
            ability_state = "READY" if cooldown <= 0 else f"{cooldown:.1f}s"
            active_effects.append(
                (
                    f"{key_name}  {ability_name}  {ability_state}",
                    (255, 190, 110),
                )
            )

        for index, (label, color) in enumerate(active_effects):
            y = 84 + index * 24
            arcade.draw_rect_filled(
                arcade.XYWH(screen_width - 92, y, 168, 21),
                (25, 32, 46, 225),
            )
            arcade.draw_rect_outline(
                arcade.XYWH(screen_width - 92, y, 168, 21),
                color,
                border_width=2,
            )
            arcade.draw_text(
                label,
                screen_width - 92,
                y,
                color,
                font_size=11,
                bold=True,
                anchor_x="center",
                anchor_y="center",
            )

    def draw_inventory(
        self,
        screen_width,
        screen_height,
        inventory,
        slot_items,
        selected_item,
        scroll_offset=0,
        armor_slots=None,
    ):
        arcade.draw_rect_filled(
            arcade.XYWH(
                screen_width / 2,
                screen_height / 2,
                screen_width,
                screen_height,
            ),
            (12, 15, 25, 220),
        )

        divider_x = screen_width * 0.56
        left_center_x = divider_x / 2
        right_left = divider_x + 12
        right_width = screen_width - right_left - 24
        panel_bottom = 30
        panel_height = screen_height - 60
        for panel_x, panel_width in (
            (left_center_x, divider_x - 30),
            (right_left + right_width / 2, right_width),
        ):
            arcade.draw_rect_filled(
                arcade.XYWH(panel_x, screen_height / 2, panel_width, panel_height),
                (25, 32, 48, 245),
            )
            arcade.draw_rect_outline(
                arcade.XYWH(panel_x, screen_height / 2, panel_width, panel_height),
                (83, 99, 125),
                border_width=2,
            )

        arcade.draw_text(
            "INVENTORY",
            28,
            screen_height - 62,
            TEXT_COLOR,
            font_size=25,
            bold=True,
        )
        arcade.draw_text(
            f"{len(inventory)} item types  |  Click an item, then an equipment slot",
            28,
            screen_height - 88,
            (175, 188, 208),
            font_size=11,
        )

        grid_left, card_width, card_height, row_height, grid_top, visible_rows = (
            self._inventory_grid_metrics(screen_width, screen_height)
        )
        max_scroll = self.inventory_scroll_limit(
            screen_width,
            screen_height,
            inventory,
        )
        scroll_offset = max(0, min(scroll_offset, max_scroll))
        entries = list(inventory.items())
        start_index = scroll_offset * 2
        end_index = min(len(entries), start_index + visible_rows * 2)

        for index in range(start_index, end_index):
            item_name, (amount, rarity) = entries[index]
            row = (index - start_index) // 2
            column = index % 2
            x = grid_left + column * (card_width + 12) + card_width / 2
            y = grid_top - row * row_height - card_height / 2
            rarity_color = RARITY_COLORS.get(rarity, SLOT_SELECTED)
            item_color = LOOT_COLORS.get(item_name, TEXT_COLOR)
            arcade.draw_rect_filled(
                arcade.XYWH(x, y, card_width, card_height),
                (39, 48, 66),
            )
            arcade.draw_rect_outline(
                arcade.XYWH(x, y, card_width, card_height),
                SLOT_SELECTED if item_name == selected_item else rarity_color,
                border_width=3 if item_name == selected_item else 2,
            )
            arcade.draw_circle_filled(x - card_width / 2 + 23, y + 7, 14, item_color)
            arcade.draw_circle_outline(
                x - card_width / 2 + 23,
                y + 7,
                14,
                rarity_color,
                border_width=2,
            )
            arcade.draw_text(
                item_name[:1].upper(),
                x - card_width / 2 + 23,
                y + 7,
                SLOT_BACKGROUND,
                font_size=13,
                bold=True,
                anchor_x="center",
                anchor_y="center",
            )
            arcade.draw_text(
                item_name,
                x - card_width / 2 + 44,
                y + 15,
                TEXT_COLOR,
                font_size=11,
                bold=True,
            )
            arcade.draw_text(
                f"{rarity.upper()}  |  {amount}x",
                x - card_width / 2 + 44,
                y - 5,
                rarity_color,
                font_size=9,
                bold=True,
            )
            equipped_slots = [
                f"SLOT {slot}"
                for slot, equipped_item in slot_items.items()
                if equipped_item == item_name
            ]
            if equipped_slots:
                arcade.draw_text(
                    " / ".join(equipped_slots),
                    x - card_width / 2 + 44,
                    y - 20,
                    ACCENT_COLOR,
                    font_size=9,
                    bold=True,
                )

        if end_index < len(entries):
            arcade.draw_text(
                f"Showing {start_index + 1}-{end_index} of {len(entries)}  |  Scroll to browse",
                28,
                panel_bottom + 10,
                (175, 188, 208),
                font_size=10,
            )
        elif not entries:
            arcade.draw_text(
                "Your inventory is empty",
                left_center_x,
                screen_height / 2,
                (175, 188, 208),
                font_size=16,
                anchor_x="center",
            )

        self._draw_player_equipment_panel(
            screen_width,
            screen_height,
            inventory,
            slot_items,
            selected_item,
            armor_slots,
        )

    def _draw_player_equipment_panel(
        self,
        screen_width,
        screen_height,
        inventory,
        slot_items,
        selected_item,
        armor_slots=None,
    ):
        armor_slots = armor_slots or {}
        divider_x = screen_width * 0.56
        right_left = divider_x + 12
        right_width = screen_width - right_left - 24
        center_x = right_left + right_width / 2
        panel_bottom = 30
        arcade.draw_text(
            "EQUIPMENT",
            right_left + 12,
            screen_height - 62,
            TEXT_COLOR,
            font_size=22,
            bold=True,
        )
        arcade.draw_text(
            "Your adventurer",
            right_left + 12,
            screen_height - 87,
            (175, 188, 208),
            font_size=11,
        )

        slot_width = min(118, right_width * 0.38)
        slot_height = 100
        slot_y = screen_height * 0.66
        slot_centers = (
            right_left + slot_width / 2 + 6,
            right_left + right_width - slot_width / 2 - 6,
        )
        body_y = screen_height * 0.58

        arcade.draw_circle_filled(center_x, body_y + 50, 20, (228, 187, 139))
        arcade.draw_circle_outline(
            center_x,
            body_y + 50,
            20,
            (255, 224, 185),
            border_width=2,
        )
        arcade.draw_rect_filled(
            arcade.XYWH(center_x, body_y + 8, 48, 50),
            (76, 113, 151),
        )
        arcade.draw_rect_outline(
            arcade.XYWH(center_x, body_y + 8, 48, 50),
            (135, 174, 211),
            border_width=2,
        )
        arcade.draw_line(
            center_x - 15,
            body_y - 15,
            center_x - 23,
            body_y - 55,
            (228, 187, 139),
            8,
        )
        arcade.draw_line(
            center_x + 15,
            body_y - 15,
            center_x + 23,
            body_y - 55,
            (228, 187, 139),
            8,
        )
        arcade.draw_line(
            center_x - 11,
            body_y - 15,
            center_x - 14,
            body_y - 61,
            (97, 113, 132),
            10,
        )
        arcade.draw_line(
            center_x + 11,
            body_y - 15,
            center_x + 14,
            body_y - 61,
            (97, 113, 132),
            10,
        )

        for slot, slot_x in enumerate(slot_centers, start=1):
            item_name = slot_items.get(slot)
            item_data = inventory.get(item_name) if item_name else None
            rarity = item_data[1] if item_data else None
            border_color = (
                RARITY_COLORS.get(rarity, SLOT_SELECTED)
                if item_data
                else (92, 108, 132)
            )
            arcade.draw_rect_filled(
                arcade.XYWH(slot_x, slot_y, slot_width, slot_height),
                (35, 44, 61),
            )
            arcade.draw_rect_outline(
                arcade.XYWH(slot_x, slot_y, slot_width, slot_height),
                ACCENT_COLOR if selected_item in inventory else border_color,
                border_width=3 if selected_item in inventory else 2,
            )
            arcade.draw_text(
                f"SLOT {slot}",
                slot_x,
                slot_y + slot_height / 2 - 17,
                ACCENT_COLOR,
                font_size=11,
                bold=True,
                anchor_x="center",
            )
            if item_data:
                arcade.draw_circle_filled(
                    slot_x,
                    slot_y + 13,
                    17,
                    LOOT_COLORS.get(item_name, TEXT_COLOR),
                )
                arcade.draw_text(
                    item_name[:1].upper(),
                    slot_x,
                    slot_y + 13,
                    SLOT_BACKGROUND,
                    font_size=15,
                    bold=True,
                    anchor_x="center",
                    anchor_y="center",
                )
                arcade.draw_text(
                    item_name,
                    slot_x,
                    slot_y - 13,
                    TEXT_COLOR,
                    font_size=9,
                    bold=True,
                    anchor_x="center",
                )
                if item_name in ITEMS:
                    arcade.draw_text(
                        f"{item_data[0]}x",
                        slot_x,
                        slot_y - 31,
                        border_color,
                        font_size=9,
                        anchor_x="center",
                    )
            else:
                arcade.draw_text(
                    "EMPTY",
                    slot_x,
                    slot_y + 4,
                    (150, 162, 181),
                    font_size=12,
                    bold=True,
                    anchor_x="center",
                )
                arcade.draw_text(
                    "select item to equip",
                    slot_x,
                    slot_y - 19,
                    (150, 162, 181),
                    font_size=8,
                    anchor_x="center",
                )

        armor_slot_y = screen_height * 0.43
        armor_width = min(104, right_width * 0.29)
        armor_slot_centers = (
            right_left + armor_width / 2 + 4,
            right_left + right_width / 2,
            right_left + right_width - armor_width / 2 - 4,
        )
        for armor_type, armor_x in zip(("mask", "belt", "boots"), armor_slot_centers):
            item_name = armor_slots.get(armor_type)
            item_data = inventory.get(item_name) if item_name else None
            border_color = RARITY_COLORS.get(item_data[1], SLOT_SELECTED) if item_data else (92, 108, 132)
            arcade.draw_rect_filled(arcade.XYWH(armor_x, armor_slot_y, armor_width, 58), (35, 44, 61))
            arcade.draw_rect_outline(arcade.XYWH(armor_x, armor_slot_y, armor_width, 58), border_color, border_width=2)
            arcade.draw_text(armor_type.upper(), armor_x, armor_slot_y + 15, ACCENT_COLOR, font_size=10, bold=True, anchor_x="center")
            if item_name:
                arcade.draw_text(item_name[:18], armor_x, armor_slot_y - 8, TEXT_COLOR, font_size=9, bold=True, anchor_x="center")
                arcade.draw_text("ARMOR", armor_x, armor_slot_y - 23, border_color, font_size=8, anchor_x="center")
            else:
                arcade.draw_text("EMPTY", armor_x, armor_slot_y - 10, (150, 162, 181), font_size=9, bold=True, anchor_x="center")

        details_x = right_left + 12
        details_width = right_width - 24
        details_center_y = screen_height * 0.28
        arcade.draw_rect_filled(
            arcade.XYWH(details_x + details_width / 2, details_center_y, details_width, 112),
            (34, 42, 58),
        )
        arcade.draw_rect_outline(
            arcade.XYWH(details_x + details_width / 2, details_center_y, details_width, 112),
            (71, 86, 108),
            border_width=1,
        )
        if selected_item in inventory:
            amount, rarity = inventory[selected_item]
            arcade.draw_text(
                selected_item,
                details_x + 10,
                details_center_y + 37,
                RARITY_COLORS.get(rarity, TEXT_COLOR),
                font_size=14,
                bold=True,
            )
            description = self._item_description(selected_item, amount)
            for index, line in enumerate(self._wrap_text(description, 45)[:4]):
                arcade.draw_text(
                    line,
                    details_x + 10,
                    details_center_y + 15 - index * 16,
                    TEXT_COLOR,
                    font_size=10,
                )
        else:
            arcade.draw_text(
                "Select an item to see its details",
                details_x + 10,
                details_center_y + 20,
                (175, 188, 208),
                font_size=11,
            )

        arcade.draw_text(
            "Click a weapon/consumable for SLOT 1/2; click armor for its type.",
            details_x,
            panel_bottom + 74,
            ACCENT_COLOR,
            font_size=10,
        )
        arcade.draw_text(
            "Click an occupied slot with no item selected to unequip.",
            details_x,
            panel_bottom + 55,
            (175, 188, 208),
            font_size=9,
        )
        arcade.draw_text(
            "TAB closes inventory",
            details_x,
            panel_bottom + 25,
            (175, 188, 208),
            font_size=9,
        )

    def inventory_item_at(
        self,
        x,
        y,
        screen_width,
        screen_height,
        inventory,
        scroll_offset=0,
    ):
        """Return the visible inventory item under the cursor, if any."""
        grid_left, card_width, card_height, row_height, grid_top, visible_rows = (
            self._inventory_grid_metrics(screen_width, screen_height)
        )
        start_index = max(0, scroll_offset) * 2
        end_index = min(len(inventory), start_index + visible_rows * 2)
        for index, item_name in enumerate(inventory):
            if not start_index <= index < end_index:
                continue
            row = (index - start_index) // 2
            column = index % 2
            center_x = grid_left + column * (card_width + 12) + card_width / 2
            center_y = grid_top - row * row_height - card_height / 2
            if (
                center_x - card_width / 2 <= x <= center_x + card_width / 2
                and center_y - card_height / 2 <= y <= center_y + card_height / 2
            ):
                return item_name
        return None

    def equipment_slot_at(self, x, y, screen_width, screen_height):
        """Return the equipment slot box clicked in the player diagram."""
        divider_x = screen_width * 0.56
        right_left = divider_x + 12
        right_width = screen_width - right_left - 24
        slot_width = min(118, right_width * 0.38)
        slot_height = 100
        slot_y = screen_height * 0.66
        slot_centers = (
            right_left + slot_width / 2 + 6,
            right_left + right_width - slot_width / 2 - 6,
        )
        for slot, slot_x in enumerate(slot_centers, start=1):
            if (
                slot_x - slot_width / 2 <= x <= slot_x + slot_width / 2
                and slot_y - slot_height / 2 <= y <= slot_y + slot_height / 2
            ):
                return slot

        armor_slot_y = screen_height * 0.43
        armor_width = min(104, right_width * 0.29)
        armor_slot_centers = (
            right_left + armor_width / 2 + 4,
            right_left + right_width / 2,
            right_left + right_width - armor_width / 2 - 4,
        )
        for armor_type, armor_x in zip(("mask", "belt", "boots"), armor_slot_centers):
            if (
                armor_x - armor_width / 2 <= x <= armor_x + armor_width / 2
                and armor_slot_y - 29 <= y <= armor_slot_y + 29
            ):
                return armor_type
        return None

    def inventory_scroll_limit(self, screen_width, screen_height, inventory):
        """Return the largest valid row offset for the visible inventory grid."""
        *_, visible_rows = self._inventory_grid_metrics(
            screen_width,
            screen_height,
        )
        total_rows = (len(inventory) + 1) // 2
        return max(0, total_rows - visible_rows)

    @staticmethod
    def _inventory_grid_metrics(screen_width, screen_height):
        divider_x = screen_width * 0.56
        grid_left = 26
        card_height = 68
        row_height = 78
        grid_top = screen_height - 128
        available_width = divider_x - grid_left - 14
        card_width = (available_width - 12) / 2
        visible_rows = max(
            1,
            int((grid_top - card_height - 58) // row_height) + 1,
        )
        return (
            grid_left,
            card_width,
            card_height,
            row_height,
            grid_top,
            visible_rows,
        )

    @staticmethod
    def _item_description(item_name, amount):
        if item_name in WEAPONS:
            weapon = WEAPONS[item_name]
            description = (
                f"{weapon['attack_type'].title()} weapon  |  "
                f"{weapon['damage']} damage  |  reach {weapon['range']:g}  |  "
                f"{weapon['cooldown']:g}s cooldown"
            )
            ability = weapon.get("ability")
            if ability:
                description += (
                    f"  |  Q: {ability['name']} "
                    f"({ability['cooldown']:g}s cooldown) - "
                    f"{ability['description']}"
                )
            return description
        if item_name in ARMOR:
            armor = ARMOR[item_name]
            effect = f"  |  {armor['description']}" if armor["effect"] != "none" else ""
            ability = armor.get("ability")
            ability_text = f"  |  Q: {ability['name']} - {ability['description']}" if ability else ""
            return f"{armor['armor_type'].title()} armor  |  +{armor['health_bonus']} max health{effect}{ability_text}  ({amount} available)"
        item = ITEMS[item_name]
        return f"{item['description']}  ({amount} available)"

    @staticmethod
    def _wrap_text(text, max_characters):
        words = text.split()
        lines = []
        current_line = ""
        for word in words:
            candidate = f"{current_line} {word}".strip()
            if len(candidate) > max_characters and current_line:
                lines.append(current_line)
                current_line = word
            else:
                current_line = candidate
        if current_line:
            lines.append(current_line)
        return lines

    def _draw_health_bar(self, health, max_health):
        # Clip the fill ratio so health changes always stay within the bar.
        left = 22
        bottom = 23
        width = 230
        height = 20
        health_ratio = max(0, min(1, health / max_health)) if max_health > 0 else 0

        arcade.draw_text(
            f"Health: {max(0, health):g} / {max_health:g}",
            left,
            bottom + height + 5,
            TEXT_COLOR,
            font_size=13,
        )
        arcade.draw_rect_filled(
            arcade.XYWH(left + width / 2, bottom + height / 2, width, height),
            HEALTH_BACKGROUND,
        )
        if health_ratio > 0:
            arcade.draw_rect_filled(
                arcade.XYWH(
                    left + width * health_ratio / 2,
                    bottom + height / 2,
                    width * health_ratio,
                    height - 4,
                ),
                HEALTH_FILL,
            )
        arcade.draw_rect_outline(
            arcade.XYWH(left + width / 2, bottom + height / 2, width, height),
            TEXT_COLOR,
            border_width=2,
        )

    def _draw_slots(self, screen_width, screen_height, inventory, slot_items):
        # Keep two fixed HUD positions; selection changes size and brightness.
        selected_size = 64
        unselected_size = 52
        gap = 12
        right_margin = 20
        bottom = 8
        group_width = selected_size * 2 + gap
        left = screen_width - right_margin - group_width

        for slot in (1, 2):
            selected = slot == self.selected_slot
            size = selected_size if selected else unselected_size
            cell_left = left + (slot - 1) * (selected_size + gap)
            x = cell_left + selected_size / 2
            y = bottom + size / 2
            item_name = slot_items.get(slot)
            item_data = inventory.get(item_name) if item_name else None
            if item_data:
                rarity_color = RARITY_COLORS.get(item_data[1], SLOT_SELECTED)
                color = rarity_color if selected else tuple(
                    int(channel * 0.55) for channel in rarity_color
                )
            else:
                color = SLOT_SELECTED if selected else SLOT_UNSELECTED

            arcade.draw_rect_filled(
                arcade.XYWH(x, y, size, size),
                SLOT_BACKGROUND if selected else (38, 43, 57),
            )
            arcade.draw_rect_outline(
                arcade.XYWH(x, y, size, size),
                color,
                border_width=3 if selected else 2,
            )
            if item_name and item_data:
                # Weapon initials stand in for art, with rarity coloring the border.
                icon_color = LOOT_COLORS.get(item_name, TEXT_COLOR)
                arcade.draw_circle_filled(x, y + 3, size * 0.25, icon_color)
                arcade.draw_circle_outline(
                    x,
                    y + 3,
                    size * 0.25,
                    color,
                    border_width=2,
                )
                arcade.draw_text(
                    item_name[:1].upper(),
                    x,
                    y + 3,
                    SLOT_BACKGROUND,
                    font_size=17 if selected else 14,
                    bold=True,
                    anchor_x="center",
                    anchor_y="center",
                )
                if item_name in ITEMS:
                    arcade.draw_text(
                        "USE",
                        x,
                        y + size * 0.3,
                        color,
                        font_size=8,
                        bold=True,
                        anchor_x="center",
                        anchor_y="center",
                    )
                arcade.draw_text(
                    str(slot),
                    x,
                    bottom + 3,
                    color,
                    font_size=11,
                    bold=True,
                    anchor_x="center",
                )
            else:
                arcade.draw_text(
                    str(slot),
                    x,
                    y,
                    color,
                    font_size=22 if selected else 17,
                    bold=selected,
                    anchor_x="center",
                    anchor_y="center",
                )