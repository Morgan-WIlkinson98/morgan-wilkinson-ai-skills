---
description: "Rules for the OSSM-hardware repo — apply when the working directory is /Users/morganwilkinson/Development/OSSM-hardware or its OSSM-hardware-wt/* worktrees"
trigger: model_decision
---

# OSSM-hardware — repo context

Repo-specific operational context moved here from the repo's former
AGENTS.md, Software/CLAUDE.md, `.cursor/rules/branch-workflow.mdc`, and
Software/.cursor/rules/*.mdc (all removed).

**This is an upstream community repo** — remote `KinkyMakers/OSSM-hardware`.
It follows the upstream project's `staging` → `main` workflow, NOT the
global feature/`dev`/changelog pipeline. `CONTRIBUTING.md` is the
community's own contributor doc and stays authoritative; repo conventions
here intentionally differ from the global ruleset.

## Branch and release policy

- Persistent branches are lowercase `staging` and `main`.
- Fetch `origin` before branching. Start feature and release work from
  `origin/staging`, then open the pull request back into `staging`.
- Only urgent production bug fixes may target `main` directly. Start them
  from `origin/main`, open the pull request into `main`, and make the
  standalone word `hotfix` the first word of the PR title
  (case-insensitive).
- Promote normal releases with a same-repository `staging` to `main` pull
  request only after every required build, unit, integration,
  artifact-verification, and OSSM hardware validation succeeds.
- Immediately merge every main hotfix back into `staging` with a `main`
  to `staging` pull request.
- Squash feature and hotfix pull requests into one focused commit with a
  concise, imperative title. Merge long-lived branch synchronization pull
  requests (`staging` to `main` and `main` to `staging`) with a merge
  commit; never squash or rebase them.
- Use matching branch names and linked pull requests for changes spanning
  RAD App or another firmware repository.
- Staging firmware reports the `staging` track and checks
  `https://staging.researchanddesire.com`. Main firmware reports `main`
  and checks `https://dashboard.researchanddesire.com`.
- Firmware is update-eligible only after its immutable Supabase artifacts
  and all required validation records verify. Missing hardware runners
  leave a release in `validating`; never bypass a gate.

## Development safety

- Preserve the dedicated TLS/update task and MQTT pause behavior. Keep
  update protocol, checksum, reboot, and rollback behavior covered by
  native tests.
- Never commit credentials, WiFi passwords, local build products, or
  generated secrets.

## Agent workflow rules (from former Software/CLAUDE.md)

- Never commit changes automatically — let the user review and commit
  manually.
- Before making any code edit, explicitly state what the change does,
  what the side effects are, and what areas are affected. Wait for
  explicit approval before editing any file.
- Be opinionated but explain reasoning.
- If you learn something new about this project, add it to this profile.
- Always verify state machine transitions when modifying device behavior.
- Never commit credentials or WiFi passwords.
- State machine (`Software/src/ossm/OSSM.h`) is the single source of
  truth for device behavior.
- Display access must use mutex protection.
- Homing calibration must complete before any operation mode can start.
- Speed knob preflight check is a safety requirement — don't bypass it.
- BLE disconnect must always trigger gradual ramp-down, never instant
  stop.
- StrokeEngine keepout boundaries are safety-critical — respect them.

## Firmware overview (from former Software/CLAUDE.md)

OSSM (Open Source Sex Machine) is an ESP32-based stepper motor device
firmware. It drives a linear actuator with pattern-based motion control,
BLE remote control, an OLED display, and rotary encoder UI. Built with
PlatformIO, Arduino framework, and Boost.SML state machine. Communicates
with the RAD Dashboard via BLE and WiFi.

### Tech stack

- **MCU:** ESP32 (esp32dev, platform espressif32@6.3.2)
- **Framework:** Arduino + FreeRTOS
- **C++ Standard:** C++17 (gnu++17)
- **State Machine:** Boost.SML (header-only, `include/boost/sml.hpp`)
- **Motor:** FastAccelStepper (trapezoidal acceleration)
- **Display:** U8g2 (128x64 SSD1306 OLED)
- **BLE:** NimBLE-Arduino 2.1.2
- **LED:** FastLED (WS2812B status indicator)
- **Build:** PlatformIO with 5 environments (development, developmentAJ,
  staging, production, test)

### Quick commands

```bash
pio run -e development            # Build development
pio run -e development -t upload  # Build + upload
pio run -e development -t monitor # Serial monitor (115200 baud)
pio run -e test -t test           # Run unit tests (native platform)
pio check                         # Run clang-tidy static analysis
```

### Project structure (`Software/`)

- `platformio.ini` — build config (5 environments)
- `pre_build_script.py` — build-time version injection (`SW_VERSION` from
  environment or GITHUB_ENV)
- `src/main.cpp` — entry point, FreeRTOS task creation
- `src/ossm/` — core state machine & operation modes (`OSSM.h` is the
  main class + Boost.SML state machine, ~515 lines; plus
  StrokeEngine/SimplePenetration/Homing/PlayControls/PatternControls/
  Menu/WiFi/Update/Preflight/Help .cpp files)
- `src/services/` — hardware abstraction (board, stepper, display,
  encoder, led, WiFiManager, communication/nimble.cpp + queue.h)
- `src/constants/` — Pins.h (all GPIO), Config.h, Menu.h, UserConfig.h
- `src/command/commands.hpp` — BLE command parsing
- `src/structs/SettingPercents.h` — global settings
- `src/utils/` — RecursiveMutex, StateLogger, StrokeEngineHelper,
  analog.h, ble.h
- `src/extensions/` — library extensions
- `lib/StrokeEngine/` — custom motion control library
- `include/boost/sml.hpp` — state machine library
- `test/` — unit tests (Unity + ArduinoFake)

### Hardware pin map

| Function          | Pin(s)          | Notes                          |
|-------------------|-----------------|--------------------------------|
| STEP signal       | 14              | Stepper pulse output           |
| DIR signal        | 27              | Stepper direction              |
| Motor Enable      | 26              | Stepper enable (active low)    |
| Home Switch       | 12              | Homing/calibration endstop     |
| Display SCL       | 19              | I2C clock (shared w/ E-stop)   |
| Display SDA       | 21              | I2C data                       |
| RGB LED           | 25              | WS2812B status LED             |
| Speed Pot (ADC)   | 34              | Analog speed knob              |
| Current Sensor    | 36              | Analog current monitoring      |
| Encoder Switch    | 35              | Rotary encoder button          |
| Encoder A         | 18              | Rotary encoder phase A         |
| Encoder B         | 5               | Rotary encoder phase B         |
| WiFi Reset        | 23              | WiFi config reset button       |
| Expansion         | 2, 15, 22, 33   | Unused GPIO                    |

### Key patterns

- **State machine (Boost.SML)**: `idle → homing → menu → operation modes
  → error`. Operation modes: `simplePenetration`, `strokeEngine`,
  `streaming`; support states `update`, `wifi`, `error`, `help`. Thread
  safety via `sml::thread_safe<ESP32RecursiveMutex>`; `StateLogger`
  traces all events/guards/actions/transitions. Guards validate stroke
  length and speed knob position before transitions.
- **FreeRTOS tasks**: button polling (high, 25ms), NimBLE init (deferred
  until menu.idle), motor control (separate task per mode), display
  header updates.
- **Motor control modes**: StrokeEngine (7 built-in patterns —
  SimpleStroke, TeasingPounding, RoboStroke, HalfnHalf, Deeper, StopNGo,
  Insist; speed BLE 0-100% ×3 = strokes/min; stroke/depth % → mm via
  calibrated stroke length; sensation −100..100 pattern modifier),
  SimplePenetration (pure linear oscillation), Streaming (real-time
  `stream:POS:TIME`).
- **StrokeEngine library** (`lib/StrokeEngine/`): own state machine
  `UNDEFINED → READY → PATTERN / SETUPDEPTH / STREAMING`; trapezoidal
  acceleration; `physicalTravel` + `keepoutBoundary` mm; `maxSpeed`,
  `maxAcceleration`, `stepsPerMillimeter`.
- **BLE protocol**: service UUID `522b443a-4f53-534d-0001-420badbabe69`;
  characteristics Command 0x1000 (write), State 0x2000 (read/notify),
  Patterns 0x3000 (read), GPIO 0x4000 (read). Commands `go:{mode}`,
  `set:{param}:{value}`, `stream:{pos}:{time}`. Safety: speed ramps down
  over 2s on BLE disconnect.
- **Settings**: `SettingPercents { speed, stroke, sensation, depth,
  pattern, speedKnob, speedBLE? }` all 0–100%.
- **Safety features**: speed-knob-zero preflight, long-press e-stop,
  2s BLE-disconnect ramp-down, keepout soft endstops, required homing.

### Build configuration

| Env           | Debug | Platform         | Notable flags                                   |
|---------------|-------|------------------|-------------------------------------------------|
| development   | 4     | espressif32@6.3.2| `DEBUG_TALKATIVE`, `PRETEND_TO_BE_FLESHY_THRUST_SYNC` |
| developmentAJ | 4     | espressif32      | Custom hardware, hardcoded WiFi                 |
| staging       | 1     | espressif32      | `PRETEND_TO_BE_FLESHY_THRUST_SYNC`              |
| production    | 0     | espressif32      | `PRETEND_TO_BE_FLESHY_THRUST_SYNC`              |
| test          | 0     | native           | `UNITY_INCLUDE_DOUBLE`, ArduinoFake             |

Uses `min_spiffs.csv` (PlatformIO minimal SPIFFS partition).

### Libraries

| Library                  | Version   | Purpose                  |
|--------------------------|-----------|--------------------------|
| NimBLE-Arduino           | ^2.1.2    | BLE stack                |
| FastAccelStepper         | ^0.30.13  | Stepper motor control    |
| U8g2                     | ^2.35.8   | OLED display (SSD1306)   |
| FastLED                  | ^3.6.0    | RGB LED status           |
| ArduinoJson              | latest    | JSON parsing             |
| QRCode                   | ^0.0.1    | QR code generation       |
| Ai Esp32 Rotary Encoder  | ^1.6      | Rotary encoder           |
| OneButton                | ^2.5.0    | Button debouncing        |
| WiFiManager (git)        | latest    | WiFi config portal       |
| ArduinoFake              | ^0.4.0    | Test mocking (test only) |

### Testing

- **Unit tests (native, no hardware):** Unity + ArduinoFake;
  `pio test -e test`.
- **Hardware tests (USB-connected OSSM):** env `hw_test` (extends
  `development`, builds full `src/`); `pio test -e hw_test`, or
  `-f test_hw_smoke` for one suite. Suites: `test_hw_smoke`,
  `test_hw_homing`, `test_hw_homing_error`, `test_hw_pairing`,
  `test_hw_state_machine`, `test_hw_wifi`. `test_hw_homing` moves the
  motor — keep the rail clear.
- C++ formatting via `clang-format` (`.clang-format` in `Software/`) +
  pre-commit hooks (`.pre-commit-config.yaml`); `.editorconfig` for
  indentation/encoding.

## ESP32 logging conventions (from former esp32-logging.mdc, globs `*.cpp,*.h,*.hpp`)

- Use ESP32's native macros by level: `ESP_LOGE`, `ESP_LOGW`, `ESP_LOGI`,
  `ESP_LOGD`, `ESP_LOGV` — never `printf`/`Serial.print` for debug
  output.
- All log tags are defined in `src/constants/LogTags.h` as
  `static const char* TAG_NAME = "ModuleName";` — short (4–8 chars),
  UPPERCASE. Existing: `STARTUP_TAG`, `STATE_MACHINE_TAG`, `UPDATE_TAG`.
- Include context in messages; use format strings for all parameters
  (never String concatenation inside log calls); use `ESP_LOGV` for very
  frequent logs; gate expensive debug builds behind
  `ESP_LOG_LEVEL_IS_ON`.
- Never log sensitive information.
- Log levels via `CORE_DEBUG_LEVEL` in `platformio.ini`: development=4,
  staging=1, production=0. Messages live in flash, not RAM.

## PROGMEM string conventions (from former progmem-strings.mdc, globs `*.cpp,*.h,*.hpp`)

- Store constant strings in PROGMEM to conserve RAM:
  `static const char name[] PROGMEM = "text";` — individual declarations
  for language/UI strings (`src/constants/copy/en-us.h`, `fr.h`,
  `src/structs/LanguageStruct.h`), command prefixes/config strings
  (`src/command/commands.hpp`, use `FPSTR()` for String ops), and
  hardcoded display strings (`OSSM.cpp`, `OSSM.Update.cpp`).
- **Do NOT use `F()` unless specifically requested.**
- Structs use `const char*` pointers, not `String` objects.
- Pass Arduino Strings by reference: `const String&` read-only, `String&`
  mutable — never by value.
- Never call `.c_str()` on a PROGMEM string; never store constant strings
  as `String` or plain `const char*` (both use RAM).

## Mintlify docs conventions (from former mint.mdc, apply:false)

- Code examples: complete, runnable, realistic data, proper error
  handling, expected outputs, language + filename, no real API keys.
- API docs: all params documented (optional too), success + error
  responses with realistic data, rate limits, auth examples, HTTP status
  codes, full request/response cycles.
- Accessibility: descriptive alt text, actionable link text (no "click
  here"), H2-first heading hierarchy, keyboard nav, contrast, scannable
  structure.
- Component selection: Steps for procedures; Tabs for platform variants;
  CodeGroup for multi-language; Accordions for progressive disclosure;
  RequestExample/ResponseExample for API endpoints; ParamField /
  ResponseField for API fields; Expandable for nested properties.

## Worktree setup

- build: `pio run -e development`   # PlatformIO installs toolchain + libs on first build (Software/)
