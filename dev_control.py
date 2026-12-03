"""In-game developer console and safe item-spawn commands for testing."""

from dataclasses import dataclass
import textwrap

import arcade

from fungeon_loot import ARMOR, ITEMS, WEAPONS


MAX_SPAWN_AMOUNT = 99
MAX_COMMAND_LENGTH = 100
MAX_OUTPUT_LINES = 40


@dataclass(frozen=True)
class DevCommandResult:
    message: str
    item: str | None = None
    amount: int = 0
    give_all: bool = False


def parse_dev_command(command: str) -> DevCommandResult:
    """Parse a built-in developer command; never execute arbitrary code."""
    normalized = " ".join(command.strip().lower().split())
    if not normalized:
        return DevCommandResult("Enter a command. Type help for commands.")
    if normalized == "help":
        return DevCommandResult(
            "Commands: help | items | spawn <item name> [amount] | give all"
        )
    if normalized == "items":
        names = sorted((*WEAPONS, *ITEMS, *ARMOR))
        return DevCommandResult("Available items: " + ", ".join(names))
    if normalized in ("give all", "give all items"):
        return DevCommandResult("Gave you 999 of every item.", give_all=True)

    parts = normalized.split()
    if parts[0] != "spawn":
        return DevCommandResult(
            "Unknown command. Type help for commands."
        )
    if len(parts) < 2:
        return DevCommandResult("Usage: spawn <item name> [amount]")

    amount = 1
    if parts[-1].isdigit():
        amount = int(parts.pop())
        if amount < 1 or amount > MAX_SPAWN_AMOUNT:
            return DevCommandResult(
                f"Amount must be between 1 and {MAX_SPAWN_AMOUNT}."
            )
    item_name = " ".join(parts[1:])
    if item_name not in WEAPONS and item_name not in ITEMS and item_name not in ARMOR:
        return DevCommandResult(
            f"Unknown item '{item_name}'. Type items to list valid names."
        )
    return DevCommandResult(f"Spawned {amount}x {item_name}.", item_name, amount)


class DevConsole:
    """Track console input/output and draw the in-game terminal overlay."""

    def __init__(self):
        self.is_open = False
        self.input_buffer = ""
        self.output_lines = [
            "Developer console - type help for commands."
        ]

    def toggle(self):
        self.is_open = not self.is_open
        if not self.is_open:
            self.input_buffer = ""

    def try_close(self) -> bool:
        if self.input_buffer:
            self._append("Submit the current command with Enter before closing.")
            return False
        self.toggle()
        return True

    def add_text(self, text: str):
        if not self.is_open:
            return
        filtered = "".join(
            character
            for character in text
            if character.isprintable() and character not in "\r\n\t"
        )
        self.input_buffer = (
            self.input_buffer + filtered
        )[:MAX_COMMAND_LENGTH]

    def backspace(self):
        self.input_buffer = self.input_buffer[:-1]

    def submit(self) -> DevCommandResult:
        command = self.input_buffer
        self.input_buffer = ""
        self._append(f"> {command}")
        result = parse_dev_command(command)
        self._append(result.message)
        return result

    def draw(self, screen_width: int, screen_height: int):
        panel_width = min(760, screen_width - 48)
        panel_height = min(380, screen_height - 48)
        center_x = screen_width / 2
        center_y = screen_height / 2
        arcade.draw_rect_filled(
            arcade.XYWH(center_x, center_y, panel_width, panel_height),
            (12, 17, 26, 245),
        )
        arcade.draw_rect_outline(
            arcade.XYWH(center_x, center_y, panel_width, panel_height),
            (100, 220, 170),
            border_width=2,
        )
        left = center_x - panel_width / 2 + 20
        top = center_y + panel_height / 2 - 30
        arcade.draw_text(
            "DEV CONSOLE  |  P close  |  Enter run  |  Esc close",
            left,
            top,
            (100, 220, 170),
            font_size=13,
            bold=True,
        )
        visible_lines = max(
            1,
            min(MAX_OUTPUT_LINES, int((panel_height - 90) // 22)),
        )
        for index, line in enumerate(self.output_lines[-visible_lines:]):
            arcade.draw_text(
                line,
                left,
                top - 35 - index * 22,
                (205, 215, 230),
                font_size=11,
            )
        arcade.draw_text(
            f"> {self.input_buffer}_",
            left,
            center_y - panel_height / 2 + 22,
            (255, 255, 255),
            font_size=13,
        )

    def _append(self, message: str):
        self.output_lines.extend(
            textwrap.wrap(message, width=88, break_long_words=False, break_on_hyphens=False) or [""]
        )
        self.output_lines = self.output_lines[-MAX_OUTPUT_LINES:]
