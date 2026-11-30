
#!/usr/bin/env python3
"""Apply the Newb X Aurora personal configuration to a Newb X checkout."""

from pathlib import Path
import re
import sys


UPSTREAM = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("upstream")
CONFIG = UPSTREAM / "src/newb/config.h"
PACK_CONFIG = UPSTREAM / "src/newb/pack_config.toml"


def set_define(source: str, name: str, value: str | None = None) -> str:
    """Replace the first definition, enabling it if it was commented out."""
    pattern = re.compile(
        rf"^[ \t]*(?://[ \t]*)?#define[ \t]+{re.escape(name)}\b.*$",
        re.MULTILINE,
    )
    replacement = f"#define {name}" + (f" {value}" if value is not None else "")
    updated, count = pattern.subn(lambda _: replacement, source, count=1)

    if count != 1:
        raise RuntimeError(f"Could not find upstream definition for {name}")

    return updated


def replace_toml_line(source: str, key: str, replacement: str) -> str:
    pattern = re.compile(rf"^{re.escape(key)}\s*=.*$", re.MULTILINE)
    updated, count = pattern.subn(lambda _: replacement, source, count=1)

    if count != 1:
        raise RuntimeError(f"Could not find pack metadata key: {key}")

    return updated


def main() -> None:
    if not CONFIG.is_file() or not PACK_CONFIG.is_file():
        raise FileNotFoundError(
            "Expected Newb X source files under src/newb/. "
            "Check the upstream checkout path."
        )

    shader = CONFIG.read_text(encoding="utf-8")

    # Color and lighting
    settings = {
        "NL_TONEMAP_TYPE": "4",
        "NL_GAMMA": "1.22",
        "NL_EXPOSURE": "1.12",
        "NL_SATURATION": "1.18",
        "NL_SUNLIGHT_INTENSITY": "3.6",
        "NL_TORCHLIGHT_INTENSITY": "1.35",
        "NL_SHADOW_INTENSITY": "0.72",
        "NL_MIN_LIGHTING_BOOST": "1.65",

        # Atmosphere
        "NL_FOG": "0.82",
        "NL_MIST_DENSITY": "0.14",

        # Emissive details and movement
        "NL_GLOW_TEX": "2.6",
        "NL_GLOW_SHIMMER": "0.65",
        "NL_PLANTS_WAVE": "0.045",
        "NL_LANTERN_WAVE": "0.12",

        # Water
        "NL_WATER_TRANSPARENCY": "0.88",
        "NL_WATER_BUMP": "0.075",
        "NL_WATER_WAVE_SPEED": "0.72",
        "NL_WATER_TEX_OPACITY": "0.26",
        "NL_CAUSTIC_INTENSITY": "1.55",
        "NL_UNDERWATER_WAVE": "0.08",
        "NL_UNDERWATER_STREAKS": "0.9",

        # Realistic clouds
        "NL_CLOUD_TYPE": "3",
        "NL_CLOUD3_SCALE": "vec2(0.03, 0.03)",
        "NL_CLOUD3_SPEED": "0.004",
        "NL_CLOUD3_SHADOW": "0.82",

        # Aurora
        "NL_AURORA": "1.55",
        "NL_AURORA_VELOCITY": "0.025",
        "NL_AURORA_SCALE": "0.04",
        "NL_AURORA_WIDTH": "0.2",
        "NL_AURORA_COL1": "vec3(0.12, 0.95, 0.55)",
        "NL_AURORA_COL2": "vec3(0.22, 0.25, 1.0)",

        # Shooting stars and rainy weather
        "NL_SHOOTING_STAR": "0.8",
        "NL_SHOOTING_STAR_PERIOD": "8.0",
        "NL_SHOOTING_STAR_DELAY": "72.0",
        "NL_GROUND_RAIN_WETNESS": "0.85",
        "NL_GROUND_RAIN_PUDDLES": "0.55",
    }

    for name, value in settings.items():
        shader = set_define(shader, name, value)

    # Enable the existing fake reflection-mask feature.
    shader = set_define(shader, "NL_WATER_REFL_MASK")

    # Keep the upstream cloud/aurora reflection feature enabled.
    shader = set_define(shader, "NL_CLOUD_AURORA_REFLECTION")

    CONFIG.write_text(shader, encoding="utf-8")

    # Give the compiled pack its own identity while preserving
    # the upstream copyright and licensing block.
    metadata = PACK_CONFIG.read_text(encoding="utf-8")
    metadata = replace_toml_line(
        metadata, "name", 'name = "Newb X Aurora"'
    )
    metadata = replace_toml_line(
        metadata, "version", "version = [1, 0, 0]"
    )
    metadata = replace_toml_line(
        metadata,
        "authors",
        'authors = ["Newb X Aurora personal configuration", "devendrn"]',
    )
    metadata = replace_toml_line(
        metadata,
        "uuid",
        'uuid = "3b1b5c2d-6a9f-4e17-9c84-7a6d2f0b51c3"',
    )

    description = (
        "description = '''\n"
        "§7Newb X Aurora - personal visual configuration\n"
        "§7Realistic clouds, atmospheric lighting, water and aurora effects\n"
        "%w\n%v\n"
        "'''"
    )
    metadata = re.sub(
        r"^description\s*=\s*'''[\s\S]*?'''",
        lambda _: description,
        metadata,
        count=1,
        flags=re.MULTILINE,
    )

    PACK_CONFIG.write_text(metadata, encoding="utf-8")

    print("Aurora configuration applied.")
    print(f"Updated: {CONFIG}")
    print(f"Updated: {PACK_CONFIG}")
    print("Upstream copyright and licensing text preserved.")


if __name__ == "__main__":
    main()
      
