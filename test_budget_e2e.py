# -*- coding: utf-8 -*-
"""오늘쏜다 · Beauty — 예산 꽉 채우기 MVP · 단위 + Playwright E2E (390x844, light/dark, 오프라인)"""
import os, sys, json, time, threading, functools, http.server, socketserver, shutil

os.environ['LD_LIBRARY_PATH'] = '/workspace/work/chromedeps/sys/usr/lib/x86_64-linux-gnu:' + os.environ.get('LD_LIBRARY_PATH', '')
from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/channel-beauty'
PORT = 8163
CH = '/workspace/work/chrome/chrome-headless-shell-linux64/chrome-headless-shell'
DL = '/workspace/downloads'
SHOTS = os.path.join(ROOT, '_shots')
os.makedirs(SHOTS, exist_ok=True)

RESULTS = []
def check(group, name, ok, detail=''):
    RESULTS.append((group, name, bool(ok), str(detail)))
    print(('  PASS ' if ok else '  FAIL ') + f'[{group}] {name}' + ('' if ok else f'  -> {detail}'))

class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
def serve():
    handler = functools.partial(Quiet, directory=ROOT)
    socketserver.TCPServer.allow_reuse_address = True
    socketserver.TCPServer(('127.0.0.1', PORT), handler).serve_forever()
threading.Thread(target=serve, daemon=True).start()
time.sleep(0.3)

CONSOLE_ERRORS, PAGE_ERRORS, EXTERNAL_REQS = [], [], []

def make_ctx(browser, scheme):
    ctx = browser.new_context(viewport={'width': 390, 'height': 844}, locale='ko-KR', is_mobile=True,
                              has_touch=True, color_scheme=scheme, device_scale_factor=2,
                              permissions=['clipboard-read', 'clipboard-write'])
    def route_h(r, req):
        u = req.url
        if u.startswith(f'http://127.0.0.1:{PORT}') or u.startswith('blob:') or u.startswith('data:'):
            r.continue_()
        else:
            EXTERNAL_REQS.append(u); r.abort()
    ctx.route('**/*', route_h)
    return ctx

def attach(pg):
    pg.on('console', lambda m: CONSOLE_ERRORS.append(m.text) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: PAGE_ERRORS.append(str(e)))

OVERFLOW_JS = """() => {
  const vw = window.innerWidth;
  const doc = document.documentElement;
  const scrollOver = Math.max(doc.scrollWidth, document.body.scrollWidth) - vw;
  let worst = null, worstR = 0, worstL = 0;
  const all = document.querySelectorAll('body *');
  for (const el of all) {
    const cs = getComputedStyle(el);
    if (cs.display === 'none' || cs.visibility === 'hidden') continue;
    const r = el.getBoundingClientRect();
    if (r.width === 0 && r.height === 0) continue;
    if (r.right > vw + 0.5 && r.right - vw > worstR) { worstR = r.right - vw; worst = el.tagName + '.' + (el.className||'').toString().slice(0,40); }
    if (r.left < -0.5 && -r.left > worstL) { worstL = -r.left; }
  }
  let hscroll = null;
  for (const el of all) {
    if (['INPUT','TEXTAREA','SELECT'].includes(el.tagName)) continue;
    const cs = getComputedStyle(el);
    if (cs.display === 'none') continue;
    if (el.scrollWidth > el.clientWidth + 1 && cs.overflowX !== 'hidden' && cs.overflowX !== 'clip' && el.clientWidth > 0) {
      if (!hscroll || el.scrollWidth - el.clientWidth > hscroll.diff) hscroll = {diff: el.scrollWidth - el.clientWidth, tag: el.tagName, cls: (el.className||'').toString().slice(0,40)};
    }
  }
  return {vw, scrollOver, worstR: Math.round(worstR*10)/10, worst: worst, worstL: Math.round(worstL*10)/10, hscroll};
}"""
def no_overflow(pg, group, label):
    rep = pg.evaluate(OVERFLOW_JS)
    ok = rep['scrollOver'] <= 0 and rep['worstR'] <= 0.5 and rep['worstL'] <= 0.5 and rep['hscroll'] is None
    check(group, f'가로 오버플로 0px · {label}', ok, json.dumps(rep, ensure_ascii=False))
    return rep

def txt(pg, sel):
    return pg.locator(sel).first.inner_text().strip()

def wait_text(pg, text, timeout=4000):
    pg.wait_for_function("""(t) => document.body.innerText.includes(t)""", arg=text, timeout=timeout)

def click_action(pg, action, extra=''):
    pg.locator(f'[data-action="{action}"]{extra}').first.click()
    pg.wait_for_timeout(160)

def pick_card(pg, item_id, wait_title):
    pg.locator(f'.pick-card[data-id="{item_id}"]').click()
    pg.wait_for_function("""(t) => { const h = document.querySelector('.h2'); return h && h.innerText.includes(t); }""", arg=wait_title, timeout=4000)
    pg.wait_for_timeout(120)

# ---------- 좌우 밸런스게임(Step 2) 레이아웃 계측 ----------
LR_JS = r"""() => {
  const row = document.querySelector('.vs-row');
  const rr = row.getBoundingClientRect();
  const badge = document.querySelector('.vs-badge');
  const br = badge.getBoundingClientRect();
  const ring = {l: br.left - 2, r: br.right + 2, t: br.top - 2, b: br.bottom + 2};
  const cards = [...document.querySelectorAll('.pick-card')].map(c => {
    const r = c.getBoundingClientRect();
    const lh = el => parseFloat(getComputedStyle(el).lineHeight);
    const lines = el => el.getBoundingClientRect().height / lh(el);
    const name = c.querySelector('.p-name'), note = c.querySelector('.p-note');
    const foot = c.querySelector('.p-foot').getBoundingClientRect();
    const cta = c.querySelector('.pick-cta').getBoundingClientRect();
    const price = c.querySelector('.p-price').getBoundingClientRect();
    const body = c.querySelector('.pick-body');
    return {id: c.getAttribute('data-id'), left: r.left, right: r.right, top: r.top, bottom: r.bottom, width: r.width, height: r.height,
            nameLines: lines(name), noteLines: lines(note),
            nameTrunc: name.scrollWidth > name.clientWidth + 1, noteTrunc: note.scrollWidth > note.clientWidth + 1,
            brandTrunc: c.querySelector('.brand-name').scrollWidth > c.querySelector('.brand-name').clientWidth + 1,
            innerHScroll: Math.max(...[...c.querySelectorAll('*')].map(e => e.scrollWidth - e.clientWidth)),
            bodyJustify: getComputedStyle(body).justifyContent,
            footBottom: foot.bottom, ctaRight: cta.right, ctaLeft: cta.left, priceRight: price.right, ctaText: c.querySelector('.pick-cta').innerText.trim()};
  });
  const clear = [...document.querySelectorAll('.pick-card .brand-name, .pick-card .src, .pick-card .p-name, .pick-card .p-note, .pick-card .p-price, .pick-card .pick-cta')].map(el => {
    const r = el.getBoundingClientRect();
    if (!(r.top < ring.b && r.bottom > ring.t)) return null;
    return r.left < rr.left + rr.width/2 ? ring.l - r.right : r.left - ring.r;
  }).filter(v => v !== null);
  const cs = getComputedStyle(row), bs = getComputedStyle(badge);
  return {
    display: cs.display, cols: cs.gridTemplateColumns.split(' ').filter(Boolean).length, gap: parseFloat(cs.columnGap),
    row: {l: rr.left, r: rr.right, t: rr.top, b: rr.bottom, w: rr.width},
    badge: {cx: br.left + br.width/2, cy: br.top + br.height/2, w: br.width, h: br.height, l: br.left, r: br.right, text: badge.innerText.trim()},
    badgeColors: {fg: bs.color, bg: bs.backgroundColor, stops: (bs.backgroundImage.match(/rgba?\([^)]+\)/g) || []), pos: bs.position},
    cards, minClear: clear.length ? Math.min(...clear) : null,
  };
}"""

def _lum(c):
    import re
    v = []
    for x in re.findall(r'[0-9.]+', c)[:3]:
        x = float(x) / 255.0
        v.append(x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4)
    return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]
def _cr(a, b):
    l1, l2 = _lum(a), _lum(b)
    return (max(l1, l2) + 0.05) / (min(l1, l2) + 0.05)

def check_lr(pg, group, label):
    m = pg.evaluate(LR_JS)
    c0, c1 = m['cards'][0], m['cards'][1]
    check(group, f'좌우 2열 grid(1fr 1fr) · gap 10~12px · {label}', m['display'] == 'grid' and m['cols'] == 2 and 10 <= m['gap'] <= 12, json.dumps({k: m[k] for k in ('display', 'cols', 'gap')}, ensure_ascii=False))
    check(group, f'카드 나란히(L→R) · 동일 높이 · 폭 165~172px · {label}',
          c0['right'] < c1['left'] and abs(c0['top'] - c1['top']) < 0.6 and abs(c0['height'] - c1['height']) < 0.6
          and abs(c0['width'] - c1['width']) < 0.6 and 165 <= c0['width'] <= 172 and c1['right'] <= m['row']['r'] + 0.5,
          json.dumps([{'id': c['id'], **{k: round(c[k], 1) for k in ('left', 'right', 'top', 'width', 'height')}} for c in m['cards']], ensure_ascii=False))
    check(group, f'가운데 원형 VS 배지(absolute) · 정중앙 · 양쪽 카드 겹침 · {label}',
          m['badge']['text'] == 'VS' and m['badgeColors']['pos'] == 'absolute' and abs(m['badge']['w'] - m['badge']['h']) < 0.5
          and abs(m['badge']['cx'] - (m['row']['l'] + m['row']['w'] / 2)) < 1 and abs(m['badge']['cy'] - (c0['top'] + c0['height'] / 2)) < 1
          and m['badge']['l'] < c0['right'] and m['badge']['r'] > c1['left'],
          json.dumps(m['badge'], ensure_ascii=False))
    check(group, f'VS 배지가 글자를 안 가림(여백 ≥2px) · {label}', m['minClear'] is not None and m['minClear'] >= 2, str(m['minClear']))
    s = [m['badgeColors']['bg']] if m['badgeColors'].get('bg') else m['badgeColors']['stops']
    crs = [round(_cr(m['badgeColors']['fg'], x), 2) for x in s] if s else []
    check(group, f'VS 배지 글자 대비 ≥ 4.5:1 · {label}', len(crs) >= 1 and min(crs) >= 4.5, f'{m["badgeColors"]["fg"]} vs {s} -> {crs}')
    check(group, f'상품명 1~3줄 · 한줄설명 1~2줄 · 잘림 0(가로 스크롤 0) · {label}',
          all(0.9 <= c['nameLines'] <= 3.05 and 0.9 <= c['noteLines'] <= 2.05 and not c['nameTrunc'] and not c['noteTrunc']
              and not c['brandTrunc'] and c['innerHScroll'] <= 1 for c in m['cards']),
          json.dumps([{k: (round(c[k], 2) if isinstance(c[k], float) else c[k]) for k in ('id', 'nameLines', 'noteLines', 'nameTrunc', 'noteTrunc', 'brandTrunc', 'innerHScroll')} for c in m['cards']], ensure_ascii=False))
    check(group, f'이걸로 → 하단 정렬 동일(flex column space-between) · 가격/라벨 안 겹침 · {label}',
          abs(c0['footBottom'] - c1['footBottom']) < 0.6 and c0['ctaText'] == '이걸로 →' and c1['ctaText'] == '이걸로 →'
          and c0['bodyJustify'] == 'space-between' and c1['bodyJustify'] == 'space-between'
          and c0['priceRight'] < c0['ctaLeft'] and c1['priceRight'] < c1['ctaLeft']
          and c0['ctaRight'] <= c0['right'] - 10 and c1['ctaRight'] <= c1['right'] - 10,
          json.dumps([{k: round(c[k], 1) for k in ('footBottom', 'priceRight', 'ctaLeft', 'ctaRight')} for c in m['cards']], ensure_ascii=False))
    return m

def goto_start(pg):
    pg.evaluate("() => window.__bb && (function(){ const s = window.__bb.state; })()")
    pg.locator('[data-action="restart"]').first.click() if pg.locator('[data-action="restart"]').count() else None
    pg.wait_for_timeout(150)

def run_to_filter(pg, budget, seq, wait_q):
    """start → budget choice → start → bracket seq(3 ids) → filter screen"""
    # start screen: choose budget chip
    pg.locator(f'.budget-chip[data-budget="{budget}"]').click()
    pg.wait_for_timeout(120)
    pg.locator('[data-action="start"]').click()
    pg.wait_for_function("""() => { const h = document.querySelector('.h2'); return h && h.innerText.includes('4강'); }""", timeout=4000)
    pg.wait_for_timeout(120)
    pick_card(pg, seq[0], '4강 · 2경기')
    pick_card(pg, seq[1], '결승')
    pick_card(pg, seq[2], wait_q)

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=CH, args=['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu'])

    # ================= 1) 단위: 데이터 =================
    G = '단위:데이터'
    ctx = make_ctx(browser, 'light')
    pg = ctx.new_page(); attach(pg)
    pg.goto(f'http://127.0.0.1:{PORT}/budget/index.html', wait_until='networkidle')
    pg.wait_for_timeout(300)

    items = pg.evaluate("() => window.__bb.ITEMS")
    tiers = pg.evaluate("() => window.__bb.TIERS")
    filters = pg.evaluate("() => window.__bb.FILTERS")

    check(G, '상품 수 24~28개 범위(28개)', 24 <= len(items) <= 28, f'{len(items)}개')
    ids = [i['id'] for i in items]
    check(G, 'id 중복 없음', len(ids) == len(set(ids)))
    check(G, '모든 상품 가격 정수>0 · 브랜드/이름/노트 존재', all(isinstance(i['price'], int) and i['price'] > 0 and i['brand'] and i['name'] and i['note'] for i in items))
    check(G, '모든 상품 url https · 출처 표기', all(i['url'].startswith('https://') and i['src'] for i in items))
    check(G, 'was(정가) 표기 상품은 was > price', all((i.get('was') or 0) > i['price'] for i in items if i.get('was')))
    check(G, '가짜 투표율·리뷰수·할인율 문구 없음', not any(k in json.dumps(items, ensure_ascii=False) for k in ['% 할인', '투표율', '리뷰 수', '찜 ']))
    # v2 (2026-12-26): 직링크 · 용량 · 단가 데이터
    check(G, '전 상품 직링크 28/28 (검색결과 링크 0)', len(items) == 28 and all(('getSearchMain.do' not in i['url'] and 'search' not in i['url'] and 'query=' not in i['url']) for i in items), str([i['id'] for i in items if 'getSearchMain.do' in i['url'] or 'query=' in i['url']]))
    check(G, '링크 형식 = 올리브영 goodsNo · 카카오 선물 product · 탬버린즈 공식 상품', all(('oliveyoung.co.kr/store/goods/getGoodsDetail.do?goodsNo=A' in i['url'] and i['src'] == '올리브영') or ('gift.kakao.com/product/' in i['url'] and i['src'] == '카카오 선물하기') or ('tamburins.com/kr/item/S' in i['url'] and i['src'] == '탬버린즈 공식') for i in items), str([i['url'] for i in items if not (('oliveyoung.co.kr/store/goods/getGoodsDetail.do?goodsNo=A' in i['url']) or ('gift.kakao.com/product/' in i['url']) or ('tamburins.com/kr/item/S' in i['url']))]))
    check(G, '전 상품 kind·vol·vshort·motif 표기', all(i.get('kind') and i.get('vol') and i.get('vshort') and i.get('motif') for i in items))
    check(G, '용량 단위(unit/uk) 26/28 · 미표기 2개(nonfic·koringko)', all((i.get('unit') and i.get('uk')) or i['id'] in ('nonfic', 'koringko') for i in items) and sum(1 for i in items if i.get('unit')) == 26)
    check(G, '단가(ml/g/매당) = 가격 ÷ 용량 > 0', all((i['price'] / i['unit']) > 0 for i in items if i.get('unit')))
    ids_host = {}
    for i in items:
        ids_host.setdefault(i['url'].split('/')[2], 0)
        ids_host[i['url'].split('/')[2]] += 1
    check(G, '직링크 판매처 분포 = 올리브영 19 · 카카오 선물 8 · 탬버린즈 공식 1', ids_host == {'www.oliveyoung.co.kr': 19, 'gift.kakao.com': 8, 'www.tamburins.com': 1}, str(ids_host))
    for b, ids4 in tiers.items():
        check(G, f'{int(b)//10000}만원 티어 메인 4개', len(ids4) == 4 and all(x in ids for x in ids4), str(ids4))
        check(G, f'{int(b)//10000}만원 티어 전 상품 예산 이내', all(next(i for i in items if i['id'] == x)['price'] <= int(b) for x in ids4))
    mains = [i for i in items if not any(i['id'] in v for k, v in tiers.items() if k != str(i.get('tier', '')))]
    # type/option 규격
    check(G, '향 필터 4개 옵션 라벨', [o['label'] for o in filters['scent']['options']] == ['우디·머스크', '플로럴·비누', '시트러스·상쾌', '바닐라·달달'], str([o['label'] for o in filters['scent']['options']]))
    check(G, '립/메이크업 필터 3개 옵션 라벨', [o['label'] for o in filters['makeup']['options']] == ['쿨톤·핑크', '웜톤·코랄', '투명·생얼'])
    check(G, '스킨케어 필터 3개 옵션 라벨', [o['label'] for o in filters['skin']['options']] == ['속건조·장벽', '잡티·광채', '진정·순함'])
    check(G, '필터 질문 문구', filters['scent']['q'] == '어떤 향 취향이세요?' and filters['makeup']['q'] == '어떤 무드·톤이 잘 어울려요?' and filters['skin']['q'] == '요즘 피부 고민 하나만 고른다면?')

    # ================= 2) 단위: 필터 매칭 전 조합 =================
    G = '단위:필터매칭'
    combos = pg.evaluate("""() => {
      const {ITEMS, TIERS, FILTERS, pickRecs} = window.__bb;
      const map = {}; ITEMS.forEach(i => map[i.id] = i);
      const out = [];
      for (const b of Object.keys(TIERS)) {
        for (const mid of TIERS[b]) {
          const main = map[mid];
          const f = FILTERS[main.type];
          for (const o of f.options) {
            const recs = pickRecs(main.type, o.key, main.id, Number(b) - main.price);
            out.push({budget:Number(b), main:mid, type:main.type, key:o.key, count:recs.length,
                      okType: recs.every(r => r.type === main.type && r.tags.includes(o.key) && r.id !== mid && r.url.startsWith('https://')),
                      uniq: new Set(recs.map(r => r.id)).size === recs.length,
                      ids: recs.map(r => r.id), prices: recs.map(r => r.price)});
          }
        }
      }
      return out;
    }""")
    check(G, f'메인 12 × 옵션 = {len(combos)}조합 전부 2~3개 추천', all(2 <= c['count'] <= 3 for c in combos), str([c for c in combos if not (2 <= c['count'] <= 3)]))
    check(G, '전 조합 타입·태그·url 일치', all(c['okType'] for c in combos), str([c for c in combos if not c['okType']]))
    check(G, '전 조합 중복 없음', all(c['uniq'] for c in combos))
    counts = {}
    for c in combos:
        counts.setdefault(c['type'], []).append(c['count'])
    print('  [단위:필터매칭] 추천 수 분포:', {k: sorted(set(v)) for k, v in counts.items()})

    # 시작 화면
    G = 'E2E:시작'
    check(G, '브랜드 워드마크 SILLAGE · 실라주 표시', 'SILLAGE' in txt(pg, '.brand') and '실라주' in txt(pg, '.brand'))
    check(G, '타이틀 나투 NATU — 나에게 투자한다', pg.title() == '나투 NATU — 나에게 투자한다 | SILLAGE 실라주', pg.title())
    chips = pg.locator('.budget-chip')
    check(G, '예산 칩 3개(3·5·7만)', chips.count() == 3 and all(lbl in pg.locator('.budget-chip').nth(i).inner_text() for i, lbl in enumerate(['3만 원', '5만 원', '7만 원'])))
    check(G, '기본 선택 5만 원', pg.locator('.budget-chip[data-budget="50000"]').get_attribute('aria-checked') == 'true')
    check(G, '시작 버튼 존재', pg.locator('[data-action="start"]').count() == 1)
    check(G, '외부 <img> 없음(오프라인 SVG만)', pg.evaluate("() => document.images.length") == 0)
    no_overflow(pg, G, '시작 화면')
    pg.screenshot(path=os.path.join(SHOTS, 'light-start.png'))

    # ================= 3) E2E Flow A: 5만 원 → 디올 50,000 (100% 케이스) =================
    G = 'E2E:5만원-디올100%'
    pg.locator('.budget-chip[data-budget="30000"]').click(); pg.wait_for_timeout(120)
    check(G, '예산 칩 탭 전환(3만 원)', pg.locator('.budget-chip[data-budget="30000"]').get_attribute('aria-checked') == 'true')
    pg.locator('.budget-chip[data-budget="50000"]').click(); pg.wait_for_timeout(120)
    click_action(pg, 'start')
    wait_text(pg, '4강 · 1경기')
    check(G, '4강 1경기 카드 2장(DIOL vs YSL)', pg.locator('.pick-card').count() == 2 and '어딕트 립 글로우' in pg.locator('.pick-card').nth(0).inner_text() and '캔디글로우' in pg.locator('.pick-card').nth(1).inner_text())
    pd = pg.locator('.pick-card .pick-detail').first
    check(G, '4강 카드 직링크 CTA(공식몰·상세 보기 ↗·새 창)', pd.inner_text().strip() == '공식몰·상세 보기 ↗' and pd.get_attribute('target') == '_blank' and 'gift.kakao.com/product/2259144' in pd.get_attribute('href'), pd.get_attribute('href'))
    pcmp = pg.locator('.pick-card .cmp').first.inner_text()
    check(G, '4강 카드 비교 요약(용량·단가)', '3.2g' in pcmp and '15,625원/g' in pcmp, pcmp)
    pchip = pg.locator('.pick-card .art-kind').first.inner_text() + ' / ' + pg.locator('.pick-card .art-vol').first.inner_text()
    check(G, '4강 카드 아트 배지(유형·용량)', '립 글로우' in pchip and '3.2g' in pchip, pchip)
    check(G, '단계 표시 02 / 04', txt(pg, '#stepInd') == '02 / 04')
    no_overflow(pg, G, '4강 1경기')
    pg.screenshot(path=os.path.join(DL, 'beauty-budget-1-pick.png'))
    pg.screenshot(path=os.path.join(SHOTS, 'light-1-pick-full.png'), full_page=True)

    pick_card(pg, 'dior', '4강 · 2경기')
    check(G, '4강 2경기 카드 2장(헤라 vs 조말론)', '헤라' in pg.locator('.pick-card').nth(0).inner_text() and '조말론' in pg.locator('.pick-card').nth(1).inner_text())
    pick_card(pg, 'jm', '결승')
    check(G, '결승 카드 2장(디올 vs 조말론)', '어딕트 립 글로우' in pg.locator('.pick-card').nth(0).inner_text() and '조말론' in pg.locator('.pick-card').nth(1).inner_text())
    pick_card(pg, 'dior', '어떤 무드·톤이 잘 어울려요?')
    check(G, '필터 질문 = 톤 필터(립/메이크업 메인)', txt(pg, '.h2') == '어떤 무드·톤이 잘 어울려요?' and pg.locator('.opt-btn').count() == 3)
    check(G, '메인 픽 요약 = 디올 50,000원 · 남은 0원', '디올' in txt(pg, '.mini-name') and '50,000원' in txt(pg, '.mini-price') and '남은 예산 0원' in txt(pg, '.mini-price'), txt(pg, '.mini-price'))
    no_overflow(pg, G, '필터 선택 전')
    pg.locator('.opt-btn[data-key="cool"]').click(); pg.wait_for_timeout(250)
    recs = pg.locator('.rec-card')
    check(G, '쿨톤·핑크 추천 3개 표시', recs.count() == 3, str(recs.count()))
    links_ok = pg.evaluate("""() => [...document.querySelectorAll('.rec-card .btn-link')].every(a => a.href.startsWith('https://') && a.target === '_blank' && a.textContent.includes('공식몰·상세 보기') && (a.href.includes('goodsNo=A') || a.href.includes('gift.kakao.com/product/') || a.href.includes('tamburins.com/kr/item/S')))""")
    check(G, '추천 전부 공식몰·상세 보기 ↗ 직링크(https·새 창·상품 상세)', links_ok)
    cmp_ok = pg.evaluate("""() => [...document.querySelectorAll('.rec-card')].every(c => { const t = c.querySelector('.cmp') && c.querySelector('.cmp').innerText; return t && t.includes('원/') && (t.includes('원/g') || t.includes('원/ml')); })""")
    check(G, '추천 카드 전부 비교 요약(정가·용량·단가) 표시', cmp_ok)
    check(G, '100% 케이스 보너스 배너 표시', pg.locator('.bonus').count() == 1 and '이미 100% 꽉 찼어요!' in txt(pg, '.bonus'))
    no_overflow(pg, G, '필터 · 추천 표시')
    pg.screenshot(path=os.path.join(SHOTS, 'light-2-addon-full.png'), full_page=True)

    pg.locator('[data-action="to-result"]').click()
    pg.wait_for_function("() => document.getElementById('pctBig') && document.getElementById('pctBig').innerText !== '0%'", timeout=3000)
    pg.wait_for_timeout(900)
    check(G, '결과 100% 찰칵', txt(pg, '#pctBig') == '100%' and txt(pg, '#pctSub') == '찰칵!', txt(pg, '#pctBig') + ' ' + txt(pg, '#pctSub'))
    check(G, '게이지 캡션 정확', txt(pg, '#gaugeCap') == '50,000원 중 50,000원 · 100% 찰칵!', txt(pg, '#gaugeCap'))
    check(G, '타입 1줄 + 실속 있는', '실속 있는' in txt(pg, '#typeLine') and '쿨톤·핑크' in txt(pg, '#typeLine'), txt(pg, '#typeLine'))
    check(G, '커피값 환산(50,000/4,700=10.6잔)', '10.6잔' in txt(pg, '#coffeeLine'), txt(pg, '#coffeeLine'))
    check(G, '결과 화면 추천 카드 3개 · 담기 버튼', pg.locator('#recList .rec-card').count() == 3 and pg.locator('#recList .btn-add').count() == 3)
    no_overflow(pg, G, '결과 화면')
    pg.screenshot(path=os.path.join(SHOTS, 'light-result-100.png'), full_page=True)

    # 담기 → 초과 상태 → 해제
    first_id = pg.locator('#recList .rec-card').first.get_attribute('data-id')
    pg.locator('#recList .rec-card').first.locator('.btn-add').click(); pg.wait_for_timeout(200)
    check(G, '담기 탭 → 120% + 예산 9,900원 초과 표시', txt(pg, '#pctBig') == '120%' and '9,900원 초과' in txt(pg, '#pctSub'), txt(pg, '#pctBig') + ' / ' + txt(pg, '#pctSub'))
    check(G, '담김 버튼 상태', '담김' in pg.locator('#recList .rec-card').first.locator('.btn-add').inner_text())
    pg.locator('#recList .rec-card').first.locator('.btn-add').click(); pg.wait_for_timeout(200)
    check(G, '담기 해제 → 100% 복귀', txt(pg, '#pctBig') == '100%' and txt(pg, '#pctSub') == '찰칵!')

    # 복사 버튼
    pg.locator('#copyBtn').click(); pg.wait_for_timeout(250)
    check(G, '복사 버튼 상태 "복사했어요 ✓"', '복사했어요' in txt(pg, '#copyBtn'), txt(pg, '#copyBtn'))
    clip = pg.evaluate("() => navigator.clipboard.readText()")
    check(G, '클립보드: SILLAGE · 메인 픽 · 게이지 · 타입 · 커피 · 해시태그', all(k in clip for k in ['SILLAGE(실라주)', '디올 어딕트 립 글로우', '50,000원 중 50,000원 · 100% 찰칵!', '실속 있는', '아메리카노 10.6잔', '#SILLAGE']), clip)
    check(G, '클립보드: 아직 없음 표기', '담은 추천 · 아직 없음' in clip, clip)

    # 다시 고르기
    pg.locator('[data-action="restart"]').click(); pg.wait_for_timeout(200)
    check(G, '다시 고르기 → 시작 화면 복귀', txt(pg, '#stepInd') == '01 / 04' and pg.locator('.budget-chip.is-on').count() == 1)

    # ================= 4) E2E Flow B: 5만 원 → 헤라 36,000 → 웜톤·코랄 → 담기 =================
    G = 'E2E:5만원-헤라-웜톤'
    run_to_filter(pg, 50000, ['ysl', 'hera', 'hera'], '어떤 무드·톤이 잘 어울려요?')
    check(G, '헤라 36,000 · 남은 예산 14,000원', '36,000원' in txt(pg, '.mini-price') and '남은 예산 14,000원' in txt(pg, '.mini-price'), txt(pg, '.mini-price'))
    check(G, '톤 필터 3옵션 · 보너스 배너 없음(잔액 14,000)', pg.locator('.opt-btn').count() == 3 and pg.locator('.bonus').count() == 0)
    pg.locator('.opt-btn[data-key="warm"]').click(); pg.wait_for_timeout(250)
    rec_cards = pg.locator('.rec-card').all_inner_texts()
    check(G, '웜톤·코랄 추천 3개 · 1순위 롬앤 멜팅 밤 9,900', len(rec_cards) == 3 and '롬앤' in rec_cards[0] and '9,900원' in rec_cards[0], str([c.replace('\n', ' ')[:60] for c in rec_cards]))
    fit0 = txt(pg, '.rec-card .fit')
    check(G, '1순위 배지 "예산 딱 · 4,100원 남음"', fit0 == '예산 딱 · 4,100원 남음', fit0)
    no_overflow(pg, G, '필터 추천')
    pg.evaluate("() => window.scrollTo(0, 0)"); pg.wait_for_timeout(150)
    pg.screenshot(path=os.path.join(DL, 'beauty-budget-2-addon.png'))
    pg.evaluate("() => { const s = document.getElementById('recSection'); if (s) window.scrollTo(0, s.getBoundingClientRect().top + window.scrollY - 12); }"); pg.wait_for_timeout(150)
    pg.locator('.rec-card .btn-add').first.click(); pg.wait_for_timeout(250)
    dock = txt(pg, '#dockCap')
    check(G, '담기 → 하단 게이지 "50,000원 중 45,900원 · 92% 찰칵!"', dock == '50,000원 중 45,900원 · 92% 찰칵!', dock)
    pg.locator('[data-action="to-result"]').click(); pg.wait_for_timeout(950)
    check(G, '결과 92% · 게이지 계산 정확', txt(pg, '#pctBig') == '92%' and txt(pg, '#gaugeCap') == '50,000원 중 45,900원 · 92% 찰칵!', txt(pg, '#gaugeCap'))
    check(G, '타입 "알뜰한 복숭아빛…"', txt(pg, '#typeLine').startswith('알뜰한 복숭아빛'), txt(pg, '#typeLine'))
    check(G, '결과 화면 메인 픽 = 헤라 · 담김 표시', '헤라' in txt(pg, '.sum-card') and '담김' in pg.locator('#recList .btn-add').first.inner_text() and 'is-added' in (pg.locator('#recList .rec-card').first.get_attribute('class') or ''))
    clip2 = pg.evaluate("() => window.__bb.buildCopyText()")
    check(G, '복사 텍스트에 담은 추천·타입 포함', '담은 추천 · 롬앤' in clip2 and '오늘의 타입 · 알뜰한' in clip2 and '웜톤·코랄' in clip2, clip2)
    pg.screenshot(path=os.path.join(SHOTS, 'light-result-92.png'), full_page=True)
    # 뒤로가기 (결과 → 필터: 선택 유지)
    pg.locator('#backBtn').click(); pg.wait_for_timeout(250)
    check(G, '뒤로가기 → 필터 유지(웜톤 선택·담김 유지)', txt(pg, '.h2') == '어떤 무드·톤이 잘 어울려요?' and pg.locator('.opt-btn.is-on').count() == 1 and pg.locator('.rec-card.is-added').count() == 1)
    # 구경하기 링크 속성
    href0 = pg.locator('.rec-card .btn-link').first.get_attribute('href')
    check(G, '추천 카드 직링크 href = 올리브영 goodsNo 상세', href0.startswith('https://') and 'oliveyoung' in href0 and 'getGoodsDetail.do?goodsNo=A' in href0, href0)
    # 뒤로가기 (필터 → 결승)
    pg.locator('#backBtn').click(); pg.wait_for_timeout(250)
    check(G, '뒤로가기 → 결승 화면', '결승' in txt(pg, '.h2'))
    pg.locator('#backBtn').click(); pg.wait_for_timeout(250)
    check(G, '결승에서 뒤로가기 → 4강 2경기', '4강 · 2경기' in txt(pg, '.h2'))

    # ================= 5) E2E Flow C: 3만 원 → 원씽 → 속건조·장벽 → 담기 (98%) =================
    G = 'E2E:3만원-원씽-속건조'
    pg.locator('[data-action="restart"]').first.click() if pg.locator('[data-action="restart"]').count() else pg.evaluate("() => history.length")
    pg.wait_for_timeout(150)
    if txt(pg, '#stepInd') != '01 / 04':
        pg.goto(f'http://127.0.0.1:{PORT}/budget/index.html', wait_until='networkidle'); pg.wait_for_timeout(250)
    run_to_filter(pg, 30000, ['lrp', 'one', 'one'], '요즘 피부 고민 하나만 고른다면?')
    check(G, '스킨케어 필터 질문 · 3옵션', txt(pg, '.h2') == '요즘 피부 고민 하나만 고른다면?' and pg.locator('.opt-btn').count() == 3)
    check(G, '원씽 14,900 · 남은 15,100', '14,900원' in txt(pg, '.mini-price') and '남은 예산 15,100원' in txt(pg, '.mini-price'), txt(pg, '.mini-price'))
    no_overflow(pg, G, '스킨 필터 선택 전')
    pg.locator('.opt-btn[data-key="dry"]').click(); pg.wait_for_timeout(250)
    rn3 = pg.locator('.rec-card').all_inner_texts()
    check(G, '속건조·장벽 추천 3개 · 1순위 토리든 마스크 14,600', len(rn3) == 3 and '토리든' in rn3[0] and '14,600원' in rn3[0], str([c.replace('\n', ' ')[:60] for c in rn3]))
    check(G, '1순위 배지 "예산 딱 · 500원 남음"', txt(pg, '.rec-card .fit') == '예산 딱 · 500원 남음', txt(pg, '.rec-card .fit'))
    no_overflow(pg, G, '스킨 필터 추천 표시')
    pg.screenshot(path=os.path.join(SHOTS, 'light-2-addon-skin-full.png'), full_page=True)
    pg.locator('.rec-card .btn-add').first.click(); pg.wait_for_timeout(250)
    check(G, '담기 → "30,000원 중 29,500원 · 98% 찰칵!"', txt(pg, '#dockCap') == '30,000원 중 29,500원 · 98% 찰칵!', txt(pg, '#dockCap'))
    pg.locator('[data-action="to-result"]').click(); pg.wait_for_timeout(950)
    check(G, '결과 98% 찰칵', txt(pg, '#pctBig') == '98%' and txt(pg, '#gaugeCap') == '30,000원 중 29,500원 · 98% 찰칵!', txt(pg, '#gaugeCap'))
    check(G, '커피 6.3잔', '6.3잔' in txt(pg, '#coffeeLine'), txt(pg, '#coffeeLine'))
    check(G, '타입 실속 있는…', txt(pg, '#typeLine').startswith('실속 있는 '), txt(pg, '#typeLine'))
    no_overflow(pg, G, '3만 원 결과 화면')
    pg.screenshot(path=os.path.join(DL, 'beauty-budget-3-result.png'))
    pg.screenshot(path=os.path.join(SHOTS, 'light-result-98-full.png'), full_page=True)

    # ================= 6) E2E Flow D: 7만 원 → 프라다 → 투명·생얼 → 담기 (69,900) =================
    G = 'E2E:7만원-프라다-생얼'
    pg.locator('[data-action="restart"]').click(); pg.wait_for_timeout(200)
    run_to_filter(pg, 70000, ['prada', 'obge', 'prada'], '어떤 무드·톤이 잘 어울려요?')
    check(G, '프라다 60,000 · 남은 10,000', '60,000원' in txt(pg, '.mini-price') and '남은 예산 10,000원' in txt(pg, '.mini-price'), txt(pg, '.mini-price'))
    pg.locator('.opt-btn[data-key="sheer"]').click(); pg.wait_for_timeout(250)
    rp4 = pg.locator('.rec-card .rec-price').all_inner_texts()
    check(G, '생얼 추천: 롬앤 9,900 → 브링그린 6,400 → 코링코 14,900', rp4 == ['9,900원', '6,400원', '14,900원'], str(rp4))
    check(G, '3순위 배지 "+4,900원 초과"', '+4,900원 초과' in pg.locator('.rec-card').nth(2).inner_text(), pg.locator('.rec-card').nth(2).inner_text().replace('\n', ' | '))
    pg.locator('.rec-card .btn-add').first.click(); pg.wait_for_timeout(250)
    check(G, '담기 → 69,900 · 100% 찰칵', txt(pg, '#dockCap') == '70,000원 중 69,900원 · 100% 찰칵!', txt(pg, '#dockCap'))
    pg.locator('[data-action="to-result"]').click(); pg.wait_for_timeout(950)
    check(G, '결과 100% · 69,900원', txt(pg, '#pctBig') == '100%' and '70,000원 중 69,900원' in txt(pg, '#gaugeCap'), txt(pg, '#gaugeCap'))
    clip4 = pg.evaluate("() => window.__bb.buildCopyText()")
    check(G, '복사 텍스트 7만원 예산 표기', '7만원, 나에게 투자한다' in clip4 and '프라다' in clip4, clip4)

    # ================= 7) E2E Flow E: 7만 원 → 탬버린즈(향) → 시트러스/우디 옵션 전환 =================
    G = 'E2E:7만원-탬버린즈-향필터'
    pg.locator('[data-action="restart"]').click(); pg.wait_for_timeout(200)
    run_to_filter(pg, 70000, ['tambu', 'nonfic', 'tambu'], '어떤 향 취향이세요?')
    check(G, '향 필터 4옵션', pg.locator('.opt-btn').count() == 4)
    labels = [pg.locator('.opt-btn .opt-label').nth(i).inner_text() for i in range(4)]
    check(G, '향 옵션 = 우디·머스크/플로럴·비누/시트러스·상쾌/바닐라·달달', labels == ['우디·머스크', '플로럴·비누', '시트러스·상쾌', '바닐라·달달'], str(labels))
    check(G, '탬버린즈 48,000 · 남은 22,000', '남은 예산 22,000원' in txt(pg, '.mini-price'), txt(pg, '.mini-price'))
    no_overflow(pg, G, '향 필터 선택 전')
    pg.locator('.opt-btn[data-key="citrus"]').click(); pg.wait_for_timeout(250)
    rn5 = pg.locator('.rec-card').all_inner_texts()
    check(G, '시트러스 추천 2개(조말론·오브제)', len(rn5) == 2 and '조말론' in rn5[0] and '오브제' in rn5[1], str([c.replace('\n', ' ')[:50] for c in rn5]))
    pg.locator('.rec-card .btn-add').first.click(); pg.wait_for_timeout(200)
    check(G, '시트러스 1순위 담기 → 초과 표시', '초과' in txt(pg, '#dockCap'), txt(pg, '#dockCap'))
    pg.locator('.opt-btn[data-key="woody"]').click(); pg.wait_for_timeout(250)
    rn6 = pg.locator('.rec-card .rec-name').all_inner_texts()
    check(G, '우디 전환 → 추천 3개 · 담김 초기화', len(rn6) == 3 and pg.locator('.rec-card.is-added').count() == 0, str(rn6))
    pg.locator('.rec-card .btn-add').first.click(); pg.wait_for_timeout(200)
    check(G, '우디 1순위(912 15,580) 담기 → 63,580원 91%', txt(pg, '#dockCap') == '70,000원 중 63,580원 · 91% 찰칵!', txt(pg, '#dockCap'))
    pg.screenshot(path=os.path.join(SHOTS, 'light-2-addon-scent-full.png'), full_page=True)

    # ================= 8) E2E Flow F: 5만 원 → 입생로랑 49,000 (잔액 1,000) → +1만원 보너스 =================
    G = 'E2E:보너스-입생로랑'
    pg.locator('[data-action="restart"]').click(); pg.wait_for_timeout(200)
    run_to_filter(pg, 50000, ['ysl', 'hera', 'ysl'], '어떤 무드·톤이 잘 어울려요?')
    check(G, '입생 49,000 · 남은 1,000 · 보너스 배너', '남은 예산 1,000원' in txt(pg, '.mini-price') and '잔액이 1,000원뿐이에요' in txt(pg, '.bonus'), txt(pg, '.mini-price') + ' / ' + txt(pg, '.bonus'))
    pg.locator('.opt-btn[data-key="cool"]').click(); pg.wait_for_timeout(250)
    badges_before = [pg.locator('.rec-card .fit').nth(i).inner_text() for i in range(pg.locator('.rec-card').count())]
    check(G, '보너스 전 전부 초과 배지', all('초과' in b for b in badges_before), str(badges_before))
    pg.locator('.switch').click(); pg.wait_for_timeout(250)
    check(G, '보너스 켜짐 → 남은 예산 11,000 · 배지 갱신', '남은 예산 11,000원' in txt(pg, '.mini-price') and '예산 딱 · 1,100원 남음' == txt(pg, '.rec-card .fit'), txt(pg, '.mini-price') + ' / ' + txt(pg, '.rec-card .fit'))
    pg.locator('.rec-card .btn-add').first.click(); pg.wait_for_timeout(250)
    check(G, '보너스 포함 게이지 98%', txt(pg, '#dockCap') == '60,000원 중 58,900원 · 98% 찰칵!', txt(pg, '#dockCap'))
    pg.locator('[data-action="to-result"]').click(); pg.wait_for_timeout(950)
    check(G, '결과 캡션: 예산 50,000 + 보너스 10,000 = 60,000 중 58,900 · 98%', '예산 50,000원 + 보너스 10,000원 = 60,000원 중 58,900원 · 98% 찰칵!' == txt(pg, '#gaugeCap'), txt(pg, '#gaugeCap'))
    no_overflow(pg, G, '보너스 결과 화면')
    pg.screenshot(path=os.path.join(SHOTS, 'light-result-bonus.png'), full_page=True)

    # ================= 8-B) 좌우 밸런스게임(Step 2) 전 12개 메인 픽 카드 검증 =================
    LG = 'E2E:좌우밸런스게임'
    lr_screens = [
        (30000, [], '3만 원 4강 1경기'),
        (30000, ['loc'], '3만 원 4강 2경기'),
        (30000, ['loc', 'fresh'], '3만 원 결승'),
        (50000, [], '5만 원 4강 1경기'),
        (50000, ['dior'], '5만 원 4강 2경기'),
        (50000, ['dior', 'hera'], '5만 원 결승'),
        (70000, [], '7만 원 4강 1경기'),
        (70000, ['prada'], '7만 원 4강 2경기'),
        (70000, ['prada', 'obge'], '7만 원 결승'),
    ]
    for budget, seq, label in lr_screens:
        pg.goto(f'http://127.0.0.1:{PORT}/budget/index.html', wait_until='networkidle'); pg.wait_for_timeout(150)
        pg.locator(f'.budget-chip[data-budget="{budget}"]').click(); pg.wait_for_timeout(100)
        pg.locator('[data-action="start"]').click(); pg.wait_for_timeout(250)
        for sid in seq:
            pg.locator(f'.pick-card[data-id="{sid}"]').click(); pg.wait_for_timeout(400)
        pg.wait_for_timeout(150)
        check_lr(pg, LG, label)
        no_overflow(pg, LG, f'좌우 밸런스게임 · {label}')
        if label == '5만 원 4강 1경기':
            pg.screenshot(path=os.path.join(DL, 'beauty-budget-1-pick-lr.png'))
            pg.screenshot(path=os.path.join(SHOTS, 'light-1-pick-lr-full.png'), full_page=True)
        if label == '3만 원 4강 2경기':
            pg.screenshot(path=os.path.join(SHOTS, 'light-1-pick-3line-full.png'), full_page=True)

    # 라이트 모드 누적 오류 0
    check('E2E:안정성', 'console error 0 (light)', len(CONSOLE_ERRORS) == 0, str(CONSOLE_ERRORS[:3]))
    check('E2E:안정성', 'pageerror 0 (light)', len(PAGE_ERRORS) == 0, str(PAGE_ERRORS[:3]))
    check('E2E:안정성', '외부 네트워크 요청 0 (light)', len(EXTERNAL_REQS) == 0, str(EXTERNAL_REQS[:3]))
    ctx.close()

    # ================= 9) 다크 모드 패스 =================
    G = 'E2E:다크모드'
    ctx_d = make_ctx(browser, 'dark')
    pgd = ctx_d.new_page(); attach(pgd)
    pgd.goto(f'http://127.0.0.1:{PORT}/budget/index.html', wait_until='networkidle'); pgd.wait_for_timeout(300)
    bg = pgd.evaluate("() => getComputedStyle(document.body).backgroundColor")
    check(G, '다크 배경 적용', bg in ('rgb(15, 15, 15)',), bg)
    no_overflow(pgd, G, '시작')
    pgd.screenshot(path=os.path.join(SHOTS, 'dark-start.png'))
    pgd.locator('[data-action="start"]').click(); pgd.wait_for_timeout(300)
    check_lr(pgd, LG, '다크 5만 원 4강 1경기')
    no_overflow(pgd, LG, '다크 좌우 밸런스게임')
    pgd.screenshot(path=os.path.join(SHOTS, 'dark-bracket-lr.png'))
    pgd.goto(f'http://127.0.0.1:{PORT}/budget/index.html', wait_until='networkidle'); pgd.wait_for_timeout(200)
    run_to_filter(pgd, 50000, ['dior', 'jm', 'dior'], '어떤 무드·톤이 잘 어울려요?')
    no_overflow(pgd, G, '4강/필터')
    pgd.screenshot(path=os.path.join(SHOTS, 'dark-bracket.png'))
    pgd.locator('.opt-btn[data-key="cool"]').click(); pgd.wait_for_timeout(250)
    no_overflow(pgd, G, '필터 추천')
    pgd.screenshot(path=os.path.join(SHOTS, 'dark-2-addon.png'))
    pgd.locator('.switch').click(); pgd.wait_for_timeout(250) if pgd.locator('.switch').count() else None
    pgd.locator('.rec-card .btn-add').first.click(); pgd.wait_for_timeout(250)
    pgd.locator('[data-action="to-result"]').click(); pgd.wait_for_timeout(950)
    no_overflow(pgd, G, '결과')
    check(G, '다크 결과 100% 찰칵(보너스 60,000 중 59,900)', txt(pgd, '#pctBig') == '100%' and '59,900원' in txt(pgd, '#gaugeCap') and '찰칵' in txt(pgd, '#gaugeCap'), txt(pgd, '#gaugeCap'))
    pgd.screenshot(path=os.path.join(SHOTS, 'dark-result.png'), full_page=True)
    # 다크 가독성: 주요 텍스트/배경 대비 계산 (본문 ink vs card bg)
    contrast = pgd.evaluate("""() => {
      function lum(c){ const m = c.match(/\\d+(\\.\\d+)?/g).map(Number).slice(0,3).map(v => { v/=255; return v<=0.03928 ? v/12.92 : Math.pow((v+0.055)/1.055, 2.4); }); return 0.2126*m[0]+0.7152*m[1]+0.0722*m[2]; }
      function cr(a,b){ const l1=lum(a), l2=lum(b); return (Math.max(l1,l2)+0.05)/(Math.min(l1,l2)+0.05); }
      const body = getComputedStyle(document.body);
      const card = document.querySelector('.rec-card');
      const cs = card ? getComputedStyle(card) : null;
      const name = document.querySelector('.rec-name');
      const muted = document.querySelector('.rec-note');
      return {
        bodyBg: body.backgroundColor, ink: body.color,
        crBody: Math.round(cr(body.backgroundColor, body.color)*10)/10,
        crName: name ? Math.round(cr(cs.backgroundColor, getComputedStyle(name).color)*10)/10 : null,
        crMuted: muted ? Math.round(cr(cs.backgroundColor, getComputedStyle(muted).color)*10)/10 : null
      };
    }""")
    check(G, '다크 본문 대비 ≥ 7:1', contrast['crBody'] >= 7, str(contrast))
    check(G, '다크 카드 이름 대비 ≥ 7:1', contrast['crName'] and contrast['crName'] >= 7, str(contrast))
    check(G, '다크 뮤트 텍스트 대비 ≥ 4.5:1', contrast['crMuted'] and contrast['crMuted'] >= 4.5, str(contrast))
    ctx_d.close()

    # 라이트 대비도 계산
    ctx_l2 = make_ctx(browser, 'light')
    pgl = ctx_l2.new_page(); attach(pgl)
    pgl.goto(f'http://127.0.0.1:{PORT}/budget/index.html', wait_until='networkidle'); pgl.wait_for_timeout(200)
    run_to_filter(pgl, 30000, ['lrp', 'one', 'one'], '요즘 피부 고민 하나만 고른다면?')
    pgl.locator('.opt-btn[data-key="dry"]').click(); pgl.wait_for_timeout(250)
    contrast_l = pgl.evaluate("""() => {
      function lum(c){ const m = c.match(/\\d+(\\.\\d+)?/g).map(Number).slice(0,3).map(v => { v/=255; return v<=0.03928 ? v/12.92 : Math.pow((v+0.055)/1.055, 2.4); }); return 0.2126*m[0]+0.7152*m[1]+0.0722*m[2]; }
      function cr(a,b){ const l1=lum(a), l2=lum(b); return (Math.max(l1,l2)+0.05)/(Math.min(l1,l2)+0.05); }
      const card = document.querySelector('.rec-card'); const cs = getComputedStyle(card);
      const name = document.querySelector('.rec-name'); const note = document.querySelector('.rec-note');
      const fit = document.querySelector('.fit');
      return {
        crName: Math.round(cr(cs.backgroundColor, getComputedStyle(name).color)*10)/10,
        crNote: Math.round(cr(cs.backgroundColor, getComputedStyle(note).color)*10)/10,
        crFit: Math.round(cr(getComputedStyle(fit).backgroundColor, getComputedStyle(fit).color)*10)/10,
        bgRaw: getComputedStyle(fit).backgroundColor, fgRaw: getComputedStyle(fit).color
      };
    }""")
    check('E2E:라이트대비', '라이트 카드 이름 대비 ≥ 10:1', contrast_l['crName'] >= 10, str(contrast_l))
    check('E2E:라이트대비', '라이트 뮤트 노트 대비 ≥ 4:1', contrast_l['crNote'] >= 4, str(contrast_l))
    check('E2E:라이트대비', '라이트 fit 배지(골드) 대비 ≥ 3:1', contrast_l['crFit'] >= 3, str(contrast_l))
    ctx_l2.close()

    check('E2E:안정성', 'console error 0 (전체)', len(CONSOLE_ERRORS) == 0, str(CONSOLE_ERRORS[:3]))
    check('E2E:안정성', 'pageerror 0 (전체)', len(PAGE_ERRORS) == 0, str(PAGE_ERRORS[:3]))
    check('E2E:안정성', '외부 네트워크 요청 0 (전체)', len(EXTERNAL_REQS) == 0, str(EXTERNAL_REQS[:3]))

    browser.close()

# ================= 요약 =================
passed = sum(1 for r in RESULTS if r[2])
total = len(RESULTS)
print('\n================ 결과 요약 ================')
failed = [r for r in RESULTS if not r[2]]
if failed:
    for g, n, ok, d in failed:
        print(f'FAIL [{g}] {n} -> {d}')
print(f'TOTAL {passed}/{total} PASS · FAIL {len(failed)}')
with open(os.path.join(ROOT, '_test_result.json'), 'w', encoding='utf-8') as f:
    json.dump([{'group': g, 'name': n, 'ok': ok, 'detail': d} for g, n, ok, d in RESULTS], f, ensure_ascii=False, indent=1)
sys.exit(0 if not failed else 1)
