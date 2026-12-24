#!/usr/bin/env python3
"""Before -> after sheets of the economy phase: python3 tools/sim/economy_numbers.py <project> <base project> <out dir>"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from economy_sheet import table_image, COL, INK, DIM

PROJ, BASE, OUT = [os.path.abspath(x) for x in sys.argv[1:4]]
def rd(root, n): return json.load(open(os.path.join(root, 'data', n), encoding='utf-8'))
def f(n): return format(int(round(n)), ',').replace(',', '.')
def dec(x): return ('%g' % x).replace('.', ',')
os.makedirs(OUT, exist_ok=True)
NEW = (150, 230, 150)

bs, ns = rd(BASE, 'stages.json')['stages'], rd(PROJ, 'stages.json')['stages']
be, ne = rd(BASE, 'economy.json') if os.path.exists(os.path.join(BASE, 'data', 'economy.json')) else None, rd(PROJ, 'economy.json')
bt, nt = rd(BASE, 'skill_tree.json'), rd(PROJ, 'skill_tree.json')
br, nr = rd(BASE, 'relics.json'), rd(PROJ, 'relics.json')
tot = lambda t, k: sum(n['cost'][k] for tr in t['trees'].values() for n in tr['nodes'])
def afk12(g0, g1, st0, st1, pos=20): return (g0 + g1 * (pos - 1)) * 720, (st0 + st1 * (pos - 1)) * 720
oa = afk12(4.0, 1.5, 0.25, 0.08); na = afk12(ne['afk']['goldPerMinBase'], ne['afk']['goldPerMinPerStage'], ne['afk']['stonesPerMinBase'], ne['afk']['stonesPerMinPerStage'])
lvl_old, lvl_new = 80 * sum(range(1, 30)), ne['upgrade']['goldPerLevel'] * sum(range(1, 30))
stn = sum(2 + l for l in range(1, 30))

rows1 = [
 ('CHIẾN DỊCH', 'Vàng mỗi lần thắng (1-1 đến 3-5)', '%d đến %d' % (bs[0]['rewards']['gold'], bs[-1]['rewards']['gold']), '%d đến %d' % (ns[0]['rewards']['gold'], ns[-1]['rewards']['gold']), 'tổng 20 màn %s -> %s' % (f(sum(x['rewards']['gold'] for x in bs)), f(sum(x['rewards']['gold'] for x in ns)))),
 ('', 'Stones mỗi lần thắng', '%d đến %d (+4 mỗi elite)' % (bs[0]['rewards']['upgradeStones'], bs[-1]['rewards']['upgradeStones']), '%d đến %d (+%d mỗi elite)' % (ns[0]['rewards']['upgradeStones'], ns[-1]['rewards']['upgradeStones'], ne['stageRun']['eliteStones']), 'Stones chỉ đủ nâng cấp, không dư'),
 ('', 'Gems mỗi lần thắng lại màn boss', '15 / 30 / 35 / 35', '0', 'Gems từ lần thắng đầu giữ nguyên: 1.400'),
 ('', 'Cơ hội rơi trang bị (màn thường)', '25% đến 55%', '12% đến 33%', 'màn chốt chương vẫn rơi chắc 100%'),
 ('', 'Hell Ember: thắng / boss / elite', '2 / 6 / 3', '%d / %d / %d' % tuple(nt['emberDrops'][k] for k in ('stageClear', 'bossClear', 'eliteNode')), 'Ember chỉ dùng cho cây kỹ năng'),
 ('AFK', 'Vàng mỗi phút', '4 + 1,5 mỗi màn', '%s + %s mỗi màn' % (dec(ne['afk']['goldPerMinBase']), dec(ne['afk']['goldPerMinPerStage'])), 'cửa sổ 12 giờ giữ nguyên'),
 ('', 'Một cửa sổ 12 giờ ở màn 3-5', '%s vàng, %s Stones' % (f(oa[0]), f(oa[1])), '%s vàng, %s Stones' % (f(na[0]), f(na[1])), 'AFK còn khoảng 1/4 thu nhập chơi'),
 ('', 'Fast Forward (quảng cáo)', '2 giờ AFK, 3 lần / ngày', 'là lượt quảng cáo Vàng', 'dùng chung giới hạn 3 lần với nút + ở Home'),
 ('CHẾ ĐỘ', 'Vàng / Stones / Gems các chế độ trả', 'bảng cũ', 'x%s / x%s / x%s' % (dec(ne['modeRewards']['goldMult']), dec(ne['modeRewards']['stonesMult']), dec(ne['modeRewards']['gemsMult'])), 'chìa khoá, Ember, Relic, trang bị giữ nguyên'),
 ('TRANG BỊ', 'Vàng nâng một món từ cấp L lên L+1', '80 x L', '%d x L' % ne['upgrade']['goldPerLevel'], 'một món lên cấp 30: %s -> %s vàng' % (f(lvl_old), f(lvl_new))),
 ('', 'Stones nâng cấp', '2 + L', '2 + L (giữ)', 'một món lên cấp 30: %s Stones' % f(stn)),
 ('', 'Bộ 4 món SSS cấp 30', '%s vàng' % f(4 * lvl_old), '%s vàng' % f(4 * lvl_new), 'cộng %s Stones' % f(4 * stn)),
 ('RƯƠNG / SHOP', 'Rương A (Gold, hoặc chìa thường)', '500 vàng', '1.500 vàng', 'ghép 5 chìa -10%: 6.750; ghép 10 chìa -20%: 12.000'),
 ('', 'Rương S (Gems, hoặc chìa đặc biệt)', '150 Gems', '200 Gems', 'ghép 5 chìa -10%: 900; ghép 10 chìa -20%: 1.600'),
 ('', 'Hero Samurai (hạng A)', '1.200 Gems', '2.400 Gems', 'mua khoảng ngày 13 nếu không xem quảng cáo'),
]
heads = ['Mục', 'Chỉ số', 'Hiện tại', 'Đề xuất', 'Ghi chú']
table_image(os.path.join(OUT, 'econ_4_numbers_a.png'), 'Bảng số 1/2: chiến dịch, AFK, chế độ, trang bị, rương, hero', 'Bên trái: số hiện tại. Bên phải: số đề xuất, đã chạy sim trên đúng các file dữ liệu này.', heads,
            [(a, b, c, (d, NEW), e) for a, b, c, d, e in rows1], [150, 430, 330, 330, 560], 40, 17)

ol = br['drops']; nl = nr['drops']
days = ne['dailyLogin']['days'][:7]   # the first week; the calendar has four (spec 12)
def lab(c, a): return {'gold': '%s vàng', 'upgradeStones': '%s Stones', 'gems': '%s Gems', 'standardKeys': '%s chìa thường', 'goldenKeys': '%s chìa đặc biệt'}[c] % f(a)
rows2 = [
 ('CÂY KỸ NĂNG', 'Tổng Hell Ember cả hai cây', f(tot(bt, 'hellEmber')), f(tot(nt, 'hellEmber')), 'mỗi nút 15 đến 150 Ember'),
 ('', 'Tổng vàng cả hai cây', f(tot(bt, 'gold')), f(tot(nt, 'gold')), 'nhân 3'),
 ('RELIC', 'Cơ hội rơi: elite / boss / boss cuối chương', '5% / 10% / 35%', ' / '.join(dec(round(nl[k]['chance'] * 100, 1)) + '%' for k in ('ELITE', 'BOSS', 'CHAPTER_BOSS')), 'nhân 0,5; đủ 12 Relic sau khoảng 18 ngày'),
 ('', 'Nâng cả 12 Relic lên cấp 5', '30.750 vàng, 495 Stones', '30.750 vàng, 495 Stones (giữ)', 'bản trùng vẫn đổi thành Ember'),
 ('ĐĂNG NHẬP', 'Chu kỳ 7 ngày (quảng cáo gấp đôi)', 'Ngày 1-3: 300 vàng, 10 Stones, 50 Gems\nNgày 4-7: 2 chìa, 600 vàng, 100 Gems, 1 chìa đặc biệt', 'Ngày 1-3: ' + ', '.join(lab(d['currency'], d['amount']) for d in days[:3]) + '\nNgày 4-7: ' + ', '.join(lab(d['currency'], d['amount']) for d in days[3:]), 'quảng cáo nhân đôi phần của ngày'),
 ('QUẢNG CÁO', 'Phần thưởng miễn phí mỗi ngày', '350 vàng x2\n30 Gems x2\n8 Stones x2', '\n'.join('%s x%d' % (lab(o['currency'], o['amount']), o['limitPerDay']) for o in ne['dailyAdOffers']), 'theo ý bạn: Vàng x3, Gems x3, 1 chìa'),
 ('', 'Quảng cáo trả bù khi thiếu nâng cấp', 'thiếu tối đa 200 vàng', 'thiếu tối đa %d vàng' % ne['upgrade']['relief']['maxMissingGold'], 'vì mỗi lần nâng giờ đắt hơn'),
 ('', 'Mốc quảng cáo trong tuần', '3 -> 60 Gems; 5 -> 2 chìa; 10 -> 1 chìa đặc biệt', 'giữ nguyên', 'có khối WEEKLY BONUS trong Shop'),
 ('NHIỆM VỤ', '6 nhiệm vụ làm một lần', '300 vàng, 12 Stones, 80 Gems,\n2 chìa đặc biệt, 15 Stones, 2 chìa', '1.500 vàng, 15 Stones, 100 Gems,\n2 chìa đặc biệt, 15 Stones, 2 chìa', 'đổi tên cửa sổ thành Quests'),
 ('KHỞI ĐẦU', 'Ví lúc mới chơi', '250 vàng, 60 Gems, 5 Stones, 1 chìa', 'giữ nguyên', ''),
]
table_image(os.path.join(OUT, 'econ_5_numbers_b.png'), 'Bảng số 2/2: cây kỹ năng, Relic, đăng nhập, quảng cáo, nhiệm vụ', 'Bên trái: số hiện tại. Bên phải: số đề xuất.', heads,
            [(a, b, c, (d, NEW), e) for a, b, c, d, e in rows2], [150, 390, 470, 560, 340], 40, 17)

# the twenty items
eq = rd(PROJ, 'equipment.json')['equipmentTemplates']
def st(t, lvl):
    out = []
    for k, short in (('attack', 'ATK'), ('maxHp', 'HP'), ('defense', 'DEF')):
        if k in t['baseStats']: out.append('%s %d' % (short, round(t['baseStats'][k] + t['statGrowthPerLevel'].get(k, 0) * (lvl - 1))))
    if 'critRate' in t['baseStats']: out.append('crit %d%%' % round((t['baseStats']['critRate'] + t['statGrowthPerLevel'].get('critRate', 0) * (lvl - 1)) * 100))
    return ', '.join(out)
pn = {'ATK_PERCENT': 'ATK +%d%%', 'HP_PERCENT': 'HP +%d%%', 'DEF_PERCENT': 'DEF +%d%%', 'BREAK_DAMAGE_BONUS': 'Break +%d%%', 'CRIT_RATE_BONUS': 'crit +%d%%', 'CRIT_DAMAGE_BONUS': 'crit dmg +%d%%', 'PARRY_WINDOW_BONUS_MS': 'parry +%dms', 'DODGE_WINDOW_BONUS_MS': 'dodge +%dms', 'START_AP_BONUS': 'start AP +%d'}
def ps(t):
    out = []
    for k, v in t.get('passives', {}).items():
        out.append(pn.get(k, k + ' %s') % (round(v * 100) if k.endswith(('PERCENT', 'BONUS')) and v < 5 and k not in ('START_AP_BONUS',) else round(v)))
    return ', '.join(out)
rk = {'R': (190, 190, 190), 'SR': (120, 190, 255), 'S': (200, 140, 255), 'SS': (255, 190, 90), 'SSS': (255, 100, 100)}
rows3 = []
for slot in ('WEAPON', 'ARMOR', 'RING', 'TALISMAN'):
    for t in [x for x in eq if x['slot'] == slot]:
        rows3.append((slot.title() if t['rank'] == 'R' else '', (t['rank'], rk[t['rank']]), t['name'], st(t, 1), st(t, 30), ps(t)))
table_image(os.path.join(OUT, 'econ_6_gear.png'), '20 món trang bị: chỉ số cấp 1 và cấp 30 (giữ nguyên công thức Phase 1)', 'So với R: SR x1,25, S x1,6, SS x2, SSS x2,5 (cả chỉ số gốc lẫn mức tăng mỗi cấp). Tính từ equipment.json.', ['Ô', 'Hạng', 'Tên', 'Cấp 1', 'Cấp 30', 'Nội tại'],
            rows3, [120, 80, 270, 330, 420, 520], 34, 16)
print('sheets written to', OUT)

# ---------------------------------------------------------------- the three modes on the campaign nodes (docs/ai_specs/11_combat_balance.md section 8)
mrows = [
 ('TRIAL TOWER', 'tầng 1', 'quái thường màn 1-10', 'x0,9', 'trước: số riêng 2,1 đến 3,85, dễ hơn chiến dịch nhiều'),
 ('', 'tầng 2, 3, 4', 'quái thường màn 2-1, 2-2, 2-3', 'x0,9', ''),
 ('', 'tầng 5 (elite)', 'elite màn 2-4', 'x0,9', ''),
 ('', 'tầng 6 đến 9', 'quái thường màn 2-5, 3-1, 3-2, 3-3', 'x0,9', ''),
 ('', 'tầng 10 (Veyrath)', 'Veyrath màn 3-5', 'x0,9', 'HP gấp 32 lần gốc, công gấp 4,9 lần'),
 ('ENDLESS ABYSS', 'tầng 1 đến 41', 'trượt từ màn 1-10 tới 3-5, một màn mỗi 4 tầng', 'x0,85 (elite x1,12)', 'tầng 1 = HP x13, công x3,2'),
 ('', 'tầng boss 10, 20 / 30, 40 / 50+', 'Veyrath của 1-10 / 2-5 / 3-5', 'x0,85', 'bậc thang: hai tầng boss liền dùng cùng một Veyrath'),
 ('', 'từ tầng 42', 'Veyrath và quái màn 3-5, tăng 3% mỗi tầng', 'tới x2,2 ở tầng 82', 'người chơi sau một tháng mạnh khoảng 3,5 lần trang bị chuẩn của 3-5'),
 ('TREASURE HUNT', 'bậc 1 (sau 1-5)', 'màn 1-5', 'thường x0,85; elite, boss x1', 'boss bậc 1 là Malvok hoặc Vaelor'),
 ('', 'bậc 2 (sau 1-10)', 'màn 1-10', 'như trên', 'boss là Veyrath của 1-10'),
 ('', 'bậc 3 (sau 2-5)', 'màn 2-5', 'như trên', 'boss là Veyrath của 2-5'),
 ('TIỀN THƯỞNG', 'mọi chế độ', 'Vàng, Stones, Gems theo bảng cũ', 'x%s / x%s / x%s' % (dec(ne['modeRewards']['goldMult']), dec(ne['modeRewards']['stonesMult']), dec(ne['modeRewards']['gemsMult'])), 'cả giá của thương nhân Treasure; chìa, Ember, Relic, trang bị giữ nguyên'),
]
table_image(os.path.join(OUT, 'econ_7_modes.png'), 'Ba chế độ cuối game theo chiến dịch (giai đoạn 2 để lại, giai đoạn 3 làm)', 'Trial, Abyss, Treasure trước đây tự tính độ khó nên dễ hơn chiến dịch; giờ kẻ địch là node chiến dịch của màn tham chiếu nhân một hệ số. Bounty, Boss Rush, Survival đã theo chiến dịch từ trước.',
            ['Chế độ', 'Phạm vi', 'Độ khó như', 'Hệ số', 'Ghi chú'], [(a, b, c, (d, NEW), e) for a, b, c, d, e in mrows], [190, 330, 520, 270, 800], 40, 17)
print('modes sheet written')
