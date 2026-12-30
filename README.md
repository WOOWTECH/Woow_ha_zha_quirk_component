<p align="center">
  <img src="https://brands.home-assistant.io/_/zha/icon.png" alt="ZHA" width="120" />
</p>

<h1 align="center">WOOW ZHA Quirks</h1>

<p align="center">
  <strong>Centralized custom ZHA quirks package for Tuya & Simon Zigbee devices with full HA entity support</strong>
</p>

<p align="center">
  <a href="#supported-devices">Supported Devices</a> &bull;
  <a href="#dp-map-reference">DP Map Reference</a> &bull;
  <a href="#architecture">Architecture</a> &bull;
  <a href="#installation">Installation</a> &bull;
  <a href="#configuration">Configuration</a> &bull;
  <a href="#project-structure">Project Structure</a> &bull;
  <a href="#development">Development</a> &bull;
  <a href="#license">License</a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Home%20Assistant-2026.3+-blue?logo=homeassistant" alt="Home Assistant 2026.3+" />
  <img src="https://img.shields.io/badge/Python-3.12+-yellow?logo=python" alt="Python 3.12+" />
  <img src="https://img.shields.io/badge/HACS-Compatible-green?logo=homeassistantcommunitystore" alt="HACS Compatible" />
  <img src="https://img.shields.io/badge/License-MIT-red" alt="MIT License" />
  <img src="https://img.shields.io/badge/Quirks-37%20files-blue" alt="37 Quirk Files" />
  <img src="https://img.shields.io/badge/Devices-48%20signatures-brightgreen" alt="48 Device Signatures" />
</p>

<p align="center">
  <a href="https://my.home-assistant.io/redirect/hacs_repository/?owner=WOOWTECH&repository=Woow_ha_zha_quirk_component&category=integration">
    <img src="https://my.home-assistant.io/badges/hacs_repository.svg" alt="Open your Home Assistant instance and open a repository inside the Home Assistant Community Store." />
  </a>
</p>

---

## Supported Devices

> The **Quirk File** column shows the file under `quirks/`, named `{model}_{type}_{manuf-suffix}.py`
> (Simon-brand devices use a `simon_{model/series}_{type}.py` variant). One file may register several
> `(manufacturer, model)` signatures. 37 files register 48 signatures in total.

| # | Device | Model | Manufacturer ID | Quirk File | HA Platform | Key Features |
|---|--------|-------|-----------------|------------|-------------|--------------|
| 1 | Simon i7 S2100-1001 | 1-Gang Smart Switch | `_TZ2000_sayvzx8wgxqoxfuj` | `simon_i7_s2100.py` | `switch` | Indicator LED mode |
| 2 | Simon i7 S2100-1002 | 2-Gang Smart Switch | `_TZ2000_vvxwtxzf96vvarzj` | `simon_i7_s2100.py` | `switch` | Indicator LED + All On/Off virtual endpoint |
| 3 | Simon i7 S2100-1003 | 3-Gang Smart Switch | `_TZ2000_bi57zocaqionffns` | `simon_i7_s2100.py` | `switch` | Indicator LED + All On/Off virtual endpoint |
| 4 | Simon i7 S2100-1004 | 4-Gang Smart Switch | `_TZ2000_o1yvtxphiwt5cwif` | `simon_i7_s2100.py` | `switch` | Indicator LED + All On/Off virtual endpoint |
| 5 | Tuya TS0001 | 1-Gang Switch Module | `_TZ3000_tqlv4ug4` (also `_TZ3000_tuucc0f5`, `_TZ3000_voy7mbpw`, `_TZ3000_6m2xazd1` = 新版零火智能開關-1開) | `ts0001_switch_TZ3000_tqlv4ug4.py` | `switch` | Light-to-switch fix, external switch type, power-on state, indicator mode, firmware suppressed |
| 6 | Tuya TS0002 | 2-Gang Switch Module | `_TZ3000_denobasq` (also `_TZ3000_vnzfigh4` = 新版零火智能開關-2開, `_TZ3000_zbzxnuaq`) | `ts0002_switch_TZ3000_denobasq.py` | `switch` | Light-to-switch fix (ON_OFF_SWITCH), **Tuya Spell sent as one unsplit request** so the two gangs stay independent — without it one command switches both relays ([see below](#gangs-switching-together-press-reconfigure-once)), global power-on state, indicator mode, firmware suppressed |
| 7 | Tuya TS0601 Roller Shade | Roller Shade Motor | `_TZE284_qxjkdfyt` | `ts0601_cover_TZE284_qxjkdfyt.py` | `cover` | Motor direction, limit switches, motor mode |
| 8 | Tuya TS0601 Ceiling Fan | Ceiling Fan + Light | `_TZE200_hmgktzj2` | `ts0601_fan_TZE200_hmgktzj2.py` | `fan` + `light` + `select` | 6-speed fan, 3 presets, direction control, 3-level color temp |
| 9 | Gledopto GL-SPI-206P | SPI LED Controller | `_TZE284_gt5al3bl` | `ts0601_light_TZE284_gt5al3bl.py` | `light` | RGBCW color, **44 scenes as light effects** (full app library), pixel count, chip type config |
| 10 | Zemismart 4-Gang Screen Switch | 4-Gang Touch Switch | `_TZE204_wwaeqnrf` | `ts0601_switch_TZE204_wwaeqnrf.py` | `switch` | Screen label auto-sync, countdown timer, child lock, LED colors |
| 11 | Tuya Curtain Track | Curtain Track Motor | `_TZE200_nogaemzt` | `tuya_cover_nogaemzt.py` | `cover` | Motor direction, limit switches, motor mode |
| 12 | Simon SM0502 | 2-Gang Dimmer Switch | `_TZ2000_qc1ntn3c` | `simon_sm0502_dimmer.py` | `light` + `number` | Min/max brightness split, All On/Off virtual endpoint, indicator LED |
| 13 | Tuya TS0502B | CCT Dimmable Light | `_TZ3000_yeygk4hw` | `ts0502b_cct_TZ3000_yeygk4hw.py` | `light` | Kelvin↔mireds auto-conversion, CCT-only mode fix (2500-6500K) |
| 14 | Simon SM0301 | 1-CH Curtain Controller | `_TYZB01_koulgwmy` | `simon_sm0301_curtain.py` | `cover` + `number` | Phantom EP2-4 removal, binary_sensor suppression, OnOff→Level open/close redirect, **time-based positioning** (accurate intermediate positions; native level positioning is nonlinear), no "device did not respond", Travel Time in seconds (1-180 s) |
| 15 | Tuya 3-Gang Screen Switch | 3-Gang Touch Switch | `_TZE204_k7v0eqke` | `ts0601_switch_TZE204_k7v0eqke.py` | `switch` | Screen label auto-sync, countdown timer, child lock, LED colors |
| 16 | Simon 10-66E8025 | TS0726 8-Gang Scene+Switch Panel | `_TZ3210_5nd2aydx` | `ts0726_scene_switch_TZ3210_5nd2aydx.py` | `switch` + `select` | 8 switches mapped EP1-8 = physical switches 1-8 (phantom EP9 removed), all gangs force-set to regular-relay (Switch) mode on startup — scene mode disabled, mode selects removed (0xE001 0xD020), indicator LED mode (Close / Off white On orange / Off orange On white — each option is an *off-colour/on-colour pair*, same wording as the 66E8015 dimmer), dead StartUpOnOff selects suppressed, firmware entities collapsed to 1 |
| 17 | Simon i7 17-70E857TY | TS1002 0-10V Smart Dimming Remote Switch (2-gang) | `_TZ3210_qe3d5gga` | `simon_i7_70e857ty_dimmer.py` | `binary_sensor` + `sensor` + `select` | 2 gang On/Off **binary_sensors** (Gang 1 / Gang 2) that **mirror** the physical wall-switch state — device is a remote whose server OnOff rejects on/off (`UNSUP_CLUSTER_COMMAND`), so the control-less default switches are suppressed and replaced with read-only binary_sensors; 2 per-gang Brightness **sensors** (%) fed by the slide-dim `current_level`, which reports on push; 2 per-gang Min Brightness **numbers** (%, 5-50) that set the floor of the slide travel via Tuya DP 103/104 (`send_data` 0x04, mirrored read-only on `min_level`); single device-global Status Light indicator mode (Close / Switch Status / Switch Position), Identify button + duplicate firmware/OTA entities removed, dead StartUpOnOff selects suppressed |
| 18 | Simon 4-58E8017 | TS0034 Rotary CCT Knob (controller) | `_TZ3000_ocqo8iwd` | `simon_58e8017_knob.py` | `zha_event` + `binary_sensor` + `sensor` ×2 | Rotary knob remote — press → OnOff `on`/`off`, rotate → LevelControl `step` (up/down), colour-mode rotate → **Tuya `0xE0`** decoded to a clean `tuya_set_color_temp` event (cluster 768, `temp_value` 0-1000). Also exposes 3 read-only **entities** reflecting its actions: On/Off `binary_sensor`, Colour Temperature `sensor` (0–100%), Brightness `sensor` (0–100%, approx). Stock Identify button + firmware/OTA `update` entity suppressed. **Needs a group bind** (knob multicasts to group `0x2760`; ZHA's unicast bind-to-coordinator is ignored by the Tuya firmware) — **the component now creates this automatically** on (re-)pair, plus a `woow_zha_quirks.rebind_knob` service to force it (see `knob_rebind.py`) |
| 19 | Simon 2-58E8002 | 2-Gang Smart Switch | `_TZ2000_euqqstyrbiynph3m` | `simon_58e8002_switch.py` | `switch` + `select` | 2 native OnOff gangs; `TuyaZBOnOffAttributeCluster` surfaces the indicator LED mode (Close / Switch Status / Switch Position); dead StartUpOnOff + firmware/OTA entities suppressed |
| 20 | Simon 3-70E8304 (S2100-1004 variant) | 4-Gang Smart Switch | `_TZ2000_kgwm3i4o4klbuaks` | `simon_i7_s2100.py` | `switch` | Second 4-gang variant registered by the Simon i7 builder; Indicator LED + All On/Off virtual endpoint |
| 21 | Simon 6-66E8003 | 3-Gang Smart Switch | `_TZ3210_z9wuslixqsbfizut` | `ts0003_switch_TZ3210_z9wuslixqsbfizut.py` | `switch` + `select` | 3 native OnOff gangs; phantom EP4-9 removed; indicator LED mode select; StartUpOnOff + firmware/OTA suppressed |
| 22 | Simon 7-58E8021 | TS0034 6-Gang Scene Panel (as plain switches) | `_TZ3000_hebcnahz` | `simon_58e8021_switch.py` | `switch` + `select` | 6 gangs as plain switches; `ScenePressOnOffCluster` catches the physical-press `0xFB` command and toggles the server OnOff so state follows; indicator LED select; StartUpOnOff + firmware/OTA suppressed; per-button scene `zha_event` intentionally out of scope |
| 23 | Simon 8-58E7101 | SM0308C Fan-Coil Thermostat | `_TZ2000_cykrrj2x` | `sm0308c_climate_TZ2000_cykrrj2x.py` | `switch` + `number` + `select` ×3 + `sensor` | Standard-ZCL fan-coil thermostat; `SM0308CThermostat` adds a custom `sleep_mode` (0x9002); `system_mode` uses device-custom enum 0/1/2 (cool/heat/fan); ZHA's own `climate` entity hidden and replaced by the wrapping HA-core `climate` from `climate.py` |
| 24 | Simon 9-241E8008TY | TS0726 4-Gang Scene Panel (as plain switches) | `_TZ3002_v0xabl0o` | `ts0726_scene_switch_TZ3002_v0xabl0o.py` | `switch` + `select` | 4 gangs forced to Switch mode on startup (`gang_mode`=0 on 0xE001/0xD020) so the indicator LED works; press → OnOff report (no scene pulse); StartUpOnOff ×4 + firmware ×4 suppressed |
| 25 | Simon 11-241E8003TY | TS0003 3-Gang Switch | `_TZ3002_wt4t1anwyef42zv4` | `ts0003_switch_TZ3002_wt4t1anwyef42zv4.py` | `switch` + `select` | device_type override 0x0100→0x0004 (Light→Switch) + drops the redundant "Opening" binary_sensor; indicator LED select; StartUpOnOff + firmware/OTA suppressed |
| 26 | Tuya 12-70E8306 | TS0022 2-Gang Scene Switch | `_TZ3000_klkkwshz` | `ts0022_scene_switch_TZ3000_klkkwshz.py` | `switch` + `select` | 2 native OnOff gangs; `ScenePressOnOffCluster` catches the physical-press `0xFB` and toggles state; `TuyaZBOnOffAttributeCluster` surfaces the indicator LED select; dead StartUpOnOff suppressed |
| 27 | Simon 14-66E7109TY | SM0308F HVAC/AC Panel | `_TZC200_qbuzgrdocufrqgdu` | `sm0308f_climate_TZC200_qbuzgrdocufrqgdu.py` | `switch` + `number` + `select` ×3 + `binary_sensor` + `sensor` ×5 | Hybrid ZCL + Tuya-DP AC panel — standard OnOff/Fan writes are ACK-then-ignored, so power/fan/mode/scenario go via DP130/115/116/152; `SM0308FMCUCluster` flips the mis-directed DP report direction bit; also ships a wrapping `climate` entity via `climate.py` |
| 28 | Simon 15-66E8015 | TS110D 1-Gang Dimmer | `_TZ3210_1znecg8a` | `ts110d_dimmer_TZ3210_1znecg8a.py` | `light` + `number` ×2 + `select` | Simon M7 single-gang dimmer; `TS110DLevelControl` mirrors the Tuya 0xF000 report to standard `current_level` (same 0-254 domain, no rescale) so wall-dim reflects in HA; **writable Min/Max Brightness `number`s in %** — the firmware only commits a window it receives as a *pair*, so the quirk always sends 0xFC03+0xFC04 in one frame (#3), and refuses a window with max at or below min (#5); a level command sent while the lamp is off is preceded by an On, because this firmware ACKs but ignores `move_to_level_with_on_off` when dark (#4); indicator LED select |
| 29 | Zemismart 18-ZM25TQ | TS0601 Roller Shade Motor | `_TZE200_fzo2pocs` | `ts0601_cover_TZE200_fzo2pocs.py` | `cover` + `switch` | Tubular roller-shade motor; `invert=True`; upper/lower limits can only be taught with the physical remote (not settable over Tuya app/network); DP106 motor_mode hidden and pinned to Linkage |
| 30 | Tuya 19-BCM500DS | TS0601 Curtain Track | `_TZE200_rmymn92d` | `ts0601_cover_TZE200_rmymn92d.py` | `cover` + `switch` + `binary_sensor` + `sensor` | Curtain track; `ReversedControlCover` swaps open↔close (DP1 direction is inverted vs the declared enum) while keeping the DP2/DP3 position pipe correct; `invert=True`; DP11 full-travel time + DP10 motor-fault diagnostics |
| 31 | Tuya 20-BCM100DB | TS0601 Curtain Track | `_TZE200_eegnwoyw` | `ts0601_cover_TZE200_eegnwoyw.py` | `cover` + `switch` + `binary_sensor` + `sensor` | Sibling of 19-BCM500DS — identical DP layout and `ReversedControlCover` / `invert=True` workaround |
| 32 | Tuya 21-TYZGTH1CH-D1RF | TS000F 1-CH Temp/Humidity Controller | `_TZ3218_7fiyo3kv` | `ts000f_temphum_ctrl_TZ3218_7fiyo3kv.py` | `switch` + `sensor` ×4 + `number` ×4 + `select` | Hybrid: the relay is **standard ZCL OnOff** (DP1 is an echo-only mirror whose writes are ignored), while temp/humidity + calibration ride the 0xEF00 DPs; `replaces_endpoint` makes the relay a `switch`; OnOff bind/report kept so relay state pushes |
| 33 | WOOW WO_40117 (MTG235-ZB-RL) | TS0601 mmWave Human-Presence Sensor + relay | `_TZE204_clrdrnya` | `ts0601_presence_TZE204_clrdrnya.py` | `binary_sensor` + `sensor` ×4 + `number` ×8 + `select` ×5 | 24 GHz radar occupancy (`binary_sensor`) + target-distance/illuminance sensors + built-in breaker (relay) mode/status/polarity selects + full radar tuning `number`s. Reproduces the proven upstream `zhaquirks.tuya.tuya_motion` map but **corrects two app-scale bugs** (illuminance ÷10, entry filter-time ÷100), adds self-test (DP6) + parameter-result (DP113) diagnostics, and suppresses the inert firmware/OTA entity. Upstream also ships a **v2** quirk for this signature, so `quirk_priority.py` keeps the woow quirk authoritative (demotes the competing upstream v2 registration) |
| 34 | WOOW 新版零火智能開關-3開 | TS0003 3-Gang Switch Module | `_TZ3000_ip6y7jj0` | `ts0003_switch_TZ3000_ip6y7jj0.py` | `switch` ×3 + `select` ×2 | 3-gang sibling of the 1開/2開; overrides device_type 0x0100→ON_OFF_SWITCH so all 3 become `switch`, **Tuya Spell sent as one unsplit request** so the three gangs stay independent — without it one command switches all three relays ([see below](#gangs-switching-together-press-reconfigure-once)), `WoowIndicatorMode` indicator select + single **global** power-on select (EP2/EP3 0x8002 return UNSUPPORTED over ZHA; per-gang restart status is a Tuya-gateway DP feature, not ZCL-reachable), firmware/OTA suppressed |
| 35 | WOOW 新版單火智能開關-1開 (WO_50804_1S) | TS0011 1-Gang Switch (single-live-wire 單火) | `_TZ3000_2xmrrjir` | `ts0001_switch_TZ3000_tqlv4ug4.py` | `switch` | Single-fire 1開; device_type 0x0100→ON_OFF_OUTPUT (Light→Switch) + `TuyaZBOnOffAttributeCluster`; indicator (0x8001) and power-on (0x8002) selects **intentionally omitted** — this firmware ACKs the ZCL writes but never applies them and has no `0xEF00` DP channel over ZHA, so exposing them would be misleading non-functional controls; firmware/OTA suppressed |
| 36 | WOOW 新版單火智能開關-3開 | TS0013 3-Gang Switch (single-live-wire 單火) | `_TZ3000_dqf2oiyz` | `ts0003_switch_TZ3000_ip6y7jj0.py` | `switch` ×3 | Single-fire twin of the 零火 3開 (`_TZ3000_ip6y7jj0`); device_type 0x0100→ON_OFF_SWITCH on all three gangs + **Tuya Spell sent as one unsplit request** so the gangs stay independent ([see below](#gangs-switching-together-press-reconfigure-once)); indicator/power-on selects omitted (single-fire firmware ACKs-but-ignores them, no `0xEF00` DP channel); firmware/OTA suppressed |
| 37 | WOOW WO_40116 (MTG275-ZB-RL) | TS0601 mmWave Human-Presence Sensor + relay (ceiling 吸頂式) | `_TZE204_dtzziy1e` | `ts0601_presence_TZE204_dtzziy1e.py` | `binary_sensor` + `sensor` ×4 + `number` ×8 + `select` ×5 | Ceiling-mounted sibling of 33-WO_40117 (`_TZE204_clrdrnya`); the Tuya thing-model is byte-for-byte identical, so it **mirrors the clrdrnya DP map verbatim** (same illuminance ÷10 / entry-filter ÷100 corrections) and adds DP6 self-test + DP113 parameter-result diagnostics; inert firmware/OTA entity suppressed |
| 38 | WOOW WO_50801_5 | TS130F Dry-Contact Curtain Module (窗簾比例模組) | `_TZ3000_9hadsgq9` | `ts130f_cover_TZ3000_9hadsgq9.py` | `cover` + `select` + `number` | Standard-ZCL WindowCovering curtain switch (the Tuya `clkg` DPs are translated to ZCL 0x0102 by the gateway MCU, so ZHA builds the cover natively); `WoowTS130FCover` swaps `up_open`↔`down_close` (this firmware runs open/close inverted while position set/report stays correct); Motor Direction select (0xF002) + Calibration Time number (0xF003 is stored in **deciseconds** → `multiplier=0.1` shows real seconds 1-900 s, 0.1 s steps, decimals supported, writable at **any** cover position unlike the app); window-covering-type + firmware/OTA entities suppressed |
| 39 | Simon 241E8016TY | TS0052 2-Gang Dimmer | `_TZ3002_cqpubrcz` | `ts0052_dimmer_TZ3002_cqpubrcz.py` | `light` ×2 + `select` + `number` ×4 | Standard-ZCL 2-gang dimmer (both endpoints are real gangs, no Tuya `0xEF00`); on/off + brightness per gang + indicator LED mode (OnOff 0x8001). **Built to the `app_version` 132 standard** — this SKU ships in two firmware revisions that are identical in every identity field except Basic `app_version`, so `QuirkBuilder` cannot tell them apart and one registration has to serve both ([ADR 0003](docs/adr/0003-firmware-divergence-within-one-quirk-registration.md)). **Min/max brightness** are four writable `%` `number`s (one pair per gang) on standard MinLevel/MaxLevel (0x0002/0x0003): on **fw 132** the writes succeed and the firmware enforces the window on HA commands *and* on the physical wall button (sniffer- and hardware-proven, 16/16 writes SUCCESS); on **fw 129** the device answers `READ_ONLY` (0x88) to everyone including the Tuya gateway itself (27/27), and the entity surfaces that as a visible error rather than failing silently. Neither revision has a writable Tuya min/max attr or an `0xEF00` DP (unlike the TS110D sibling). The quirk refuses `min > max` itself, because the device stores an inverted window without complaint. **Indicator mode** is written as `uint8` (0x20) — fw 132 rejects the upstream `enum8` with `INVALID_DATA_TYPE`; this fixes fw 132 and knowingly breaks the same control on fw 129, which wants `enum8`. No single type serves both. **Upgrading from 1.3.0:** the two brightness limits per gang were `sensor`s and are `number`s in 1.3.1 — same unique_id, different platform, so the old `sensor.<dimmer>_{min,max}_brightness_{1,2}` rows linger in the entity registry as permanently unavailable alongside the new `number.*` ones. Delete the stale `sensor.*` rows (Settings → Devices & Services → Entities) and repoint any dashboard card or automation at the `number.*` ids. **Power-on behaviour/level removed** (StartUpOnOff 0x4003 / StartUpCurrentLevel 0x4000 are ACKed+stored but never applied at power-up, and the app has no power-on setting for this SKU — dead controls). Transition-time/on-level/move-rate + duplicate Tuya power-on/child-lock + per-endpoint firmware/OTA suppressed |
| 40 | WOOW WO_50802_8 (永恆3路模組) | TS0003 3-Gang Wiring Module | `_TZ3000_e5iaacsp` | `ts0003_switch_TZ3000_e5iaacsp.py` | `switch` ×3 + `select` | Light→Switch on all three gangs; **Tuya Spell sent as one unsplit request** so the gangs stay independent (zha-quirks before 2.2.2 splits it, and one command then switches all three relays); global Power On State select; Switch Type and Indicator Mode intentionally omitted; firmware/OTA suppressed |
| 41 | WOOW WO_50802_5 (2 迴路開關模組) | TS0601 2-Gang Wiring Module | `_TZE200_fwowfefu` | `ts0601_switch_TZE200_fwowfefu.py` | `switch` ×2 + `select` | Tuya MCU module; the state is queried after a power cycle and when Home Assistant starts, because the module does not report it by itself; Power On State select shared by both gangs; inching intentionally omitted; firmware/OTA suppressed |
| 42 | Maisi ProAir X10 (迈斯) | VRV-To-Zigbee-Controller, 1 controller for many Indoor Units — **test release, simulator only** | `_TZE208_7aovt83n` | `ts0603_vrv_TZE208_7aovt83n.py` | `climate` + `binary_sensor` + `sensor` per Indoor Unit | Every Indoor Unit becomes its own HA device, found automatically and named by its address (內機 1-1). Off / cool / heat / dry / fan only, fan auto / low / medium / high, 16-32 °C; fault and raw fault code. Entities are created by `vrv.py`, not by ZHA (ADR 0009) |

---

## DP Map Reference

### Simon i7 S2100 Series

Standard ZCL switches (genOnOff), NOT Tuya MCU devices.

| Feature | Cluster | Attribute | Entity Type | Description |
|---------|---------|-----------|-------------|-------------|
| Switch (per gang) | 0x0006 | `on_off` | Standard | On/Off control |
| Indicator Mode | 0x0006 | `backlight_mode` (0x8001) | Config | Off / Normal / Inverted |
| All On/Off | 0x0006 (EP 200) | `on_off` | Standard | Virtual endpoint, multi-gang only |

---

### Simon i7 17-70E857TY (`_TZ3210_qe3d5gga`, model `TS1002`)

Standard ZCL device. A 0-10V **dimming remote switch** (2-gang): the
wall unit pairs with a separate Simon 0-10V converter module that drives the actual
lamp. Profile/device_type `0x0104` (DIMMER_SWITCH), two identical gang endpoints (1, 2).
Firmware `app_version` 134 declares a `0xEF00` Tuya MCU cluster on both endpoints. Gang state and
slide-dim level do **not** go through it — taps and slides all arrive as standard ZCL
`Report_Attributes` on `0x0006` / `0x0008` — but it does carry the **per-gang minimum brightness**
(DP 103 / DP 104). That cluster only answers to the `send_data` (0x04) command; the zhaquirks
default `set_data` (0x00) is rejected with `UNSUP_CLUSTER_COMMAND 0x81`, which is why the cluster
looked unused at first. Measured on the air against the Tuya gateway, 2026-08-20.

> **Upgrade note.** The Brightness sensors moved to the device's 1-based percent scale, so every
> reading is one point higher than the previous release reported (raw 127: 50 % before, 51 % now).
> Nothing on the device changed and the Min Brightness numbers are untouched — only the sensor's
> conversion. The point of the change is that the floor of a slide now equals the minimum you set.

| Feature | Cluster | Attribute | EP | Entity Type | Description |
|---------|---------|-----------|-----|-------------|-------------|
| Gang 1 / Gang 2 state | 0x0006 | `on_off` | 1, 2 | `binary_sensor` (Standard) | Read-only on/off mirror of the physical gang state |
| Gang 1 / Gang 2 brightness | 0x0008 | `current_level` | 1, 2 | `sensor` (Standard, %) | Read-only slide-dim level, reported on **this device's own 1-based percent scale** (`min(100, round(raw/255*100)+1)`) so that it agrees with Min Brightness — slide a gang to the bottom and it reads back exactly the minimum you set. Consequences of the 1-based origin: raw 0 reads 1 % (there is no zero on this scale, and it is unreachable while the minimum is >= 5), and raw 252-255 all read 100 %. See ADR 0008 |
| Gang 1 / Gang 2 min brightness | 0xEF00 | DP 103 / DP 104 | 1 | `number` (Config, %, 5-50) | Floor of the slide-to-dim travel, per gang. Written with Tuya `send_data` (0x04); read back from the read-only mirror `min_level` (0x0002). The value is the device's own percent, and it is 1-based (1 % means raw 0, no floor): the panel converts it as `round((pct-1)*255/100)`. The Brightness sensor uses the same scale, so **the floor reads back the number you set** — verified for all 46 settings from 5 to 50. A DP write always reports success, so the entity state is a request, not a reading — see ADR 0007 |
| Status Light | 0x0006 | `backlight_mode` (0x8001) | 1 | Config (`select`) | Close (0, off) / Switch Status (1, LED on when gang ON) / Switch Position (2, LED on when gang OFF) |

**Control note (operator-verified):** the device is a *remote* — its server OnOff
cluster rejects `on`/`off` commands (`UNSUP_CLUSTER_COMMAND`), so a `switch` entity could
never drive it. The quirk therefore **suppresses the default switches and exposes the two
gang states as read-only `binary_sensor` entities** (Gang 1 / Gang 2) that mirror the
physical wall-switch state. The real 0-10V load is controlled by the separate Simon
converter module, which is not part of the ZHA network. The Color output cluster is left
unexposed (entity set = 2 binary_sensors + 2 Brightness sensors + 1 Status Light select).
A sniff of the gang presses shows each
gang emits a standard OnOff On/Off — so the presses can alternatively be used as HA
`zha_event` triggers by binding each gang's OnOff output to the ZHA coordinator.

**Dimming note (operator-verified 2026-08-19):** `current_level` on each gang *does*
record the slide-dim level — a live slide of gang 2 walked it `19 → 196 → 255 → 133 → 0`
over eight seconds, and the value persists after the gesture. ZHA binds and configures
reporting for it (min 1 s / max 900 s / change 1) and the device accepts it, so the
sensors update on push. Two wrinkles the quirk handles: the firmware's full scale is
**255**, not the ZCL 254, and 255 is exactly the uint8 "non value" sentinel that ZHA
blanks to `unknown` — so `WoowLevelControlCluster` clamps a reported 255 down to 254.
A device paired before this quirk gained the sensors needs one *Reconfigure device* for
the reporting binding to be written.

---

### Simon 4-58E8017 (`_TZ3000_ocqo8iwd`, model `TS0034`)

Tuya **rotary CCT knob controller** (device_type `0x0105`, EP1 output clusters
OnOff/LevelControl/ColorControl).  It is a remote that **emits commands** which become
`zha_event`s for automations to control any HA `light`, and the quirk also exposes a few
**read-only entities** that mirror its actions.  The exact protocol was established by
sniffing the Tuya gateway:

| Gesture | Cluster | Command → `zha_event` | Payload |
|---------|---------|-----------------------|---------|
| Short-press | 0x0006 OnOff | `on` / `off` | stateful |
| Rotate (brightness) | 0x0008 Level | `step` | `params.step_mode` 0 up / 1 down, `params.step_size` |
| Rotate (colour mode) | 0x0300 Color | `tuya_set_color_temp` (**Tuya 0xE0**) | `params.temp_value` 0..1000 |

The quirk replaces EP1's Color *output* cluster with `KnobColorCluster` (declares the Tuya
`0xE0` command so ZHA decodes it; mirrors the value to a synthetic attribute) and the Level
*output* cluster with `KnobLevelCluster` (accumulates relative `step` into a 0..254 level);
OnOff stays standard (ZHA tracks `on_off` natively).  **Read-only entities** created (they
reflect the knob's actions — an input device — and cannot control it):

| Entity | Source | Notes |
|--------|--------|-------|
| `binary_sensor` On/Off | OnOff client `on_off` (synthesized) | tracks the physical press AND flips **on** when the user rotates (brightness/colour changes) / **off** when brightness reaches 0 — matching the habit that rotating drives the bound light |
| `sensor` Colour Temperature | Color client `0xE0` → % | absolute (accurate); temp_value 0..1000 mapped 0–100% (0% = warm) |
| `sensor` Brightness (approx) | Level client `step` accumulator | relative 0–100%, may drift |

The stock Identify `button` and firmware/OTA `update` entity are **suppressed** (no real use on a
controller).

**Setup (now automatic, verified 2026-06-29):** this Tuya firmware only emits to a multicast
**group** and **ignores** ZHA's standard unicast bind-to-coordinator.  A working setup needs:
(1) a ZHA group `0x2760` with the **coordinator** as a member; (2) a ZDO group-bind of ep1
OnOff(6)/Level(8)/Color(768) → that group.  A re-pair wipes the knob's bind, which is why the
sensors go "Unknown".  **The component now does this for you** (`knob_rebind.py`): it watches
for the knob to (re-)pair and recreates the group + group-bind automatically, and registers a
`woow_zha_quirks.rebind_knob` service to force it on demand.  The coordinator IEEE is
auto-discovered and the knob is matched by manufacturer/model, so it works on any server.

> Note: the **first** time the group is created the coordinator radio's multicast table may
> need one ZHA reload/restart to take effect; once the group is persisted by ZHA it is
> re-applied on every startup, so later re-pairs are bound automatically with no reload.

---

### Simon SM0502 (`_TZ2000_qc1ntn3c`)

Standard ZCL 2-gang dimmer (NOT Tuya MCU). Silicon Labs EFR32MG24 chip. Device exposes 4 endpoints but only EP1 & EP2 are real physical gangs; EP3 & EP4 are phantom and removed by the quirk.

| Feature | Cluster | Attribute | EP | Entity Type | Description |
|---------|---------|-----------|-----|-------------|-------------|
| Light (per gang) | 0x0006 + 0x0008 | `on_off` + `current_level` | 1, 2 | Standard (light) | Dimmable light, brightness 0-254 |
| Indicator Mode | 0x0006 | `backlight_mode` (0x8001) | 1 | Config | Off / Normal / Inverted |
| Min Brightness | 0x0008 | `min_brightness` (virtual 0xFC10) | 1, 2 | Config (number) | Per-gang min brightness (0-255) |
| Max Brightness | 0x0008 | `max_brightness` (virtual 0xFC11) | 1, 2 | Config (number) | Per-gang max brightness (0-255) |
| All On/Off | 0x0006 (EP 200) | `on_off` | 200 | Standard | Virtual endpoint, controls both gangs |

**Min/Max Brightness Technical Detail:**

The device stores min and max brightness in a single packed uint16 attribute `0xFC00`:
- High byte = min brightness (0x00-0xFF)
- Low byte = max brightness (0x00-0xFF)
- Example: `0x4DFF` = min 77 (~30%), max 255 (100%)

The quirk splits this into two virtual attributes (`0xFC10` / `0xFC11`) as separate number entities. Writes to either virtual attribute perform read-modify-write on the underlying `0xFC00`.

---

### Tuya TS0502B (`_TZ3000_yeygk4hw`)

Standard ZCL CCT dimmable light (NOT Tuya MCU). Silicon Labs EFR32MG24 chip. The device reports color temperature attributes in **Kelvin** instead of ZCL-standard **mireds**; the quirk converts automatically.

| Feature | Cluster | Attribute | Entity Type | Description |
|---------|---------|-----------|-------------|-------------|
| Light | 0x0006 + 0x0008 | `on_off` + `current_level` | Standard (light) | Dimmable CCT light, brightness 0-254 |
| Color Temperature | 0x0300 | `color_temperature` (0x0007) | Standard (light) | 2500-6500K, auto Kelvin↔mireds conversion |
| Color Capabilities | 0x0300 | `color_capabilities` (0x400A) | — | Forced to 0x10 (CCT only, removes xy mode) |

**Kelvin↔Mireds Conversion:**

The device stores color temperature in Kelvin but ZCL expects mireds (1,000,000 / K). The quirk converts transparently:
- **Reads**: Kelvin (from device) → mireds (to ZHA/HA)
- **Writes**: mireds (from HA) → Kelvin (to device)
- **Commands**: `move_to_color_temperature` command also converted

| Device Attribute | Device Value | Quirk Output |
|------------------|-------------|--------------|
| `color_temperature` (0x0007) | 5499 (Kelvin) | 181 (mireds) → HA shows 5524K |
| `color_temp_physical_min` (0x400B) | 2500 (Kelvin) | 400 (mireds) → HA shows 2500K |
| `color_temp_physical_max` (0x400C) | 6500 (Kelvin) | 153 (mireds) → HA shows 6535K |

---

### Simon SM0301 (`_TYZB01_koulgwmy`)

1-channel curtain controller with forward/reverse relay output. Standard ZCL Shade device (device_type 0x0200) using OnOff + LevelControl clusters.

**Problem:** Device reports 4 identical endpoints (EP1-EP4) but only EP1 is functional. Creates ~22 entities without quirk. Quirk removes EP2-4, suppresses config entities + the redundant OnOff "opening" binary_sensor, and fixes two firmware quirks in ZHA's `Shade` cover mapping (below), leaving a clean cover plus one travel-time control.

| Feature | Cluster | Attribute | Entity Type | Description |
|---------|---------|-----------|-------------|-------------|
| Cover | 0x0006 + 0x0008 | `on_off` + `current_level` | Standard (cover) | Open/close/stop/set_position, device_class=shade. Position **not** inverted (level 254 = fully open). |
| Travel Time | 0x0100 | `closed_limit` (0x0010) | Config (number) | Full open↔close time in **seconds** (1-180 s, device_class=duration). `closed_limit` steps ÷ 97; full travel matches the setting and is the basis for time-based positioning. |

> **`CurtainOnOff` + `CurtainLevelControl` (custom clusters).** ZHA builds a `Shade` cover (open/close → OnOff `on()/off()`, set_position → LevelControl `move_to_level`). Four device firmware quirks, all worked around (live-verified on the bulb rig):
> 1. **OnOff doesn't drive the motor** → `CurtainOnOff` redirects `on→` full-open, `off→` full-close.
> 2. **`move_to_level` withholds its ZCL response until the move ends** → ZHA timed out ("device did not respond"); moves are sent **fire-and-forget** (`expect_reply=False`).
> 3. **Native `move_to_level` positioning is nonlinear/unreliable** — "50 %" (level 128) physically lands ~25 %, "25 %" near closed; only full open/close are accurate.
> 4. **An explicit LevelControl stop halts the motor mid-move only with `expect_reply=True`** (fire-and-forget stop is ignored).
>
> **Fix = time-based positioning.** `CurtainLevelControl` ignores the device's broken level mapping and instead drives the motor toward an end-stop for the **proportional time** (e.g. 50 % from open = close for ½ × Travel Time) then stops (`expect_reply=True`). Motor speed is constant, so physical position is linear in run-time — accurate (verified: 50 % move runs ~10 s and lands at the middle, was 15 s → 25 %). Position is tracked internally and re-referenced at the end-stops; it can **drift after power loss / manual use until the next full open or close**. No mid-move position feedback, so HA shows the target optimistically during a move.
>
> **Calibration buttons removed (v5):** a live Start→run→End cycle drove `closed_limit` to 1 (≈ zero travel) — the device's learn-cycle needs a real end-stop. The redundant `binary_sensor` (opening) is suppressed; standard `update` (OTA) + Identify `button` remain.

**Tuya Cloud DP Map (for reference — this product exposes only three DPs):**

| DP ID | Name | Identifier | Type | Values |
|-------|------|-----------|------|--------|
| 1 | Curtain Control | `control` | Enum | open, stop, close |
| 2 | Position | `percent_control` | Value | 0-100, step 10, unit % |
| 101 | Calibration | `cur_calibration` | Enum | start, end (Tuya-app only; not exposed over ZHA) |

**How positioning & travel time work:**

Positioning is **time-based** (no encoder) and **done by the quirk** (not the device's broken native positioning): the quirk drives the motor for a fraction of the full travel time. Set the full open↔close time (seconds) in the **Travel Time** number — get it by stopwatching a full open→close, or by calibrating once in the Tuya app. Accuracy depends on this value being correct and on the quirk's tracked position; a full open or close re-references it. (Tuya's `cur_calibration` DP101 auto-cal is not reachable over standard ZCL.)

---

### Tuya TS0001 (`_TZ3000_tqlv4ug4`)

Fixes device_type from `ON_OFF_LIGHT` to `ON_OFF_OUTPUT` so HA creates switch entities instead of light entities.

| Feature | Cluster | Attribute | Entity Type | Description |
|---------|---------|-----------|-------------|-------------|
| Switch | 0x0006 | `on_off` | Standard | On/Off control |
| Power On State | 0x0006 | `power_on_state` (0x8002) | Config | Off / On / Memory |
| Switch Type | 0xE001 | `external_switch_type` | Config | Toggle / State / Momentary |

Also covers `_TZ3000_tuucc0f5` and `_TZ3000_voy7mbpw` (switch panels, with `backlight_mode` instead of `external_switch_type`) and `_TZ3000_6m2xazd1` (WOOW "新版零火智能開關-1開"). The same file additionally registers the single-live-wire (單火) `_TZ3000_2xmrrjir` (model `TS0011`, WOOW "新版單火智能開關-1開") — see its own section below, where the indicator/power-on selects are intentionally omitted.

---

### WOOW 新版單火智能開關-1開 (`_TZ3000_2xmrrjir`, model `TS0011`)

Single-live-wire (單火) 1-gang switch, WOOW WO_50804_1S. Registered by the TS0001 builder file.
Reports as `ON_OFF_LIGHT` (0x0100) → flipped to `ON_OFF_OUTPUT` so HA renders a `switch`.

| Feature | Cluster | Attribute | Entity Type | Description |
|---------|---------|-----------|-------------|-------------|
| Switch | 0x0006 | `on_off` | Standard | On/Off control (`TuyaZBOnOffAttributeCluster`) |

> **Indicator mode (0x8001) and Power On State (0x8002) are intentionally NOT exposed.** This
> single-fire firmware ACKs standard-ZCL writes to those attributes but never applies them
> (verified live: the device holds fixed `0x8001=0` / `0x8002=1` regardless of what is written),
> and it has **no `0xEF00` Tuya-DP cluster** (in-clusters `{0,3,4,5,6}`), so ZHA has no channel to
> configure them — those settings are only honoured via the Tuya gateway's DP path. `countdown_1`
> is likewise Tuya-DP only. Dead StartUpOnOff (0x4003) + firmware/OTA `update` entity suppressed.

---

### WOOW 新版單火智能開關-3開 (`_TZ3000_dqf2oiyz`, model `TS0013`)

Single-live-wire (單火) 3-gang twin of the zero-fire 34-新版零火智能開關-3開 (`_TZ3000_ip6y7jj0`).
Same standard-ZCL 3-gang shape (EP1/2/3, OnOff 0x0006 per gang; no `0xEF00`), registered by the
`ts0003_switch_TZ3000_ip6y7jj0.py` builder file.

| Feature | Cluster | Attribute | EP | Entity Type | Description |
|---------|---------|-----------|-----|-------------|-------------|
| Switch (per gang) | 0x0006 | `on_off` | 1, 2, 3 | Standard | Gang 1-3 On/Off (`TuyaZBOnOffAttributeCluster`) |

Fixes the same two problems as the 零火 sibling: (1) device_type 0x0100→0x0004 per gang so all
three render as `switch` (not light); (2) **`EnchantedDeviceV2` casts the Tuya Spell** on
join/Reconfigure so that commanding one gang stops switching the others
([see below](#gangs-switching-together-press-reconfigure-once)). Indicator (0x8001) and power-on (0x8002) selects are
**intentionally omitted** — this single-fire firmware ACKs those ZCL writes but does not apply
them, and there is no `0xEF00` DP channel over ZHA. Firmware/OTA `update` entity suppressed.

---

### WOOW WO_50802_8 永恆3路模組 (`_TZ3000_e5iaacsp`, model `TS0003`)

3-gang wiring module with dry-contact relays (NO/COM/NC) and three wall-switch inputs. Standard
ZCL, one OnOff cluster per gang, no `0xEF00`.

| Feature | Cluster | Attribute | EP | Entity Type | Description |
|---------|---------|-----------|-----|-------------|-------------|
| Switch (per gang) | 0x0006 | `on_off` | 1, 2, 3 | Standard | Gang 1-3 On/Off |
| Power On State | 0x0006 | `power_on_state` | 1 | Config | Off / On / LastState (global) |

**Already paired before installing this quirk?** Press **Reconfigure** once on the ZHA device page.
The gangs stay linked until then. The fix survives a power cycle.

**Output style is set by the slide switch on the board**, and applies to HA commands and wall
switches alike:

| Slide switch | Behaviour |
|---|---|
| 自鎖 | Relay stays on until switched off (lights) |
| 點動 | Relay releases by itself after about 0.6 s (roller doors, door locks) |

> **Switch Type (0xE001/0xD030) and Indicator Mode (0x8001) are intentionally NOT exposed.**
> Switch Type must stay at Toggle: Momentary flips the relay twice per press and, with the slide
> switch on 點動, chattered a relay for over a minute. Indicator Mode has nothing to control,
> because the only LED is the pairing indicator.

---

### Maisi ProAir X10 VRV-To-Zigbee-Controller (`_TZE208_7aovt83n`, model `TS0603`)

> **Test release.** Verified against the controller's built-in simulator only, not yet with a real
> Indoor Unit or any particular air-conditioner brand.

One controller stands in front of a whole VRV system. After pairing, each Indoor Unit appears as its
own device under the controller. The datapoints below travel on `0xEF00` in frames that also carry
the Indoor Unit Address; the frame format is documented at the top of the quirk file.

| DP | Type | Entity | Values |
|----|------|--------|--------|
| 101 | bool | `climate` on/off | 0 off, 1 on |
| 102 | value | `climate` current temperature | °C; not yet confirmed on a real unit |
| 103 | value | `climate` target temperature | whole °C, 16-32 |
| 104 | enum | `climate` fan mode | 0 auto, 1 high, 2 medium, 4 low |
| 105 | enum | `climate` mode | 1 cool, 2 dry, 4 fan only, 8 heat |
| 106 | string | Fault, Fault code | raw byte in hex, for example `5E`; `00` is no fault |
| 108, 109 | raw | - | never seen to change, meaning unknown |

- Choosing a mode on a unit that is off also switches it on.
- After a command the card shows what you asked for until the controller has finished reporting: about
  5 seconds for one unit, about 20 seconds after switching eight units at once. Then it shows what the
  unit reports.
- If the **controller** stops answering, its units become unavailable within about 10 minutes. A single
  Indoor Unit that loses its connection to the VRV line is **not** detected yet.
- A unit that no longer exists keeps its card until you delete it: open its device page and choose
  **Delete**. Deleting the controller from ZHA removes its units too.
- **Deleted a unit by mistake?** Reload the WOOW ZHA Quirks integration. It asks every unit to report,
  and the unit comes back when it does (within about 35 seconds for eight units), with its name, area
  and entity IDs. **Reconfigure** on the controller in ZHA works too, but can take about a minute
  longer. Pairing again is not needed.
- Fresh-air and floor-heating equipment on the controller's RS485 port is not supported.

---

### WOOW WO_50802_5 2 迴路開關模組 (`_TZE200_fwowfefu`, model `TS0601`)

2-gang wiring module with two wall-switch inputs. Everything goes through `0xEF00`. Momentary
buttons and rocker switches both work without any setting.

| DP | Type | Entity | Description |
|----|------|--------|-------------|
| 1, 2 | bool | Switch 1, Switch 2 | Gang on/off |
| 14 | enum | Power On State | Off / On / LastState, shared by both gangs. Shows unknown until it is set once |
| 19 | string | - | Inching (點動), not exposed |

After a power cycle the module does not report whether its gangs are on or off. The quirk asks for
it, so Home Assistant is correct about 1 second after the module is back on the network.

> When both gangs are commanded at the same moment, one of them can show its old state for about
> half a second.

---

### Gangs switching together? Press Reconfigure once

These multi-gang switches keep their gangs independent only after a one-time handshake, the Tuya
Spell, which must arrive as a single request. zha-quirks before 2.2.2 (Home Assistant before
2026.9.2) can split it in two. The switch then moves **every** relay when Home Assistant commands
one gang, while its wall buttons still work normally.

**Fix:** update this integration to 1.4.4 or later, restart Home Assistant, then press
**Reconfigure** once on the ZHA device page of each affected switch. Updating and restarting alone
do not fix a switch that is already paired. The fix survives a power cycle.

| Switch | Manufacturer / model | Status |
|---|---|---|
| 新版零火智能開關-2開 | `_TZ3000_vnzfigh4` / TS0002 | Fixed in 1.4.4, verified on hardware |
| 新版零火智能開關-3開 | `_TZ3000_ip6y7jj0` / TS0003 | Fixed in 1.4.4, verified on hardware |
| WO_50802_8 永恆3路模組 | `_TZ3000_e5iaacsp` / TS0003 | Fixed in 1.4.2, verified on hardware |
| 新版單火智能開關-3開 | `_TZ3000_dqf2oiyz` / TS0013 | Fixed in 1.4.4, not yet tested on hardware |
| TS0002 2-gang modules | `_TZ3000_denobasq`, `_TZ3000_zbzxnuaq` / TS0002 | Fixed in 1.4.4, not yet tested on hardware |

---

### Tuya TS0002 (`_TZ3000_denobasq`, `_TZ3000_vnzfigh4`, `_TZ3000_zbzxnuaq`)

2-gang version with both endpoints fixed from `ON_OFF_LIGHT` to `ON_OFF_SWITCH`.
`_TZ3000_vnzfigh4` is the WOOW "新版零火智能開關-2開". Shared builder; the redundant
firmware/OTA update entity is suppressed and the indicator select uses the
`WoowIndicatorMode` labels (Off / Switch Status / Switch Position).

Power-on state is a **single global** setting over ZHA (EP1 only). The Tuya app
*can* set the restart status per gang (the cloud thing-model exposes
`relay_status_1` / `relay_status_2`), but that is a Tuya-MCU DP feature handled
through the Tuya gateway — these standard-ZCL devices only implement
`power_on_state` (0x8002) on EP1. Verified live on ZHA: writing 0x8002 on EP2
returns `UNSUPPORTED_ATTRIBUTE` while EP1 accepts it, so only one Power On State
select is exposed (a per-gang EP2 select would just error on every write).

| Feature | Cluster | Attribute | EP | Entity Type | Description |
|---------|---------|-----------|-----|-------------|-------------|
| Switch 1 | 0x0006 | `on_off` | 1 | Standard | Gang 1 On/Off |
| Switch 2 | 0x0006 | `on_off` | 2 | Standard | Gang 2 On/Off |
| Indicator Mode | 0x0006 | `backlight_mode` | 1 | Config | Off / Switch Status / Switch Position |
| Power On State | 0x0006 | `power_on_state` | 1 | Config | Off / On / Memory (global) |

---

### Tuya TS0601 Roller Shade (`_TZE284_qxjkdfyt`)

| DP | Type | Attribute | Entity Type | Description |
|----|------|-----------|-------------|-------------|
| 1 | ENUM | `tuya_cover_command` | Standard | Open (0) / Stop (1) / Close (2) |
| 2 | VALUE | `position_control` | Standard | Set target position (0-100) |
| 3 | VALUE | `current_position` | Standard | Position report (0-100) |
| 5 | ENUM | `motor_direction` | Config | Forward (0) / Reversed (1) |
| 101 | BOOL | `remote_register` | Config | Remote pairing toggle |
| 102 | BOOL | `reset_all_limits` | Config | Reset all limit positions |
| 103 | BOOL | `upper_limit_set` | Config | Set/Reset upper limit |
| 104 | BOOL | `middle_limit_set` | Config | Set/Reset middle limit |
| 105 | BOOL | `lower_limit_set` | Config | Set/Reset lower limit |
| 106 | ENUM | `motor_mode` | Config | Linkage (0) / Inching (1) |

---

### Tuya TS0601 Ceiling Fan (`_TZE200_hmgktzj2`)

Monkey-patches ZHA fan platform at import time: `SPEED_RANGE=(1,6)`, 3 preset modes, direction support.

| DP | Type | Attribute | Entity Type | Description |
|----|------|-----------|-------------|-------------|
| 1 | BOOL | Fan switch | Standard (fan) | Fan on/off |
| 3 | ENUM | Fan speed | Standard (fan) | 0=off, 1-6=speed, 7=natural, 8=sleep |
| 5 | BOOL | Light switch | Standard (light) | Light on/off (EP 2) |
| 101 | ENUM | Fan direction | Standard (fan) | Forward (1) / Reverse (0) |
| 102 | ENUM | `color_temp_level` | Standard (select) | Warm (0) / Natural (50) / White (100) |

**Fan Speed Mapping:**

| fan_mode | DP3 Value | Display Name |
|----------|-----------|-------------|
| 1-6 | 1-6 | Speed 1-6 |
| 7 | 3 | Preset: Normal |
| 8 | 7 | Preset: Natural Wind |
| 9 | 8 | Preset: Sleep |

---

### Gledopto GL-SPI-206P (`_TZE284_gt5al3bl`)

WLED-style light entity with deferred DP batch queue (15ms window) for single-frame Zigbee commands.

| DP | Type | Attribute | Entity Type | Description |
|----|------|-----------|-------------|-------------|
| 1 | BOOL | Power on/off | Standard (light) | On/Off via OnOff cluster |
| 2 | ENUM | Work mode | Standard (light) | White (0) / Colour (1) / Scene (2) / Music (3) |
| 3 | VALUE | Brightness | Standard (light) | 10-1000 mapped to ZCL 1-254 |
| 4 | VALUE | Color temperature | Standard (light) | 0-1000 mapped to 153-370 mireds |
| 51 | RAW | Scene data | light **effect** | 44 built-in scene effects (full app library) |
| 53 | VALUE | `pixel_count` | Config | LED pixel count (10-1000) |
| 61 | RAW | Color data | Standard (light) | SmearFormater 11-byte HSV payload |
| 101 | ENUM | `color_order` | Config | RGB/RBG/GRB/... (16 options) |
| 102 | ENUM | `chip_type` | Config | WS2801/WS2811/SK6812/... (10 options) |
| 103 | BOOL | `do_not_disturb` | Config | DND mode toggle |

**Scene Presets (44 — the app's full "dreamlight" library):**

The **44** scenes are exposed as the light entity's native **effects** (the light
card's "Effect" button, `light.turn_on(effect=…)`), in the SmartLife app's display
order across its four tabs. ZHA hard-codes the light `effect_list` (off/colorloop only,
no quirk hook), so `light_effects.py` applies a guarded runtime patch of the zha `Light`
class that adds these 44 effects for `_TZE284_gt5al3bl` and routes the chosen effect to
`TuyaSPILightMCUCluster.play_scene()` (DP51). All 44 raw payloads were captured live from
the app (via Tuya-cloud DP51 read-back); the full name↔payload table lives in the quirk file
(`ts0601_light_TZE284_gt5al3bl.py`).

- **landscape (20):** Iceland Blue, Glacier Express, Sea of Clouds, Fireworks at Sea, Hut in the Snow, Firefly Night, Northland, Grassland, Northern Lights, Late Autumn, Dream Meteor, Early Spring, Spring Outing, Night Service, Wind Chime, City Lights, Color Marbles, Summer Train, Christmas Eve, Dream Sea
- **Life (8):** Game, Holiday, Work, Party, Trend, Sports, Meditation, Dating
- **festival (8):** Christmas, Valentine's Day, Halloween, Thanksgiving Day, Forest Day, Mother's Day, Father's Day, Football Day
- **Feeling (8):** Summer Idyll, Dream of the Sea, Love and Dream, Spring Fishing, Neon World, Dreamland, Summer Wind, Planet Journey

---

### Zemismart 4-Gang Screen Switch (`_TZE204_wwaeqnrf`)

| DP | Type | Attribute | Entity Type | Description |
|----|------|-----------|-------------|-------------|
| 1-4 | BOOL | `on_off_1` - `on_off_4` | Standard | Switch 1-4 on/off |
| 13 | BOOL | `on_off_all` | Standard | All switches on/off |
| 7-10 | VALUE | `countdown_1` - `countdown_4` | Config | Countdown timer (0-86400 sec) |
| 15 | ENUM | `indicator_mode` | Config | Off (0) / Relay (1) / Position (2) |
| 16 | BOOL | `backlight_switch` | Config | Backlight master switch |
| 29-32 | ENUM | `power_on_state_1` - `power_on_state_4` | Config | Off (0) / On (1) / Memory (2) |
| 101 | BOOL | `child_lock` | Config | Child lock toggle |
| 102 | VALUE | `backlight_level` | Config | Backlight brightness (0-100%) |
| 103 | ENUM | `on_color` | Config | ON indicator color (7 colors) |
| 104 | ENUM | `off_color` | Config | OFF indicator color (7 colors) |
| 105-108 | RAW | `screen_label_1` - `screen_label_4` | Write-only | Screen text (UTF-8, 12-char max, auto-synced) |

**Screen Label Auto-Sync:**

Screen labels are automatically synced from HA entity `friendly_name` on device startup and whenever an entity is renamed. No external automation needed — the sync logic is built into the quirk cluster itself.

Manual write is also supported:

```yaml
service: zha.set_zigbee_cluster_attribute
data:
  ieee: "XX:XX:XX:XX:XX:XX:XX:XX"
  endpoint_id: 1
  cluster_id: 0xEF00
  cluster_type: in
  attribute: screen_label_1
  value: "Living Room"
```

---

### Tuya 3-Gang Screen Switch (`_TZE204_k7v0eqke`)

Same MCU firmware as the 4-gang `_TZE204_wwaeqnrf` but with 3 physical gangs. DP 4/10/32/108 are phantom (MCU accepts but no physical hardware).

| DP | Type | Attribute | Entity Type | Description |
|----|------|-----------|-------------|-------------|
| 1-3 | BOOL | `on_off_1` - `on_off_3` | Standard | Switch 1-3 on/off |
| 13 | BOOL | `on_off_all` | Standard | All switches on/off |
| 7-9 | VALUE | `countdown_1` - `countdown_3` | Config | Countdown timer (0-86400 sec) |
| 15 | ENUM | `indicator_mode` | Config | Off (0) / Relay (1) / Position (2) |
| 16 | BOOL | `backlight_switch` | Config | Backlight master switch |
| 29-31 | ENUM | `power_on_state_1` - `power_on_state_3` | Config | Off (0) / On (1) / Memory (2) |
| 101 | BOOL | `child_lock` | Config | Child lock toggle |
| 102 | VALUE | `backlight_level` | Config | Backlight brightness (0-100%) |
| 103 | ENUM | `on_color` | Config | ON indicator color (7 colors) |
| 104 | ENUM | `off_color` | Config | OFF indicator color (7 colors) |
| 105-107 | RAW | `screen_label_1` - `screen_label_3` | Write-only | Screen text (UTF-8, 12-char max, auto-synced) |

Screen label auto-sync behavior is identical to the 4-gang version above.

---

### Tuya Curtain Track (`_TZE200_nogaemzt`)

Uses single DP2 for both position set and position report.

| DP | Type | Attribute | Entity Type | Description |
|----|------|-----------|-------------|-------------|
| 1 | ENUM | `tuya_cover_command` | Standard | Open (0) / Stop (1) / Close (2) |
| 2 | VALUE | `current_position_lift_percentage` | Standard | Position set AND report (0-100) |
| 5 | ENUM | `motor_direction` | Config | Normal (0) / Reversed (1) |
| 101 | BOOL | `remote_register` | Config | Remote pairing toggle |
| 102 | BOOL | `reset_all_limits` | Config | Reset all limit positions |
| 103 | BOOL | `upper_limit_set` | Config | Set/Reset upper limit |
| 104 | BOOL | `middle_limit_set` | Config | Set/Reset middle limit |
| 105 | BOOL | `lower_limit_set` | Config | Set/Reset lower limit |
| 106 | ENUM | `motor_mode` | Config | Linkage (0) / Inching (1) |

---

### Simon 2-58E8002 (`_TZ2000_euqqstyrbiynph3m`, model `S2100-1002`)

Standard ZCL 2-gang switch (NOT Tuya MCU). `device_type` is already `0x0004` (On/Off Switch), so no override is needed; the quirk only surfaces the Tuya indicator-LED attribute.

| Feature | Cluster | Attribute | EP | Entity Type | Description |
|---------|---------|-----------|-----|-------------|-------------|
| Switch (per gang) | 0x0006 | `on_off` | 1, 2 | Standard | Gang 1 / Gang 2 On/Off |
| Indicator Mode | 0x0006 | `backlight_mode` (0x8001) | 1 | Config (`select`) | Close (0) / Switch Status (1, LED on when relay closed) / Switch Position (2, LED on when relay open) |

`OnOff` is replaced with `TuyaZBOnOffAttributeCluster` to expose `backlight_mode` (stock ZHA does not surface it). Dead StartUpOnOff selects and redundant firmware/OTA `update` entities are suppressed. Sibling of 11-241E8003TY (`_TZ3002_`) — same indicator labels.

---

### Simon 6-66E8003 (`_TZ3210_z9wuslixqsbfizut`, model `TS0003`)

Standard ZCL 3-gang switch. The device advertises 9 endpoints but only EP1-3 are real gangs; the quirk removes phantom EP4-9.

| Feature | Cluster | Attribute | EP | Entity Type | Description |
|---------|---------|-----------|-----|-------------|-------------|
| Switch (per gang) | 0x0006 | `on_off` | 1, 2, 3 | Standard | Gang 1-3 On/Off |
| Indicator Mode | 0x0006 | `backlight_mode` (0x8001) | 1 | Config (`select`) | Close (0) / Off white, On orange (1) / Off orange, On white (2) |

No Tuya power-on DP (StartUpOnOff 0x4003 is inert → suppressed). Firmware/OTA `update` entities suppressed on all endpoints. Firmware `0x00000087`.

---

### Simon 7-58E8021 (`_TZ3000_hebcnahz`, model `TS0034`)

Standard ZCL 6-gang scene panel used here as **plain switches** (`device_type` already `0x0004`).

| Feature | Cluster | Attribute / Command | EP | Entity Type | Description |
|---------|---------|---------------------|-----|-------------|-------------|
| Switch (per gang) | 0x0006 (server) | `on_off` | 1-6 | Standard | Gang 1-6 relay On/Off |
| Indicator Mode | 0x0006 (server) | `backlight_mode` (0x8001) | 1 | Config (`select`) | Close (0) / Switch Status (1) / Switch Position (2) |
| Physical press | 0x0006 (client) | cmd `0xFB` | 1-6 | — (drives server toggle) | On a press the gang unicasts OnOff cmd `0xFB` to the coordinator; `ScenePressOnOffCluster` catches it in `handle_cluster_request()` and toggles that gang's server OnOff, so the switch entity follows |

Per-button scene `zha_event` is intentionally **out of scope** here (the device is used as a plain 6-gang switch). The `0xE001` / `0xEF00` manufacturer clusters are left untouched. StartUpOnOff ×6 + firmware/OTA suppressed.

---

### Simon 8-58E7101 (`_TZ2000_cykrrj2x`, model `SM0308C`)

Standard ZCL fan-coil thermostat (NOT Tuya MCU). EP1 exposes OnOff + Thermostat + Fan clusters.

| Feature | Cluster | Attribute | Entity Type | Description |
|---------|---------|-----------|-------------|-------------|
| Power | 0x0006 | `on_off` | Standard (`switch`) | AC on/off (auto-created) |
| Setpoint | 0x0201 | `occupied_cooling_setpoint` | Config (`number`) | 15-35 °C. Device stores **integer °C** (e.g. 24 = 24 °C), not ZCL 0.01 °C — read/written raw |
| Current Temperature | 0x0201 | `local_temperature` | Sensor | ÷10 (ZCL 0.1 °C) |
| Mode | 0x0201 | `system_mode` | Config (`select`) | **Device-custom enum**: Cool (0) / Heat (1) / Fan (2) — NOT ZCL-standard 3/4/7 |
| Sleep Mode | 0x0201 | `sleep_mode` (0x9002, custom) | Config (`select`) | Null (0) / Sleep (1). Added by `SM0308CThermostat`; written with no manufacturer code; only accepted while the AC is powered |
| Fan Speed | 0x0202 | `fan_mode` | Config (`select`) | Low (0x01) / Medium (0x03) / High (0x05) / Auto (0x06) |

Prevents default `climate` (hidden by `climate.py`), Thermostat setpoint-limit numbers, Identify/OTA/lqi/rssi. `climate.py` puts a single HA-core `climate` entity back in its place, wrapping the entities above (off/cool/heat/fan_only + fan speed + sleep preset) and hiding them from the device card. Verified on ZHA 2026-06-26.

---

### Simon 9-241E8008TY (`_TZ3002_v0xabl0o`, model `TS0726`)

Standard ZCL 4-gang scene+switch panel used as **plain switches**. `device_type` already `0x0004`.

| Feature | Cluster | Attribute | EP | Entity Type | Description |
|---------|---------|-----------|-----|-------------|-------------|
| Switch (per gang) | 0x0006 | `on_off` | 1-4 | Standard | Gang 1-4 On/Off (native ZCL; a physical press emits an OnOff report, no scene pulse) |
| Indicator Mode | 0x0006 | `backlight_mode` (0x8001) | 1 | Config (`select`) | Switch Status (0) / Switch Position (1) / Close (2) |
| Gang mode | 0xE001 | `gang_mode` (0xD020) | 1-4 | — (internal, not exposed) | Per-gang Switch (0) / Scene (1, trigger). The quirk writes `0` on the first frame (`_ensure_switch_mode()`) so the indicator LED works (LED only lights in Switch mode) |

This panel has **no load output terminals** (L/N supply only), so "Switch mode" drives an internal firmware latch — nothing physical is switched. That is what makes Switch mode the right choice: it is free, and the latch's state change is what forces the firmware to report **every** press immediately. In Scene mode the latch is not driven at all, so presses produce nothing usable (measured: 5 presses → ~1 report, on a ~5 min periodic timer). **Press → HA** therefore works with no group, scene, or binding: press → immediate `on_off` report → the gang's `switch` entity changes state → trigger an HA automation on that state change.

Each physical press sends the OnOff report **twice** (~0.3 s apart). StartUpOnOff ×4 + firmware ×4 suppressed. After an HA restart the quirk may not apply immediately — reload the ZHA integration if so. Live-verified on `7c:c6:b6:ff:fe:82:46:64`.

---

### Simon 11-241E8003TY (`_TZ3002_wt4t1anwyef42zv4`, model `TS0003`)

Standard ZCL 3-gang switch. This unit advertises `device_type` `0x0100` (On/Off **Light**); the quirk overrides it to `0x0004` (On/Off Switch) so ZHA renders `switch` entities and drops the redundant "Opening" binary_sensor.

| Feature | Cluster | Attribute | EP | Entity Type | Description |
|---------|---------|-----------|-----|-------------|-------------|
| Switch (per gang) | 0x0006 | `on_off` | 1, 2, 3 | Standard | Gang 1-3 On/Off |
| Indicator Mode | 0x0006 | `backlight_mode` (0x8001) | 1 | Config (`select`) | Close (0) / Switch Status (1) / Switch Position (2) |

No Tuya power-on DP (StartUpOnOff suppressed). Only EP1-3 + EP242 (Green Power) — no phantom endpoints. Firmware/OTA suppressed. Live IEEE `7c:c6:b6:ff:fe:82:f7:f2`.

---

### Tuya 12-70E8306 (`_TZ3000_klkkwshz`, model `TS0022`)

Standard ZCL 2-gang scene switch (NOT Tuya MCU). EP1 & EP2 each carry an OnOff cluster.

| Feature | Cluster | Attribute / Command | EP | Entity Type | Description |
|---------|---------|---------------------|-----|-------------|-------------|
| Switch (per gang) | 0x0006 (server) | `on_off` | 1, 2 | Standard | Gang 1 / Gang 2 On/Off |
| Indicator Mode | 0x0006 (server) | `backlight_mode` (0x8001) | 1 | Config (`select`) | Close (0) / Switch Status (1) / Switch Position (2) |
| Physical press | 0x0006 (client) | cmd `0xFB` | 1, 2 | — (drives server toggle) | `ScenePressOnOffCluster` catches the press command and toggles the same endpoint's server OnOff so HA follows |

`OnOff` is replaced with `TuyaZBOnOffAttributeCluster` (superset) to surface `backlight_mode`. Dead StartUpOnOff selects and firmware/OTA suppressed. The press-enablement handshake (join group `0x270f` → store scene `0xff` → bind the output OnOff to the coordinator) lives separately in `scene_activate.py`; without it the firmware stays silent on a press. Verified via gateway sniff (IEEE `6c:e4:a4:ff:fe:c4:c7:16`).

---

### Simon 14-66E7109TY (`_TZC200_qbuzgrdocufrqgdu`, model `SM0308F`)

Hybrid **ZCL + Tuya-DP** AC/HVAC panel (EP1 has standard OnOff/Thermostat/Fan **and** Tuya `0xEF00`). Standard OnOff / Fan writes are **ACK-then-ignored** by the firmware, so control is routed through Tuya DPs; only the Thermostat cooling setpoint accepts standard writes.

**Control entities**

| Feature | Source | Attribute / DP | Entity Type | Description |
|---------|--------|----------------|-------------|-------------|
| Power | Tuya DP | DP 130 (`ac_power`) | `switch` | AC on/off (standard OnOff 0x0006 is ignored) |
| Setpoint | ZCL | Thermostat `occupied_cooling_setpoint` | `number` | 15-35 °C, ×10 encoded (multiplier 0.1 / divisor 10) |
| Fan Speed | Tuya DP | DP 115 (`ac_fan`) | `select` | Auto (1) / Low (3) / Medium (5) / High (7) |
| Mode | Tuya DP | DP 116 (`ac_mode`) | `select` | Cool (1) / Heat (2) / Fan-only (3) |
| Scenario | Tuya DP | DP 152 (`ac_scenario`) | `select` | Standard (0) / Sleep (1) / Energy-saving (2) |

**Status sensors (read-only)**

| Feature | Source | Attribute / DP | Entity Type |
|---------|--------|----------------|-------------|
| Power Status | DP 130 | `ac_power` | `binary_sensor` (POWER) |
| Fan Speed Status | DP 115 | `ac_fan` | `sensor` |
| Mode Status | DP 116 | `ac_mode` | `sensor` |
| Target Temperature | ZCL | `occupied_cooling_setpoint` ÷10 | `sensor` |
| Scenario Status | DP 152 | `ac_scenario` | `sensor` |
| Current Temperature | ZCL | `local_temperature` ÷10 | `sensor` |

`SM0308FMCUCluster` fixes a firmware bug where DP reports are sent Client→Server (wrong direction) by flipping the direction bit on deserialize, so the DP state actually ingests. Prevents default OnOff switch, default `climate` (mis-reads the ×10 setpoint), Thermostat helper sensors, Identify/OTA/lqi/rssi. Also ships a wrapping HA-core `climate` entity via `climate.py`. DP 135/146/147/148 (humidity/PM2.5/HCHO/CO₂) are not reported by this AC-only unit and stay commented out. Live-verified on 192.168.2.6 (2026-06-23/24).

---

### Simon 15-66E8015 (`_TZ3210_1znecg8a`, model `TS110D`)

Standard ZCL dimmer of the TS110E family (single EP1: OnOff + LevelControl). This variant supports standard `move_to_level*` commands, so `TS110DLevelControl` keeps standard command handling and only mirrors the Tuya report.

| Feature | Cluster | Attribute | Entity Type | Description |
|---------|---------|-----------|-------------|-------------|
| Light | 0x0006 + 0x0008 | `on_off` + `current_level` (0x0000) | Standard (`light`) | Dimmable, brightness 0-254 (DP2) |
| Indicator Mode | 0x0006 | `backlight_mode` (0x8001) | Config (`select`) | Light Close (0) / Off white On orange (1) / Off orange On white (2) — each option names the LED colour when the gang is **off** and when it is **on** |
| Min Brightness | 0x0008 | `manufacturer_min_level` (0xFC03) | Config (`number`) | Writable, 1-100 % (device stores raw 1-255; quirk converts) |
| Max Brightness | 0x0008 | `manufacturer_max_level` (0xFC04) | Config (`number`) | Writable, 1-100 % (device stores raw 1-255; quirk converts) |
| (mirror) | 0x0008 | `manufacturer_current_level` (0xF000) | — | Tuya level report; copied verbatim to `current_level` (same 0-254 domain, **no rescale**) so wall-dimming reflects in HA |

Min/max % conversion is done in the cluster's `get()` (`round(raw*100/255)`), not via a ZHA `multiplier`. Suppresses redundant LevelControl config entities (transition time, on_level, move rate, start-up level), both power-on selects (StartUpOnOff + duplicate Tuya power_on_state), and firmware/OTA entities. Live IEEE `f0:82:c0:ff:fe:c9:24:97`.

**Min/max only commit when written as a pair (issue #3).** `0xFC03`/`0xFC04` are ordinary writable uint16 attributes — every write is ACKed, echoed, read back and persisted — but the firmware keeps a *separate committed window* and only replaces it when it receives min and max close together. A lone write, or a pair more than ~1 s apart, updates storage and leaves the committed window untouched, so the device goes on clamping to the previous one. Measured on hardware (2026-08-14): a pair 2.5 s apart stored 102/204 but still clamped to the old window; the same pair 0.1 s apart committed. `TS110DLevelControl` therefore always sends **both attributes in one frame** (reading the partner from the cache when only one is being set), which is strictly tighter than the ~100 ms pair the Tuya gateway sends. Note a read-back proves nothing here: it returns the *stored* value, not the committed one.

This is why earlier versions of this quirk shipped the two as read-only `sensor`s — every ZHA test that "proved" the attributes inert wrote them ~1.5 s apart. They are now writable `number`s again. (The TS0052 sibling is read-only **on firmware `app_version` 129** — it rejects every write with ZCL `READ_ONLY` 0x88. On `app_version` 132 the same writes succeed and are enforced, so that quirk also ships writable `number`s; see [ADR 0003](docs/adr/0003-firmware-divergence-within-one-quirk-registration.md).)

**Inverted windows are refused (issue #5).** The device silently accepts max ≤ min, so the quirk raises instead, with a message naming the value to change first. The Tuya app's extra "max − min ≥ 30 %" rule is deliberately *not* copied — it exists because the app's slider is relative to the window, while HA's brightness is absolute.

**Level commands need the lamp already on (issue #4).** While the lamp is off, `move_to_level_with_on_off` is answered SUCCESS and then acted on for neither the implicit on nor the level — HA's "turn on at brightness X" left the lamp dark while HA believed it was lit. `TS110DLevelControl.command()` sends OnOff `on` first whenever the cached `on_off` says the lamp is off. (Routing through the Tuya private `0x00F0` command was rejected: the upstream `F000LevelControlCluster.command()` override returns `None` on that path and crashes `light.async_turn_on`.)

> **Upgrading from 1.2.x:** the two brightness limits were `sensor`s in 1.2.x and are `number`s again in 1.3.0. The unique_id is unchanged but the platform is not, so the old `sensor.<dimmer>_min_brightness` / `_max_brightness` rows linger in the entity registry as permanently unavailable while the new `number.*` ones appear alongside. Delete the stale `sensor.*` rows (Settings → Devices & Services → Entities) and repoint any dashboard card or automation at the `number.*` ids.

---

### Zemismart 18-ZM25TQ (`_TZE200_fzo2pocs`, model `TS0601`)

True Tuya `0xEF00` tubular roller-shade motor.

| DP | Type | Attribute | Entity Type | Description |
|----|------|-----------|-------------|-------------|
| 1 | ENUM | `control` | Standard (cover) | Open (0) / Stop (1) / Close (2) / Continue (3) |
| 2 | VALUE | `position_control_dp` | Standard (cover) | Set target position 0-100 % |
| 3 | VALUE | `position_state_dp` | Standard (cover) | Position report 0-100 % (read-only) |
| 5 | BOOL | `motor_direction` | Config (`switch`) | Forward (0) / Back (1) |
| 106 | ENUM | `motor_mode` | — (hidden) | Pinned to Linkage (0); mapped only so ZHA can write it and DP106 reports are handled |

`invert=True` (verified 2026-07-02). Upper/lower limits can **only** be taught with the physical remote — the Tuya app / network cannot set them, so the limit / jog / reset DPs are deliberately not exposed to avoid misleading controls. The ZCL WindowCovering "type" diagnostic and firmware/OTA entities are suppressed.

---

### Tuya 19-BCM500DS (`_TZE200_rmymn92d`, model `TS0601`)

Tuya `0xEF00` curtain-track (open/close) motor.

| DP | Type | Attribute | Entity Type | Description |
|----|------|-----------|-------------|-------------|
| 1 | ENUM | `control` | Standard (cover) | Open (0) / Stop (1) / Close (2) |
| 2 | VALUE | `percent_control` | Standard (cover) | Set target position 0-100 % |
| 3 | VALUE | `percent_state` | Standard (cover) | Position report 0-100 % (read-only) |
| 5 | BOOL | `control_back` | Config (`switch`) | Motor reverse: Forward (0) / Reversed (1) |
| 10 | BITMAP | `fault` | Binary Sensor (DIAGNOSTIC) | Motor fault (device_class = PROBLEM) |
| 11 | VALUE | `time_total` | Sensor (DIAGNOSTIC) | Full-travel time 0-120000 ms → seconds (÷1000, DURATION) |

`ReversedControlCover` swaps `up_open` ↔ `down_close` because DP1's direction is **inverted vs the declared enum** (sending ZCL up_open actually closes); the DP2/DP3 position pipe stays correct. `invert=True` confirmed. Motor Reverse (DP5) is kept default-OFF as a per-install escape hatch. WindowCovering "type" + firmware/OTA suppressed. Verified on 192.168.2.6 (2026-06-29).

---

### Tuya 20-BCM100DB (`_TZE200_eegnwoyw`, model `TS0601`)

Sibling of 19-BCM500DS — **identical DP layout and workaround**.

| DP | Type | Attribute | Entity Type | Description |
|----|------|-----------|-------------|-------------|
| 1 | ENUM | `control` | Standard (cover) | Open (0) / Stop (1) / Close (2) |
| 2 | VALUE | `percent_control` | Standard (cover) | Set target position 0-100 % |
| 3 | VALUE | `percent_state` | Standard (cover) | Position report 0-100 % (read-only) |
| 5 | BOOL | `control_back` | Config (`switch`) | Motor reverse: Forward (0) / Reversed (1) |
| 10 | BITMAP | `fault` | Binary Sensor (DIAGNOSTIC) | Motor fault (device_class = PROBLEM) |
| 11 | VALUE | `time_total` | Sensor (DIAGNOSTIC) | Full-travel time 0-120000 ms → seconds (÷1000, DURATION) |

Same `ReversedControlCover` + `invert=True` as rmymn92d. Verified on 192.168.2.6 (2026-06-30).

---

### Tuya 21-TYZGTH1CH-D1RF (`_TZ3218_7fiyo3kv`, model `TS000F`)

Hybrid 1-channel temp/humidity controller: EP1 has Basic + **standard ZCL OnOff (0x0006)** + Tuya `0xEF00`. Sniffing confirmed the **relay is driven by standard ZCL OnOff**, not a DP — DP1 (`switch_1`) is an ACK-then-ignore status echo. The quirk uses `replaces_endpoint()` to re-type EP1 from On/Off Light to On/Off Switch so ZHA exposes the native OnOff as a `switch`.

| DP / Cluster | Type | Attribute | Entity Type | Description |
|--------------|------|-----------|-------------|-------------|
| ZCL 0x0006 | BOOL | `on_off` | `switch` | Relay On/Off (standard ZCL, bind + report kept) |
| DP 102 | VALUE | `temp_current` | Sensor | Current temperature -50…100 °C (scale 10 → ZCL 0.01 °C) |
| DP 103 | VALUE | `humidity_value` | Sensor | Current humidity 0-100 % (scale 100) |
| DP 115 | ENUM | `probe_type` | Sensor (DIAGNOSTIC) | None (0) / Temperature (1) / TempHumidity (2) / Soil (3), auto-detected |
| DP 14 | ENUM | `relay_status` | Config (`select`) | Power-on: Off (0) / On (1) / Memory (2) |
| DP 108 | VALUE | `temp_correction` | Config (`number`) | Temp offset -9…9 °C (×10, ×0.1) |
| DP 109 | VALUE | `hum_calibration` | Config (`number`) | Humidity offset -10…10 % |
| DP 112 | VALUE | `hum_sensitivity` | Config (`number`) | Humidity deadband 1-10 % |
| DP 113 | VALUE | `temp_sensitivity` | Config (`number`) | Temp deadband 0.1-1.0 °C (×10, ×0.1) |

**NOT** `skip_configuration()` — OnOff supports bind + reporting, so ZHA is left to configure on/off reporting (on change + max 900 s) and the relay pushes state changes. Alarm/limit/auto DPs are left as device-side logic (not exposed). Trimmed 2026-07-02 to keep only useful/working entities.

---

### WOOW WO_40116 (`_TZE204_dtzziy1e`, model `TS0601`)

24 GHz mmWave human-presence sensor with a built-in relay (通斷器), model **MTG275-ZB-RL** — the
**ceiling-mounted (吸頂式)** sibling of 33-WO_40117 (`_TZE204_clrdrnya`, MTG235-ZB-RL). The Tuya
thing-model is byte-for-byte identical (same 20 DPs, codes, ranges and scales), so this quirk
**mirrors the `_TZE204_clrdrnya` map verbatim**, changing only the manufacturer signature. The
native 0x0400 / 0x0406 clusters are Tuya placeholders; real radar data arrives over `0xEF00`, so
DP1 is routed to OccupancySensing and DP104 to IlluminanceMeasurement.

| DP | Type | Attribute | Entity Type | Description |
|----|------|-----------|-------------|-------------|
| 1 | ENUM | `presence_state` | Binary Sensor (occupancy) | None (0) / Presence (1), overlaid on 0x0406 |
| 2 | VALUE | `sensitivity` | Config (`number`) | Motion sensitivity 1-9 |
| 3 | VALUE | `near_detection` | Config (`number`) | Minimum range 0-10 m (scale 2) |
| 4 | VALUE | `far_detection` | Config (`number`) | Maximum range 1.5-10 m (scale 2) |
| 6 | ENUM | `checking_result` | Sensor (DIAGNOSTIC) | Self-test result (NEW vs upstream) |
| 9 | VALUE | `target_dis_closest` | Sensor | Target distance 0-10 m (scale 2) |
| 101 | VALUE | `confirm_delay` | Config (`number`) | Entry filter time 0-5 s (÷100) |
| 102 | VALUE | `fading_time` | Config (`number`) | Fading/hold time 5-1500 s |
| 104 | VALUE | `illuminance` | Sensor | Illuminance (÷10), overlaid on 0x0400 |
| 105 | VALUE | `trigger_sensitivity` | Config (`number`) | Entry sensitivity 1-7 |
| 106 | VALUE | `trigger_distance` | Config (`number`) | Entry distance indentation 0-10 m (scale 2) |
| 107 | ENUM | `relay_mode` | Config (`select`) | Breaker mode (Standard / Local only; force/none rejected) |
| 108 | ENUM | `relay_state` | Config (`select`) | Breaker status Off/On (manual On needs Standard mode) |
| 109 | ENUM | `running_sta` | Config (`select`) | Status indication LED |
| 110 | VALUE | `illumin_threshold` | Config (`number`) | Illuminance threshold 0-420 lux (scale 1) |
| 111 | ENUM | `relay_polarity` | Config (`select`) | Breaker polarity (NO only; NC rejected) |
| 112 | VALUE | `block_time` | Config (`number`) | Block time 0-60 s (scale 1) |
| 113 | ENUM | `param_result` | Sensor (DIAGNOSTIC) | Parameter-config result (NEW vs upstream) |
| 115 | ENUM | `sensor_ctrl` | Config (`select`) | Sensor mode (on/off/occupied/unoccupied) |

DP103 (`cli`, opaque) and DP114 (`resfacset`, destructive write-only factory reset) are not
exposed. Firmware-specific number minimums / omitted enum values are inherited from the verified
`_TZE204_clrdrnya` sibling and are to be re-confirmed on live MTG275 hardware. The inert
firmware/OTA `update` entity is suppressed.

---

### WOOW WO_50801_5 (`_TZ3000_9hadsgq9`, model `TS130F`)

Dry-contact curtain (position) module — 窗簾比例模組: three potential-free relays (Open / Stop /
Close) driving a 3/4-wire dry-contact curtain motor. Although the Tuya cloud models it as a `clkg`
curtain switch with datapoints, on Zigbee it is a **standard ZCL `WindowCovering` (0x0102)** device
— the gateway MCU translates the DPs ↔ ZCL — so ZHA builds a working `cover` **natively**. The
quirk fixes the inverted open/close and surfaces the manufacturer config attributes.

| Feature | Cluster | Attribute | Entity Type | Description |
|---------|---------|-----------|-------------|-------------|
| Cover | 0x0102 | `current_position_lift_percentage` (0x0008) + up_open / down_close / stop / go_to_lift_percentage | Standard (cover) | Open/close/stop/set_position. `WoowTS130FCover` swaps `up_open`↔`down_close` — this firmware ran them inverted (open drove to 0 %, close to 100 %) while `set_position` was correct; after the swap the buttons agree with the slider. |
| Motor Direction | 0x0102 | `motor_reversal` (0xF002) | Config (select) | Forward / Reversed — per-install physical motor reversal. |
| Calibration Time | 0x0102 | `calibration_time` (0xF003) | Config (number) | Full-travel time in **seconds** (1-900 s). The raw attribute is in **deciseconds** (raw 100 = 10.0 s, verified by timing), so `multiplier=0.1` converts read+write; `step=0.1` exposes the native 0.1 s granularity — **decimals are supported** (raw 105 = 10.5 s survived a restart). Writable at **any** cover position; the Tuya app's "fully close first" is a UI flow, not a firmware/ZCL constraint. |

> **Live-verified 2026-07-23** on ZHA 192.168.2.6 (`quirk_applied=True`). The OnOff (0x0006)
> attributes read `unsupported` and the Tuya DP7 `switch_backlight` has no reliable ZCL attribute on
> this variant, so **backlight is not exposed**. Hardware-only functions with **no Zigbee
> representation**: the board jog/latch (點動/自鎖) DIP switch, the self-powered kinetic-switch
> receiver socket, and the momentary 4-pin external-switch inputs.

**Tuya Cloud DP Map (for reference — transported as ZCL, not `0xEF00`):**

| DP ID | Name | Identifier | Type | Values → ZHA |
|-------|------|-----------|------|--------------|
| 1 | Control | `control` | Enum | open / stop / close / continue → WindowCovering commands |
| 2 | Position | `percent_control` | Value | 0-100 % → `current_position_lift_percentage` |
| 7 | Backlight | `switch_backlight` | Bool | panel LED (no reliable ZCL attribute → not exposed) |
| 8 | Motor direction | `control_back` | Enum | forward / back → `0xF002 motor_reversal` |
| 10 | Calibration | `quick_calibration_1` | Value | 1-900 s → `0xF003 calibration_time` (deciseconds) |

---

## Architecture

```mermaid
graph TB
    subgraph "Home Assistant"
        HA_ZHA[ZHA Integration]
        HA_ENTITIES["HA Entities<br/>(switch / cover / fan / light / select / number)"]
    end

    subgraph "WOOW ZHA Quirks"
        INIT["__init__.py<br/>Auto-loader"]
        QUIRKS["Quirk Modules<br/>(33 files)"]
    end

    subgraph "ZHA + zigpy"
        ZIGPY_REG["zigpy DEVICE_REGISTRY"]
    end

    subgraph "Zigbee Network"
        DEVICES["Zigbee Devices<br/>(Tuya MCU / ZCL)"]
    end

    HA_ZHA --> HA_ENTITIES
    INIT -->|"pkgutil.walk_packages()"| QUIRKS
    QUIRKS -->|"QuirkBuilder.add_to_registry()"| ZIGPY_REG
    ZIGPY_REG --> HA_ZHA
    HA_ZHA <--> DEVICES
```

### How It Works

1. **Auto-loading**: `__init__.py` uses `pkgutil.walk_packages()` to discover and import all quirk modules under `quirks/` directory at HA startup.

2. **Quirk Registration**: Each quirk module uses `QuirkBuilder` or `TuyaQuirkBuilder` fluent chain API to define device behavior and register into zigpy's `DEVICE_REGISTRY`.

3. **Entity Creation**: ZHA reads the quirk metadata (clusters, attributes, entity types) and creates appropriate HA entities (switches, covers, fans, lights, selects, numbers).

4. **Tuya MCU Bridge**: For TS0601 devices, custom ZCL clusters bridge between standard ZCL protocol and Tuya MCU DP commands on cluster `0xEF00`.

5. **Self-heal + orphan sweep**: HA's boot order is not guaranteed, so on some restarts ZHA restores its devices before this component's import-time registration lands and they come up with `quirk_applied=False` (a 3-gang switch appears as 3 *lights*). `quirk_heal.py` detects that once per start and reloads the ZHA config entry to re-create the devices against the now-populated registry — the old manual "reload ZHA integration", automated. A healthy boot is a complete no-op. `orphan_sweep.py` separately removes entity-registry rows left behind by a quirk change or a re-pair, but only when all four safety signals hold (ZHA platform, state `unavailable`, `restored=True`, and the owning device currently available), so a genuinely offline device is never touched.

6. **HA-core climate wrapper**: the AC/thermostat panels get a real `ClimateEntity` from `climate.py` instead of ZHA's own, which has no `fan_only`, no low/med/high fan and no presets. It wraps the quirk's own switch/select/number/sensor entities and hides them. Because everything it shows is second-hand, it treats the power switch as the only authority on off-vs-running, distinguishes a *missing* backing entity (ZHA rebuilding — ignore) from an *unavailable* one (device unreachable — go unavailable too), and backs the state-change subscription with a 60 s reconcile plus a 5 min watchdog that rebuilds a climate lost to a delete/re-pair. See `docs/adr/0001-backing-state-semantics.md`.

---

## Installation

### Quick Install (One-Click)

Click the button below to add this repository directly to HACS:

[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=WOOWTECH&repository=Woow_ha_zha_quirk_component&category=integration)

After adding, search for **WOOW ZHA Quirks** in HACS and click **Install**, restart Home Assistant, then add the integration from **Settings → Devices & Services → Add Integration → WOOW ZHA Quirks**.

### HACS (Manual Steps)

1. Open **HACS** in your Home Assistant
2. Click the top-right menu &rarr; **Custom repositories**
3. Enter `https://github.com/WOOWTECH/Woow_ha_zha_quirk_component`
4. Select category **Integration**
5. Search for **WOOW ZHA Quirks** &rarr; Install
6. Restart Home Assistant
7. Go to **Settings &rarr; Devices & Services &rarr; Add Integration**, search for **WOOW ZHA Quirks** and confirm

### Manual Installation

1. Download or clone this repository
2. Copy `custom_components/woow_zha_quirks/` to your HA `config/custom_components/`:

```
config/
└── custom_components/
    └── woow_zha_quirks/
        ├── __init__.py
        ├── manifest.json
        ├── services.yaml
        ├── climate.py
        ├── scene_activate.py
        ├── knob_rebind.py
        ├── relay_resync.py
        ├── light_effects.py
        ├── presence_defaults.py
        ├── quirk_priority.py
        ├── quirk_heal.py
        ├── orphan_sweep.py
        ├── const.py
        ├── config_flow.py
        ├── repairs.py
        ├── strings.json
        ├── translations/              # en, zh-Hant
        ├── brand/                     # HACS icon/logo images
        └── quirks/
            ├── __init__.py
            ├── simon_i7_s2100.py
            ├── ts0001_switch_TZ3000_tqlv4ug4.py
            └── ... (31 more quirk files)
```

3. Restart Home Assistant
4. Go to **Settings &rarr; Devices & Services &rarr; Add Integration**, search for **WOOW ZHA Quirks** and confirm

---

## Configuration

There is nothing to configure. Add the integration once from **Settings &rarr; Devices & Services
&rarr; Add Integration &rarr; WOOW ZHA Quirks** and confirm the single screen; only one entry is
possible. From then on the component automatically:

- Discovers and loads all quirk modules at startup
- Registers them into zigpy's device registry
- ZHA will match your devices to the correct quirk on next restart

### Upgrading from 1.3.x — action required

**1.4.0 removes setup through `configuration.yaml`.** The `woow_zha_quirks:` key no longer does
anything, and until you add the integration from the UI the runtime hooks (knob rebind, relay
re-sync, scene-switch activation, presence defaults, quirk self-heal, orphan sweep) and the
climate entities for the AC panels will not run.

If you left the `woow_zha_quirks:` line in `configuration.yaml`, Home Assistant shows a **repair**
notification after the upgrade — confirm it and the entry is created for you, then delete the
line. Otherwise add the integration manually from **Settings → Devices & Services**.

Your quirks themselves keep working throughout; only the hooks and the climate entities depend on
the entry. Reasoning and rejected alternatives: `docs/adr/0005-config-entry-setup.md`.

### Important Notes

- **No `custom_quirks_path` needed** — This component handles quirk loading automatically
- If you previously set `zha: custom_quirks_path:`, you can remove it (unless you have other quirks outside this package)
- Requires ZHA integration to be installed and configured
- Dependencies: `zha`, `zha-quirks`, `zigpy`

---

## Project Structure

```
Woow_ha_zha_quirk_component/
├── custom_components/
│   └── woow_zha_quirks/
│       ├── __init__.py                                     # Auto-loader (pkgutil.walk_packages)
│       ├── manifest.json                                   # HA component manifest
│       ├── services.yaml                                   # Service definitions (activate_scene_switches, rebind_knob, apply_presence_defaults, resync_relay)
│       ├── const.py                                         # Side-effect-free constants (imported by config_flow.py)
│       ├── config_flow.py                                   # UI setup (single entry, no options)
│       ├── repairs.py                                       # Repair flow migrating a 1.3.x YAML install
│       ├── climate.py                                      # HA-core climate platform (SM0308F/SM0308C wrappers)
│       ├── vrv.py                                          # VRV Indoor Units: discovery, state, reachability (TS0603)
│       ├── vrv_entities.py                                 # Their climate / fault / fault code entities (+ binary_sensor.py, sensor.py)
│       ├── scene_activate.py                               # Press-enablement hook: group+scene+bind (TS0034/TS0022 press → HA)
│       ├── knob_rebind.py                                  # Auto group-bind + rebind_knob service (58E8017 knob)
│       ├── relay_resync.py                                 # Relay state re-sync helper (21-TYZGTH1CH-D1RF)
│       ├── light_effects.py                                # Runtime patch adding 44 scene effects (GL-SPI-206P)
│       ├── presence_defaults.py                            # First-pair curated defaults + apply_presence_defaults service (WO_40117/WO_40116)
│       ├── quirk_priority.py                               # Guard: keeps woow v2 quirks ahead of competing upstream v2 quirks
│       ├── quirk_heal.py                                   # Boot-race safety net: one ZHA reload when a device came up unquirked
│       ├── orphan_sweep.py                                 # Removes entity-registry rows orphaned by a quirk change / re-pair
│       ├── brand/                                          # HACS brand images (icon.png, icon@2x.png, logo.png, logo@2x.png)
│       └── quirks/                                         # 37 quirk files (48 (manufacturer, model) signatures)
│           ├── __init__.py
│           ├── simon_58e8002_switch.py                     # Simon 2-58E8002 — 2-gang switch (_TZ2000_euqqstyrbiynph3m)
│           ├── simon_58e8017_knob.py                       # Simon 4-58E8017 — TS0034 rotary CCT knob controller
│           ├── simon_58e8021_switch.py                     # Simon 7-58E8021 — TS0034 6-gang panel as switches
│           ├── simon_i7_70e857ty_dimmer.py                 # Simon i7 17-70E857TY — TS1002 0-10V dimming remote
│           ├── simon_i7_s2100.py                           # Simon i7 S2100-1001..1004 + 3-70E8304 (5 signatures)
│           ├── simon_sm0301_curtain.py                     # Simon SM0301 — 1-CH curtain controller
│           ├── simon_sm0502_dimmer.py                      # Simon SM0502 — 2-gang dimmer
│           ├── sm0308c_climate_TZ2000_cykrrj2x.py          # Simon 8-58E7101 — SM0308C fan-coil thermostat
│           ├── sm0308f_climate_TZC200_qbuzgrdocufrqgdu.py  # Simon 14-66E7109TY — SM0308F HVAC/AC panel
│           ├── ts0001_switch_TZ3000_tqlv4ug4.py            # TS0001 single switch (+ tuucc0f5, voy7mbpw, 6m2xazd1 新版零火1開)
│           ├── ts0002_switch_TZ3000_denobasq.py            # TS0002 dual switch (+ vnzfigh4 新版零火2開, zbzxnuaq)
│           ├── ts0003_switch_TZ3000_e5iaacsp.py           # WOOW WO_50802_8 — TS0003 3-gang wiring module (Light→Switch)
│           ├── ts0003_switch_TZ3000_ip6y7jj0.py            # WOOW 新版零火智能開關-3開 — TS0003 3-gang (Light→Switch)
│           ├── ts0003_switch_TZ3002_wt4t1anwyef42zv4.py    # Simon 11-241E8003TY — TS0003 3-gang (Light→Switch)
│           ├── ts0003_switch_TZ3210_z9wuslixqsbfizut.py    # Simon 6-66E8003 — TS0003 3-gang switch
│           ├── ts0022_scene_switch_TZ3000_klkkwshz.py      # Tuya 12-70E8306 — TS0022 2-gang scene switch
│           ├── ts0052_dimmer_TZ3002_cqpubrcz.py            # Simon 241E8016TY — TS0052 2-gang dimmer (built to fw 132)
│           ├── ts0502b_cct_TZ3000_yeygk4hw.py              # TS0502B CCT dimmable light
│           ├── ts000f_temphum_ctrl_TZ3218_7fiyo3kv.py      # Tuya 21-TYZGTH1CH-D1RF — TS000F temp/humidity ctrl
│           ├── ts0603_vrv_TZE208_7aovt83n.py               # Maisi ProAir X10 — TS0603 VRV-To-Zigbee-Controller
│           ├── ts0601_cover_TZE200_eegnwoyw.py             # Tuya 20-BCM100DB — curtain track
│           ├── ts0601_cover_TZE200_fzo2pocs.py             # Zemismart 18-ZM25TQ — roller shade motor
│           ├── ts0601_cover_TZE200_rmymn92d.py             # Tuya 19-BCM500DS — curtain track
│           ├── ts0601_cover_TZE284_qxjkdfyt.py             # Roller shade motor
│           ├── ts0601_fan_TZE200_hmgktzj2.py               # Ceiling fan + light
│           ├── ts0601_light_TZE284_gt5al3bl.py             # Gledopto GL-SPI-206P SPI LED controller
│           ├── ts0601_presence_TZE204_clrdrnya.py          # WOOW WO_40117 — TS0601 mmWave presence + relay
│           ├── ts0601_presence_TZE204_dtzziy1e.py          # WOOW WO_40116 — TS0601 mmWave presence (ceiling), clrdrnya sibling
│           ├── ts0601_switch_TZE200_fwowfefu.py            # WOOW WO_50802_5 — TS0601 2-gang wiring module
│           ├── ts0601_switch_TZE204_k7v0eqke.py            # 3-gang screen switch
│           ├── ts0601_switch_TZE204_wwaeqnrf.py            # 4-gang screen switch
│           ├── ts0726_scene_switch_TZ3002_v0xabl0o.py      # Simon 9-241E8008TY — TS0726 4-gang panel as switches
│           ├── ts0726_scene_switch_TZ3210_5nd2aydx.py      # Simon 10-66E8025 — TS0726 8-gang panel
│           ├── ts110d_dimmer_TZ3210_1znecg8a.py            # Simon 15-66E8015 — TS110D 1-gang dimmer
│           ├── ts130f_cover_TZ3000_9hadsgq9.py             # WOOW WO_50801_5 — TS130F dry-contact curtain module
│           └── tuya_cover_nogaemzt.py                      # Tuya curtain track motor
│
├── docs/
│   ├── adr/                                                # Architecture decision records
│   ├── agents/                                             # Agent skill docs (issue tracker, triage labels, domain)
│   ├── simon-product/                                      # Per-SKU sniff findings
│   └── woow-product/
├── tests/                                                  # pytest suite (climate platform state handling)
├── CONTEXT.md                                              # Domain glossary (the four meanings of "scene", gang/gang-mode, …)
├── hacs.json                                               # HACS metadata
├── LICENSE                                                 # MIT License
└── README.md                                               # This file
```

---

## Development

### Prerequisites

- Home Assistant 2026.3+ (2026.7 / zha 2.0 supported, with a 2026.3 fallback path)
- Python 3.12+
- ZHA integration configured with a Zigbee coordinator
- `zha-quirks` and `zigpy` packages

### Adding a New Quirk

1. Create a new Python file in `custom_components/woow_zha_quirks/quirks/`
2. Use the `QuirkBuilder` or `TuyaQuirkBuilder` fluent API:

```python
from zigpy.quirks.v2 import EntityType
from zhaquirks.tuya.builder import TuyaQuirkBuilder

(
    TuyaQuirkBuilder("_MANUFACTURER_ID", "MODEL")
    .tuya_switch(dp_id=1, attribute_name="on_off", ...)
    .tuya_enum(dp_id=2, attribute_name="mode", enum_class=MyEnum, ...)
    .skip_configuration()
    .add_to_registry()
)
```

3. Restart Home Assistant — the auto-loader picks up new files automatically

### Tests

```bash
pytest tests/
```

`tests/` covers `climate.py`, the one module with logic worth testing off-device. It needs no Home Assistant install: `tests/conftest.py` stubs the handful of HA names `climate.py` imports and loads the module straight from its path, so the integration's `__init__.py` never runs.

---

## License

This project is licensed under the [MIT License](LICENSE).

---

<p align="center">
  Made with &#10084; by <a href="https://github.com/WOOWTECH">WOOWTECH</a>
</p>

---

## Running the tests

Two suites, deliberately separate — `tests/standalone/conftest.py` stubs `homeassistant.*`
into `sys.modules`, so it cannot share a process with a real Home Assistant.

```bash
# Fast, no dependencies: quirk logic and the climate wrapper's state machine
pytest tests/standalone

# Setup mechanism against a real Home Assistant (needs Linux + Python 3.14)
pip install -r requirements-test.txt
pytest tests/ha
```

`tests/ha` cannot run on Windows: `homeassistant.runner` imports `fcntl`. Use WSL, a
container, or CI.
