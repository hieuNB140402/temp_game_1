"""Hand edits on the cells ("y x letters", '.' leaves a cell) and the other faces of the head (RigSwap shows one at a time)."""
PAL = {"mortal": {"K": "18101a", "s": "fdd9bd", "S": "eba091", "q": "b8605e", "r": "7c2026", "o": "6b4526", "O": "3c2620", "G": "c79a48", "d": "3f3849", "a": "6d6375", "A": "a39aa6", "g": "e6bf68", "n": "96632f", "v": "2c2538", "c": "533338", "C": "38222a"},
       "corrupted": {"K": "110c16", "s": "f6cfa6", "S": "d07c6a", "q": "a0444c", "r": "5a1420", "o": "4a2030", "O": "24141f", "G": "8a2a34", "d": "2a2438", "a": "463d55", "A": "675b78", "g": "bf4a44", "n": "6f212c", "v": "1c1626", "c": "3c2028", "C": "24141c"}}
EDITS = {"mortal": {}, "corrupted": {}}
FACES = {
    "mortal": {"head_shut": "16 38 KKssK", "head_hurt": "16 38 KSsSK|17 38 sKsKs|19 39 srr"},
    "corrupted": {"head_shut": "16 38 KKssK", "head_hurt": "16 38 KSsSK|17 38 sKsKs|19 39 srr"},
}
HIDDEN = {   # whole limbs behind what covers them, so that an arm can reach out or draw in: only covered cells take these
    "blade": "33 51 KoK|34 49 KoOK|35 48 KoOoK|36 47 KoOoK|37 46 KoOoK|38 45 KoOoK|39 45 KGGK|40 45 KKK",
    # her left arm, behind the chest
    "upper_f": "22 42 KKK|23 41 KdaaK|24 41 KdaAd|25 41 KnggnK|26 41 KdaAad|27 41 KOdaad|28 41 KqSssS|29 42 KnggnnK|30 42 KOddaaK|31 43 KOddaK|32 44 KOddK|33 45 KKK",
    "fore_f": "27 45 KKK|28 44 KddK|29 44 KdaadK|30 43 KdaAadK|31 43 KnggnnK|32 43 KdaAaddK|33 44 KdaAaadK|34 45 KddaAadK|35 46 KKddaAdK|36 48 KKddnK|37 50 KKK",
    "hand_f": "31 48 KKKK|32 48 KdaadK|33 48 KdaAadK|34 48 KddaAdK|35 49 KddadK|36 50 KKKK",
    # her right arm
    "upper_n": "20 33 KKKK|21 32 KSssSK|22 32 KSsssK|23 32 KSsssqK|24 32 KSsssqK|25 32 KSssSqK|26 32 KSsssSqK|27 37 qK|28 37 qK|29 33 KOoooOK|30 33 KOooOOK|31 33 KOooOK|32 33 KOooOK|33 34 KOOK|34 35 KK",
    "fore_n": "30 34 KdaK|31 33 KdaAAgn|32 33 KdaA|33 33 KdaaA|34 33 KOddaaaK|35 35 KKddaaaa|35 45 AAaK|36 38 KKKddaa|36 45 aAAadK|37 42 KKKddaaadK|38 46 KKddKK|39 48 KK",
    "hand_n": "34 46 KKKK|35 45 KdaadK|36 45 KdaAAd|37 45 KddaAd|38 46 KddaadK|39 47 KKddK|40 48 KKK",
    # the chest and the corset behind her right arm
    "torso": "21 33 KKKK|22 33 KOOdd|23 34 KdaA|24 34 KnSss|25 34 KnSsss|26 34 KndgGg|27 34 KndaAA|28 34 KOdaAa|29 34 KOOddd|30 34 KOOOnOOO|31 34 KOOdaOgOadOOK|32 34 KOOdaOnOadOOK|33 35 KOdaOgOadOOK|34 35 KOdaOnOadOOK|35 35 KOOdOgOdOOK|36 35 KOOOOnOOOOK|37 36 KKKKKKKKK"}

# The legs on one knee, drawn for that pose (picture swaps of the clip "defeated"): slot, whether the bare cut or the filled part is the base, rows.
# "thigh_f_up" is drawn standing as it is on the screen, knee up; its track turns it back against the thigh's own turn.
KNEEL = {
    "thigh_f_up": ("thigh_f", None, "31 48 KKKK|32 47 KccCCK|33 46 KccccCCK|34 45 KccccCCCK|35 45 KcccccCCK|36 44 KgGngGnGnK|37 44 KSsssSSSqK|38 43 KSssssssSSqK|39 43 KssssssssSSqK"
        "|40 42 KSssssssssSSqK|41 42 KSssssssssSSqK|42 42 KSsssssssSSSqK|43 42 KSSsssssSSSqqK|44 43 KSSssSSSSqqK|45 43 KqSSSSSSqqK|46 44 KqqSSqqqK|47 45 KKqqqKKK|48 47 KKK"),
    "thigh_n_down": ("thigh_n", "full", "38 28 KKKKKKKK|39 27 KSssssSSqK|40 27 KSssssSSqK|41 27 KsssssSSqK|42 27 KsssssSSqK|43 27 KsssssSSqK|44 27 KsssssSSqK"
        "|52 25 KcccCCK|53 24 KgGnGnK|54 23 KaAAadKK|55 23 KAAagadK|56 23 KaagnadK|57 23 KdaaaddK|58 24 KnGndK|59 25 KKKK"),
    "shin_n_down": ("shin_n", "cut", ""),
    "shin_f_up": ("shin_f", "cut", "47 50 KKKK|48 49 KaAadK|49 48 KaAAagdK|50 48 KAAagnaK|51 48 KdaagadK|52 49 KngGdK"),
}

# Whole pictures for the moves: what the rest pose hides is drawn in full, with an outline all round. They show only while she moves (WHOLE in
# valeria_anims), so that the guard stays the owner's picture cell for cell.
KNEEL.update({
    "torso_w": ("torso", "cut", "20 34 KK|21 33 KKvd|22 33 Kvda|23 33 Kvda|24 33 Kvda|25 33 Kvda|26 33 KvnG|27 33 Kvda|28 33 Kvdd|29 33 Kvvdd|30 34 Kvdd|31 34 KvdaAdGd"
        "|32 34 KvdaAdGdaadK|33 35 KdaAdgdaadK|34 35 KvaAdGdadvK|35 35 KvaAdgdadvK|36 35 KvdadGddvK|37 36 KKKKKKKK"),
    "hips_w": ("hips", "full", "30 35 KKKKKKKKKK|31 34 KvdaAdGdaadK|32 34 KvdaAdGdaadK|33 35 KdaAdgdaadK|34 35 KvaAdGdadvK|35 34 KvdaAdgdadvK"),
    "thigh_n_w": ("thigh_n", "cut", "39 29 KKKKKKK|40 28 KSssssSK|41 28 KSssssSK|42 28 KSssssSK|43 27 KSsssssSK|44 27 KSsssssSK|45 35 K|46 35 K|47 26 K|47 35 K|48 26 K|49 26 K|50 25 K|51 25 K|52 25 K"
        "|53 25 KcccCCK|54 25 KccCCK|55 26 KKKK"),
    "upper_n_w": ("upper_n", "full", "20 33 KKKK|21 32 KvddvK|22 32 KddadvK|23 32 KdaaddvK|24 32 KdaaddvK|25 32 KKvvvvK"),
    "shin_n_w": ("shin_n", "cut", "50 26 KKK|51 25 KaAaK|52 24 KaAAadK|53 23 KdAAagdK"),
    "thigh_f_w": ("thigh_f", "cut", "39 42 KKKKK|40 41 KSsssSK|41 40 KSssssSK|42 40 KSssssssK|43 40 KSssssssK|44 40 KSssssssK|45 40 KSs|46 40 KSs|47 40 KSS|48 40 KqS|49 41 KqqSS|50 42 KKKK"),
})


def _forearm(long):
    """Her left forearm drawn along its whole length, `long` cells from the elbow (47, 30.5) to the hand, on the slot's own line: the same plates, bronze
    bands and light as the right one, so that the two match wherever both are seen."""
    ux, uy = 0.7756, 0.6312; rows = []
    for y in range(22, 48):
        for x in range(38, 68):
            dx, dy = x + 0.5 - 47, y + 0.5 - 30.5; t = dx * ux + dy * uy; d = -dx * uy + dy * ux; q = t / long; w = min(2.7 - 0.7 * max(0.0, q), 1.5 + 0.9 * (t + 2.2))
            if t < -2.2 or t > long + 0.5 or abs(d) > w: continue
            band = 0.16 < q < 0.27 or 0.42 < q < 0.52 or q > 0.93
            c = "K" if d > w - 0.9 or d < -w + 0.75 or t < -1.5 else ("g" if d < 0 else "n") if band else "A" if d < -0.1 else "a" if d < 0.75 else "d"
            rows.append(f"{y} {x} {c}")
    return "|".join(rows)


KNEEL["fore_f_across"], KNEEL["fore_f_long"] = ("fore_f", "", _forearm(15.5)), ("fore_f", "", _forearm(10.3))
# both arms over her head, one on each side of the face, after the owner's pictures with the sword raised; they ride on the chest (slots raise_n, raise_f)
KNEEL["raise_n_up"] = ("raise_n", "", "1 36 KKKK|2 36 KgGK|3 35 KAGdK|4 35 KAadK|5 34 KAAadK|6 34 KAaadK|7 33 KAAadK|8 32 KdAaadK|9 32 KggGdK|10 31 KdgGndK|11 30 KAaggnK|12 30 KdaaGnK|13 30 KgGGnK|14 31 KOdOK"
    "|15 31 KssSK|16 31 KssSK|17 31 KssSK|18 31 KssSK|19 31 KssSqK|20 32 KssSqK|21 32 KsssSqK|22 33 KssSSq|23 33 KsSSSq|24 33 KSSSqq|25 34 KSqqK|26 35 KKK")
KNEEL["torso_up"] = ("torso", "", "")   # raised.body draws it
KNEEL["raise_f_up"] = ("raise_f", "", "0 39 KKK|1 39 KdaK|2 40 KaaK|3 40 KdaaK|4 41 KdaaK|5 41 KdaaK|6 41 KngGaK|7 42 KdaaK|8 42 KddaaK|9 43 KddaaK|10 43 KdddaaK|11 44 KdagGK|12 45 KgnaaK|13 45 KnddadK|14 45 KdnGK|15 45 KOOK"
    "|16 43 KKKSSK|17 42 KKKKSSK|18 41 KKKKSSqK|19 41 KKKKSSqK|20 41 KKKKSSqK|21 41 KKKSSqK|22 41 KKKSSqK|23 42 KKSSqK|24 43 KSqqK|25 43 KKKK")
for _n in ("upper_n", "fore_n", "pauldron_n", "upper_f", "fore_f", "pauldron_f"): KNEEL[_n + "_none"] = (_n, "", "")   # the arm's own pieces, out of sight meanwhile
OVER = {"fore_f_across": "pauldron_f"}   # a picture that lies as high in the stack as another slot


# Her left thigh is the owner's own picture in every move; the belly comes from the pictures with the sword raised (raised.py).
KNEEL["thigh_f_w"] = ("thigh_f", "full", "")
KNEEL["torso_w"] = ("torso", "cut", "20 34 KK|21 33 KKdd|22 33 Kdda|23 33 Kdda|24 33 Kdda|25 33 Kdda|26 33 KdnG|27 33 KdaA|28 34 Kda")
KNEEL["hips_w"] = ("hips", "full", "")
BELLY, HIPS = {"torso_w": (29, 37)}, {"hips_w": (34, 41)}   # picture: the guard rows it takes from there
