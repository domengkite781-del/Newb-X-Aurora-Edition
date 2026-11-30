
#!/usr/bin/env python3
"""
Newb X Luminara v1.1
Light Beyond the Ordinary.

Applies the Luminara visual configuration to the Newb X
Minecraft Bedrock shader source.

Upstream shader code and licensing are preserved.
"""

from pathlib import Path
import re
import sys


ROOT = Path(__file__).resolve().parents[1]

CONFIG_FILE = ROOT / "src" / "newb" / "config.h"
PACK_CONFIG_FILE = ROOT / "src" / "newb" / "pack_config.toml"


# ---------------------------------------------------------
# LUMINARA VISUAL CONFIGURATION
# ---------------------------------------------------------

SETTINGS = {
    # Tonemapping and color
    "NL_TONEMAP_TYPE": "4",
    "NL_GAMMA": "1.22",
    "NL_EXPOSURE": "1.12",
    "NL_SATURATION": "1.18",

    # Lighting
    "NL_SUNLIGHT_INTENSITY": "3.6",
    "NL_TORCHLIGHT_INTENSITY": "1.35",
    "NL_SHADOW_INTENSITY": "0.78",
    "NL_MIN_LIGHTING_BOOST": "1.65",

    # Atmosphere and fog
    "NL_FOG": "0.82",
    "NL_MIST_DENSITY": "0.14",
    "NL_RAIN_MIST_OPACITY": "0.18",

    # Glow and illumination
    "NL_GLOW_TEX": "2.6",
    "NL_GLOW_SHIMMER": "0.65",
    "NL_GODRAY": "0.38",

    # Environmental animation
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

    # Clouds
    "NL_CLOUD_TYPE": "3",
    "NL_CLOUD3_SCALE": "vec2(0.03, 0.03)",
    "NL_CLOUD3_SPEED": "0.004",
    "NL_CLOUD3_SHADOW": "0.85",

    # Aurora
    "NL_AURORA": "1.55",
    "NL_AURORA_VELOCITY": "0.025",
    "NL_AURORA_SCALE": "0.04",
    "NL_AURORA_WIDTH": "0.2",
    "NL_AURORA_COL1": "vec3(0.12, 0.95, 0.55)",
    "NL_AURORA_COL2": "vec3(0.22, 0.25, 1.0)",

    # Shooting stars
    "NL_SHOOTING_STAR": "0.8",
    "NL_SHOOTING_STAR_PERIOD": "8.0",
    "NL_SHOOTING_STAR_DELAY": "72.0",

    # Rain and wet surfaces
    "NL_GROUND_RAIN_WETNESS": "0.85",
    "NL_GROUND_RAIN_PUDDLES": "0.55",
}


# Optional shader switches.
# These are enabled only if the upstream source defines them.
SWITCHES = {
    "NL_WATER_REFL_MASK": "1",
    "NL_CLOUD_AURORA_REFLECTION": "1",
}


# ---------------------------------------------------------
# CONFIGURATION HELPERS
# ---------------------------------------------------------

def set_define(source, name, value):
    """
    Replace an existing active or commented-out #define.
    Supports upstream lines such as:
        #define NAME value
        //#define NAME value
    """

    pattern = re.compile(
        r"^[ \t]*(?://[ \t]*)?#define[ \t]+"
        + re.escape(name)
        + r"(?:[ \t]+.*)?$",
        re.MULTILINE,
    )

    replacement = f"#define {name} {value}"
    updated, count = pattern.subn(replacement, source, count=1)

    if count == 0:
        raise RuntimeError(
            f"Required shader setting not found: {name}"
        )

    return updated


def set_optional_define(source, name, value):
    """
    Update an optional switch if it exists.
    Missing optional switches do not stop the build.
    """

    pattern = re.compile(
        r"^[ \t]*(?://[ \t]*)?#define[ \t]+"
        + re.escape(name)
        + r"(?:[ \t]+.*)?$",
        re.MULTILINE,
    )

    replacement = f"#define {name} {value}"
    updated, count = pattern.subn(replacement, source, count=1)

    if count:
        print(f"Enabled optional feature: {name}")
    else:
        print(f"Optional feature unavailable: {name}")

    return updated


def replace_toml_value(source, key, value):
    """
    Replace an existing top-level TOML value.
    """

    pattern = re.compile(
        r"^" + re.escape(key) + r"\s*=.*$",
        re.MULTILINE,
    )

    updated, count = pattern.subn(
        f"{key} = {value}",
        source,
        count=1,
    )

    if count == 0:
        raise RuntimeError(
            f"Metadata field not found in pack_config.toml: {key}"
        )

    return updated


# ---------------------------------------------------------
# APPLY SHADER SETTINGS
# ---------------------------------------------------------

def configure_shader():
    if not CONFIG_FILE.is_file():
        raise FileNotFoundError(
            f"Missing shader configuration: {CONFIG_FILE}"
        )

    source = CONFIG_FILE.read_text(encoding="utf-8")

    for name, value in SETTINGS.items():
        source = set_define(source, name, value)

    for name, value in SWITCHES.items():
        source = set_optional_define(source, name, value)

    CONFIG_FILE.write_text(source, encoding="utf-8")

    print("Luminara visual settings applied.")


# ---------------------------------------------------------
# PACK METADATA
# ---------------------------------------------------------

def configure_metadata():
    if not PACK_CONFIG_FILE.is_file():
        raise FileNotFoundError(
            f"Missing pack metadata: {PACK_CONFIG_FILE}"
        )

    source = PACK_CONFIG_FILE.read_text(encoding="utf-8")

    source = replace_toml_value(
        source,
        "name",
        '"Newb X Luminara"',
    )

    source = replace_toml_value(
        source,
        "version",
        "[1, 1, 0]",
    )

    source = replace_toml_value(
        source,
        "authors",
        '["Shirou3078", "devendrn"]',
    )

    source = replace_toml_value(
        source,
        "description",
        (
            '"Newb X Luminara - Light Beyond the Ordinary. '
            'Radiant skies, atmospheric lighting, flowing water, '
            'immersive shadows and vivid auroras. '
            'Created by Shirou3078."'
        ),
    )

    PACK_CONFIG_FILE.write_text(
        source,
        encoding="utf-8",
    )

    print("Luminara pack metadata applied.")


# ---------------------------------------------------------
# MAIN
# ---------------------------------------------------------

def main():
    print("===================================")
    print("       NEWB X LUMINARA v1.1")
    print("       Light Beyond the Ordinary")
    print("===================================")

    try:
        configure_shader()
        configure_metadata()

    except Exception as error:
        print(f"BUILD CONFIGURATION ERROR: {error}")
        sys.exit(1)

    print("-----------------------------------")
    print("Newb X Luminara configuration ready.")
    print("Upstream shader source preserved.")
    print("-----------------------------------")


if __name__ == "__main__":
    main()
    
