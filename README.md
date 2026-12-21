# Zephyr (tc-hero_shooter)

A 5v5 bomb-defuse hero shooter for DiamondFire, written in
[Terracotta](https://github.com/Owlfroggy/terracotta) (1.0.0-beta). Heavily
inspired by VALORANT: buy, plant or defuse, first to 13.

How the game works, the characters and where every number comes from:
[docs/design.md](docs/design.md).

## Layout

| Path | What |
| --- | --- |
| `src/game/` | State, rounds and money, parties and queue, HUD, practice range, events |
| `src/combat/` | Guns, spray and spread, damage |
| `src/heroes/` | The five characters and their abilities |
| `src/rig/` | The characters you see: a player rig on item displays (from tc-dungeon_quest) |
| `src/ui/` | Menus: screen-locked displays, a cursor that follows your look |
| `src/map/` | Barriers, sites, the charge |
| `src/generated/` | Written by `tools/`; don't edit |
| `pack/` | The resource pack: skins, guns, shaders |
| `maps/zephyr_dock.py` | The map, as a tc-builder script |
| `tools/` | Generators, checks and the pack builder |

## Changing things

```bash
python3 tools/gen_weapons.py      # gun stats, models, sprays   -> build/weapons.png
python3 tools/gen_clips.py        # rig animations
python3 tools/gen_characters.py   # skins and portraits         -> build/characters.png
python3 tools/gen_ui.py           # interface and effect textures
python3 tools/build_pack.py       # check every shader, build the zip; --publish puts it online
~/Projects/mcp_servers/tc-builder/.venv/bin/python tools/gen_map.py   # barriers and spawns from the map's blocks
~/.claude/skills/terracotta/scripts/tc-check.sh .                     # compile
```

The generators need Python with numpy and Pillow, and the pack check needs
`glslc`. After publishing a pack, send the plot code again: it holds the
pack's address.

## On the plot

The map stands with its 0, 0, 0 at plot 400, 100, 140, the practice range at
400, 100, 330. `python3 tools/send.py` sends the code that changed since last
time (`--all` for all of it).

Players use the menu, or type `@menu`, `@accept` (a party invitation) or
`@pack` (the resource pack again). Builders of the plot also have:

| Command | What |
| --- | --- |
| `@start`, `@stop` | A match now, even alone; end it |
| `@skip`, `@win` | End the phase; take the round |
| `@half`, `@last` | Jump to round 12; to match point |
| `@goto a`, `@goto b`, `@swap` | Stand on a site; change sides |
| `@hit`, `@blind`, `@mirror` | Hurt or flash yourself; see your own rig |
| `@debug` | CPU use, loops, the state of your rig |
| `@range build` | Build the practice range, once |
