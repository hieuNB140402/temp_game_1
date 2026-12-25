# 14 — Hero levels (2026-12-24)

Each hero has a level of his own, 1 to 30, and one point a level (29 in all) for ATK, HP, DEF or crit rate. Data: `data/hero_levels.json`; code: `autoload/HeroLevels.gd`
(static, like `ArchiveBook`); screen: `scenes/home/StatsDialog.gd` (the STATS button; a board from the foot since Task 20.106, `PipRail` marks each point); the card at the end of a run: `scenes/battle/ExpCard.gd`, its light `ExpCardFx.gd`; the bar: `scenes/ui/LevelBar.gd`.

## Rules
- **Experience:** every won fight pays the hero who fought, in the campaign and all modes: `roleXp` (NORMAL 10, ELITE 20, BOSS 40) x (1 + `perStage` x (position - 1)). Position is
  the stage in the campaign list, the floor / wave in the Abyss and the Arena, the player's progress in the other modes. It is paid at once (`HeroLevels.win`), so a lost run keeps it. Practice and
  vault traps pay nothing. Level L to L+1 takes `needBase` + `needStep` x (L - 1).
- **Points:** no cap per stat. A point is a share of the stat with gear in (`pct`, at least `least` a point so that it always shows), or `add` for the crit rate; what takes the crit
  rate past 100% becomes crit damage. `HeroLevels.apply` runs inside `CombatFormula.load_hero_combat_stats`: fights, the Hero tab and the sims all see it.
- **Reset:** gives back every point; the first is free for each hero, then `reset.gold`.
- **Gifts:** levels 5, 10, ... 30, once per hero, claimed on the hero's page in the ARCHIVE (`ArchiveEntry`, `ArchiveBook.claim` pays). **Old saves:** a hero without an entry starts with `creditXp` for each win the ARCHIVE counted.
- Save: `roster.levels[hero id]` = `{"xp", "spent": {stat: n}, "resets", "gifts": [levels]}`.

## Screens
- **STATS** opens the level, the bar, the points left, four rows with - and + (held, they repeat; the new value is green until CONFIRM; closing lets go of it) and RESET. A red dot on
  STATS and on the HERO tab says a point waits, one on the ARCHIVE tab that a gift does. Under the hero's name stands the level bar and the avatar card the level.
- **His page in the ARCHIVE** (Task 20.122): a gift that can be taken is lit from behind with a red dot on its corner, one taken shows a check, one to come is dim; a red gem hangs on his paper in the list.
- **The end of a run** (owner: only there, not after each fight), won or lost, in every mode: `EndScreen` puts the row of `ExpCard` at the head of its panel, with all the experience of
  the run in one bar. A new result screen gets it through `ExpeditionOverlay.end_run`. Nothing earned, no row.
- **A level gained** must look natural (owner): the full bar's fire flows into the portrait, which warms, flickers and cools, embers rise, the words go from ember to gold. He turned down a ring,
  turning rays, a white flash and a shake.

## Numbers (sims of 2026-12-24)
- 29 points in one stat at 3-5 with the reference gear: ATK or CRIT end the boss fight 12 to 24% sooner, HP or DEF take about 35% more hits (`combat_sim.gd`, env `POINTS=attack:29`).
  No enemy number changed.
- 90 minutes a day, campaign fights only: the first hero is level 5 on day 1, 10 on day 2, about 17 when the campaign is cleared, 30 on day 14; a later hero takes about 11 days.
  The gifts bring "everything" with four heroes from day 67 to 63 (`economy_sim.py`, `--set levels=0`, `level_gifts`).
