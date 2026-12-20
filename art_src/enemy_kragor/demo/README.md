# Kragor demo backup

`kragor_demo24.tgz` holds every file the Kragor demo copy changed or added, relative to the project root. That copy was made from commit
dd320b2, before the 64 x 64 samurai landed (1459331), so several of these scripts (BattleFSM, UnitActor, RigView, CombatMechHud...)
must be merged three ways when Kragor is ported, never copied over: `git merge-file -p <current> <dd320b2 version> <demo version>`.

Approved in it (2026-12-19): the idle (rig) and Hàm Xé Rung Trời (picture and mechanic: Sóng Gầm dodge-only, a hit costs 1 AP;
Hưng Phấn +15% for 2 of his turns, cleared by a perfect parry of the bite). Not approved: the hurt pose (to be redone from the owner's
GIF), the other moves. See `../design_turns.md` and `../rig/README.md`.
