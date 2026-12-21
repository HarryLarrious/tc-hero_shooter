# Design

## A match

Two teams of five. Everybody chooses a character, one of each a team. Each
round starts with a buy phase (30 seconds, 45 at the start of a half) behind
energy barriers. Then attackers have 100 seconds to plant the charge on site A
or B. Planting takes 4 seconds. A planted charge blows after 45 seconds;
defusing takes 7, with a checkpoint half way. Both need you to stand still. A side also wins by eliminating
the other, unless the charge is down. Sides swap after 12 rounds. First to 13,
two ahead after 12-12.

Money: 800 to start, 3000 for a win, 1900 / 2400 / 2900 for losses in a row,
200 a kill, 300 each for a plant, 9000 at most. Attackers who run out of time
and live get 1000.

Nobody can sprint. Walking speed depends on what's in hand; the knife is
fastest. Minecraft widens the view a little with speed: *FOV Effects* in its
video or accessibility options turns that off.

## Characters

| | Role | 4 | 5 | 6 (signature) | 7 (ultimate) |
| --- | --- | --- | --- | --- | --- |
| **Ember** | Duelist | Flare: a thrown flash | Cinder Flask: fire for 5 s | Kindle: heals 50 | Wildfire (7): 10 s of faster fire and reloads, kills heal |
| **Gale** | Duelist | Cloudlet: small smoke, 4.5 s | Updraft: a high jump | Tailwind: a dash | Kite Knives (8): five precise throwing knives |
| **Lumen** | Initiator | Shockbolt: slows and shakes aim | Glare: a close flash through walls | Beacon Dart: marks enemies it can see | First Light (8): marks everybody three times |
| **Nimbus** | Controller | Downpour: slowing field | Static Front: a blinding wave through walls | Cloudbank: smoke for 15 s | Thunderhead (7): a storm over an area |
| **Rook** | Sentinel | Bulkhead: a wall for 30 s | Tripline: a hidden trap | Patch Up: heals an ally 100 or himself 50 | Second Wind (8): revives an ally |

4 and 5 are bought. The duelists' signatures come back with two kills, the
others' after 40 seconds. Ultimate points come from kills, deaths, plants and
defuses.

They are plain player skins, painted by `tools/gen_characters.py`, in an attack
(orange) and a defence (teal) version.

## Weapons

Prices, fire rates, magazines, reloads, equip times, first-shot spread, zoom,
pellets and damage by range are VALORANT's published values, read from
valorant-api.com on 2026-12-21. Names and models are our own.

| Ours | Theirs | Ours | Theirs |
| --- | --- | --- | --- |
| Pip | Classic | Terrier | Bulldog |
| Stub | Shorty | Picket | Guardian |
| Rattle | Frenzy | Wraith | Phantom |
| Hush | Ghost | Corsair | Vandal |
| Drifter | Bandit | Rampart | Warden |
| Magnate | Sheriff | Longbow | Marshal |
| Hornet | Stinger | Twinshot | Outlaw |
| Shade | Spectre | Skylance | Operator |
| Mule | Bucky | Grinder | Ares |
| Verdict | Judge | Leviathan | Odin |

**Tuned here, not published anywhere:** the spread moving and jumping add, how
far a spray climbs and sways, spread gained during a spray, spare ammunition and
walking speeds. They are in `MOVE`, `CLIMB`, `KICK` and `SPEED` in
`tools/gen_weapons.py`. The shape is theirs: sprays climb almost straight, then
swing from side to side, and which way they swing is random.

Left out for now: the alternate fire of the Pip and Mule, and shooting through
walls.
