#!/usr/bin/env python3
"""يدوّر على مرسيدس 560 SL موديل 1989 المعروضة للبيع ويبني صفحة وحدة.
التشغيل: python3 -I tools/sl560/update.py   (يكتب data.json و index.html جنبه)
مصدر ما فتح = نخلي سياراته مثل ما هي ونكتب إنه ما انفحص. ما يخترع أي رقم أو سعر.
"""
import base64, html, io, json, pathlib, re, subprocess, sys, tarfile, urllib.parse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone

D = pathlib.Path(__file__).resolve().parent
NOW = datetime.now(timezone(timedelta(hours=3)))
TODAY = NOW.strftime('%Y-%m-%d')

def get(url, binary=False):
    r = subprocess.run(['curl', '-sL', '--compressed', '--max-time', '30', '-A', 'Mozilla/5.0',
                        '-w', '\n%{http_code}', url], capture_output=True)
    body, _, code = r.stdout.rpartition(b'\n')
    if code != b'200' or len(body) < 1000:
        raise RuntimeError(f'{code.decode()} {url}')
    return body if binary else body.decode('utf-8', 'ignore')

def text(s):
    s = re.sub(r'(?s)<(script|style|svg).*?</\1>', ' ', s)
    return html.unescape(re.sub(r'\s*\n\s*', ' | ', re.sub(r'<[^>]+>', '\n', s)))

def find(p, s, d=''):
    m = re.search(p, s)
    return m[1].strip() if m else d

def num(s):
    s = re.sub(r'[^\d]', '', s or '')
    return int(s) if s else None

COL = {'black': 'أسود', 'jade black': 'أسود', 'white': 'أبيض', 'arctic white': 'أبيض', 'artic white': 'أبيض',
       'red': 'أحمر', 'garnet red': 'عنابي', 'silver': 'فضي', 'grey': 'رمادي', 'gray': 'رمادي', 'green': 'أخضر',
       'smoke silver metalli': 'فضي دخاني', 'petrol blue-green': 'أزرق بترولي'}
CTRY = {'IT': ('إيطاليا', 30), 'AT': ('النمسا', 31), 'DE': ('ألمانيا', 32), 'FR': ('فرنسا', 33),
        'BE': ('بلجيكا', 34), 'NL': ('هولندا', 35), 'ES': ('إسبانيا', 36), 'LU': ('لوكسمبورغ', 34)}

def car(**k):
    b = dict(year=1989, price=None, cur='', km=None, color='', seller='', phones=[], wa='', note='', near='')
    b.update(k); return b

# ---------- المصادر ----------
def q8nitro():
    known = {'https://www.q8nitro.com/1989-mercedes-benz-sl-560-61k-mile'}
    for p in ('https://www.q8nitro.com/cars', 'https://www.q8nitro.com/cars?page=2', 'https://www.q8nitro.com/cars?page=3'):
        try:
            known |= {u for u in re.findall(r'href="(https://www\.q8nitro\.com/1989-[^"]+)"', get(p))
                      if re.search(r'560-?sl(-|$)|sl-?560', u)}
        except RuntimeError: pass
    out = []
    for u in known:
        s = get(u); t = text(s); head = t[:1500]
        if re.search(r'\| Sold \|', head): continue
        if 'For Sale' not in head: raise RuntimeError('شكل الصفحة تغيّر ' + u)
        loc = find(r'Location: \| ([^|]+)', t)
        bh = 'Bahrain' in loc
        mi, km = num(find(r'Mileage: ([\d,]+) miles', t)), num(find(r'Mileage: ([\d,]+) km', t))
        up = find(r'/upload/listing/(\d{4}/\d{2})/', s)
        ph = list(dict.fromkeys(re.findall(r'tel:(\d{8,})', s)))
        out.append(car(id='q8:' + u.rsplit('/', 1)[1], url=u, src='Q8Nitro', region='البحرين' if bh else 'الخليج',
            place='البحرين' if bh else loc, rank=1 if bh else 8, price=num(find(r'Price: \| ([\d,]+)', t)),
            cur=find(r'Price: \| [\d,]+ \| (\w+)', t), km=km or (round(mi * 1.60934) if mi else None),
            color='عنابي' if 'Maroon' in t else '', seller='بائع شخصي' if 'Private' in head else '',
            phones=['+' + p for p in ph], wa=ph[0] if ph else '',
            note=('وارد أمريكا. ' if 'U.S. import' in t else '') + (f'صور الإعلان من {up[5:]}/{up[:4]}، فتأكد إنها للحين موجودة.' if up else '')))
    return out

def haraj():
    ids, ok = {}, 0
    for q in ('560SL 1989', 'مرسيدس 560SL', 'مرسيدس كشف 1989', 'مرسيدس SL 1989'):
        s = get('https://haraj.com.sa/search/' + urllib.parse.quote(q)); ok += 1
        for i, slug in re.findall(r'href="/(1\d{10})/([^"]*)"', s):
            ids[i] = urllib.parse.unquote(slug)
    cand = [i for i, n in ids.items() if re.search(r'SL|كشف', n, re.I)
            and not re.search(r'SEL|SEC|CLS|GLS|AMG|قطع|تأجير|لتأجير|علامة|سلف', n, re.I)]
    out = []
    def one(i):
        t = text(get(f'https://haraj.com.sa/{i}/'))
        return i, t.split('قسم العقارات')[0]
    with ThreadPoolExecutor(4) as ex: pages = list(ex.map(one, cand))
    for i, t in pages:
        if 'SL 1989' not in t or re.search(r'\(?(تم البيع|مباع|مباعة)', t): continue
        m = re.search(r'\| ([^|]+) \| تحديث \| ([^|]+) \| ([^|]+) \|', t) or re.search(r'\| ([^|]+) \| ((?:قبل|أمس|اليوم|الأسبوع|الشهر|أول)[^|]*) \| ([^|]+) \|', t)
        city, when, seller = (m[1], m[2], m[3]) if m else ('السعودية', '', '')
        ph = re.search(r'(?<!\d)05\d{8}(?!\d)', t)
        wa = '966' + ph[0][1:] if ph else ''
        km = find(r'الممشى: (\d+) ألف كيلو', t)
        pr = num(find(r'السعر\s*:\s*([\d,،]+)', t))
        city = city.replace('جده', 'جدة')
        note = f'وقت الفحص، البائع محدّث إعلانه {when}. ' if when else ''
        if 'عدم الاتصال' in t: note += 'البائع يبي رسايل بس، بدون اتصال. '
        if 'متوقف' in t: note += 'العداد متوقف.'
        east = city in ('الشرقيه', 'الدمام', 'الخبر', 'الهفوف', 'الظهران', 'القطيف', 'الجبيل')
        out.append(car(id='haraj:' + i, url=f'https://haraj.com.sa/{i}/', src='حراج', region='السعودية', place=city,
            rank=10 if east else 11 if city == 'الرياض' else 13, price=pr, cur='SAR' if pr else '', km=int(km) * 1000 if km else None,
            near='' if '560' in t else 'المحرك مو مذكور، فاسأل البائع هل هي 560.',
            color='تركواز' if 'تركواز' in t else '', seller=seller, phones=['+' + wa] if wa else [], wa=wa, note=note.strip()))
    return out

def opensooq():
    out = []
    for cc, name, rank in (('bh', 'البحرين', 2), ('sa', 'السعودية', 12), ('kw', 'الكويت', 14)):
        s = get(f'https://{cc}.opensooq.com/en/cars/cars-for-sale/mercedes-benz/sl-class/sl-560')
        for b in re.findall(r'<script[^>]*application/ld\+json"[^>]*>(.*?)</script>', s, re.S):
            def walk(o):
                if isinstance(o, dict):
                    if o.get('@type') == 'Vehicle': yield o
                    else:
                        for v in o.values(): yield from walk(v)
                elif isinstance(o, list):
                    for v in o: yield from walk(v)
            for v in walk(json.loads(b)):
                blob = v.get('name', '') + ' ' + v.get('description', '')
                y = find(r'(?<!\d)(198[5-9])(?!\d)', blob)
                if y not in ('1988', '1989') or '560' not in blob or re.search('SEL|SEC', blob): continue
                of = v.get('offers', {})
                out.append(car(id='os:' + v['url'].rsplit('/', 1)[1], url=v['url'], src='السوق المفتوح', region=name,
                    place='الرفاع الشرقي' if 'Eastern Riffa' in s and cc == 'bh' else name, rank=rank, year=int(y),
                    price=num(str(of.get('price', '')).split('.')[0]), cur=of.get('priceCurrency', ''),
                    km=num(find(r'([\d,]{5,}) KM', blob)), seller=(of.get('offeredBy') or {}).get('name', ''),
                    note='الرقم يطلع لك إذا فتحت الإعلان.'))
    return out

def autoscout():
    s = get('https://www.autoscout24.com/lst/mercedes-benz/sl-560/re_1989')
    d = json.loads(find(r'(?s)<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', s))
    out = []
    for l in d['props']['pageProps']['listings']:
        det = [x.get('data') or '' for x in l.get('vehicleDetails', [])]
        if not any(x.endswith('/1989') for x in det): continue
        cc = l['location'].get('countryCode', ''); nm, rk = CTRY.get(cc, (cc, 37))
        ph = list(dict.fromkeys(p['callTo'] for p in l['seller'].get('phones', []) if p.get('callTo')))[:2]
        slug = l['url']
        out.append(car(id='as:' + slug[-36:], url='https://www.autoscout24.com' + slug, src='AutoScout24', region='أوروبا',
            place=f"{l['location'].get('city', '').split(' - ')[0].title()}، {nm}", rank=rk, price=num(l['price']['priceFormatted']), cur='EUR',
            km=num(next((x for x in det if x.endswith(' km')), '')), color=COL.get(find(r'-gasoline-(\w+)-cat_', slug), ''),
            seller=l['seller'].get('companyName') or 'بائع شخصي', phones=ph))
    return out

ST = {'new-york': ('نيويورك', 40), 'pennsylvania': ('بنسلفانيا', 41), 'virginia': ('فرجينيا', 42), 'georgia': ('جورجيا', 43),
      'florida': ('فلوريدا', 44), 'tennessee': ('تينيسي', 45), 'illinois': ('إلينوي', 46), 'arizona': ('أريزونا', 48),
      'nevada': ('نيفادا', 49), 'washington': ('واشنطن', 50)}

def classiccars():
    s = get('https://classiccars.com/listings/find/1989/mercedes-benz/560sl')
    urls = sorted(set(re.findall(r'href="(/listings/view/\d+/1989-mercedes-benz-560sl[^"]*)"', s)))
    if not urls: raise RuntimeError('ما طلعت إعلانات')
    def one(u):
        t = text(get('https://classiccars.com' + u)); t = t.split('7400 E Monte')[0]
        loc = u.split('-for-sale-in-')[1]
        st = next((k for k in ST if re.search(k + r'-\d+$', loc)), None)
        nm, rk = ST.get(st, ('أمريكا', 47))
        city = re.sub(r'-\d+$', '', loc).replace('-' + (st or '~'), '').replace('-', ' ').title()
        if not st: city = find(r'Location: \| ([^|]+)', t)
        ph = [re.sub(r'\D', '', x) for x in re.findall(r'(?:[Cc]all|Cell|CALL)(?: us)?(?: at)? (\(?\d{3}\)?[-. ]\d{3}[-. ]\d{4})', t)]
        ph = [p for p in dict.fromkeys(ph) if p != '4802851600'][:2]
        mi = num(find(r'Odometer: \| ([\d,]+)', t)); col = find(r'Exterior Color: \| ([^|]+)', t)
        auc = 'Auction Vehicle' in t
        return car(id='cc:' + u.split('/')[3], url='https://classiccars.com' + u, src='ClassicCars', region='أمريكا',
            place=f'{city}، {nm}', rank=rk, price=None if auc else num(find(r'Price: \| \$([\d,]+)', t)), cur='USD',
            km=round(mi * 1.60934) if mi else None, color=COL.get(col.lower(), ''), seller=find(r'Listed By: \| (?!Private)([^|]+)', t) or 'بائع شخصي',
            phones=['+1' + p for p in ph], note='معروضة في مزاد، بدون سعر ثابت.' if auc else '')
    with ThreadPoolExecutor(4) as ex: return list(ex.map(one, urls))

def motorcar():
    u = 'https://www.motorcarclassics.com/1989-mercedes-benz-560-class-560-sl-c-1641.htm'
    t = text(get(u))
    if 'Price: $' not in t: return []
    return [car(id='mcc:1641', url=u, src='Motorcar Classics', region='أمريكا', place='Farmingdale، نيويورك', rank=40,
        price=num(find(r'Price: \$([\d,]+)', t)), cur='USD', km=round(num(find(r'Mileage: \| ([\d,]+)', t)) * 1.60934),
        color='أبيض', seller='Motorcar Classics', phones=['+16317796200'] if '631-779-6200' in t else [])]

def rates(old):
    try:
        m = json.loads(get('https://registry.npmjs.org/@fawazahmed0/currency-api/latest'))
        tf = tarfile.open(fileobj=io.BytesIO(get(m['dist']['tarball'], True)))
        b = json.load(tf.extractfile('package/v1/currencies/bhd.json'))
        return {'date': b['date'], **{c.upper(): b['bhd'][c] for c in ('usd', 'eur', 'sar', 'kwd', 'aed')}}
    except Exception as e:
        print('rates', e); return old

SRC = {'Q8Nitro': q8nitro, 'حراج': haraj, 'السوق المفتوح': opensooq, 'AutoScout24': autoscout,
       'ClassicCars': classiccars, 'Motorcar Classics': motorcar}

def main():
    f = D / 'data.json'
    old = json.loads(f.read_text()) if f.exists() else {'cars': {}, 'gone': {}, 'rates': {}}
    cars, gone, status = {}, old['gone'], {}
    def run(kv):
        try: return kv[0], kv[1](), None
        except Exception as e: return kv[0], None, f'{type(e).__name__}: {e}'
    with ThreadPoolExecutor(6) as ex: res = list(ex.map(run, SRC.items()))
    for name, got, err in res:
        prev = {i: c for i, c in old['cars'].items() if c['src'] == name}
        status[name] = err is None
        print(name, err or len(got))
        if err:
            cars |= prev; continue
        for c in got:
            o = prev.get(c['id']) or gone.pop(c['id'], None) or {}
            c['first'] = o.get('first', TODAY); c['seen'] = TODAY
            c['was'] = o.get('price') if o.get('price') and o['price'] != c['price'] else o.get('was')
            cars[c['id']] = c
        for i, c in prev.items():
            if i not in cars: gone[i] = {**c, 'gone': TODAY}
    lim = (NOW - timedelta(days=30)).strftime('%Y-%m-%d')
    gone = {i: c for i, c in gone.items() if c['gone'] >= lim}
    rt = rates(old['rates'])
    for c in cars.values():
        r = 1 if c['cur'] == 'BHD' else rt.get(c['cur'])
        c['bhd'] = round(c['price'] / r / 50) * 50 if c['price'] and r else None
        if c['cur'] == 'BHD': c['bhd'] = c['price']
    new = [c for c in cars.values() if c['first'] == TODAY and old['cars']]
    data = {'updated': NOW.strftime('%Y-%m-%d %H:%M'), 'start': old.get('start', TODAY), 'rates': rt, 'status': status, 'cars': cars, 'gone': gone}
    f.write_text(json.dumps(data, ensure_ascii=False, indent=1))
    pub = {**data, 'cars': sorted(cars.values(), key=lambda c: (c['rank'], c['bhd'] or 9e9)), 'gone': list(gone.values())}
    img = D / 'hero.jpg'
    page = (D / 'template.html').read_text()
    page = page.replace('/*DATA*/null', json.dumps(pub, ensure_ascii=False).replace('<', '\\u003c'))
    page = page.replace('HERO', 'data:image/jpeg;base64,' + base64.b64encode(img.read_bytes()).decode())
    (D / 'index.html').write_text(page)
    print('سيارات', len(cars), '| جديد', [(c['place'], c['price'], c['cur'], c['url']) for c in new],
          '| اختفت اليوم', [c['place'] for c in gone.values() if c['gone'] == TODAY])
    if not any(status.values()): sys.exit('ولا مصدر فتح')

main()
