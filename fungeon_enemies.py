"""Enemy definitions and the shared enemy behavior used by every level."""

import math

import arcade


MIN_ENEMY_DAMAGE = 5


# Each entry supplies both combat behavior and the appearance of an enemy type.
ENEMY_TYPES = {
    "slime": {
        "name": "Slime",
        "damage": 5,
        "health": 30,
        "color": (90, 205, 120),
        "size": 16,
        "speed": 75,
        "points": 10,
        "attack_range": 38,
        "attack_cooldown": 1.0,
        "abilities": ["melee", "leap"],
        "dash_trigger_range": 180,
        "dash_speed_multiplier": 3.2,
        "dash_duration": 0.34,
        "dash_cooldown": 2.2,
        "dash_windup": 0.55,
        "slam_radius": 62,
    },
    "skeleton": {
        "name": "Skeleton",
        "damage": 12,
        "health": 55,
        "color": (220, 220, 195),
        "size": 19,
        "speed": 55,
        "points": 25,
        "attack_range": 40,
        "attack_cooldown": 1.25,
        "abilities": ["melee", "ranged", "volley"],
        "ranged_range": 260,
        "projectile_speed": 230,
        "ranged_projectile_count": 3,
        "ranged_spread": 0.16,
    },
    "orc": {
        "name": "Orc",
        "damage": 20,
        "health": 90,
        "color": (190, 90, 75),
        "size": 25,
        "speed": 38,
        "points": 50,
        "attack_range": 44,
        "attack_cooldown": 1.5,
        "abilities": ["melee", "dash", "charge"],
        "dash_trigger_range": 220,
        "dash_speed_multiplier": 3.2,
        "dash_duration": 0.28,
        "dash_cooldown": 2.4,
        "dash_windup": 0.45,
    },
    "bat": {
        "name": "Bat",
        "damage": 7,
        "health": 24,
        "color": (155, 115, 195),
        "size": 12,
        "speed": 115,
        "points": 8,
        "attack_range": 32,
        "attack_cooldown": 0.8,
        "abilities": ["melee", "dash", "flying"],
        "dash_trigger_range": 190,
        "dash_speed_multiplier": 3.8,
        "dash_duration": 0.2,
        "dash_cooldown": 1.8,
    },
    "spider": {
        "name": "Spider",
        "damage": 9,
        "health": 42,
        "color": (90, 150, 135),
        "size": 17,
        "speed": 85,
        "points": 15,
        "attack_range": 36,
        "attack_cooldown": 1.0,
        "abilities": ["melee", "ranged", "web"],
        "ranged_range": 210,
        "projectile_speed": 165,
        "web_slow_duration": 1.8,
    },
    "berserker": {
        "name": "Berserker",
        "damage": 22,
        "health": 105,
        "color": (225, 80, 55),
        "size": 22,
        "speed": 48,
        "points": 55,
        "attack_range": 42,
        "attack_cooldown": 1.1,
        "abilities": ["melee", "rage"],
        "rage_health_ratio": 0.45,
        "rage_speed_multiplier": 1.65,
        "rage_damage_multiplier": 1.35,
    },
    "shaman": {
        "name": "Shaman",
        "damage": 10,
        "health": 60,
        "color": (65, 195, 180),
        "size": 18,
        "speed": 52,
        "points": 35,
        "attack_range": 38,
        "attack_cooldown": 1.2,
        "abilities": ["melee", "ranged", "heal_aura"],
        "ranged_range": 280,
        "projectile_speed": 220,
        "heal_range": 160,
        "heal_amount": 12,
        "heal_cooldown": 3.0,
    },
    "assassin": {
        "name": "Assassin",
        "damage": 18,
        "health": 48,
        "color": (155, 75, 210),
        "size": 17,
        "speed": 92,
        "points": 45,
        "attack_range": 36,
        "attack_cooldown": 0.75,
        "abilities": ["melee", "blink", "backstab"],
        "blink_range": 240,
        "blink_distance": 105,
        "blink_cooldown": 2.8,
    },
    "golem": {
        "name": "Golem",
        "damage": 28,
        "health": 150,
        "color": (135, 125, 115),
        "size": 32,
        "speed": 24,
        "points": 100,
        "attack_range": 52,
        "attack_cooldown": 1.8,
        "abilities": ["melee", "armor", "shockwave"],
        "armor_multiplier": 0.65,
        "shockwave_range": 104,
        "shockwave_damage": 34,
        "shockwave_windup": 0.45,
    },
    "wraith": {
        "name": "Wraith",
        "damage": 16,
        "health": 68,
        "color": (100, 185, 210),
        "size": 21,
        "speed": 68,
        "points": 40,
        "attack_range": 43,
        "attack_cooldown": 1.15,
        "abilities": ["melee", "ranged", "dash", "phase"],
        "ranged_range": 300,
        "projectile_speed": 270,
        "dash_trigger_range": 240,
        "dash_speed_multiplier": 3.0,
        "dash_duration": 0.24,
        "dash_cooldown": 2.1,
        "phase_duration": 1.15,
        "phase_interval": 4.2,
    },
    "ember_hound": {
        "name": "Ember Hound",
        "damage": 15,
        "health": 70,
        "color": (245, 105, 55),
        "size": 20,
        "speed": 82,
        "points": 48,
        "attack_range": 38,
        "attack_cooldown": 1.0,
        "abilities": ["melee", "leap", "dash"],
        "dash_trigger_range": 205,
        "dash_speed_multiplier": 3.6,
        "dash_duration": 0.26,
        "dash_cooldown": 2.0,
        "dash_windup": 0.38,
        "slam_radius": 54,
    },
    "rune_sentry": {
        "name": "Rune Sentry",
        "damage": 13,
        "health": 78,
        "color": (105, 180, 230),
        "size": 20,
        "speed": 42,
        "points": 55,
        "attack_range": 38,
        "attack_cooldown": 1.3,
        "abilities": ["melee", "ranged", "volley", "phase"],
        "ranged_range": 310,
        "projectile_speed": 260,
        "ranged_projectile_count": 4,
        "ranged_spread": 0.13,
        "ranged_windup": 0.6,
        "phase_duration": 0.8,
        "phase_interval": 5.2,
    },
    "crystal_turtle": {
        "name": "Crystal Turtle",
        "damage": 24,
        "health": 205,
        "color": (95, 205, 190),
        "size": 31,
        "speed": 20,
        "points": 115,
        "attack_range": 48,
        "attack_cooldown": 1.7,
        "abilities": ["melee", "armor", "shockwave"],
        "armor_multiplier": 0.58,
        "shockwave_range": 112,
        "shockwave_damage": 29,
        "shockwave_windup": 0.7,
    },
    "mire_oracle": {
        "name": "Mire Oracle",
        "damage": 14,
        "health": 95,
        "color": (120, 170, 90),
        "size": 21,
        "speed": 44,
        "points": 85,
        "attack_range": 38,
        "attack_cooldown": 1.35,
        "abilities": ["melee", "ranged", "web", "heal_aura"],
        "ranged_range": 265,
        "projectile_speed": 190,
        "heal_range": 185,
        "heal_amount": 16,
        "heal_cooldown": 3.8,
        "web_slow_duration": 2.2,
    },
    "riftstalker": {
        "name": "Riftstalker",
        "damage": 25,
        "health": 92,
        "color": (170, 90, 225),
        "size": 19,
        "speed": 102,
        "points": 95,
        "attack_range": 38,
        "attack_cooldown": 0.82,
        "abilities": ["melee", "blink", "backstab", "phase"],
        "blink_range": 285,
        "blink_distance": 125,
        "blink_cooldown": 2.4,
        "phase_duration": 0.7,
        "phase_interval": 5.0,
    },
    "sand_diver": {
        "name": "Sand Diver",
        "damage": 22,
        "health": 105,
        "color": (205, 155, 85),
        "size": 21,
        "speed": 58,
        "points": 100,
        "attack_range": 48,
        "attack_cooldown": 1.25,
        "abilities": ["melee", "burrow"],
        "burrow_range": 260,
        "burrow_radius": 78,
        "burrow_duration": 1.15,
        "burrow_cooldown": 4.2,
    },
    "spore_bomber": {
        "name": "Spore Bomber",
        "damage": 17,
        "health": 115,
        "color": (175, 205, 90),
        "size": 23,
        "speed": 37,
        "points": 105,
        "attack_range": 36,
        "attack_cooldown": 2.4,
        "abilities": ["melee", "ranged", "radial"],
        "ranged_range": 235,
        "projectile_speed": 175,
        "ranged_projectile_count": 8,
        "ranged_windup": 0.9,
    },
    "volt_monk": {
        "name": "Volt Monk",
        "damage": 19,
        "health": 125,
        "color": (245, 215, 90),
        "size": 20,
        "speed": 72,
        "points": 125,
        "attack_range": 42,
        "attack_cooldown": 1.05,
        "abilities": ["melee", "blink", "backstab", "ranged"],
        "blink_range": 230,
        "blink_distance": 86,
        "blink_cooldown": 2.6,
        "ranged_range": 180,
        "projectile_speed": 300,
        "ranged_projectile_count": 1,
        "ranged_windup": 0.3,
    },
    "boss": {
        "name": "The Dreadlord",
        "damage": 30,
        "health": 1350,
        "color": (170, 55, 85),
        "size": 36,
        "speed": 42,
        "points": 500,
        "attack_range": 58,
        "attack_cooldown": 1.15,
        "abilities": ["melee", "dash"],
        "dash_trigger_range": 280,
        "dash_speed_multiplier": 3.4,
        "dash_duration": 0.34,
        "dash_cooldown": 1.9,
    },
    "storm_tyrant": {
        "name": "Storm Tyrant",
        "damage": 27,
        "health": 1550,
        "color": (105, 145, 235),
        "size": 34,
        "speed": 72,
        "points": 700,
        "attack_range": 52,
        "attack_cooldown": 0.95,
        "abilities": ["melee", "dash"],
        "dash_trigger_range": 340,
        "dash_speed_multiplier": 4.2,
        "dash_duration": 0.34,
        "dash_cooldown": 1.65,
    },
    "frost_colossus": {
        "name": "Frost Colossus",
        "damage": 40,
        "health": 1900,
        "color": (115, 205, 235),
        "size": 43,
        "speed": 28,
        "points": 900,
        "attack_range": 65,
        "attack_cooldown": 1.65,
        "abilities": ["melee", "shockwave"],
        "shockwave_range": 122,
        "shockwave_damage": 36,
    },
    "cinder_queen": {
        "name": "Cinder Queen",
        "damage": 33,
        "health": 1750,
        "color": (245, 105, 65),
        "size": 38,
        "speed": 52,
        "points": 1100,
        "attack_range": 58,
        "attack_cooldown": 1.0,
        "abilities": ["melee", "dash"],
        "dash_trigger_range": 300,
        "dash_speed_multiplier": 3.6,
        "dash_duration": 0.3,
        "dash_cooldown": 1.8,
    },
    "clockwork_leviathan": {
        "name": "Clockwork Leviathan",
        "damage": 36,
        "health": 2050,
        "color": (100, 185, 190),
        "size": 42,
        "speed": 31,
        "points": 1400,
        "attack_range": 62,
        "attack_cooldown": 1.25,
        "abilities": ["melee", "shockwave"],
        "shockwave_range": 110,
        "shockwave_damage": 42,
        "shockwave_windup": 0.65,
    },
    "thorn_matriarch": {
        "name": "Thorn Matriarch",
        "damage": 31,
        "health": 1850,
        "color": (120, 185, 105),
        "size": 39,
        "speed": 46,
        "points": 1350,
        "attack_range": 58,
        "attack_cooldown": 1.1,
        "abilities": ["melee", "dash"],
        "dash_trigger_range": 270,
        "dash_speed_multiplier": 3.0,
        "dash_duration": 0.32,
        "dash_cooldown": 2.0,
    },
}

# Boss attack scripts are intentionally data-only: edit order, timing, pattern,
# projectile count, speed, and damage here without changing the combat engine.
# Patterns: radial fills the room, fan spreads shots toward the aimed direction,
# aimed fires a tight lane, and cross rotates four perpendicular firing lanes.
BOSS_ATTACKS = {
    "boss": {
        "phase_one": (
            {
                "name": "Soul Ring",
                "pattern": "radial",
                "windup": 1.0,
                "cooldown": 2.7,
                "count": 12,
                "speed": 220,
                "damage": 13,
            },
            {
                "name": "Grave Fan",
                "pattern": "fan",
                "windup": 0.85,
                "cooldown": 2.4,
                "count": 7,
                "spread": 0.18,
                "speed": 255,
                "damage": 15,
            },
        ),
        "phase_two": (
            {
                "name": "Ruinous Ring",
                "pattern": "radial",
                "windup": 0.75,
                "cooldown": 1.8,
                "count": 16,
                "speed": 270,
                "damage": 17,
            },
            {
                "name": "Reaping Fan",
                "pattern": "fan",
                "windup": 0.65,
                "cooldown": 1.7,
                "count": 9,
                "spread": 0.16,
                "speed": 300,
                "damage": 18,
            },
        ),
    },
    "storm_tyrant": {
        "phase_one": (
            {
                "name": "Thunder Fan",
                "pattern": "fan",
                "windup": 0.8,
                "cooldown": 2.2,
                "count": 7,
                "spread": 0.15,
                "speed": 320,
                "damage": 13,
            },
            {
                "name": "Lightning Line",
                "pattern": "aimed",
                "windup": 0.75,
                "cooldown": 2.0,
                "count": 3,
                "spread": 0.11,
                "speed": 360,
                "damage": 15,
            },
        ),
        "phase_two": (
            {
                "name": "Tempest Fan",
                "pattern": "fan",
                "windup": 0.6,
                "cooldown": 1.55,
                "count": 9,
                "spread": 0.14,
                "speed": 370,
                "damage": 17,
            },
            {
                "name": "Forked Lightning",
                "pattern": "aimed",
                "windup": 0.55,
                "cooldown": 1.5,
                "count": 5,
                "spread": 0.1,
                "speed": 410,
                "damage": 18,
            },
        ),
    },
    "frost_colossus": {
        "phase_one": (
            {
                "name": "Rotating Cross",
                "pattern": "cross",
                "windup": 1.0,
                "cooldown": 2.5,
                "count": 4,
                "speed": 215,
                "damage": 17,
            },
            {
                "name": "Glacial Ring",
                "pattern": "radial",
                "windup": 0.9,
                "cooldown": 2.3,
                "count": 10,
                "speed": 180,
                "damage": 20,
            },
        ),
        "phase_two": (
            {
                "name": "Shattering Cross",
                "pattern": "cross",
                "windup": 0.75,
                "cooldown": 1.8,
                "count": 4,
                "speed": 255,
                "damage": 21,
            },
            {
                "name": "Whiteout Ring",
                "pattern": "radial",
                "windup": 0.7,
                "cooldown": 1.7,
                "count": 14,
                "speed": 225,
                "damage": 24,
            },
        ),
    },
    "cinder_queen": {
        "phase_one": (
            {
                "name": "Cinder Halo",
                "pattern": "radial",
                "windup": 0.95,
                "cooldown": 2.5,
                "count": 10,
                "speed": 235,
                "damage": 14,
            },
            {
                "name": "Ashen Sweep",
                "pattern": "fan",
                "windup": 0.8,
                "cooldown": 2.25,
                "count": 7,
                "spread": 0.2,
                "speed": 260,
                "damage": 16,
            },
        ),
        "phase_two": (
            {
                "name": "Inferno Ring",
                "pattern": "radial",
                "windup": 0.7,
                "cooldown": 1.8,
                "count": 14,
                "speed": 280,
                "damage": 18,
            },
            {
                "name": "Queen's Barrage",
                "pattern": "fan",
                "windup": 0.6,
                "cooldown": 1.55,
                "count": 9,
                "spread": 0.17,
                "speed": 310,
                "damage": 19,
            },
        ),
    },
    "clockwork_leviathan": {
        "phase_one": (
            {
                "name": "Gyre Engine",
                "pattern": "spiral",
                "windup": 1.0,
                "cooldown": 2.6,
                "count": 9,
                "speed": 215,
                "damage": 16,
                "turn_rate": 1.25,
            },
            {
                "name": "Pendulum Cross",
                "pattern": "cross",
                "windup": 0.9,
                "cooldown": 2.4,
                "count": 4,
                "speed": 250,
                "damage": 18,
            },
        ),
        "phase_two": (
            {
                "name": "Broken Gyre",
                "pattern": "spiral",
                "windup": 0.7,
                "cooldown": 1.7,
                "count": 13,
                "speed": 275,
                "damage": 20,
                "turn_rate": 1.7,
            },
            {
                "name": "Escapement Cross",
                "pattern": "cross",
                "windup": 0.65,
                "cooldown": 1.6,
                "count": 4,
                "speed": 310,
                "damage": 22,
            },
        ),
    },
    "thorn_matriarch": {
        "phase_one": (
            {
                "name": "Briar Lattice",
                "pattern": "lattice",
                "windup": 0.95,
                "cooldown": 2.5,
                "count": 8,
                "speed": 225,
                "damage": 15,
            },
            {
                "name": "Rooted Fan",
                "pattern": "fan",
                "windup": 0.8,
                "cooldown": 2.3,
                "count": 7,
                "spread": 0.2,
                "speed": 240,
                "damage": 17,
            },
        ),
        "phase_two": (
            {
                "name": "Thorn Maze",
                "pattern": "lattice",
                "windup": 0.68,
                "cooldown": 1.7,
                "count": 12,
                "speed": 280,
                "damage": 20,
            },
            {
                "name": "Overgrowth",
                "pattern": "fan",
                "windup": 0.6,
                "cooldown": 1.6,
                "count": 9,
                "spread": 0.18,
                "speed": 300,
                "damage": 22,
            },
        ),
    },
}

RANGED_PROJECTILE_RADIUS = 7


class Enemy:
    """Enemy that chases the player and can use configured combat abilities."""

    def __init__(
        self,
        enemy_type,
        x,
        y,
        health_multiplier=1.0,
        damage_multiplier=1.0,
    ):
        if enemy_type not in ENEMY_TYPES:
            raise ValueError(f"Unknown enemy type: {enemy_type}")
        if health_multiplier <= 0 or damage_multiplier <= 0:
            raise ValueError("Enemy stat multipliers must be positive.")

        details = ENEMY_TYPES[enemy_type]
        self.enemy_type = enemy_type
        self.name = details["name"]
        self.base_damage = details["damage"]
        self.base_shockwave_damage = details.get("shockwave_damage", 0)
        self.damage_multiplier = damage_multiplier
        self.boss_damage_multiplier = 1.0
        self.damage = max(
            MIN_ENEMY_DAMAGE,
            round(self.base_damage * damage_multiplier),
        )
        self.max_health = max(1, round(details["health"] * health_multiplier))
        self.health = self.max_health
        self.color = details["color"]
        self.size = details["size"]
        self.speed = details["speed"]
        self.points = details["points"]
        self.attack_range = details["attack_range"]
        self.attack_cooldown = details["attack_cooldown"]
        self.abilities = list(details["abilities"])
        self.ranged_range = details.get("ranged_range", 0)
        self.projectile_speed = details.get("projectile_speed", 0)
        self.ranged_projectile_count = details.get("ranged_projectile_count", 1)
        self.ranged_spread = details.get("ranged_spread", 0)
        self.ranged_windup = details.get("ranged_windup", 0.4)
        self.web_slow_duration = details.get("web_slow_duration", 0)
        self.player_slow_duration = 0
        self.dash_trigger_range = details.get("dash_trigger_range", 0)
        self.dash_speed_multiplier = details.get("dash_speed_multiplier", 1)
        self.dash_duration = details.get("dash_duration", 0)
        self.dash_cooldown = details.get("dash_cooldown", 0)
        self.dash_windup = details.get("dash_windup", 0)
        self.dash_windup_remaining = 0
        self.slam_radius = details.get("slam_radius", 0)
        self.burrow_range = details.get("burrow_range", 0)
        self.burrow_radius = details.get("burrow_radius", 0)
        self.burrow_duration = details.get("burrow_duration", 0)
        self.burrow_cooldown = details.get("burrow_cooldown", 0)
        self.burrow_cooldown_remaining = 0
        self.burrow_timer = 0
        self.is_burrowed = False
        self.attack_timer = (
            self.ranged_windup if "ranged" in self.abilities else 0
        )
        self.stunned_timer = 0
        self.dash_timer = 0
        self.dash_cooldown_remaining = 0
        self.dash_direction = (0, 0)
        self.projectiles = []
        self.rage_health_ratio = details.get("rage_health_ratio", 0)
        self.rage_speed_multiplier = details.get("rage_speed_multiplier", 1)
        self.rage_damage_multiplier = details.get("rage_damage_multiplier", 1)
        self.raging = False
        self.heal_range = details.get("heal_range", 0)
        self.heal_amount = details.get("heal_amount", 0)
        self.heal_cooldown = details.get("heal_cooldown", 0)
        self.heal_timer = self.heal_cooldown
        self.blink_range = details.get("blink_range", 0)
        self.blink_distance = details.get("blink_distance", 0)
        self.blink_cooldown = details.get("blink_cooldown", 0)
        self.blink_cooldown_remaining = 0
        self.backstab_ready = False
        self.armor_multiplier = details.get("armor_multiplier", 1)
        self.shockwave_range = details.get("shockwave_range", 0)
        self.shockwave_damage = (
            max(
                MIN_ENEMY_DAMAGE,
                round(self.base_shockwave_damage * damage_multiplier),
            )
            if self.base_shockwave_damage
            else 0
        )
        self.shockwave_windup = details.get("shockwave_windup", 0.4)
        self.shockwave_windup_remaining = 0
        self.phase_duration = details.get("phase_duration", 1.2)
        self.phase_interval = details.get("phase_interval", 4.0)
        self.phase_timer = self.phase_interval
        self.phase_active = False
        self.attack_warning = None
        self.center_x = x
        self.center_y = y
        self._path_target = None
        self._path = ()
        self._path_index = 0

    @property
    def is_alive(self):
        return self.health > 0

    def take_damage(self, amount):
        # Health is clamped at zero so dead enemies cannot have negative HP.
        damage_multiplier = self.armor_multiplier
        if self.phase_active:
            damage_multiplier *= 0.4
        self.health = max(
            0,
            self.health - max(0, round(amount * damage_multiplier)),
        )
        if (
            "rage" in self.abilities
            and not self.raging
            and self.health / self.max_health <= self.rage_health_ratio
        ):
            self.raging = True

    def apply_damage_multiplier(self, damage_multiplier):
        """Update future attacks without changing an enemy's remaining health."""
        if damage_multiplier <= 0:
            raise ValueError("Enemy damage multiplier must be positive.")
        self.damage_multiplier = damage_multiplier
        self.damage = max(
            MIN_ENEMY_DAMAGE,
            round(
                self.base_damage
                * damage_multiplier
                * self.boss_damage_multiplier
            ),
        )
        if self.base_shockwave_damage:
            self.shockwave_damage = max(
                MIN_ENEMY_DAMAGE,
                round(
                    self.base_shockwave_damage
                    * damage_multiplier
                    * self.boss_damage_multiplier
                ),
            )

    def apply_stun(self, duration):
        """Stop this enemy and clear shots already in flight for the stun duration."""
        self.stunned_timer = max(self.stunned_timer, duration)
        self.projectiles.clear()

    def update(self, player_x, player_y, delta_time, block_grid=None, allies=None):
        if not self.is_alive:
            return 0

        self.player_slow_duration = 0
        self.attack_warning = None
        # Move existing ranged shots and report any that hit the player.
        incoming_damage = 0
        remaining_projectiles = []
        for projectile in self.projectiles:
            if projectile.update(player_x, player_y, delta_time, block_grid):
                incoming_damage += projectile.damage
                self.player_slow_duration = max(
                    self.player_slow_duration,
                    projectile.slow_duration,
                )
            elif projectile.lifetime > 0:
                remaining_projectiles.append(projectile)
        # Build the survivors once instead of copying and removing repeatedly.
        self.projectiles = remaining_projectiles

        distance_x = player_x - self.center_x
        distance_y = player_y - self.center_y
        distance = math.hypot(distance_x, distance_y)
        self.attack_timer = max(0, self.attack_timer - delta_time)
        self.stunned_timer = max(0, self.stunned_timer - delta_time)
        self.dash_cooldown_remaining = max(
            0,
            self.dash_cooldown_remaining - delta_time,
        )
        self.blink_cooldown_remaining = max(
            0,
            self.blink_cooldown_remaining - delta_time,
        )
        self.heal_timer = max(0, self.heal_timer - delta_time)
        self.burrow_cooldown_remaining = max(
            0,
            self.burrow_cooldown_remaining - delta_time,
        )
        self.phase_timer -= delta_time
        if "phase" in self.abilities and self.phase_timer <= 0:
            self.phase_active = not self.phase_active
            self.phase_timer = (
                self.phase_duration
                if self.phase_active
                else max(0.5, self.phase_interval - self.phase_duration)
            )

        if "heal_aura" in self.abilities and self.heal_timer == 0:
            if allies:
                for ally in allies:
                    if ally is not self and ally.is_alive:
                        ally_distance = math.hypot(
                            ally.center_x - self.center_x,
                            ally.center_y - self.center_y,
                        )
                        if ally_distance <= self.heal_range:
                            ally.health = min(
                                ally.max_health,
                                ally.health + self.heal_amount,
                            )
            self.heal_timer = self.heal_cooldown

        if self.stunned_timer > 0:
            return incoming_damage

        if self.is_burrowed:
            self.burrow_timer = max(0, self.burrow_timer - delta_time)
            self.attack_warning = ("ERUPT", self.burrow_timer, self.damage)
            if self.burrow_timer == 0:
                self.is_burrowed = False
                if math.hypot(
                    player_x - self.center_x,
                    player_y - self.center_y,
                ) <= self.burrow_radius:
                    incoming_damage += self.damage
                self.attack_timer = self.attack_cooldown
            else:
                self._move_toward_player(
                    player_x,
                    player_y,
                    delta_time,
                    block_grid,
                )
            return incoming_damage

        if (
            "burrow" in self.abilities
            and self.burrow_cooldown_remaining == 0
            and distance <= self.burrow_range
        ):
            self.is_burrowed = True
            self.burrow_timer = self.burrow_duration
            self.burrow_cooldown_remaining = self.burrow_cooldown
            self.attack_warning = ("BURROW", self.burrow_duration, self.damage)
            return incoming_damage

        if (
            "blink" in self.abilities
            and self.blink_cooldown_remaining == 0
            and self.attack_range < distance <= self.blink_range
        ):
            self.blink_cooldown_remaining = self.blink_cooldown
            direction_x = distance_x / distance
            direction_y = distance_y / distance
            target_x = self.center_x + direction_x * self.blink_distance
            target_y = self.center_y + direction_y * self.blink_distance
            blink_succeeded = False
            if block_grid:
                target_x = max(0, min(block_grid.width, target_x))
                target_y = max(0, min(block_grid.height, target_y))
                if not block_grid.collides_circle(target_x, target_y, self.size):
                    self.center_x, self.center_y = target_x, target_y
                    blink_succeeded = True
            else:
                self.center_x, self.center_y = target_x, target_y
                blink_succeeded = True
            self.backstab_ready = (
                "backstab" in self.abilities and blink_succeeded
            )

        if self.dash_windup_remaining > 0:
            self.attack_warning = (
                "LEAP" if "leap" in self.abilities else "CHARGE",
                self.dash_windup_remaining,
                self.damage,
            )
            self.dash_windup_remaining = max(
                0,
                self.dash_windup_remaining - delta_time,
            )
            if self.dash_windup_remaining == 0:
                self.dash_timer = self.dash_duration
            return incoming_damage

        if self.dash_timer > 0:
            if self._move_in_dash(
                delta_time,
                player_x,
                player_y,
                block_grid,
            ):
                incoming_damage += round(
                    self.damage
                    * (self.rage_damage_multiplier if self.raging else 1)
                )
            return incoming_damage

        if (
            ("dash" in self.abilities or "leap" in self.abilities)
            and self.dash_cooldown_remaining == 0
            and self.attack_timer == 0
            and self.attack_range < distance <= self.dash_trigger_range
        ):
            self.dash_direction = (
                distance_x / distance,
                distance_y / distance,
            )
            self.attack_timer = self.attack_cooldown
            if self.dash_windup:
                self.dash_windup_remaining = self.dash_windup
                self.attack_warning = (
                    "LEAP" if "leap" in self.abilities else "CHARGE",
                    self.dash_windup,
                    self.damage,
                )
            else:
                self.dash_timer = self.dash_duration
            return incoming_damage

        has_line_of_sight = not (
            block_grid
            and block_grid.blocked_cells
            and block_grid.segment_hits_block(
                self.center_x,
                self.center_y,
                player_x,
                player_y,
                1,
            )
        )
        if (
            "shockwave" in self.abilities
            and distance <= self.shockwave_range
            and has_line_of_sight
        ):
            if self.shockwave_windup_remaining > 0:
                self.shockwave_windup_remaining = max(
                    0,
                    self.shockwave_windup_remaining - delta_time,
                )
                self.attack_warning = (
                    "SHOCKWAVE",
                    self.shockwave_windup_remaining,
                    self.shockwave_damage,
                )
                if self.shockwave_windup_remaining == 0:
                    self.attack_timer = self.attack_cooldown
                    incoming_damage += self.shockwave_damage
            elif self.attack_timer == 0:
                self.shockwave_windup_remaining = self.shockwave_windup
                self.attack_warning = (
                    "SHOCKWAVE",
                    self.shockwave_windup,
                    self.shockwave_damage,
                )
            elif self.attack_timer <= self.shockwave_windup:
                self.attack_warning = (
                    "SHOCKWAVE",
                    self.attack_timer,
                    self.shockwave_damage,
                )
        elif distance <= self.attack_range and has_line_of_sight:
            if "melee" in self.abilities and self.attack_timer == 0:
                self.attack_timer = self.attack_cooldown
                damage = round(
                    self.damage
                    * (self.rage_damage_multiplier if self.raging else 1)
                    * (1.8 if self.backstab_ready else 1)
                )
                incoming_damage += damage
                self.backstab_ready = False
        elif (
            "ranged" in self.abilities
            and distance <= self.ranged_range
            and has_line_of_sight
        ):
            if self.attack_timer == 0:
                self._fire_projectile(player_x, player_y)
                self.attack_timer = self.attack_cooldown
            elif self.attack_timer <= self.ranged_windup:
                attack_name = (
                    "SPORE BURST"
                    if "radial" in self.abilities
                    else "WEB SHOT"
                    if "web" in self.abilities
                    else "VOLLEY"
                    if "volley" in self.abilities
                    else "RANGED SHOT"
                )
                self.attack_warning = (
                    attack_name,
                    self.attack_timer,
                    self.damage,
                )
        elif distance > 0:
            # Close distance when no attack is ready or the player is out of range.
            self._move_toward_player(
                player_x,
                player_y,
                delta_time,
                block_grid,
            )

        return incoming_damage

    def _effective_speed(self):
        if self.raging:
            return round(self.speed * self.rage_speed_multiplier)
        return self.speed

    def _move_toward_player(self, player_x, player_y, delta_time, block_grid):
        """Follow an A* route when blocks exist; otherwise preserve direct chase."""
        distance_x = player_x - self.center_x
        distance_y = player_y - self.center_y
        distance = math.hypot(distance_x, distance_y)
        if (
            not block_grid
            or not block_grid.blocked_cells
            or "flying" in self.abilities
            or ("phase" in self.abilities and self.phase_active)
        ):
            if distance:
                travel_distance = min(
                    distance,
                    self._effective_speed() * delta_time,
                )
                self.center_x += distance_x / distance * travel_distance
                self.center_y += distance_y / distance * travel_distance
            return

        target_cell = block_grid.cell_at(player_x, player_y)
        if target_cell != self._path_target:
            self._path_target = target_cell
            self._path = block_grid.find_path(
                (self.center_x, self.center_y),
                (player_x, player_y),
                self.size,
            )
            self._path_index = 0

        travel_distance = self._effective_speed() * delta_time
        while self._path_index < len(self._path):
            waypoint_x, waypoint_y = self._path[self._path_index]
            waypoint_distance = math.hypot(
                waypoint_x - self.center_x,
                waypoint_y - self.center_y,
            )
            if waypoint_distance > travel_distance + 3:
                break
            self._path_index += 1

        if self._path_index < len(self._path):
            target_x, target_y = self._path[self._path_index]
        else:
            target_x, target_y = player_x, player_y
        offset_x = target_x - self.center_x
        offset_y = target_y - self.center_y
        target_distance = math.hypot(offset_x, offset_y)
        if target_distance == 0:
            return
        move_distance = min(travel_distance, target_distance)
        self.center_x, self.center_y = block_grid.move_circle(
            self.center_x,
            self.center_y,
            offset_x / target_distance * move_distance,
            offset_y / target_distance * move_distance,
            self.size,
        )

    def _move_in_dash(self, delta_time, player_x, player_y, block_grid=None):
        """Move quickly along the direction recorded when the dash began."""
        step_time = min(delta_time, self.dash_timer)
        previous_x = self.center_x
        previous_y = self.center_y
        dash_speed = self._effective_speed() * self.dash_speed_multiplier
        desired_x = previous_x + self.dash_direction[0] * dash_speed * step_time
        desired_y = previous_y + self.dash_direction[1] * dash_speed * step_time
        can_ignore_blocks = (
            "flying" in self.abilities
            or ("phase" in self.abilities and self.phase_active)
        )
        hit_block = bool(
            block_grid
            and not can_ignore_blocks
            and block_grid.segment_hits_block(
                previous_x,
                previous_y,
                desired_x,
                desired_y,
                self.size,
            )
        )
        if not hit_block:
            self.center_x = desired_x
            self.center_y = desired_y
        else:
            self.dash_timer = 0
        self.dash_timer = max(0, self.dash_timer - delta_time)

        # Check the whole movement segment so a fast dash cannot pass through the player.
        segment_x = self.center_x - previous_x
        segment_y = self.center_y - previous_y
        segment_length_squared = segment_x**2 + segment_y**2
        if segment_length_squared:
            projection = (
                (player_x - previous_x) * segment_x
                + (player_y - previous_y) * segment_y
            ) / segment_length_squared
            projection = max(0, min(1, projection))
            closest_x = previous_x + projection * segment_x
            closest_y = previous_y + projection * segment_y
        else:
            closest_x = previous_x
            closest_y = previous_y

        hit = (
            not hit_block
            and math.hypot(player_x - closest_x, player_y - closest_y)
            <= self.size + 22
        )
        landed = self.dash_timer == 0
        if (
            landed
            and "leap" in self.abilities
            and not hit_block
            and math.hypot(player_x - self.center_x, player_y - self.center_y)
            <= self.slam_radius
        ):
            hit = True
        if hit or hit_block or self.dash_timer == 0:
            self.dash_cooldown_remaining = self.dash_cooldown
        if hit:
            self.dash_timer = 0
        return hit

    def _fire_projectile(self, player_x, player_y):
        """Launch a visible ranged shot aimed at the player's current position."""
        offset_x = player_x - self.center_x
        offset_y = player_y - self.center_y
        distance = math.hypot(offset_x, offset_y)
        if distance:
            if "radial" in self.abilities:
                angles = tuple(
                    math.tau * index / self.ranged_projectile_count
                    for index in range(self.ranged_projectile_count)
                )
            else:
                aim_angle = math.atan2(offset_y, offset_x)
                midpoint = (self.ranged_projectile_count - 1) / 2
                angles = tuple(
                    aim_angle + (index - midpoint) * self.ranged_spread
                    for index in range(self.ranged_projectile_count)
                )
            for angle in angles:
                self.projectiles.append(
                    EnemyProjectile(
                        self.center_x,
                        self.center_y,
                        math.cos(angle),
                        math.sin(angle),
                        self.projectile_speed,
                        self.damage,
                        self.color,
                        slow_duration=self.web_slow_duration,
                        radius=8 if "radial" in self.abilities else RANGED_PROJECTILE_RADIUS,
                    )
                )

    def draw(self):
        if not self.is_alive:
            return

        for projectile in self.projectiles:
            projectile.draw()

        if self.is_burrowed:
            arcade.draw_circle_filled(
                self.center_x,
                self.center_y,
                self.burrow_radius,
                (220, 175, 85, 24),
            )
            arcade.draw_circle_outline(
                self.center_x,
                self.center_y,
                self.burrow_radius,
                (255, 205, 105),
                border_width=3,
            )
            arcade.draw_text(
                f"ERUPT  {self.burrow_timer:.1f}s",
                self.center_x,
                self.center_y,
                (255, 225, 160),
                font_size=11,
                bold=True,
                anchor_x="center",
                anchor_y="center",
            )
            return

        if self.attack_warning and self.attack_warning[0] == "SHOCKWAVE":
            arcade.draw_circle_filled(
                self.center_x,
                self.center_y,
                self.shockwave_range,
                (*self.color, 34),
            )
            arcade.draw_circle_outline(
                self.center_x,
                self.center_y,
                self.shockwave_range,
                (255, 115, 80),
                border_width=4,
            )
        if self.phase_active:
            arcade.draw_circle_outline(
                self.center_x,
                self.center_y,
                self.size + 8,
                (150, 235, 255),
                border_width=3,
            )
        if self.raging:
            arcade.draw_circle_outline(
                self.center_x,
                self.center_y,
                self.size + 5,
                (255, 90, 50),
                border_width=3,
            )
        if self.dash_windup_remaining:
            warning_end_x = self.center_x + self.dash_direction[0] * 170
            warning_end_y = self.center_y + self.dash_direction[1] * 170
            arcade.draw_line(
                self.center_x,
                self.center_y,
                warning_end_x,
                warning_end_y,
                (255, 105, 75),
                5,
            )
            for step in (0.32, 0.62, 0.9):
                marker_x = self.center_x + self.dash_direction[0] * 170 * step
                marker_y = self.center_y + self.dash_direction[1] * 170 * step
                arcade.draw_circle_filled(
                    marker_x,
                    marker_y,
                    4,
                    (255, 220, 160),
                )

        # Draw the enemy body, label, and a health bar scaled to its size.
        arcade.draw_circle_filled(
            self.center_x,
            self.center_y,
            self.size,
            self.color,
        )
        arcade.draw_text(
            self.name,
            self.center_x,
            self.center_y + self.size + 5,
            arcade.color.WHITE,
            font_size=12,
            anchor_x="center",
        )

        bar_width = self.size * 2
        health_ratio = self.health / self.max_health
        arcade.draw_rect_filled(
            arcade.XYWH(
                self.center_x,
                self.center_y - self.size - 7,
                bar_width,
                5,
            ),
            (95, 45, 50),
        )
        if health_ratio > 0:
            arcade.draw_rect_filled(
                arcade.XYWH(
                    self.center_x - bar_width / 2 + bar_width * health_ratio / 2,
                    self.center_y - self.size - 7,
                    bar_width * health_ratio,
                    3,
                ),
                (220, 65, 78),
            )
        self._draw_ability_badge()

    def _draw_ability_badge(self):
        if not self.attack_warning:
            return

        label, remaining, damage = self.attack_warning
        caption = f"{label}  {damage} DMG"
        color = (255, 135, 85)
        countdown = f"{remaining:.1f}s"
        badge_y = self.center_y - self.size - 31
        badge_width = max(72, len(caption) * 7 + (48 if countdown else 8))
        arcade.draw_rect_filled(
            arcade.XYWH(self.center_x, badge_y, badge_width, 19),
            (18, 24, 36, 225),
        )
        arcade.draw_rect_outline(
            arcade.XYWH(self.center_x, badge_y, badge_width, 19),
            color,
            border_width=1,
        )
        badge_text = f"{caption}  {countdown}" if countdown else caption
        arcade.draw_text(
            badge_text,
            self.center_x,
            badge_y,
            color,
            font_size=8,
            bold=True,
            anchor_x="center",
            anchor_y="center",
        )


class Boss(Enemy):
    """Boss with a readable scripted attack cycle and an enraged second phase."""

    def __init__(
        self,
        boss_type,
        x,
        y,
        health_multiplier=1.0,
        damage_multiplier=1.0,
    ):
        super().__init__(
            boss_type,
            x,
            y,
            health_multiplier=health_multiplier,
            damage_multiplier=damage_multiplier,
        )
        self.boss_type = boss_type
        self.attack_scripts = BOSS_ATTACKS[boss_type]
        self.attack_range_limit = 520
        self.attack_cooldown_remaining = 0.9
        self.current_attack = None
        self.current_attack_timer = 0
        self.next_attack_index = 0
        self.pattern_rotation = 0
        self.targeted_attack_angle = 0
        self.second_phase = False

    def take_damage(self, amount):
        was_alive = self.is_alive
        super().take_damage(amount)
        if was_alive and not self.is_alive:
            self.current_attack = None
            self.current_attack_timer = 0
            self.projectiles.clear()
            self.attack_warning = None
            self.phase_active = False
            self.raging = False
            self.dash_timer = 0
            self.dash_windup_remaining = 0
            self.shockwave_windup_remaining = 0
            self.backstab_ready = False

    def update(self, player_x, player_y, delta_time, block_grid=None, allies=None):
        damage = super().update(player_x, player_y, delta_time, block_grid, allies)
        if not self.is_alive or self.stunned_timer > 0:
            return damage

        if not self.second_phase and self.health / self.max_health <= 0.5:
            self.second_phase = True
            self.speed = round(self.speed * 1.18)
            self.boss_damage_multiplier = 1.12
            self.damage = round(self.damage * 1.12)
            self.current_attack = None
            self.current_attack_timer = 0
            self.attack_cooldown_remaining = 0.8
            self.next_attack_index = 0

        distance = math.hypot(
            player_x - self.center_x,
            player_y - self.center_y,
        )
        if self.current_attack is not None:
            self.current_attack_timer -= delta_time
            if self.current_attack_timer <= 0:
                self._fire_boss_pattern(self.current_attack)
                self.attack_cooldown_remaining = self.current_attack["cooldown"]
                self.current_attack = None
        else:
            self.attack_cooldown_remaining = max(
                0,
                self.attack_cooldown_remaining - delta_time,
            )
            if (
                distance <= self.attack_range_limit
                and self.attack_cooldown_remaining == 0
            ):
                self._begin_boss_attack(player_x, player_y)
        return damage

    def _begin_boss_attack(self, player_x, player_y):
        phase = "phase_two" if self.second_phase else "phase_one"
        script = self.attack_scripts[phase]
        self.current_attack = script[self.next_attack_index % len(script)]
        self.next_attack_index += 1
        self.current_attack_timer = self.current_attack["windup"]
        self.targeted_attack_angle = math.atan2(
            player_y - self.center_y,
            player_x - self.center_x,
        )

    def _attack_angles(self, attack):
        count = attack["count"]
        pattern = attack["pattern"]
        if pattern == "radial":
            return tuple(math.tau * index / count for index in range(count))
        if pattern == "cross":
            angles = tuple(
                self.pattern_rotation + math.pi * index / 2
                for index in range(count)
            )
            self.pattern_rotation += math.pi / 8
            return angles
        if pattern == "lattice":
            base_angle = self.pattern_rotation + self.targeted_attack_angle
            angles = tuple(
                base_angle + (math.pi / 2 if index % 2 else 0)
                for index in range(count)
            )
            self.pattern_rotation += math.pi / 18
            return angles
        if pattern == "spiral":
            angles = tuple(
                self.pattern_rotation + math.tau * index / count
                for index in range(count)
            )
            self.pattern_rotation += math.pi / 7
            return angles

        midpoint = (count - 1) / 2
        spread = attack.get("spread", 0)
        return tuple(
            self.targeted_attack_angle + (index - midpoint) * spread
            for index in range(count)
        )

    def _fire_boss_pattern(self, attack):
        """Spawn the active data-configured pattern after its visible windup."""
        for index, angle in enumerate(self._attack_angles(attack)):
            start_x, start_y = self.center_x, self.center_y
            if attack["pattern"] == "lattice":
                offset_x, offset_y = self._lattice_offset(index, angle, attack)
                start_x += offset_x
                start_y += offset_y
            self.projectiles.append(
                EnemyProjectile(
                    start_x,
                    start_y,
                    math.cos(angle),
                    math.sin(angle),
                    attack["speed"] * (1.12 if self.second_phase else 1),
                    max(
                        MIN_ENEMY_DAMAGE,
                        round(
                            attack["damage"]
                            * self.damage_multiplier
                            * (1.15 if self.second_phase else 1)
                        ),
                    ),
                    self.color,
                    radius=9,
                    turn_rate=(
                        attack.get("turn_rate", 0)
                        * (1 if index % 2 == 0 else -1)
                        if attack["pattern"] == "spiral"
                        else 0
                    ),
                )
            )

    def _lattice_offset(self, index, angle, attack):
        lane_count = (attack["count"] + 1) // 2
        lane = index // 2
        offset = (lane - (lane_count - 1) / 2) * 28
        normal_angle = angle + math.pi / 2
        return (
            math.cos(normal_angle) * offset,
            math.sin(normal_angle) * offset,
        )

    def draw(self):
        if not self.is_alive:
            return

        super().draw()
        if self.second_phase:
            arcade.draw_circle_outline(
                self.center_x,
                self.center_y,
                self.size + 13,
                (255, 75, 85),
                border_width=4,
            )
        if self.current_attack is None:
            return

        attack_color = {
            "radial": (255, 90, 105),
            "fan": (255, 165, 75),
            "aimed": (255, 225, 95),
            "cross": (110, 220, 255),
            "spiral": (210, 115, 255),
            "lattice": (125, 235, 135),
        }.get(self.current_attack["pattern"], (255, 120, 100))
        angles = self._attack_angles_for_telegraph(self.current_attack)
        for index, angle in enumerate(angles):
            start_x, start_y = self.center_x, self.center_y
            if self.current_attack["pattern"] == "lattice":
                offset_x, offset_y = self._lattice_offset(
                    index,
                    angle,
                    self.current_attack,
                )
                start_x += offset_x
                start_y += offset_y
            end_x, end_y = start_x, start_y
            if self.current_attack["pattern"] == "spiral":
                turn_rate = self.current_attack.get("turn_rate", 0)
                turn_rate *= 1 if index % 2 == 0 else -1
                steps = 14
                step_time = 0.1
                for step in range(1, steps + 1):
                    elapsed = step * step_time
                    path_angle = angle + turn_rate * elapsed
                    next_x = (
                        end_x
                        + math.cos(path_angle)
                        * self.current_attack["speed"]
                        * step_time
                    )
                    next_y = (
                        end_y
                        + math.sin(path_angle)
                        * self.current_attack["speed"]
                        * step_time
                    )
                    arcade.draw_line(
                        end_x,
                        end_y,
                        next_x,
                        next_y,
                        (*attack_color, 165),
                        3,
                    )
                    end_x, end_y = next_x, next_y
            else:
                end_x = start_x + math.cos(angle) * 210
                end_y = start_y + math.sin(angle) * 210
                arcade.draw_line(
                    start_x,
                    start_y,
                    end_x,
                    end_y,
                    (*attack_color, 165),
                    5 if self.current_attack["pattern"] == "aimed" else 3,
                )
            arcade.draw_circle_filled(
                end_x,
                end_y,
                5,
                attack_color,
            )
        warning_x = self.center_x
        warning_y = self.center_y + self.size + 47
        warning_width = min(220, max(142, len(self.current_attack["name"]) * 8 + 92))
        arcade.draw_rect_filled(
            arcade.XYWH(warning_x, warning_y, warning_width, 44),
            (22, 24, 37, 235),
        )
        arcade.draw_rect_outline(
            arcade.XYWH(warning_x, warning_y, warning_width, 44),
            attack_color,
            border_width=2,
        )
        arcade.draw_text(
            f"WARNING: {self.current_attack['name']}",
            warning_x,
            warning_y + 8,
            attack_color,
            font_size=9,
            bold=True,
            anchor_x="center",
        )
        arcade.draw_text(
            f"{self.current_attack['count']} SHOTS  |  {self.current_attack['damage']} DAMAGE",
            warning_x,
            warning_y - 7,
            arcade.color.WHITE,
            font_size=8,
            anchor_x="center",
        )
        progress = max(
            0,
            min(
                1,
                self.current_attack_timer / self.current_attack["windup"],
            ),
        )
        bar_width = warning_width - 12
        arcade.draw_rect_filled(
            arcade.XYWH(warning_x, warning_y - 17, bar_width, 4),
            (70, 74, 88),
        )
        if progress:
            arcade.draw_rect_filled(
                arcade.XYWH(
                    warning_x - bar_width / 2 + bar_width * progress / 2,
                    warning_y - 17,
                    bar_width * progress,
                    4,
                ),
                attack_color,
            )

    def _attack_angles_for_telegraph(self, attack):
        if attack["pattern"] in ("radial", "spiral"):
            count = attack["count"]
            offset = (
                self.pattern_rotation
                if attack["pattern"] == "spiral"
                else 0
            )
            return tuple(
                offset + math.tau * index / count
                for index in range(count)
            )
        if attack["pattern"] == "cross":
            count = attack["count"]
            return tuple(
                self.pattern_rotation + math.pi * index / 2
                for index in range(count)
            )
        if attack["pattern"] == "lattice":
            base_angle = self.pattern_rotation + self.targeted_attack_angle
            return tuple(
                base_angle + (math.pi / 2 if index % 2 else 0)
                for index in range(attack["count"])
            )
        count = attack["count"]
        midpoint = (count - 1) / 2
        spread = attack.get("spread", 0)
        return tuple(
            self.targeted_attack_angle + (index - midpoint) * spread
            for index in range(count)
        )

    def draw_health_bar(self, screen_width, screen_height):
        """Draw the boss name and health across the upper part of the screen."""
        bar_width = min(440, screen_width - 48)
        bar_height = 18
        center_x = screen_width / 2
        bar_y = screen_height - 68
        health_ratio = max(0, self.health / self.max_health)

        arcade.draw_text(
            f"{self.name} - ENRAGED" if self.second_phase else self.name,
            center_x,
            screen_height - 42,
            arcade.color.WHITE,
            font_size=16,
            bold=True,
            anchor_x="center",
        )
        arcade.draw_rect_filled(
            arcade.XYWH(center_x, bar_y, bar_width, bar_height),
            (65, 30, 42),
        )
        arcade.draw_rect_outline(
            arcade.XYWH(center_x, bar_y, bar_width, bar_height),
            arcade.color.WHITE,
            border_width=2,
        )
        if health_ratio > 0:
            fill_width = bar_width * health_ratio
            arcade.draw_rect_filled(
                arcade.XYWH(
                    center_x - bar_width / 2 + fill_width / 2,
                    bar_y,
                    fill_width,
                    bar_height - 4,
                ),
                (205, 45, 75),
            )


class EnemyProjectile:
    """A moving enemy shot that can steer and damage the player on contact."""

    def __init__(
        self,
        x,
        y,
        direction_x,
        direction_y,
        speed,
        damage,
        color,
        slow_duration=0,
        radius=RANGED_PROJECTILE_RADIUS,
        turn_rate=0,
    ):
        self.center_x = x
        self.center_y = y
        self.direction_x = direction_x
        self.direction_y = direction_y
        self.speed = speed
        self.damage = damage
        self.color = color
        self.radius = radius
        self.slow_duration = slow_duration
        self.turn_rate = turn_rate
        self.lifetime = 2.5

    def update(self, player_x, player_y, delta_time, block_grid=None):
        """Advance the shot; return true and remove it when it hits the player."""
        if self.turn_rate:
            angle = math.atan2(self.direction_y, self.direction_x)
            angle += self.turn_rate * delta_time
            self.direction_x = math.cos(angle)
            self.direction_y = math.sin(angle)
        previous_x = self.center_x
        previous_y = self.center_y
        next_x = previous_x + self.direction_x * self.speed * delta_time
        next_y = previous_y + self.direction_y * self.speed * delta_time
        if block_grid and block_grid.segment_hits_block(
            previous_x,
            previous_y,
            next_x,
            next_y,
            self.radius,
        ):
            self.lifetime = 0
            return False
        self.center_x = next_x
        self.center_y = next_y
        self.lifetime -= delta_time
        return math.hypot(
            player_x - self.center_x,
            player_y - self.center_y,
        ) <= self.radius + 22

    def draw(self):
        direction_length = math.hypot(self.direction_x, self.direction_y) or 1
        tail_length = self.radius * (2.1 if self.slow_duration else 1.5)
        tail_x = self.center_x - self.direction_x / direction_length * tail_length
        tail_y = self.center_y - self.direction_y / direction_length * tail_length
        projectile_color = (
            (120, 245, 205)
            if self.slow_duration
            else (255, 115, 145)
            if self.radius >= 9
            else self.color
        )
        arcade.draw_line(
            tail_x,
            tail_y,
            self.center_x,
            self.center_y,
            (*projectile_color, 180),
            line_width=max(2, self.radius // 2),
        )
        arcade.draw_circle_filled(
            self.center_x,
            self.center_y,
            self.radius + 3,
            (*projectile_color, 55),
        )
        arcade.draw_circle_filled(
            self.center_x,
            self.center_y,
            self.radius,
            projectile_color,
        )
        arcade.draw_circle_outline(
            self.center_x,
            self.center_y,
            self.radius,
            arcade.color.WHITE,
            border_width=2,
        )
        if self.slow_duration > 0 or self.radius >= 9:
            arcade.draw_circle_outline(
                self.center_x,
                self.center_y,
                self.radius + 4,
                (180, 255, 235) if self.slow_duration else (255, 205, 125),
                border_width=2,
            )
        if self.slow_duration:
            for offset in (-4, 4):
                arcade.draw_line(
                    self.center_x - self.radius,
                    self.center_y + offset,
                    self.center_x + self.radius,
                    self.center_y - offset,
                    (215, 255, 235),
                    2,
                )


def create_enemy(
    enemy_type,
    x,
    y,
    health_multiplier=1.0,
    damage_multiplier=1.0,
):
    """Create the specialized class for bosses and the standard class otherwise."""
    if enemy_type in BOSS_ATTACKS:
        return Boss(
            enemy_type,
            x,
            y,
            health_multiplier=health_multiplier,
            damage_multiplier=damage_multiplier,
        )
    return Enemy(
        enemy_type,
        x,
        y,
        health_multiplier=health_multiplier,
        damage_multiplier=damage_multiplier,
    )
