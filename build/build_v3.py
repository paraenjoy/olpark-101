"""Build the OlPark 101 site (option 3 design) from the CSV exports and src/ files.

Usage: python3 build_v3.py <data dir> <src dir> <out dir>
Writes index.html, sw.js and manifest.webmanifest into <out dir>.
"""
import csv, sys, json, re, html, collections, datetime, io
import qrcode, qrcode.image.svg

D, SRC, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
SITE = 'https://paraenjoy.github.io/olpark-101/'


def rd(n):
    return list(csv.DictReader(open(f'{D}/{n}.csv', encoding='utf-8')))


# Shows (English performance list). No venue field in this dataset.
perf = []
for r in rd('performances_en'):
    t = html.unescape(re.sub(r'\s+', ' ', r['공연제목'])).replace('＂', '').strip().strip('" ')
    perf.append({'t': t, 'd': r['공연일자'], 'u': r['상세주소'].strip()})
perf.sort(key=lambda x: x['d'], reverse=True)

# Venues: official facts in venues.json, plus the name staff use and gate in Korean.
venues = json.load(open(f'{SRC}/venues.json', encoding='utf-8'))
STAFF = {'kspo': '올림픽체조경기장', 'arena': '핸드볼경기장', 'hall': '올림픽홀',
         'woori': '우리금융아트홀', 'lawn88': '88잔디마당'}
PLATE = {'kspo': '체조경기장', 'arena': '핸드볼경기장', 'hall': '올림픽홀',
         'woori': '우리금융아트홀', 'lawn88': '88잔디마당'}
GATE_KO = {'East Gate 2': '동2문', 'North Gate 2': '북2문', 'South Gate 2': '남2문'}
posters = rd('posters')
for v in venues:
    v['posters'] = sum(1 for p in posters if any(m in p['공연장소'].replace(' ', '') for m in v['match']))
    del v['match']
    v['staff'] = STAFF[v['id']]
    v['plate'] = PLATE[v['id']]
    gates = [g.strip() for g in (v['gate'] or '').split('/') if g.strip()]
    v['gates'] = [{'en': g, 'ko': GATE_KO.get(g, '')} for g in gates]
    img = qrcode.make(f"{SITE}?v={v['id']}", image_factory=qrcode.image.svg.SvgPathImage, box_size=10, border=1)
    buf = io.BytesIO(); img.save(buf)
    v['qr'] = re.sub(r'<\?xml[^>]*>', '', buf.getvalue().decode())

# Parking congestion records.
cong = rd('parking_congestion')
ST = {'원활': 'ok', '혼잡': 'busy', '만차': 'full'}
byhour = collections.defaultdict(lambda: {'ok': 0, 'busy': 0, 'full': 0})
bylot = collections.defaultdict(lambda: {'ok': 0, 'busy': 0, 'full': 0})
wk = {'weekend': {'ok': 0, 'busy': 0, 'full': 0}, 'weekday': {'ok': 0, 'busy': 0, 'full': 0}}
for r in cong:
    s = ST[r['혼잡도']]; h = int(r['등록시간'][:2])
    wd = datetime.date.fromisoformat(r['등록일']).weekday()
    wk['weekend' if wd >= 5 else 'weekday'][s] += 1
    bylot[r['주차구역']][s] += 1
    if wd >= 5 and 9 <= h <= 21:
        byhour[h][s] += 1
congestion = {'n': len(cong), 'from': min(r['등록일'] for r in cong), 'to': max(r['등록일'] for r in cong),
              'hours': [{'h': h, **byhour[h]} for h in range(9, 22)],
              'lots': dict(sorted(bylot.items())), 'wk': wk}

# Lawns: open all year, or 1 June to 31 October.
LN = {'나홀로나무': 'Lone Tree hill', '피크닉장': 'Picnic area', '가족놀이동산': 'Family playground',
      '88마당': '88 Lawn Field', '지구촌공원': 'Global Village Park', '전시마당': 'Exhibition lawn'}
KO_FIX = {'88마당': '88잔디마당'}
lawn, seen = [], set()
for r in rd('lawn'):
    k = r['장소']
    if k in LN and k not in seen:
        seen.add(k)
        lawn.append({'n': LN[k], 'ko': KO_FIX.get(k, k), 'season': None if '상시' in r['개방내용'] else [6, 10]})

faq = json.load(open(f'{SRC}/faq_en.json', encoding='utf-8'))
data = {'built': datetime.date.today().isoformat(), 'perf': perf, 'venues': venues,
        'cong': congestion, 'lawn': lawn, 'faq': faq}
tpl = open(f'{SRC}/v3.tpl.html', encoding='utf-8').read()
out = tpl.replace('/*__DATA__*/', json.dumps(data, ensure_ascii=False).replace('</', '<\\/'))
open(f'{OUT}/index.html', 'w', encoding='utf-8').write(out)

ver = datetime.datetime.now().strftime('%Y%m%d%H%M')
open(f'{OUT}/sw.js', 'w', encoding='utf-8').write(open(f'{SRC}/sw.tpl.js', encoding='utf-8').read().replace('__VER__', ver))
open(f'{OUT}/manifest.webmanifest', 'w', encoding='utf-8').write(json.dumps({
    'name': 'OlPark 101', 'short_name': 'OlPark 101', 'start_url': './', 'scope': './',
    'display': 'standalone', 'background_color': '#F3F2F7', 'theme_color': '#6E3F8F',
    'description': 'English guide for concert visitors at Seoul Olympic Park'}, ensure_ascii=False))
print('built', len(out), 'bytes;', len(perf), 'shows;', [(v['id'], v['posters']) for v in venues])
