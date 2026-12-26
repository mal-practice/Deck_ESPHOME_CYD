#!/usr/bin/env python3
"""Generate an LCARS-inspired ha_deck_cyd-28 config using ESPHome's native
display / touchscreen / LVGL components. Usage: python3 tools/gen_lcars.py examples/ha_deck_cyd-28.yaml"""
import sys

# ---- Mounting ----
# True when the unit is mounted the other way up (USB socket on the opposite side).
# Flips the picture and the touch mapping together; no recalibration needed.
UPSIDE_DOWN = True

# ---- Palette (LCARS-inspired) ----
ORANGE = "0xFF9900"
PEACH = "0xFFCC99"
LILAC = "0xCC99CC"
PERI = "0x9999FF"
TAN = "0xFFAA77"
RED = "0xCC6666"
OFF = "0x6666AA"      # pill colour when a light is off
BLACK = "0x000000"
SLIDER_BG = "0x333366"

ROOM_COLOURS = [LILAC, PERI, TAN, PEACH]

# Each room: (key, label, [(id, entity_id, label), ...])
ROOMS = [
    ("lounge", "LOUNGE", [
        ("lounge_corner", "light.lounge_corner", "CORNER"),
        ("lounge_centre", "switch.lounge_centre", "CENTRE"),
        ("lounge_right", "switch.lounge_right", "RIGHT"),
        ("lounge_tree", "switch.lounge_tree", "TREE"),
    ]),
    ("kitchen", "KITCHEN", [
        ("extension_1", "light.extension_1", "EXT 1"),
        ("extension_2", "light.extension_2", "EXT 2"),
        ("extension_3", "light.extension_3", "EXT 3"),
        ("ext_fire", "switch.extension_tree", "EXT FIRE"),   # HA name: "Extension Fire"
        ("ext_tree", "switch.ben_lamp", "EXT TREE"),         # HA name: "Extension Tree"
        ("kitchen_tree", "switch.kitchen_tree", "TREE"),
    ]),
    ("hall", "HALL", [
        ("hall_lamp", "switch.hall_lamp", "LAMP"),
        ("stairs", "switch.stair_lights", "STAIRS"),
        ("hall_tree", "switch.hall_tree", "TREE"),
        ("patio", "switch.patio_lights", "PATIO"),
    ]),
    ("study", "STUDY", [
        ("study_main", "light.study_main_light", "MAIN"),
        ("study_lamp", "light.study_lamp", "LAMP"),
        ("block_lamp", "switch.block_lamp", "BLOCK"),
    ]),
]
DIMMABLE = {"lounge_corner", "extension_1", "extension_2", "extension_3", "study_main", "study_lamp"}
COLOR_TEMP = {"study_main"}

ALL_ITEMS = [item for _, _, items in ROOMS for item in items]
ROOM_OF = {i[0]: (key, label) for key, label, items in ROOMS for i in items}
ALL_ENTITIES = ", ".join(e for _, e, _ in ALL_ITEMS)

# ---- Geometry (320x240 landscape) ----
SW = 84          # sidebar width
BH = 26          # header bar height
CX = 100         # content area left
CY = 44          # content area top
PILL_W, PILL_H = 104, 44
PILL_COLS = [CX, CX + PILL_W + 8]
PILL_ROWS = [CY, CY + 52, CY + 104]
ROOM_Y0, ROOM_H, ROOM_GAP = 74, 37, 4

out = []
w = out.append


def obj(x, y, width, height, colour, radius=0, ident=None):
    id_line = f"\n          id: {ident}" if ident else ""
    return f"""
      - obj:{id_line}
          x: {x}
          y: {y}
          width: {width}
          height: {height}
          radius: {radius}
          bg_color: {colour}
          bg_opa: COVER
          border_width: 0
          pad_all: 0
          scrollable: false
          clickable: false
"""


# =====================================================================
w("""# LCARS-inspired lighting deck for ESP32-2432S028 (2.8" CYD, ILI9341)
# Uses ESPHome's native mipi_spi display, xpt2046 touchscreen and LVGL.
# Needs examples/secrets.yaml with: wifi_ssid, wifi_password, ota_password, api_key, deck_title
#
# In Home Assistant, enable "Allow the device to perform Home Assistant actions"
# on this device's ESPHome integration options, or the buttons won't do anything.

substitutions:
  # Set to true when the unit is mounted the other way up. Flips the picture
  # and the touch mapping together; re-upload after changing it.
  upside_down: UPSIDE_DOWN_VALUE

esphome:
  name: ha-deck-cyd-28
  friendly_name: HA_Deck_CYD_28

esp32:
  board: esp32dev
  framework:
    type: arduino

logger:

api:
  encryption:
    key: !secret api_key

wifi:
  ssid: !secret wifi_ssid
  password: !secret wifi_password

ota:
  - platform: esphome
    id: my_ota
    password: !secret ota_password

spi:
  - id: tft_spi
    clk_pin: GPIO14
    mosi_pin: GPIO13
    miso_pin: GPIO12
  - id: touch_spi
    clk_pin: GPIO25
    mosi_pin: GPIO32
    miso_pin: GPIO39

display:
  - platform: mipi_spi
    id: tft
    model: ESP32-2432S028
    spi_id: tft_spi
    # Landscape. Normal mounting = MV|MX|MY; upside_down clears both mirrors.
    dimensions:
      width: 320
      height: 240
    transform:
      swap_xy: true
      mirror_x: ${ not upside_down }
      mirror_y: ${ not upside_down }

touchscreen:
  - platform: xpt2046
    id: touch
    spi_id: touch_spi
    cs_pin: GPIO33
    interrupt_pin: GPIO36
    display: tft
    # Measured on this board: screen X follows the chip's Y axis and screen Y its
    # X axis, both reversed. Corners read TL(3592,3533) TR(3619,275)
    # BL(586,3659) BR(483,313). Ranges below apply after swap_xy.
    calibration:
      x_min: 220
      x_max: 3850
      y_min: 310
      y_max: 3773
    transform:
      swap_xy: true
      mirror_x: ${ not upside_down }
      mirror_y: ${ not upside_down }
    on_touch:
      - light.turn_on:
          id: backlight
          brightness: 100%

output:
  - platform: ledc
    pin: GPIO21
    id: backlight_pwm

light:
  - platform: monochromatic
    output: backlight_pwm
    name: "Display Backlight"
    id: backlight
    restore_mode: ALWAYS_ON

font:
  - file: "gfonts://Antonio@700"
    id: lcars_title
    size: 26
    glyphs: " ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789:/%-.'"
  - file: "gfonts://Antonio@700"
    id: lcars_label
    size: 20
    glyphs: " ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789:/%-.'"
  - file: "gfonts://Antonio@700"
    id: lcars_small
    size: 15
    glyphs: " ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789:/%-."
  - file: "gfonts://Antonio@700"
    id: lcars_room
    size: 17
    glyphs: " ABCDEFGHIJKLMNOPQRSTUVWXYZ"
  - file: "gfonts://Antonio@700"
    id: lcars_tiny
    size: 12
    glyphs: "0123456789/"
  - file: "gfonts://Antonio@700"
    id: lcars_clock
    size: 64
    glyphs: "0123456789:"

time:
  - platform: sntp
    id: sntp_time
    timezone: Europe/London
    on_time:
      - seconds: /1
        then:
          - if:
              condition:
                lambda: return id(sntp_time).now().is_valid();
              then:
                - lvgl.label.update:
                    id: clock_label
                    text: !lambda return id(sntp_time).now().strftime("%H:%M:%S");
                - lvgl.label.update:
                    id: date_label
                    text: !lambda return id(sntp_time).now().strftime("%A %d %B");

""")

# ---- Home Assistant sensors ----
w("# Brightness / colour temperature of dimmable lights, for the sliders\nsensor:\n")
for ident, entity, label in ALL_ITEMS:
    if ident not in DIMMABLE:
        continue
    w(f"""  - platform: homeassistant
    id: {ident}_brightness
    entity_id: {entity}
    attribute: brightness
    on_value:
      - lvgl.slider.update:
          id: {ident}_bright_slider
          value: !lambda |-
            return std::isnan(x) ? 0 : (int) lroundf(x / 2.55f);
""")
    if ident in COLOR_TEMP:
        w(f"""  - platform: homeassistant
    id: {ident}_kelvin
    entity_id: {entity}
    attribute: color_temp_kelvin
    on_value:
      - lvgl.slider.update:
          id: {ident}_warm_slider
          value: !lambda |-
            if (std::isnan(x)) return 0;
            float kmin = std::isnan(id({ident}_kmin).state) ? 2000.0f : id({ident}_kmin).state;
            float kmax = std::isnan(id({ident}_kmax).state) ? 6500.0f : id({ident}_kmax).state;
            if (kmax <= kmin) return 0;
            return (int) lroundf((kmax - x) / (kmax - kmin) * 100.0f);
  - platform: homeassistant
    id: {ident}_kmin
    entity_id: {entity}
    attribute: min_color_temp_kelvin
  - platform: homeassistant
    id: {ident}_kmax
    entity_id: {entity}
    attribute: max_color_temp_kelvin
""")

w("\n# On/off state of each light: lights up its pill and feeds the room counts\ntext_sensor:\n")
for ident, entity, label in ALL_ITEMS:
    w(f"""  - platform: homeassistant
    id: {ident}_state
    entity_id: {entity}
    on_value:
      - lvgl.widget.update:
          id: {ident}_pill
          state:
            checked: !lambda return x == "on";
""")
    if ident in DIMMABLE:
        w(f"""      - lvgl.widget.update:
          id: {ident}_dim_pill
          state:
            checked: !lambda return x == "on";
      - if:
          condition:
            lambda: return x != "on";
          then:
            - lvgl.slider.update:
                id: {ident}_bright_slider
                value: 0
""")
    w("""      - script.execute: update_counts
""")

# ---- Room counts script ----
w("""
script:
  - id: update_counts
    then:
""")
for key, label, items in ROOMS:
    checks = " + ".join(f'(id({i[0]}_state).state == "on")' for i in items)
    w(f"""      - lvgl.label.update:
          id: {key}_count
          text: !lambda |-
            int on = {checks};
            return std::to_string(on) + "/{len(items)}";
""")
all_checks = " + ".join(f'(id({i[0]}_state).state == "on")' for i in ALL_ITEMS)
w(f"""      - lvgl.label.update:
          id: home_status
          text: !lambda |-
            int on = {all_checks};
            if (on == 0) return std::string("ALL LIGHTS OFF");
            return std::to_string(on) + (on == 1 ? " LIGHT ON" : " LIGHTS ON");
""")


def select_room_actions(selected, indent=12):
    pad = " " * indent
    acts = ""
    for key, _, _ in ROOMS:
        acts += (f"\n{pad}- lvgl.widget.update:"
                 f"\n{pad}    id: {key}_room_btn"
                 f"\n{pad}    state:"
                 f"\n{pad}      checked: {'true' if key == selected else 'false'}")
    return acts


# ---- LVGL ----
w(f"""
lvgl:
  displays: [tft]
  touchscreens: [touch]
  buffer_size: 25%
  default_font: lcars_label
  bg_color: {BLACK}
  text_color: {PEACH}
  theme:
    button:
      radius: 0
      border_width: 0
      shadow_width: 0
      outline_width: 0
      bg_color: {OFF}
      text_color: {BLACK}
      pad_all: 6
      checked:
        bg_color: {ORANGE}
      pressed:
        bg_color: 0xFFFFFF
  on_idle:
    timeout: 60s
    then:
      - light.turn_on:
          id: backlight
          brightness: 30%
      - lvgl.page.show: home_page{select_room_actions(None, indent=6)}

  # Frame and room sidebar: drawn above every page
  top_layer:
    widgets:""")
# Top-left elbow: block with only its top-left corner rounded, joined to the header bar
w(obj(0, 0, SW, 70, ORANGE, radius=30))
w(obj(0, 30, SW, 40, ORANGE))
w(obj(SW // 2, 0, SW - SW // 2, 30, ORANGE))
w(obj(SW, 0, 70, BH, ORANGE))               # header bar
w(obj(SW, BH, 10, 10, ORANGE))              # inner fillet: orange square...
w(obj(SW, BH, 20, 20, BLACK, radius=10))    # ...with a black circle cut out of it
# Title, right-aligned at the end of the header bar
w(f"""
      - label:
          x: {SW + 76}
          y: -4
          width: {320 - SW - 76 - 4}
          text: !secret deck_title
          text_font: lcars_title
          text_color: {ORANGE}
          text_align: RIGHT
      # Elbow doubles as the HOME button
      - button:
          x: 0
          y: 0
          width: {SW}
          height: 70
          bg_opa: TRANSP
          pressed:
            bg_opa: COVER
            bg_color: 0xFFFFFF
          widgets:
            - label:
                text: "HOME"
                text_font: lcars_small
                text_color: {BLACK}
                align: BOTTOM_RIGHT
          on_click:
            - lvgl.page.show: home_page{select_room_actions(None)}
""")
for n, (key, label, items) in enumerate(ROOMS):
    y = ROOM_Y0 + n * (ROOM_H + ROOM_GAP)
    w(f"""
      - button:
          id: {key}_room_btn
          x: 0
          y: {y}
          width: {SW}
          height: {ROOM_H}
          bg_color: {ROOM_COLOURS[n]}
          pad_all: 4
          widgets:
            - label:
                id: {key}_count
                text: "0/{len(items)}"
                text_font: lcars_tiny
                align: TOP_LEFT
            - label:
                text: "{label}"
                text_font: lcars_room
                align: BOTTOM_RIGHT
          on_click:
            - lvgl.page.show: {key}_page{select_room_actions(key)}
""")

w("""
  pages:
""")

# ---- Home page ----
w(f"""    - id: home_page
      widgets:
        - label:
            id: clock_label
            x: {CX}
            y: {CY - 4}
            text: "--:--:--"
            text_font: lcars_clock
            text_color: {ORANGE}
        - label:
            id: date_label
            x: {CX}
            y: {CY + 70}
            text: ""
            text_color: {LILAC}
        - label:
            id: home_status
            x: {CX}
            y: {CY + 100}
            text: ""
            text_color: {PEACH}
        - button:
            x: {CX}
            y: {CY + 140}
            width: {2 * PILL_W + 8}
            height: {PILL_H + 8}
            radius: 26
            bg_color: {RED}
            widgets:
              - label:
                  text: "ALL OFF"
                  text_font: lcars_title
                  align: RIGHT_MID
            on_click:
              - homeassistant.action:
                  action: homeassistant.turn_off
                  data:
                    entity_id: "{ALL_ENTITIES}"
""")


def pill(ident, entity, label, x, y, width=PILL_W, height=PILL_H, pill_id=None, long_press=True):
    lp = ""
    if long_press and ident in DIMMABLE:
        room_key = ROOM_OF[ident][0]
        lp = f"""
            on_long_press:
              - lvgl.page.show: dim_{ident}_page"""
    return f"""
        - button:
            id: {pill_id or ident + '_pill'}
            x: {x}
            y: {y}
            width: {width}
            height: {height}
            radius: {height // 2}
            widgets:
              - label:
                  text: "{label}"
                  align: LEFT_MID
                  x: 10
            on_short_click:
              - homeassistant.action:
                  action: homeassistant.toggle
                  data:
                    entity_id: {entity}{lp}
"""


# ---- Room pages ----
for key, label, items in ROOMS:
    w(f"""    - id: {key}_page
      widgets:
""")
    for i, (ident, entity, plabel) in enumerate(items):
        w(pill(ident, entity, plabel, PILL_COLS[i % 2], PILL_ROWS[i // 2]))
    room_entities = ", ".join(e for _, e, _ in items)
    # Room-off pill sits in the bottom-right slot
    w(f"""
        - button:
            x: {PILL_COLS[1]}
            y: {PILL_ROWS[2] + 52 if len(items) > 4 else PILL_ROWS[2]}
            width: {PILL_W}
            height: {PILL_H if len(items) <= 4 else 36}
            radius: 22
            bg_color: {RED}
            widgets:
              - label:
                  text: "ROOM OFF"
                  align: LEFT_MID
                  x: 10
            on_click:
              - homeassistant.action:
                  action: homeassistant.turn_off
                  data:
                    entity_id: "{room_entities}"
""")


# ---- Dimmer pages ----
def slider(ident, kind, y):
    sid = f"{ident}_{kind}_slider"
    entity = next(e for i, e, _ in ALL_ITEMS if i == ident)
    if kind == "bright":
        action = f"""
            on_release:
              - if:
                  condition:
                    lambda: return x < 1;
                  then:
                    - homeassistant.action:
                        action: light.turn_off
                        data:
                          entity_id: {entity}
                  else:
                    - homeassistant.action:
                        action: light.turn_on
                        data:
                          entity_id: {entity}
                          brightness_pct: !lambda return std::to_string((int) x);"""
    else:
        action = f"""
            on_release:
              - homeassistant.action:
                  action: light.turn_on
                  data:
                    entity_id: {entity}
                    color_temp_kelvin: !lambda |-
                      float kmin = std::isnan(id({ident}_kmin).state) ? 2000.0f : id({ident}_kmin).state;
                      float kmax = std::isnan(id({ident}_kmax).state) ? 6500.0f : id({ident}_kmax).state;
                      return std::to_string((int) lroundf(kmax - (x / 100.0f) * (kmax - kmin)));"""
    return f"""
        - slider:
            id: {sid}
            x: {CX}
            y: {y}
            width: {2 * PILL_W + 8}
            height: 26
            min_value: 0
            max_value: 100
            value: 0
            radius: 0
            bg_color: {SLIDER_BG}
            bg_opa: COVER
            indicator:
              radius: 0
              bg_color: {ORANGE if kind == 'bright' else PEACH}
            knob:
              radius: 0
              bg_color: 0xFFFFFF
              pad_all: 0
              width: 6{action}
"""


for ident, entity, plabel in ALL_ITEMS:
    if ident not in DIMMABLE:
        continue
    room_key, room_label = ROOM_OF[ident]
    ct = ident in COLOR_TEMP
    w(f"""    - id: dim_{ident}_page
      widgets:
        - label:
            x: {CX}
            y: {CY - 6}
            text: "{room_label} {plabel}"
            text_font: lcars_title
            text_color: {ORANGE}
        - label:
            x: {CX}
            y: {CY + 30}
            text: "BRIGHTNESS"
            text_font: lcars_small
            text_color: {LILAC}
""")
    w(slider(ident, "bright", CY + 50))
    if ct:
        w(f"""
        - label:
            x: {CX}
            y: {CY + 86}
            text: "WARMTH"
            text_font: lcars_small
            text_color: {LILAC}
""")
        w(slider(ident, "warm", CY + 106))
    w(pill(ident, entity, "ON / OFF", CX, CY + 148, width=PILL_W, pill_id=f"{ident}_dim_pill",
           long_press=False))
    w(f"""
        - button:
            x: {PILL_COLS[1]}
            y: {CY + 148}
            width: {PILL_W}
            height: {PILL_H}
            radius: 22
            bg_color: {LILAC}
            widgets:
              - label:
                  text: "BACK"
                  align: LEFT_MID
                  x: 10
            on_click:
              - lvgl.page.show: {room_key}_page
""")

text = "".join(out).replace("UPSIDE_DOWN_VALUE", "true" if UPSIDE_DOWN else "false")
with open(sys.argv[1], "w", encoding="utf-8") as f:
    f.write(text)
