# Home Assistant Deck CYD Component

This project is inspired by the CYD Screen (2 USB Version) support component for [HA_Deck](https://github.com/strange-v/ha_deck) by [strange_v](https://github.com/strange-v). It has been updated to be installed on ESP32-2432S024R or ESP32-2432S028.

To launch the application on `ESP32-2432S024R`, use the command:

```bash
esphome run examples/ha_deck_cyd-24.yaml
```

For `ESP32-2432S028`, use the command:

```bash
esphome run examples/ha_deck_cyd-28.yaml
```

### Fork notes (ESPHome 2026.x)

- **Secrets:** copy `examples/secrets.example.yaml` to `examples/secrets.yaml` and fill in your Wi-Fi, OTA password, API encryption key and home-screen title. `secrets.yaml` is git-ignored.
- **Home Assistant:** after adopting the device, enable *"Allow the device to perform Home Assistant actions"* in the ESPHome integration options, or the buttons won't control anything.
- **Builds on current ESPHome:** ESPHome now compiles Arduino projects through ESP-IDF. The device components re-enable the ESP-IDF parts LovyanGFX needs (`esp_lcd` etc.), pass the LVGL flags with `add_build_flag`, and set `LV_KCONFIG_IGNORE` so LVGL uses `lv_conf.h`. Without that, LVGL's tick stays at 0 and touch input is never read.
- **2.8" example:** `ha_deck_cyd-28.yaml` is a rooms-based lighting layout. The home screen shows lights-on counts per room and an *All off* button; each room screen has on/off tiles. Long-press a dimmable light's tile to open a brightness slider (plus a warmth slider for colour-temperature bulbs).

The code has been completely rewritten to display a view and provide control of connected objects on my Home Assistant server (e.g., light control, temperature display, etc.).

### Description

This project provides a touchscreen interface for your Home Assistant installation using an ESP32-based CYD display.  
Currently, the interface is organized into 5 different pages:

- **Power Monitoring:** Displays the real-time power consumption (Watts) of all monitored equipment available in Home Assistant.
- **Lights Control:** Allows activation/deactivation of lights in the children's rooms.
- **Heating Control:** Allows activation/deactivation of heating in the children's rooms and in the washroom.
- **Garden Control:** Allows activation/deactivation of the garden watering system and the swimming pool pump.
- **Temperature Monitoring:** Displays the temperature values for each room in the house.

All these data points are sourced from Home Assistant and can be monitored and controlled directly from the ESP32 Home Deck.

### Hardware reference:
[ESP32-2432S028 aka CYD (Cheap Yellow Display) or ESP32-2432S024R ](https://ali.ski/vNTYds)

---

## Result of Development

Below are some screenshots and animations of the current interface:

**Home Screen:**  
![](/images/HomeScreen.jpeg)

**Animation Result:**  
![](/images/animated-deck.gif)

**Temperature Screen:**  
![](/images/House-temperature.jpg)

---

## Legal Notice

This project is provided as-is, without any warranty or guarantee of fitness for a particular purpose.  
All trademarks, product names, and company names or logos cited herein are the property of their respective owners.  
This project is not affiliated with or endorsed by Home Assistant, Espressif, or any hardware manufacturer.  
Use at your own risk.
