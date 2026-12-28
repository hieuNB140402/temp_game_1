# 15. The tutorial and its cutscenes (PLAN Task 20.155)

A new player goes from the splash to stage 1-1 without a dead end; everybody else never meets it unless he asks for it in the settings.

## The way (`scenes/tutorial/TutorialFlow.gd`, save key `tutorial`)

`LANG > NIGHT > FIGHT > LEGION > GEAR > SKILLS > PLAY > GATE > DONE`; the step is saved, so closing the game begins the same part again.

| Step | Where | What |
|---|---|---|
| LANG | `Story.tscn` | the five languages once, English first and Vietnamese last, none lit (`StoryBoard`) |
| NIGHT, LEGION, GATE | `Story.tscn` | a cutscene (`Cutscene`) |
| FIGHT | the battle, mode `TUTORIAL` | the teaching fight (`TutorialCoach`) |
| GEAR, SKILLS, PLAY | Home | `HomeGuide`: wear the sword, see the skills, press PLAY |
| DONE | | the gate is behind him, stage 1-1 starts |

- Only `Splash` sends a player to `Story.tscn` (its own list of steps: scripts of `scenes/boot/` name no other class). A test or tool that opens `MainHome` with a new save is not disturbed.
- An old save has no `tutorial`: `SaveMigration.no_tutorial` marks it DONE with every introduction seen, before the defaults are merged.
- The gift is one `eq_sword_r`, given after the legion or by any skip, once (`gift`). No Gold, no Gems. Measured on 1-1 with the three free skills (120 fights each): ATK 48 > 60, actions 2.9 > 2.5 (normal), 5.6 > 4.7 (elite), 6.8 > 6.1 (last); the enemies were left as they are (the owner). `WEAR=eq_sword_r` in `combat_sim.gd`.
- SKIP: a cutscene asks once (go on, this scene, the whole tutorial), the fight asks through the pause board, Home does not ask.
- REPLAY THE TUTORIAL in the settings: `TutorialFlow.again` runs the three cutscenes and the fight, saves nothing, gives nothing.
- After it, SHOP, QUESTS, the ARCHIVE and UPGRADE say one line the first time they open (`HomeGuide.FIRST`, `seen`). A new such screen needs its line there and its name in `TutorialFlow.LOOKS` and `no_tutorial`.
- The first fight with a rule of its own (2-1, or a mode met before it): `RulesGuide` lights the scroll beside the Perfect bar at the hero's turn; the press opens the rules and puts `RULES` in `seen` (Task 20.218, `test_rules_guide`).

## The teaching fight (`data/tutorial.json`, `TutorialCoach`, `TutorialVeil`, `TutorialLine`)

Aldric with his three free skills against one Gargoyle; he cannot fall. Nine steps, each a row: the basic attack, PARRY and its counter, a skill for AP, DODGE, what the Break bar is (`tell`: it fills until a tap), a heavy blow that fills the Break gauge, two parries at full speed (`alone`), the stagger, the ultimate.
The veil darkens all but the lit button and swallows every other touch. `TutorialGuard` does the same between the lessons and for the keys (Task 20.217), and a lesson takes no press in its first 0.35 s. `TutorialNeeds` keeps the Break bar under 75% before its lesson, or EXECUTE would never come. An enemy blow slows, then halts 42 ms before it lands until the right button is pressed; `alone` does not halt until he has failed twice.
It halts with `Engine.time_scale` near 0: what must go on meanwhile counts real time.

## The cutscenes (`data/cutscenes.json`, `Cutscene`, `CutsceneStage`, `CutsceneSky`, `CutsceneGate`)

`night` (31 s: the sun goes out, Aldric takes the black lightning on his shield, his men fall), `legion` (15 s: they rise from the ash behind him), `gate` (18 s: he breaks the bar put on from outside; within, the light creeps down the scratches). Played by the game's own rigs in a SubViewport; a beat is a row of data with its line, its moves and its sounds. A tap goes to the end of the beat.
The gate is `assets/sprites/tutorial/gate.png`, painted by `art_src/tutorial/gate.py` with the kit of `art_src/ui_modes/event_props.py`.

The owner's taste: the lightning fierce (two bolts first, the last nearly twice as large); the gate tall, detailed and of the Order (dead sun, black sword, hooded statues, wax seals); nothing may simply appear: the scratches are found by the light. It is night everywhere since the Black Eclipse.

### The narrator

English for everyone, the captions in the player's language. Made on this machine by `tools/audio/narrate.py` with Kokoro-82M (Apache 2.0; 0.6 `am_michael` + 0.4 `am_onyx`, lowered, a little stone room): `assets/audio/voice/vo_<scene>_<beat>.wav`. The music steps back during a scene. Change a line: change it in `cutscenes.json`, run the script (its header says what it needs), import, check the beat is still longer than the voice.

## The ending of the campaign (`scenes/tutorial/Ending.gd`, PLAN Task 20.164)

Scenes `end_*` of `cutscenes.json`; `Ending.PARTS` says which ones a hero has: `end_morning`, `end_gate`, `end_rest` (Aldric lets his own men go in his part instead), `end_<hero>`, whose last beat carries the cue `title`. 29 to 32 s.

- `RunEnd.victory` asks `Ending.due` before the win is written (5-5, not cleared yet), writes it, plays the ending over the HUD, and opens the result on `over`. So a game closed in the middle has lost nothing, and no save key is needed. A second win never shows it.
- SKIP and Back ask once and skip all of it. `ArchiveChronicle` plays it again at passage 5-5 with the hero in use.
- A new hero needs a row in `PARTS`, a scene, its lines read and translated (`test_ending` checks).
- Art: `art_src/tutorial/ending.py` (altar, the crumbling soldiers, day moon, soft sun; usage in the header), then `pack.py` on the sheets. The Samurai's clip `morning`: `art_src/hero_samurai64/rig/tools/clips/morning.py`.
- The owner's taste: about 30 s, a small soft sun without fire, nobody gets up in one frame.

## Checking

`test_tutorial` (the fight), `test_tutorial_flow` (the whole way by finger, every resume, skips, replay, old save, introductions; `PART=WAY|SKIP|MORE`), both `--fixed-fps 60`.
`test_ending` (`--fixed-fps 60`).
Sound (Task 20.222): `TutorialCoach._sounds(speed)` puts the sounds of the fight at the speed of the lesson (0.4 before the halt, 0 in it, 1 as it is answered) through `SfxPace`; the fight always plays with the sounds of its own hero (`AudioManager.fighter`).

Films: `tools/rig/tutorial_shot.gd`, `cutscene_shot.gd`, `home_guide_shot.gd`, the ending with sound `ending_sound.gd` (`HERO=<id>`).
