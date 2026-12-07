# Desk CO₂ monitor (ESP32-S3)

A desk gadget built around an ESP32-S3 board with a 3.5" touchscreen. It measures CO₂, temperature, humidity and room light, shows them next to a GIF and the weather forecast, and logs every reading to its SD card.
A Python program on the PC sets the monitor's brightness from the room light, sends game FPS to the board, and backs up the logs. Those logs are the data set for the analysis.

![The screen design in all themes (normal and game layouts)](docs/images/themes_1.png)

More themes are in [docs/images/themes_2.png](docs/images/themes_2.png).

## Repository map

| Path | What it is |
|---|---|
| `desk_display/` | Firmware (Arduino sketch). `fonts.h` and `icons.h` are generated files, committed as they are |
| `bringup/` | First hardware test: PSRAM/flash size, I²C scan, sensor readings over serial |
| `tools/auto_brightness.py` | PC program: monitor brightness from lux, game stats to the board, log backup |
| `tools/weekly_report.py` | Weekly analysis report (HTML) from the logs |
| `tools/desklink/` | Source of the small Windows launcher that runs `auto_brightness.py` in the background |
| `tools/install_linux.sh` | Linux setup for the PC program (permissions, venv, systemd user service) |
| `tools/prepare_media.py`, `tools/sd_upload.py` | GIF preparation for the screen; file upload to the SD card over serial |
| `tools/logs/` | The data: `board/` CSV logs, `reports/` weekly reports, `README.md` data dictionary |
| `sd_card/config.example.txt` | Settings template (WiFi, forecast spot, time zone, location) |
| `docs/` | Hardware notes and pictures |
| `FLASHING.md` | Step-by-step build, flash and SD card setup |

## Hardware

- ESP32-S3 3.5" display board (LCDWIKI / Heemol, same design as the Freenove FNK0104N): ESP32-S3R8 with 8 MB PSRAM, 16 MB flash, 320×480 ST77922 display, FT6336 touch, microSD.
- Sensirion SCD30 (CO₂, temperature, humidity), I²C address 0x61.
- BH1750 light sensor, I²C address 0x23.
- Wiring: both sensors on the board's I²C connector, SDA IO38, SCL IO39, 3.3 V and GND. The bus runs at 50 kHz because the SCD30 uses clock stretching.

Details: [docs/hardware.md](docs/hardware.md).

## Build and run

**Firmware:** Arduino IDE or arduino-cli, board "ESP32S3 Dev Module" with OPI PSRAM and 16 MB flash. Libraries: Freenove's TFT_eSPI and TJpg_Decoder, AnimatedGIF, Sensirion I2C SCD30, BH1750 and ArduinoJson. All steps are in [FLASHING.md](FLASHING.md). Copy `sd_card/config.example.txt` to the SD card as `config.txt` and fill it in.

**PC program:**

```
pip install -r requirements.txt
python tools/auto_brightness.py COM18      # the board's serial port
```

It works on Windows and Linux (`bash tools/install_linux.sh` sets it up as a service). Close it before flashing, because it holds the serial port.

**Weekly report:**

```
python tools/weekly_report.py last          # or: this, or a date YYYY-MM-DD
```

## The data

- The board writes one row per SCD30 measurement (every 30 s) to a daily CSV on its SD card: time, CO₂ (ppm), temperature (°C), relative humidity (%), illuminance (lux) and whether a game is running.
- It also keeps `events.csv` (boots, sensor recalibrations), `play_sessions.csv` (one row per game session) and `airings.csv` (one row per window opening that it detects from the CO₂ curve).
- `auto_brightness.py` copies the logs to `tools/logs/board/` at start and every 12 h.
- Data available: 17 Oct 2026 onwards, about 2,580 readings per full day.
- Columns, units and caveats: [tools/logs/README.md](tools/logs/README.md).

## Analysis

`tools/weekly_report.py` (pandas) builds a self-contained HTML page for one week (Monday to Sunday). It contains:

- stat tiles
- a day-by-hour CO₂ heatmap
- the week's CO₂, temperature and humidity curves
- nights
- airings and play sessions
- a daily table

Play sessions less than 3 min apart are merged. Gaps over 2 min (board off) don't count as measured time. Two example reports are in `tools/logs/reports/`.

## Progress

| Date (2026) | Step |
|---|---|
| 8 Oct | Hardware bring-up: PSRAM, flash, I²C scan, SCD30 and BH1750 readings |
| 9 Oct | Display bring-up with Freenove's ST77922 setup |
| 17 Oct | Themed dashboard; data logging to the SD card starts |
| 18 Oct | Window airing detection from the CO₂ curve |
| 22 Oct | Weekly report; game session report card |
| 31 Oct | Linux port of the PC program |

**Next steps:**

- Estimate the room's air volume and leak rate from the overnight CO₂ rise.
- Calculate the air-change rate of each airing from the CO₂ decay.
- A morning card with last night's CO₂ peak.
- A bedtime CO₂ forecast.
- Firmware updates over WiFi.

**Known data issues:**

- Some game sessions are split into pieces; the report merges them.
- Airing end times before 22 Oct 19:30 are wrong because of a fixed bug; their start times are correct.

## Credits

- Display driver and touch: Freenove ESP32-S3 Display examples and libraries (FNK0104N: TFT_eSPI fork with the ST77922 driver, TJpg_Decoder).
- Libraries: AnimatedGIF (Larry Bank), Sensirion I2C SCD30, BH1750 (Christopher Laws), ArduinoJson (Benoit Blanchon). PC side: pyserial, monitorcontrol, hidapi, pandas, numpy, Pillow.
- Data sources:
  - Weather forecast from Windguru, through the request its own website uses (not an official API).
  - Game FPS from RivaTuner Statistics Server.
- Fonts in `fonts.h`: Jost, Barlow Condensed, Libre Baskerville, Share Tech Mono, Orbitron, Nunito, Manrope, VT323 and Inter (Google Fonts, SIL Open Font License).

## AI assistance

The firmware and the PC tools were developed with the help of Claude (Anthropic), an AI assistant, which wrote most of the code. I specified what the device should do, made the design decisions, tested everything on the hardware and directed the changes.
