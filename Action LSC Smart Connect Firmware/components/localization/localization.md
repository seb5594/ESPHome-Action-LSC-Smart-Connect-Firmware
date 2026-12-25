# localization

Shows the names of all entities in the language chosen on the device, from one firmware.

ESPHome reads the YAML with the English texts (`lib/translations/en.yaml`). The entity IDs and the keys Home
Assistant tells entities apart by follow from those names and stay English. This component holds the translations
of every other language (`lib/translations/<code>.yaml`) as tables in the flash and, while the device starts,
replaces the name of each entity with the translated one. The language is kept in the flash, the
"Firmware Language" select stores it and restarts the device (Home Assistant has to read the names again).

```yaml
external_components:
  - source: Action LSC Smart Connect Firmware/components
    components: [localization]

localization:
  id: localization_hub
  default_language: en        # until one is chosen, a code of lib/translations

select:
  - platform: localization    # options: the languages found, English first
    name: Firmware Language
```

- `default_language` (default `en`): the code of the language until one is chosen on the device. Home Assistant
  makes the entity IDs from the names it sees when it adopts a device, so only change this if the IDs should come
  from that language.
- `translations_dir` (optional): the folder with `en.yaml`, `de.yaml`, ... relative to the ESPHome folder. By default
  `lib/translations` of this project, found from the folder of the component.

## What is translated

- The name of every entity (sensors, switches, buttons, lights, selects, updates, ...), by its English text. A
  name that ends in a number (`Socket 2`) is translated without the number and keeps it.
- The texts the Action Smart-Home Custom Firmware shows in its status sensor (`esphome::localization::tr()`).

Not translated, because the firmware compares against them: select options, the names of light effects. Names
that have no entry in the translation stay English.

Each language holds only the names this firmware has: while ESPHome builds the firmware, a translation is kept
when its English text occurs somewhere in the configuration (a name, a text in a lambda). A plug gets a few dozen
entries per language, not the effect names of all lights.

A text that two keys translate differently ("Light" as a kind of device and as a name) takes the translation of
the first key in `en.yaml`.

## In your own code

```yaml
lambda: return std::string(esphome::localization::tr("Uptime"));
```

returns the translation in the active language, or the text itself.

## How the name is replaced

ESPHome offers no way to change the name of an entity after it has been registered, and `EntityBase::name_` is
not accessible. The component takes a pointer to that member through an explicit template instantiation, which
the language allows for private members, and assigns the translated string once in `setup()`, before the API, the
web server or MQTT read the names. The hash that is the key of an entity is computed at compile time from the
English name and is not touched. This depends on the layout of `EntityBase`: an ESPHome release that moves the
name (or computes the key from it at runtime) can break the build or the keys, check the CI and a real device after
raising the ESPHome version.

Tests: `tests/test_localization.py` (the tables), the C++ builds with the devices in `validate.yml`.
