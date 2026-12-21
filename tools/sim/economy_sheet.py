#!/usr/bin/env python3
"""The sheets of the economy phase (docs/ai_specs/12_economy.md): runs tools/sim/economy_sim.py on the game's own data and draws PNGs with Pillow.

  python3 tools/sim/economy_sheet.py <out dir> [--runs 60]
"""
import argparse, json, os, statistics, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import economy_sim as E
from PIL import Image, ImageDraw, ImageFont

FD = '/usr/share/fonts/truetype/dejavu/'
def font(sz, bold=False): return ImageFont.truetype(FD + ('DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf'), sz)
def mono(sz): return ImageFont.truetype(FD + 'DejaVuSansMono.ttf', sz)
BG, PANEL, INK, DIM, GRID = (22, 20, 28), (34, 31, 44), (236, 228, 214), (150, 142, 132), (62, 58, 76)
COL = {'campaign': (240, 168, 72), 'gear': (110, 190, 255), 'tree': (190, 140, 255), 'relics': (120, 220, 150), 'hero': (255, 110, 110)}


def scenario(minutes, ads, path):
    S = dict(E.DEFAULT_S); S['minutes'] = minutes; S['ads'] = ads
    sc = json.load(open(path)) if path else {}
    S.update(sc)
    if 'modeRewards' in E.ECON:
        for k, m in (('mode_mult', 'goldMult'), ('mode_stone_mult', 'stonesMult'), ('mode_gems_mult', 'gemsMult')):
            if k not in sc: S[k] = E.ECON['modeRewards'][m]
    for k, v in S.pop('econ', {}).items():
        if isinstance(v, dict) and isinstance(E.ECON.get(k), dict): E.ECON[k].update(v)
        else: E.ECON[k] = v
    return S


def pct(v, p): v = sorted(v); return v[min(len(v) - 1, int(p * len(v)))]


def run_many(S, runs, days=150):
    res, curves = {}, []
    for i in range(runs):
        p, curve = E.simulate(S, 1000 + i, days)
        for k in ('trees', 'hero', 'gear', 'relics', 'campaign', 'everything'): res.setdefault(k, []).append(p.done_day.get(k, days + 1))
        curves.append((curve, p))
    return res, curves


def median_curve(curves, field, horizon):
    out = []
    for d in range(horizon):
        vals = []
        for c, _ in curves:
            row = c[min(d, len(c) - 1)]
            vals.append(field(row))
        out.append(statistics.median(vals))
    return out


def frame(w, h, title, sub=''):
    im = Image.new('RGB', (w, h), BG); d = ImageDraw.Draw(im)
    d.text((28, 18), title, font=font(30, True), fill=INK)
    if sub: d.text((28, 62), sub, font=font(17), fill=DIM)
    return im, d


def chart_progress(path, curves_a, curves_b, final_power):
    W, H = 1700, 900
    im, d = frame(W, H, 'Tiến độ 30 ngày: 90 phút mỗi ngày (trung vị của nhiều lần chạy sim)', 'Mỗi đường chạy từ 0 đến 100%; "mọi thứ" xong khi cả bốn đường chạm 100%. Trái: không quảng cáo. Phải: 5 quảng cáo mỗi ngày.')
    for pi, (curves, name) in enumerate(((curves_a, 'Không quảng cáo'), (curves_b, '5 quảng cáo mỗi ngày'))):
        x0, y0, x1, y1 = 70 + pi * 830, 140, 70 + pi * 830 + 740, 800
        d.rectangle((x0 - 40, y0 - 30, x1 + 10, y1 + 70), fill=PANEL)
        d.text((x0, y0 - 24), name, font=font(20, True), fill=INK)
        hz = 40
        n_nodes = max(1, len([n for h in E.HEROES for n in E.TREES['trees'].get(h, {}).get('nodes', [])]) - 2)   # the sim calls the tree done 2 nodes short of all
        series = {
            'campaign': median_curve(curves, lambda r: r[1] / 20.0, hz),
            'gear': median_curve(curves, lambda r: min(1.0, r[2] / final_power), hz),
            'tree': median_curve(curves, lambda r: min(1.0, r[4] / n_nodes), hz),
            'relics': median_curve(curves, lambda r: r[5] / 12.0, hz),
        }
        for g in range(0, 101, 25):
            y = y1 - (y1 - y0) * g / 100.0
            d.line((x0, y, x1, y), fill=GRID); d.text((x0 - 38, y - 9), '%d%%' % g, font=font(13), fill=DIM)
        for day in range(0, hz + 1, 5):
            x = x0 + (x1 - x0) * day / hz
            d.line((x, y0, x, y1), fill=GRID); d.text((x - 8, y1 + 8), str(day), font=font(13), fill=DIM)
        d.text((x1 - 60, y1 + 30), 'ngày', font=font(14), fill=DIM)
        for k, ys in series.items():
            pts = [(x0 + (x1 - x0) * (i + 1) / hz, y1 - (y1 - y0) * min(1.0, v)) for i, v in enumerate(ys)]
            pts = [(x0, y1)] + pts
            d.line(pts, fill=COL[k], width=4)
        hero = median_curve(curves, lambda r: 1.0 if r[6] else 0.0, hz)
        hd = next((i + 1 for i, v in enumerate(hero) if v >= 0.5), None)
        if hd:
            x = x0 + (x1 - x0) * hd / hz
            d.line((x, y0, x, y1), fill=COL['hero'], width=2)
            d.text((x + 6, y0 + 4), 'mua Samurai ngày %d' % hd, font=font(14, True), fill=COL['hero'])
        lx = x0 + 10; ly = y1 + 40
        for k, label in (('campaign', 'chiến dịch (20 màn)'), ('gear', 'sức mạnh trang bị'), ('tree', 'cây kỹ năng'), ('relics', 'Relic (12)')):
            d.rectangle((lx, ly + 3, lx + 18, ly + 13), fill=COL[k]); d.text((lx + 26, ly - 2), label, font=font(15), fill=INK); lx += 180
    im.save(path)


def chart_grid(path, rows):
    W, H = 1500, 130 + 90 * (len(rows) + 1)
    im, d = frame(W, H, '"Mọi thứ" xong sau bao nhiêu ngày chơi', 'Trung vị (khoảng p10 - p90) của nhiều lần chạy sim. "Mọi thứ" = cả hai cây kỹ năng, Samurai, một bộ 4 món SSS cấp tối đa, đủ 12 Relic cấp 5.')
    heads = ['Chơi mỗi ngày', 'Không quảng cáo', '5 quảng cáo / ngày', '10 quảng cáo / ngày']
    xs = [40, 330, 700, 1080]
    y = 110
    for x, h in zip(xs, heads): d.text((x, y), h, font=font(19, True), fill=DIM)
    y += 50
    for r in rows:
        d.rectangle((24, y - 8, W - 24, y + 74), fill=PANEL)
        d.text((xs[0], y + 14), r[0], font=font(26, True), fill=INK)
        for x, cell in zip(xs[1:], r[1:]):
            d.text((x, y + 4), '%d ngày' % cell[0], font=font(30, True), fill=COL['campaign'])
            d.text((x, y + 44), '(%d - %d)  khoảng %d giờ chơi' % (cell[1], cell[2], round(cell[0] * cell[3] / 60.0)), font=font(14), fill=DIM)
        y += 90
    im.save(path)


def chart_income(path, p, days_ran):
    W, H = 1700, 880
    im, d = frame(W, H, 'Thu nhập trên mỗi giờ chơi và các khoản chi (90 phút mỗi ngày, không quảng cáo)', 'Một lần chạy mẫu; "giờ chơi" tính 1,5 giờ mỗi ngày, AFK nằm riêng.')
    hours = p.day * 1.5
    names = {'stages': 'chiến dịch', 'modes': 'chế độ', 'afk': 'AFK', 'login': 'đăng nhập', 'quests': 'nhiệm vụ', 'ads': 'quảng cáo'}
    cols = {'stages': COL['campaign'], 'modes': COL['gear'], 'afk': COL['relics'], 'login': COL['tree'], 'quests': (230, 200, 90), 'ads': COL['hero']}
    cur = [('gold', 'Gold'), ('upgradeStones', 'Stones'), ('gems', 'Gems'), ('hellEmber', 'Hell Ember')]
    x = 40
    for c, label in cur:
        tot = {src: dd.get(c, 0) for src, dd in p.inc.items() if c in dd and src != 'start'}
        s = sum(tot.values()) or 1
        d.rectangle((x - 10, 110, x + 395, 560), fill=PANEL)
        d.text((x, 122), label, font=font(24, True), fill=INK)
        d.text((x, 160), '%s / giờ chơi' % format(round(s / hours), ','), font=font(20), fill=COL['campaign'])
        y = 210
        for src, v in sorted(tot.items(), key=lambda kv: -kv[1]):
            w = int(330 * v / s)
            d.rectangle((x, y, x + max(2, w), y + 22), fill=cols.get(src, DIM))
            d.text((x, y + 26), '%s  %s  (%d%%)' % (names.get(src, src), format(round(v / hours), ',') + '/giờ', round(100 * v / s)), font=font(14), fill=INK)
            y += 60
        x += 420
    # spending
    d.text((40, 590), 'Đã chi trong cả quãng chơi (cùng một lần chạy)', font=font(22, True), fill=INK)
    labels = {'gear_upgrade': 'nâng cấp trang bị', 'chest_gold': 'rương A bằng Gold', 'chest_gems': 'rương S bằng Gems', 'hero': 'mua Samurai', 'relic_upgrade': 'nâng cấp Relic', 'skill_tree': 'cây kỹ năng'}
    y = 640
    for why, dd in sorted(p.sink.items(), key=lambda kv: -sum(kv[1].values())):
        txt = '   '.join('%s %s' % (format(round(v), ','), {'gold': 'Gold', 'gems': 'Gems', 'upgradeStones': 'Stones', 'hellEmber': 'Ember'}.get(c, c)) for c, v in dd.items())
        d.text((60, y), labels.get(why, why), font=font(18), fill=DIM); d.text((420, y), txt, font=font(18, True), fill=INK); y += 34
    im.save(path)


def table_image(path, title, sub, heads, rows, widths, row_h=34, fs=16):
    """Cells may hold newlines (a row grows to its tallest cell); a cell may be (text, colour)."""
    def lines(c): return str(c[0] if isinstance(c, tuple) else c).count('\n') + 1
    hs = [row_h * max(lines(c) for c in r) if max(lines(c) for c in r) == 1 else int(fs * 1.35) * max(lines(c) for c in r) + row_h - fs for r in rows]
    W = sum(widths) + 60; H = 130 + row_h + sum(hs) + 30
    im, d = frame(W, H, title, sub)
    x = 30; y = 108
    for h, w in zip(heads, widths): d.text((x, y), h, font=font(fs, True), fill=COL['campaign']); x += w
    y += row_h
    for i, (r, rh) in enumerate(zip(rows, hs)):
        if i % 2 == 0: d.rectangle((20, y - 4, W - 20, y + rh - 6), fill=PANEL)
        x = 30
        for j, (cell, w) in enumerate(zip(r, widths)):
            color = INK if j != 0 else (210, 200, 180)
            if isinstance(cell, tuple): cell, color = cell
            d.multiline_text((x, y), str(cell), font=font(fs, j == 0), fill=color, spacing=4); x += w
        y += rh
    im.save(path)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('out'); ap.add_argument('--runs', type=int, default=60)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    sc = os.path.join(E.ROOT, 'tools', 'sim', 'economy_final.json')
    final_power = E.Player.power_of([(i, 30) for i in ('eq_eclipse_reaver', 'eq_hellforged_plate', 'eq_dying_sun_band', 'eq_black_sun_heart')])
    S0 = scenario(90, 0, sc)
    res0, cur0 = run_many(S0, a.runs)
    S5 = scenario(90, 5, sc)
    res5, cur5 = run_many(S5, a.runs)
    chart_progress(os.path.join(a.out, 'econ_1_progress.png'), cur0, cur5, final_power)
    rows = []
    for m in (60, 90, 120):
        row = ['%d phút' % m]
        for ads in (0, 5, 10):
            S = scenario(m, ads, sc); r, _ = run_many(S, max(40, a.runs))
            v = sorted(r['everything']); row.append((v[len(v) // 2], v[len(v) // 10], v[(9 * len(v)) // 10], m))
        rows.append(row)
    chart_grid(os.path.join(a.out, 'econ_2_days.png'), rows)
    p0 = cur0[-1][1]
    chart_income(os.path.join(a.out, 'econ_3_income.png'), p0, p0.day)
    parts = {}
    for k, v in res0.items(): v = sorted(v); parts[k] = (v[len(v) // 2], v[len(v) // 10], v[(9 * len(v)) // 10])
    json.dump({'parts_no_ads': parts, 'grid': rows}, open(os.path.join(a.out, 'econ_sheet.json'), 'w'))
    print('parts (median, p10, p90):', parts)
    print('grid:', rows)


if __name__ == '__main__':
    main()
