"""Chest contents, dropped weapon visuals, and chest behavior."""

import math
import random
from typing import Literal, NotRequired, TypedDict

import arcade


# Restrict rarity values to the tiers used by the loot and UI systems.
Rarity = Literal["common", "uncommon", "rare", "epic", "legendary", "mythic"]
AttackType = Literal["slash", "stab", "slam", "spin"]
ChestRarity = Literal["common", "uncommon", "rare", "epic", "legendary"]


class LootDefinition(TypedDict):
    rarity: Rarity
    quantity: tuple[int, int]
    range: float
    damage: int
    cooldown: float
    attack_type: AttackType
    width: float
    arc_angle: float


class WeaponAbility(TypedDict):
    name: str
    description: str
    effect: str
    cooldown: float
    value: int
    radius: int
    duration: float
    count: NotRequired[int]


class WeaponLootDefinition(LootDefinition):
    ability: NotRequired[WeaponAbility]


class ItemDefinition(TypedDict):
    rarity: Rarity
    description: str
    effect: str
    value: int
    radius: int
    duration: float


ArmorType = Literal["mask", "belt", "boots"]


class ArmorAbility(TypedDict):
    name: str
    description: str
    effect: str
    cooldown: float
    value: int
    radius: int
    duration: float


class ArmorDefinition(TypedDict):
    rarity: Rarity
    armor_type: ArmorType
    description: str
    health_bonus: int
    effect: str
    value: float
    ability: NotRequired[ArmorAbility]


class LootDrop(TypedDict):
    rarity: Rarity
    quantity: int


class ChestDefinition(TypedDict):
    color: tuple[int, int, int]
    item_count: tuple[int, int]
    rarity_weights: dict[Rarity, int]


CHEST_DARK = (82, 49, 32)
CHEST_TRIM = (240, 190, 75)
CHEST_WIDTH = 56
CHEST_HEIGHT = 42
LOOT_DROP_RADIUS = 105
LOOT_ITEM_RADIUS = 12
LOOT_ITEM_SPACING = LOOT_ITEM_RADIUS * 2 + 8

# Weapons use distinct attack shapes and trade reach, area, damage, and speed.
WEAPONS: dict[str, WeaponLootDefinition] = {
    "training sword": {
        "rarity": "common",
        "quantity": (1, 1),
        "range": 92,
        "damage": 10,
        "cooldown": 1.0,
        "attack_type": "slash",
        "width": 0,
        "arc_angle": 76,
    },
    "rusty dagger": {
        "rarity": "common",
        "quantity": (1, 2),
        "range": 82,
        "damage": 13,
        "cooldown": 0.48,
        "attack_type": "stab",
        "width": 22,
        "arc_angle": 0,
    },
    "woodcutter axe": {
        "rarity": "common",
        "quantity": (1, 1),
        "range": 78,
        "damage": 20,
        "cooldown": 1.3,
        "attack_type": "slam",
        "width": 90,
        "arc_angle": 0,
    },
    "copper shortblade": {
        "rarity": "common",
        "quantity": (1, 2),
        "range": 76,
        "damage": 15,
        "cooldown": 0.42,
        "attack_type": "stab",
        "width": 20,
        "arc_angle": 0,
    },
    "iron sword": {
        "rarity": "uncommon",
        "quantity": (1, 1),
        "range": 112,
        "damage": 22,
        "cooldown": 0.82,
        "attack_type": "slash",
        "width": 0,
        "arc_angle": 92,
    },
    "duelist's rapier": {
        "rarity": "uncommon",
        "quantity": (1, 1),
        "range": 132,
        "damage": 24,
        "cooldown": 0.72,
        "attack_type": "stab",
        "width": 28,
        "arc_angle": 0,
    },
    "stone maul": {
        "rarity": "uncommon",
        "quantity": (1, 1),
        "range": 82,
        "damage": 31,
        "cooldown": 1.45,
        "attack_type": "slam",
        "width": 118,
        "arc_angle": 0,
    },
    "boar-spear": {
        "rarity": "uncommon",
        "quantity": (1, 1),
        "range": 148,
        "damage": 27,
        "cooldown": 0.88,
        "attack_type": "stab",
        "width": 32,
        "arc_angle": 0,
    },
    "hunters spear": {
        "rarity": "rare",
        "quantity": (1, 1),
        "range": 158,
        "damage": 32,
        "cooldown": 0.9,
        "attack_type": "stab",
        "width": 34,
        "arc_angle": 0,
    },
    "moonfang sabre": {
        "rarity": "rare",
        "quantity": (1, 1),
        "range": 118,
        "damage": 29,
        "cooldown": 0.66,
        "attack_type": "slash",
        "width": 0,
        "arc_angle": 118,
    },
    "ironquake hammer": {
        "rarity": "rare",
        "quantity": (1, 1),
        "range": 92,
        "damage": 43,
        "cooldown": 1.55,
        "attack_type": "slam",
        "width": 142,
        "arc_angle": 0,
    },
    "frostbite twinblades": {
        "rarity": "rare",
        "quantity": (1, 1),
        "range": 92,
        "damage": 24,
        "cooldown": 0.5,
        "attack_type": "spin",
        "width": 0,
        "arc_angle": 0,
    },
    "flame greatsword": {
        "rarity": "epic",
        "quantity": (1, 1),
        "range": 136,
        "damage": 48,
        "cooldown": 0.95,
        "attack_type": "slash",
        "width": 0,
        "arc_angle": 106,
    },
    "needle of embers": {
        "rarity": "epic",
        "quantity": (1, 1),
        "range": 176,
        "damage": 42,
        "cooldown": 0.72,
        "attack_type": "stab",
        "width": 38,
        "arc_angle": 0,
    },
    "volcanic crusher": {
        "rarity": "epic",
        "quantity": (1, 1),
        "range": 105,
        "damage": 62,
        "cooldown": 1.65,
        "attack_type": "slam",
        "width": 166,
        "arc_angle": 0,
    },
    "cyclone chakram": {
        "rarity": "epic",
        "quantity": (1, 1),
        "range": 100,
        "damage": 27,
        "cooldown": 0.58,
        "attack_type": "spin",
        "width": 0,
        "arc_angle": 0,
    },
    "glacier fang": {
        "rarity": "epic",
        "quantity": (1, 1),
        "range": 142,
        "damage": 46,
        "cooldown": 0.82,
        "attack_type": "slash",
        "width": 0,
        "arc_angle": 112,
        "ability": {
            "name": "Glacial Nova",
            "description": "Freeze and wound enemies around you",
            "effect": "frost_wave",
            "cooldown": 10,
            "value": 38,
            "radius": 170,
            "duration": 1.4,
        },
    },
    "stormblade": {
        "rarity": "legendary",
        "quantity": (1, 1),
        "range": 155,
        "damage": 66,
        "cooldown": 0.76,
        "attack_type": "slash",
        "width": 0,
        "arc_angle": 132,
    },
    "sky-piercer": {
        "rarity": "legendary",
        "quantity": (1, 1),
        "range": 205,
        "damage": 58,
        "cooldown": 0.82,
        "attack_type": "stab",
        "width": 44,
        "arc_angle": 0,
    },
    "thunderhead maul": {
        "rarity": "legendary",
        "quantity": (1, 1),
        "range": 116,
        "damage": 86,
        "cooldown": 1.5,
        "attack_type": "slam",
        "width": 190,
        "arc_angle": 0,
    },
    "tempest orbit": {
        "rarity": "legendary",
        "quantity": (1, 1),
        "range": 132,
        "damage": 43,
        "cooldown": 0.52,
        "attack_type": "spin",
        "width": 0,
        "arc_angle": 0,
    },
    "sunflare bow": {
        "rarity": "legendary",
        "quantity": (1, 1),
        "range": 215,
        "damage": 63,
        "cooldown": 0.78,
        "attack_type": "stab",
        "width": 46,
        "arc_angle": 0,
        "ability": {
            "name": "Solar Burst",
            "description": "Detonate a powerful blast around you",
            "effect": "nova",
            "cooldown": 12,
            "value": 72,
            "radius": 205,
            "duration": 0,
        },
    },
    "void reaver": {
        "rarity": "mythic",
        "quantity": (1, 1),
        "range": 176,
        "damage": 88,
        "cooldown": 0.86,
        "attack_type": "slash",
        "width": 0,
        "arc_angle": 148,
    },
    "singularity lance": {
        "rarity": "mythic",
        "quantity": (1, 1),
        "range": 232,
        "damage": 82,
        "cooldown": 0.78,
        "attack_type": "stab",
        "width": 52,
        "arc_angle": 0,
    },
    "worldbreaker": {
        "rarity": "mythic",
        "quantity": (1, 1),
        "range": 126,
        "damage": 115,
        "cooldown": 1.55,
        "attack_type": "slam",
        "width": 220,
        "arc_angle": 0,
    },
    "event horizon": {
        "rarity": "mythic",
        "quantity": (1, 1),
        "range": 155,
        "damage": 58,
        "cooldown": 0.48,
        "attack_type": "spin",
        "width": 0,
        "arc_angle": 0,
    },
    "rift cleaver": {
        "rarity": "mythic",
        "quantity": (1, 1),
        "range": 185,
        "damage": 92,
        "cooldown": 0.84,
        "attack_type": "slash",
        "width": 0,
        "arc_angle": 152,
        "ability": {
            "name": "Rift Chain",
            "description": "Chain a void strike through nearby enemies",
            "effect": "chain_surge",
            "cooldown": 14,
            "value": 58,
            "radius": 360,
            "duration": 0,
            "count": 4,
        },
    },
    "worldsplitter": {
        "rarity": "mythic",
        "quantity": (1, 1),
        "range": 132,
        "damage": 118,
        "cooldown": 1.48,
        "attack_type": "slam",
        "width": 218,
        "arc_angle": 0,
        "ability": {
            "name": "Worldquake",
            "description": "Damage and blast enemies away from you",
            "effect": "quake",
            "cooldown": 15,
            "value": 78,
            "radius": 195,
            "duration": 0,
        },
    },
    "thorn hook": {
        "rarity": "common",
        "quantity": (1, 1),
        "range": 106,
        "damage": 17,
        "cooldown": 0.78,
        "attack_type": "stab",
        "width": 26,
        "arc_angle": 0,
    },
    "bellringer": {
        "rarity": "uncommon",
        "quantity": (1, 1),
        "range": 90,
        "damage": 34,
        "cooldown": 1.32,
        "attack_type": "slam",
        "width": 126,
        "arc_angle": 0,
    },
    "glasswing rapier": {
        "rarity": "rare",
        "quantity": (1, 1),
        "range": 168,
        "damage": 34,
        "cooldown": 0.68,
        "attack_type": "stab",
        "width": 25,
        "arc_angle": 0,
        "ability": {
            "name": "Prismatic Lunge",
            "description": "Freeze enemies in a long arc",
            "effect": "frost_wave",
            "cooldown": 11,
            "value": 30,
            "radius": 210,
            "duration": 1.0,
        },
    },
    "echo sickle": {
        "rarity": "rare",
        "quantity": (1, 1),
        "range": 104,
        "damage": 31,
        "cooldown": 0.56,
        "attack_type": "spin",
        "width": 0,
        "arc_angle": 0,
    },
    "comet glaive": {
        "rarity": "epic",
        "quantity": (1, 1),
        "range": 154,
        "damage": 52,
        "cooldown": 0.9,
        "attack_type": "slash",
        "width": 0,
        "arc_angle": 104,
        "ability": {
            "name": "Comet Fall",
            "description": "Blast enemies around you",
            "effect": "nova",
            "cooldown": 13,
            "value": 64,
            "radius": 185,
            "duration": 0,
        },
    },
    "gravebell flail": {
        "rarity": "epic",
        "quantity": (1, 1),
        "range": 112,
        "damage": 58,
        "cooldown": 1.22,
        "attack_type": "slam",
        "width": 178,
        "arc_angle": 0,
    },
    "tempest longbow": {
        "rarity": "legendary",
        "quantity": (1, 1),
        "range": 224,
        "damage": 68,
        "cooldown": 0.74,
        "attack_type": "stab",
        "width": 34,
        "arc_angle": 0,
        "ability": {
            "name": "Storm Relay",
            "description": "Chain lightning through nearby foes",
            "effect": "chain_surge",
            "cooldown": 13,
            "value": 62,
            "radius": 390,
            "duration": 0,
            "count": 5,
        },
    },
    "moonlit greatsword": {
        "rarity": "legendary",
        "quantity": (1, 1),
        "range": 162,
        "damage": 78,
        "cooldown": 0.9,
        "attack_type": "slash",
        "width": 0,
        "arc_angle": 140,
    },
    "astral cleaver": {
        "rarity": "mythic",
        "quantity": (1, 1),
        "range": 148,
        "damage": 124,
        "cooldown": 1.38,
        "attack_type": "slam",
        "width": 225,
        "arc_angle": 0,
        "ability": {
            "name": "Starquake",
            "description": "Rupture the ground around you",
            "effect": "quake",
            "cooldown": 14,
            "value": 92,
            "radius": 225,
            "duration": 0,
        },
    },
    "quietus needles": {
        "rarity": "mythic",
        "quantity": (1, 1),
        "range": 245,
        "damage": 96,
        "cooldown": 0.64,
        "attack_type": "stab",
        "width": 58,
        "arc_angle": 0,
    },
    "sunken pike": {
        "rarity": "rare",
        "quantity": (1, 1),
        "range": 188,
        "damage": 38,
        "cooldown": 0.88,
        "attack_type": "stab",
        "width": 32,
        "arc_angle": 0,
        "ability": {
            "name": "Undertow",
            "description": "Pierce every enemy in a straight line",
            "effect": "piercing_line",
            "cooldown": 12,
            "value": 54,
            "radius": 265,
            "duration": 0,
            "width": 30,
        },
    },
    "undertaker's bell": {
        "rarity": "epic",
        "quantity": (1, 1),
        "range": 100,
        "damage": 64,
        "cooldown": 1.28,
        "attack_type": "slam",
        "width": 164,
        "arc_angle": 0,
        "ability": {
            "name": "Grave Toll",
            "description": "Drain the nearest enemy to restore health",
            "effect": "soul_siphon",
            "cooldown": 15,
            "value": 95,
            "radius": 300,
            "duration": 0,
        },
    },
    "needle star": {
        "rarity": "legendary",
        "quantity": (1, 1),
        "range": 210,
        "damage": 72,
        "cooldown": 0.72,
        "attack_type": "stab",
        "width": 38,
        "arc_angle": 0,
        "ability": {
            "name": "Starline",
            "description": "Pierce enemies with a long-range beam",
            "effect": "piercing_line",
            "cooldown": 10,
            "value": 86,
            "radius": 390,
            "duration": 0,
            "width": 22,
        },
    },
    "last light": {
        "rarity": "mythic",
        "quantity": (1, 1),
        "range": 176,
        "damage": 106,
        "cooldown": 0.88,
        "attack_type": "slash",
        "width": 0,
        "arc_angle": 142,
        "ability": {
            "name": "Last Benediction",
            "description": "Drain life from every nearby enemy",
            "effect": "soul_siphon",
            "cooldown": 18,
            "value": 120,
            "radius": 240,
            "duration": 0,
        },
    },
}

# Armor uses dedicated mask, belt, and boots slots. Higher rarities add
# passive effects and some grant a unique armor ability activated with Q.
ARMOR: dict[str, ArmorDefinition] = {
    "leather mask": {"rarity": "common", "armor_type": "mask", "description": "Gain 10 maximum health", "health_bonus": 10, "effect": "none", "value": 0},
    "sturdy belt": {"rarity": "common", "armor_type": "belt", "description": "Gain 10 maximum health", "health_bonus": 10, "effect": "none", "value": 0},
    "woven boots": {"rarity": "common", "armor_type": "boots", "description": "Gain 10 maximum health", "health_bonus": 10, "effect": "none", "value": 0},
    "patchwork mask": {"rarity": "common", "armor_type": "mask", "description": "Gain 8 maximum health", "health_bonus": 8, "effect": "none", "value": 0},
    "coin belt": {"rarity": "common", "armor_type": "belt", "description": "Gain 12 maximum health and 5% damage", "health_bonus": 12, "effect": "damage", "value": 5},
    "trail boots": {"rarity": "common", "armor_type": "boots", "description": "Gain 12 maximum health and 5% movement speed", "health_bonus": 12, "effect": "movement", "value": 5},

    "fox mask": {"rarity": "uncommon", "armor_type": "mask", "description": "Gain 12 maximum health and 7% damage", "health_bonus": 12, "effect": "damage", "value": 7},
    "traveler's belt": {"rarity": "uncommon", "armor_type": "belt", "description": "Gain 12 maximum health and 10% movement speed", "health_bonus": 12, "effect": "movement", "value": 10},
    "swift boots": {"rarity": "uncommon", "armor_type": "boots", "description": "Gain 12 maximum health and 10% movement speed", "health_bonus": 12, "effect": "movement", "value": 10},
    "mothwing mask": {"rarity": "uncommon", "armor_type": "mask", "description": "Gain 14 maximum health and dodge 3% of attacks", "health_bonus": 14, "effect": "dodge", "value": 3},
    "spring belt": {"rarity": "uncommon", "armor_type": "belt", "description": "Gain 14 maximum health and 5% lifesteal", "health_bonus": 14, "effect": "lifesteal", "value": 5},
    "stone-step boots": {"rarity": "uncommon", "armor_type": "boots", "description": "Gain 14 maximum health and reduce damage by 4%", "health_bonus": 14, "effect": "damage_reduction", "value": 4},
    "duelist's sash": {"rarity": "uncommon", "armor_type": "belt", "description": "Gain 12 maximum health and 7% damage", "health_bonus": 12, "effect": "damage", "value": 7},
    "reedrunner wraps": {"rarity": "uncommon", "armor_type": "boots", "description": "Gain 12 maximum health and 12% movement speed", "health_bonus": 12, "effect": "movement", "value": 12},

    "bloodmoon mask": {"rarity": "rare", "armor_type": "mask", "description": "Gain 20 maximum health and heal 8% of damage dealt", "health_bonus": 20, "effect": "lifesteal", "value": 8, "ability": {"name": "Blood Pulse", "description": "Restore health and briefly burst damage", "effect": "heal_pulse", "cooldown": 12, "value": 35, "radius": 0, "duration": 5}},
    "ironheart belt": {"rarity": "rare", "armor_type": "belt", "description": "Gain 20 maximum health and reduce damage by 12%", "health_bonus": 20, "effect": "damage_reduction", "value": 12},
    "phase boots": {"rarity": "rare", "armor_type": "boots", "description": "Gain 20 maximum health and dodge 10% of attacks", "health_bonus": 20, "effect": "dodge", "value": 10, "ability": {"name": "Flicker", "description": "Dash forward through walls and obstacles", "effect": "flicker", "cooldown": 8, "value": 220, "radius": 22, "duration": 0}},
    "mirror mask": {"rarity": "rare", "armor_type": "mask", "description": "Gain 22 maximum health and reflect 10% damage", "health_bonus": 22, "effect": "reflect", "value": 10},
    "warden belt": {"rarity": "rare", "armor_type": "belt", "description": "Gain 22 maximum health and reduce damage by 15%", "health_bonus": 22, "effect": "damage_reduction", "value": 15, "ability": {"name": "Fortify", "description": "Gain a large shield immediately", "effect": "shield", "cooldown": 15, "value": 50, "radius": 0, "duration": 0}},
    "rusher boots": {"rarity": "rare", "armor_type": "boots", "description": "Gain 22 maximum health and 25% movement speed", "health_bonus": 22, "effect": "movement", "value": 25},
    "mirrorweave hood": {"rarity": "rare", "armor_type": "mask", "description": "Gain 18 maximum health and dodge 8% of attacks", "health_bonus": 18, "effect": "dodge", "value": 8, "ability": {"name": "Mirror Flare", "description": "Blast nearby enemies", "effect": "nova", "cooldown": 17, "value": 42, "radius": 140, "duration": 0}},

    "dragon visage": {"rarity": "epic", "armor_type": "mask", "description": "Gain 25 maximum health and 20% damage", "health_bonus": 25, "effect": "damage", "value": 20, "ability": {"name": "Dragonfire", "description": "Blast nearby enemies", "effect": "nova", "cooldown": 14, "value": 55, "radius": 155, "duration": 0}},
    "aegis belt": {"rarity": "epic", "armor_type": "belt", "description": "Gain 25 maximum health and reduce damage by 18%", "health_bonus": 25, "effect": "damage_reduction", "value": 18},
    "gale boots": {"rarity": "epic", "armor_type": "boots", "description": "Gain 25 maximum health and 30% movement speed", "health_bonus": 25, "effect": "movement", "value": 30, "ability": {"name": "Gale Rush", "description": "Gain a burst of extreme movement speed", "effect": "speed_surge", "cooldown": 18, "value": 80, "radius": 0, "duration": 4}},
    "seraph mask": {"rarity": "epic", "armor_type": "mask", "description": "Gain 24 maximum health and 12% damage", "health_bonus": 24, "effect": "damage", "value": 12, "ability": {"name": "Radiant Revival", "description": "Restore 60 health", "effect": "heal_pulse", "cooldown": 20, "value": 60, "radius": 0, "duration": 0}},
    "gravity belt": {"rarity": "epic", "armor_type": "belt", "description": "Gain 28 maximum health and pull nearby enemies", "health_bonus": 28, "effect": "gravity", "value": 20, "ability": {"name": "Gravity Pull", "description": "Pull and damage nearby enemies", "effect": "gravity_pull", "cooldown": 16, "value": 40, "radius": 260, "duration": 0}},
    "quake boots": {"rarity": "epic", "armor_type": "boots", "description": "Gain 28 maximum health and deal 8 damage on dodge", "health_bonus": 28, "effect": "dodge", "value": 8},
    "bastion harness": {"rarity": "epic", "armor_type": "belt", "description": "Gain 24 maximum health and reduce damage by 16%", "health_bonus": 24, "effect": "damage_reduction", "value": 16, "ability": {"name": "Bulwark", "description": "Gain a protective shield", "effect": "shield", "cooldown": 18, "value": 65, "radius": 0, "duration": 0}},

    "celestial crown": {"rarity": "legendary", "armor_type": "mask", "description": "Gain 35 maximum health and regenerate 1.25 health/sec", "health_bonus": 35, "effect": "health_regeneration", "value": 1.25, "ability": {"name": "Celestial Blessing", "description": "Restore health and grant 80 shield", "effect": "revive_guard", "cooldown": 28, "value": 80, "radius": 0, "duration": 0}},
    "titan belt": {"rarity": "legendary", "armor_type": "belt", "description": "Gain 35 maximum health and reduce damage by 25%", "health_bonus": 35, "effect": "damage_reduction", "value": 25},
    "stormwalk boots": {"rarity": "legendary", "armor_type": "boots", "description": "Gain 35 maximum health and 40% movement speed", "health_bonus": 35, "effect": "movement", "value": 40, "ability": {"name": "Thunderstep", "description": "Flicker forward and damage enemies at the destination", "effect": "thunderstep", "cooldown": 12, "value": 70, "radius": 180, "duration": 0}},
    "eclipse mask": {"rarity": "legendary", "armor_type": "mask", "description": "Gain 38 maximum health and 18% lifesteal", "health_bonus": 38, "effect": "lifesteal", "value": 18, "ability": {"name": "Solar Eclipse", "description": "Drain nearby enemies and restore health", "effect": "drain", "cooldown": 24, "value": 45, "radius": 220, "duration": 0}},
    "prism belt": {"rarity": "legendary", "armor_type": "belt", "description": "Gain 38 maximum health and 20% damage", "health_bonus": 38, "effect": "damage", "value": 20, "ability": {"name": "Overcharge", "description": "Increase weapon damage for 8 seconds", "effect": "damage_surge", "cooldown": 30, "value": 80, "radius": 0, "duration": 8}},
    "windrunner boots": {"rarity": "legendary", "armor_type": "boots", "description": "Gain 38 maximum health and dodge 18% of attacks", "health_bonus": 38, "effect": "dodge", "value": 18, "ability": {"name": "Double Flicker", "description": "Dash twice as far through all obstacles", "effect": "flicker", "cooldown": 10, "value": 440, "radius": 22, "duration": 0}},

    "void halo": {"rarity": "mythic", "armor_type": "mask", "description": "Gain 50 maximum health, 25% damage, and 10% lifesteal", "health_bonus": 50, "effect": "voidmask", "value": 25, "ability": {"name": "Void Nova", "description": "Damage and stun every enemy around you", "effect": "void_nova", "cooldown": 24, "value": 90, "radius": 310, "duration": 2}},
    "world-eater belt": {"rarity": "mythic", "armor_type": "belt", "description": "Gain 50 maximum health and reduce damage by 35%", "health_bonus": 50, "effect": "damage_reduction", "value": 35, "ability": {"name": "World Guard", "description": "Gain 150 shield and fortify incoming damage", "effect": "world_guard", "cooldown": 35, "value": 150, "radius": 0, "duration": 0}},
    "chrono boots": {"rarity": "mythic", "armor_type": "boots", "description": "Gain 50 maximum health, 50% movement speed, and 20% dodge", "health_bonus": 50, "effect": "chronoboots", "value": 50, "ability": {"name": "Flicker", "description": "Teleport forward through walls, enemies, and hazards", "effect": "flicker", "cooldown": 5, "value": 300, "radius": 22, "duration": 0}},
    "starforged mask": {"rarity": "mythic", "armor_type": "mask", "description": "Gain 55 maximum health, 30% damage, and 15% lifesteal", "health_bonus": 55, "effect": "voidmask", "value": 30},
    "singularity belt": {"rarity": "mythic", "armor_type": "belt", "description": "Gain 55 maximum health and reduce damage by 40%", "health_bonus": 55, "effect": "damage_reduction", "value": 40, "ability": {"name": "Event Horizon", "description": "Pull, damage, and stun nearby enemies", "effect": "event_horizon", "cooldown": 32, "value": 110, "radius": 300, "duration": 2.5}},
    "godspeed boots": {"rarity": "mythic", "armor_type": "boots", "description": "Gain 55 maximum health and 60% movement speed", "health_bonus": 55, "effect": "movement", "value": 60, "ability": {"name": "Infinite Flicker", "description": "Dash 500 pixels through every obstacle", "effect": "flicker", "cooldown": 4, "value": 500, "radius": 22, "duration": 0}},
    "phoenix mantle": {"rarity": "mythic", "armor_type": "mask", "description": "Gain 42 maximum health and regenerate 1.5 health/sec", "health_bonus": 42, "effect": "health_regeneration", "value": 1.5, "ability": {"name": "Ashen Return", "description": "Restore health and gain a shield", "effect": "revive_guard", "cooldown": 30, "value": 65, "radius": 0, "duration": 0}},
    "deep-time greaves": {"rarity": "mythic", "armor_type": "boots", "description": "Gain 42 maximum health and 35% movement speed", "health_bonus": 42, "effect": "movement", "value": 35, "ability": {"name": "Second Hand", "description": "Blink a long distance through danger", "effect": "flicker", "cooldown": 9, "value": 360, "radius": 22, "duration": 0}},
    "duelist's clasp": {"rarity": "rare", "armor_type": "belt", "description": "Gain 18 maximum health and trade places with a nearby foe", "health_bonus": 18, "effect": "none", "value": 0, "ability": {"name": "Feint Exchange", "description": "Swap places with and stun the nearest enemy", "effect": "phase_exchange", "cooldown": 20, "value": 1, "radius": 240, "duration": 1.2}},
    "mirrorplate vest": {"rarity": "epic", "armor_type": "belt", "description": "Gain 26 maximum health and parry with a damaging ward", "health_bonus": 26, "effect": "damage_reduction", "value": 10, "ability": {"name": "Reversal", "description": "Gain a shield and blast nearby enemies", "effect": "parry_burst", "cooldown": 22, "value": 42, "radius": 155, "duration": 0}},
    "starwarden mantle": {"rarity": "legendary", "armor_type": "mask", "description": "Gain 32 maximum health and regenerate 1 health/sec", "health_bonus": 32, "effect": "health_regeneration", "value": 1.0, "ability": {"name": "Astral Reversal", "description": "Exchange places with a foe and stun it", "effect": "phase_exchange", "cooldown": 18, "value": 1, "radius": 300, "duration": 1.7}},
    "graviton treads": {"rarity": "legendary", "armor_type": "boots", "description": "Gain 32 maximum health and 22% movement speed", "health_bonus": 32, "effect": "movement", "value": 22, "ability": {"name": "Anchor Field", "description": "Shield yourself and repel nearby enemies", "effect": "parry_burst", "cooldown": 20, "value": 55, "radius": 220, "duration": 0}},
    "heart of the kiln": {"rarity": "mythic", "armor_type": "belt", "description": "Gain 44 maximum health and reduce damage by 24%", "health_bonus": 44, "effect": "damage_reduction", "value": 24, "ability": {"name": "Cinder Parry", "description": "Gain a ward and retaliate in a wide burst", "effect": "parry_burst", "cooldown": 18, "value": 80, "radius": 245, "duration": 0}},
    "wayfarer's hourglass": {"rarity": "mythic", "armor_type": "boots", "description": "Gain 40 maximum health and dodge 12% of attacks", "health_bonus": 40, "effect": "dodge", "value": 12, "ability": {"name": "Folded Path", "description": "Swap places with and stun a distant enemy", "effect": "phase_exchange", "cooldown": 14, "value": 1, "radius": 420, "duration": 2}},
}

# Consumables have distinct effects and are grouped with weapon rarities.
ITEMS: dict[str, ItemDefinition] = {
    "health potion": {
        "rarity": "common",
        "description": "Restore 35 health",
        "effect": "heal",
        "value": 35,
        "radius": 0,
        "duration": 0,
    },
    "bomb": {
        "rarity": "common",
        "description": "Blast nearby enemies",
        "effect": "blast",
        "value": 45,
        "radius": 115,
        "duration": 0,
    },
    "smoke bomb": {
        "rarity": "uncommon",
        "description": "Stun enemies in a wide area",
        "effect": "stun",
        "value": 0,
        "radius": 190,
        "duration": 1.8,
    },
    "ward rune": {
        "rarity": "uncommon",
        "description": "Absorb the next 60 damage",
        "effect": "shield",
        "value": 60,
        "radius": 0,
        "duration": 0,
    },
    "chain lightning": {
        "rarity": "rare",
        "description": "Strike up to 3 distant enemies",
        "effect": "chain",
        "value": 52,
        "radius": 280,
        "duration": 0,
    },
    "berserker draught": {
        "rarity": "rare",
        "description": "Deal 50% more damage briefly",
        "effect": "damage_boost",
        "value": 50,
        "radius": 0,
        "duration": 8,
    },
    "frost mine": {
        "rarity": "epic",
        "description": "Freeze and wound nearby enemies",
        "effect": "frost",
        "value": 32,
        "radius": 145,
        "duration": 2.4,
    },
    "phoenix feather": {
        "rarity": "legendary",
        "description": "Restore 100 health and 25 shield",
        "effect": "phoenix",
        "value": 100,
        "radius": 0,
        "duration": 0,
    },
    "time-stop crystal": {
        "rarity": "mythic",
        "description": "Freeze every enemy for 3 seconds",
        "effect": "time_stop",
        "value": 0,
        "radius": 10000,
        "duration": 3,
    },
    "void bomb": {
        "rarity": "mythic",
        "description": "Devastate a large area",
        "effect": "void_blast",
        "value": 105,
        "radius": 260,
        "duration": 0,
    },
    "quickstep tonic": {
        "rarity": "uncommon",
        "description": "Move 40% faster for 8 seconds",
        "effect": "speed_boost",
        "value": 40,
        "radius": 0,
        "duration": 8,
    },
    "healing salve": {
        "rarity": "rare",
        "description": "Restore 65 health",
        "effect": "heal",
        "value": 65,
        "radius": 0,
        "duration": 0,
    },
    "meteor capsule": {
        "rarity": "epic",
        "description": "Drop a 170-radius blast for 75 damage",
        "effect": "blast",
        "value": 75,
        "radius": 170,
        "duration": 0,
    },
    "guardian idol": {
        "rarity": "legendary",
        "description": "Restore 35 health and gain 80 shield",
        "effect": "guardian",
        "value": 80,
        "radius": 0,
        "duration": 0,
    },
    "starfall core": {
        "rarity": "mythic",
        "description": "Drop a 310-radius blast for 145 damage",
        "effect": "void_blast",
        "value": 145,
        "radius": 310,
        "duration": 0,
    },
    "ironbark tonic": {
        "rarity": "uncommon",
        "description": "Gain 90 shield",
        "effect": "shield",
        "value": 90,
        "radius": 0,
        "duration": 0,
    },
    "rally horn": {
        "rarity": "rare",
        "description": "Deal 35% more damage for 12 seconds",
        "effect": "damage_boost",
        "value": 35,
        "radius": 0,
        "duration": 12,
    },
    "briar snare": {
        "rarity": "epic",
        "description": "Freeze and wound enemies in a wide area",
        "effect": "frost",
        "value": 24,
        "radius": 210,
        "duration": 3.0,
    },
    "comet jar": {
        "rarity": "legendary",
        "description": "Drop a wide blast for 105 damage",
        "effect": "blast",
        "value": 105,
        "radius": 220,
        "duration": 0,
    },
    "starroot elixir": {
        "rarity": "mythic",
        "description": "Restore 35 health and gain 120 shield",
        "effect": "guardian",
        "value": 120,
        "radius": 0,
        "duration": 0,
    },
    "tether spool": {
        "rarity": "rare",
        "description": "Swap places with the nearest enemy",
        "effect": "phase_exchange",
        "value": 0,
        "radius": 260,
        "duration": 1.0,
    },
    "cinder seal": {
        "rarity": "epic",
        "description": "Gain 55 shield and blast enemies away",
        "effect": "parry_burst",
        "value": 55,
        "radius": 180,
        "duration": 0,
    },
    "soul lantern": {
        "rarity": "legendary",
        "description": "Drain the nearest enemy and restore health",
        "effect": "soul_siphon",
        "value": 90,
        "radius": 320,
        "duration": 0,
    },
    "folded map": {
        "rarity": "mythic",
        "description": "Swap with and stun the nearest enemy",
        "effect": "phase_exchange",
        "value": 0,
        "radius": 420,
        "duration": 2.0,
    },
}

# Chest rarity controls its appearance, number of drops, and rarity odds.
CHEST_RARITIES: dict[ChestRarity, ChestDefinition] = {
    "common": {
        "color": (170, 125, 75),
        "item_count": (1, 4),
        "rarity_weights": {
            "common": 720,
            "uncommon": 210,
            "rare": 60,
            "epic": 9,
            "legendary": 1,
            "mythic": 0,
        },
    },
    "uncommon": {
        "color": (90, 190, 125),
        "item_count": (2, 5),
        "rarity_weights": {
            "common": 400,
            "uncommon": 350,
            "rare": 180,
            "epic": 55,
            "legendary": 14,
            "mythic": 1,
        },
    },
    "rare": {
        "color": (85, 145, 235),
        "item_count": (3, 5),
        "rarity_weights": {
            "common": 150,
            "uncommon": 300,
            "rare": 300,
            "epic": 160,
            "legendary": 70,
            "mythic": 20,
        },
    },
    "epic": {
        "color": (185, 105, 235),
        "item_count": (3, 6),
        "rarity_weights": {
            "common": 50,
            "uncommon": 150,
            "rare": 280,
            "epic": 270,
            "legendary": 180,
            "mythic": 70,
        },
    },
    "legendary": {
        "color": (245, 180, 65),
        "item_count": (4, 6),
        "rarity_weights": {
            "common": 10,
            "uncommon": 50,
            "rare": 160,
            "epic": 280,
            "legendary": 300,
            "mythic": 200,
        },
    },
}
CHEST_SPAWN_WEIGHTS: dict[ChestRarity, int] = {
    "common": 700,
    "uncommon": 200,
    "rare": 75,
    "epic": 22,
    "legendary": 3,
}


def chest_spawn_weights(rooms_cleared: int) -> dict[ChestRarity, int]:
    """Increase chest rarity odds gradually over the first ten cleared rooms."""
    if rooms_cleared < 0:
        raise ValueError("The number of cleared rooms cannot be negative.")
    progress = min(rooms_cleared / 10, 1)
    return {
        "common": round(1000 - 300 * progress),
        "uncommon": round(200 * progress),
        "rare": round(75 * progress),
        "epic": round(22 * progress),
        "legendary": round(3 * progress),
    }


RARITY_ORDER: tuple[Rarity, ...] = (
    "common",
    "uncommon",
    "rare",
    "epic",
    "legendary",
    "mythic",
)

ARMOR_BY_RARITY: dict[Rarity, tuple[str, ...]] = {
    rarity: tuple(name for name, armor in ARMOR.items() if armor["rarity"] == rarity)
    for rarity in RARITY_ORDER
}
ARMOR_BY_TYPE: dict[ArmorType, tuple[str, ...]] = {
    armor_type: tuple(name for name, armor in ARMOR.items() if armor["armor_type"] == armor_type)
    for armor_type in ("mask", "belt", "boots")
}

# Cache weapon and item pools; these catalogs are static during gameplay.
WEAPONS_BY_RARITY: dict[Rarity, tuple[str, ...]] = {
    rarity: tuple(
        name for name, weapon in WEAPONS.items()
        if weapon["rarity"] == rarity
    )
    for rarity in RARITY_ORDER
}
ITEMS_BY_RARITY: dict[Rarity, tuple[str, ...]] = {
    rarity: tuple(
        name for name, item in ITEMS.items()
        if item["rarity"] == rarity
    )
    for rarity in RARITY_ORDER
}
CHEST_DROP_OPTIONS = {
    chest_rarity: (
        tuple(
            rarity
            for rarity in RARITY_ORDER
            if definition["rarity_weights"][rarity] > 0
        ),
        tuple(
            definition["rarity_weights"][rarity]
            for rarity in RARITY_ORDER
            if definition["rarity_weights"][rarity] > 0
        ),
    )
    for chest_rarity, definition in CHEST_RARITIES.items()
}

# These colors distinguish item icons and rarity labels in the game and UI.
LOOT_COLORS = {
    "training sword": (185, 190, 200),
    "rusty dagger": (160, 125, 90),
    "woodcutter axe": (145, 105, 65),
    "copper shortblade": (195, 135, 95),
    "iron sword": (155, 175, 195),
    "duelist's rapier": (190, 210, 220),
    "stone maul": (135, 125, 110),
    "boar-spear": (170, 190, 130),
    "hunters spear": (100, 190, 150),
    "moonfang sabre": (120, 185, 230),
    "ironquake hammer": (170, 125, 95),
    "frostbite twinblades": (135, 225, 255),
    "flame greatsword": (240, 100, 60),
    "needle of embers": (255, 135, 80),
    "volcanic crusher": (215, 75, 45),
    "cyclone chakram": (225, 175, 255),
    "glacier fang": (120, 200, 255),
    "stormblade": (100, 180, 255),
    "sky-piercer": (150, 210, 255),
    "thunderhead maul": (255, 215, 95),
    "tempest orbit": (125, 235, 230),
    "sunflare bow": (255, 205, 95),
    "void reaver": (190, 100, 255),
    "singularity lance": (205, 155, 255),
    "worldbreaker": (245, 90, 150),
    "event horizon": (145, 95, 235),
    "rift cleaver": (205, 85, 255),
    "worldsplitter": (255, 100, 145),
    "thorn hook": (150, 195, 115),
    "bellringer": (210, 175, 95),
    "glasswing rapier": (140, 225, 235),
    "echo sickle": (155, 110, 220),
    "comet glaive": (255, 145, 95),
    "gravebell flail": (145, 115, 135),
    "tempest longbow": (115, 205, 245),
    "moonlit greatsword": (190, 185, 255),
    "astral cleaver": (250, 125, 210),
    "quietus needles": (185, 145, 225),
    "sunken pike": (100, 175, 185),
    "undertaker's bell": (175, 135, 105),
    "needle star": (255, 220, 110),
    "last light": (250, 190, 125),
    "leather mask": (155, 125, 95), "fox mask": (205, 155, 110),
    "bloodmoon mask": (210, 75, 95), "dragon visage": (235, 110, 65),
    "celestial crown": (255, 210, 95), "void halo": (155, 95, 255),
    "sturdy belt": (145, 115, 75), "traveler's belt": (120, 175, 130),
    "ironheart belt": (170, 150, 115), "aegis belt": (105, 155, 215),
    "titan belt": (210, 185, 90), "world-eater belt": (175, 75, 210),
    "woven boots": (125, 115, 95), "swift boots": (105, 205, 155),
    "phase boots": (125, 175, 220), "gale boots": (170, 220, 205),
    "stormwalk boots": (95, 180, 255), "chrono boots": (225, 145, 255),
    "duelist's sash": (195, 155, 105),
    "reedrunner wraps": (120, 195, 145),
    "mirrorweave hood": (135, 205, 225),
    "bastion harness": (145, 165, 195),
    "phoenix mantle": (255, 135, 90),
    "deep-time greaves": (185, 115, 235),
    "duelist's clasp": (195, 175, 115),
    "mirrorplate vest": (160, 195, 220),
    "starwarden mantle": (225, 210, 135),
    "graviton treads": (125, 185, 225),
    "heart of the kiln": (235, 105, 75),
    "wayfarer's hourglass": (190, 155, 235),
    "health potion": (225, 75, 95),
    "bomb": (245, 125, 55),
    "smoke bomb": (145, 155, 175),
    "ward rune": (105, 205, 225),
    "chain lightning": (255, 230, 85),
    "berserker draught": (225, 80, 65),
    "frost mine": (115, 205, 245),
    "phoenix feather": (255, 155, 65),
    "time-stop crystal": (110, 225, 220),
    "void bomb": (165, 80, 230),
    "quickstep tonic": (125, 235, 165),
    "healing salve": (245, 115, 135),
    "meteor capsule": (255, 145, 75),
    "guardian idol": (255, 210, 105),
    "starfall core": (225, 95, 245),
    "ironbark tonic": (125, 185, 105),
    "rally horn": (255, 195, 85),
    "briar snare": (115, 195, 130),
    "comet jar": (255, 130, 75),
    "starroot elixir": (235, 155, 255),
    "tether spool": (120, 210, 225),
    "cinder seal": (245, 120, 75),
    "soul lantern": (210, 110, 230),
    "folded map": (150, 195, 245),
}
RARITY_COLORS = {
    "common": (205, 210, 220),
    "uncommon": (100, 220, 140),
    "rare": (90, 160, 255),
    "epic": (190, 110, 255),
    "legendary": (255, 190, 70),
    "mythic": (255, 95, 160),
}


class GroundItem:
    """One weapon or consumable dropped onto the floor for pickup."""

    def __init__(self, item: str, amount: int, rarity: Rarity, x: float, y: float):
        self.item = item
        self.amount = amount
        self.rarity = rarity
        self.center_x = x
        self.center_y = y

    def draw(self):
        # The colored token and labels show what dropped and how rare it is.
        color = LOOT_COLORS.get(self.item, (160, 210, 170))
        arcade.draw_circle_filled(
            self.center_x,
            self.center_y,
            LOOT_ITEM_RADIUS,
            color,
        )
        arcade.draw_circle_outline(
            self.center_x,
            self.center_y,
            LOOT_ITEM_RADIUS,
            CHEST_DARK,
            border_width=2,
        )
        arcade.draw_text(
            self.item,
            self.center_x,
            self.center_y - LOOT_ITEM_RADIUS - 16,
            color,
            font_size=11,
            anchor_x="center",
        )
        arcade.draw_text(
            self.rarity,
            self.center_x,
            self.center_y - LOOT_ITEM_RADIUS - 28,
            RARITY_COLORS[self.rarity],
            font_size=9,
            anchor_x="center",
        )


def spawn_loot(chest_x: float, chest_y: float, loot: dict[str, LootDrop]):
    """Create individual floor items scattered around a chest without overlap."""
    # Split each weapon quantity into separate pickups, then place each in a
    # random point within the chest's drop radius.
    items = [
        GroundItem(item, 1, drop["rarity"], chest_x, chest_y)
        for item, drop in loot.items()
        for _ in range(drop["quantity"])
    ]
    placed_positions = []

    for item in items:
        for _ in range(100):
            angle = random.uniform(0, 2 * math.pi)
            distance = LOOT_DROP_RADIUS * random.random() ** 0.5
            x = chest_x + distance * math.cos(angle)
            y = chest_y + distance * math.sin(angle)
            # Reject candidates too close to an already placed item.
            if all(
                (x - other_x) ** 2 + (y - other_y) ** 2
                >= LOOT_ITEM_SPACING**2
                for other_x, other_y in placed_positions
            ):
                item.center_x = x
                item.center_y = y
                placed_positions.append((x, y))
                break
        else:
            # Search spaced grid points if random attempts could not fit an item.
            fallback_positions = [
                (x, y)
                for x in range(
                    int(chest_x - LOOT_DROP_RADIUS),
                    int(chest_x + LOOT_DROP_RADIUS) + 1,
                    LOOT_ITEM_SPACING,
                )
                for y in range(
                    int(chest_y - LOOT_DROP_RADIUS),
                    int(chest_y + LOOT_DROP_RADIUS) + 1,
                    LOOT_ITEM_SPACING,
                )
                if (x - chest_x) ** 2 + (y - chest_y) ** 2
                <= LOOT_DROP_RADIUS**2
                and all(
                    (x - other_x) ** 2 + (y - other_y) ** 2
                    >= LOOT_ITEM_SPACING**2
                    for other_x, other_y in placed_positions
                )
            ]
            if not fallback_positions:
                raise ValueError("Too many loot items to place around the chest.")
            item.center_x, item.center_y = random.choice(fallback_positions)
            placed_positions.append((item.center_x, item.center_y))

    return items


class Chest:
    """A drawable, one-use chest that rolls weapon drops when opened."""

    def __init__(
        self,
        x,
        y,
        rarity: ChestRarity | None = None,
        rooms_cleared: int = 0,
    ):
        if rooms_cleared < 0:
            raise ValueError("The number of cleared rooms cannot be negative.")
        if rarity is None:
            spawn_weights = chest_spawn_weights(rooms_cleared)
            rarity = random.choices(
                tuple(spawn_weights),
                weights=tuple(spawn_weights.values()),
                k=1,
            )[0]
        if rarity not in CHEST_RARITIES:
            raise ValueError(f"Unknown chest rarity: {rarity}")
        self.center_x = x
        self.center_y = y
        self.rarity = rarity
        self.is_open = False

    def draw(self):
        # Change the lid appearance after the chest has been opened.
        chest_color = CHEST_RARITIES[self.rarity]["color"]
        arcade.draw_rect_filled(
            arcade.XYWH(self.center_x, self.center_y - 5, CHEST_WIDTH, 30),
            chest_color,
        )
        arcade.draw_rect_filled(
            arcade.XYWH(self.center_x, self.center_y - 22, CHEST_WIDTH + 4, 5),
            CHEST_DARK,
        )
        if self.is_open:
            arcade.draw_rect_filled(
                arcade.XYWH(self.center_x, self.center_y + 20, CHEST_WIDTH, 10),
                CHEST_DARK,
            )
        else:
            arcade.draw_rect_filled(
                arcade.XYWH(self.center_x, self.center_y + 14, CHEST_WIDTH, 14),
                chest_color,
            )
            arcade.draw_rect_filled(
                arcade.XYWH(self.center_x, self.center_y + 7, CHEST_WIDTH + 4, 5),
                CHEST_DARK,
            )
        arcade.draw_rect_filled(
            arcade.XYWH(self.center_x, self.center_y - 5, 8, 30),
            CHEST_TRIM if self.rarity == "common" else (255, 255, 235),
        )

    def open(self):
        """Mark the chest open and return its randomized loot."""
        if self.is_open:
            return {}

        self.is_open = True
        definition = CHEST_RARITIES[self.rarity]
        item_count = random.randint(*definition["item_count"])
        available_rarities, rarity_weights = CHEST_DROP_OPTIONS[self.rarity]

        loot: dict[str, LootDrop] = {}
        for drop_index in range(item_count):
            rarity = random.choices(
                available_rarities,
                weights=rarity_weights,
                k=1,
            )[0]
            # The first slot guarantees a weapon; later slots can drop
            # consumables, armor, or additional weapons.
            if drop_index:
                roll = random.random()
                if roll < 0.65:
                    item_pool = ITEMS_BY_RARITY[rarity]
                elif roll < 0.85:
                    item_pool = ARMOR_BY_RARITY[rarity]
                else:
                    item_pool = WEAPONS_BY_RARITY[rarity]
            else:
                item_pool = WEAPONS_BY_RARITY[rarity]
            item = random.choice(item_pool)
            if item not in loot:
                loot[item] = {"rarity": rarity, "quantity": 0}
            loot[item]["quantity"] += 1
        return loot
