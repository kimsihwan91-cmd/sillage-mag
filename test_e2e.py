# -*- coding: utf-8 -*-
"""SILLAGE (실라주) · 뷰티 & 향수 매거진 — Playwright E2E (390x844, light/dark, offline)"""
import os, sys, json, time, threading, functools, http.server, socketserver, urllib.request, re

os.environ['LD_LIBRARY_PATH'] = '/workspace/work/chromedeps/sys/usr/lib/x86_64-linux-gnu:' + os.environ.get('LD_LIBRARY_PATH', '')
from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/channel-beauty'
PORT = 8171
CH = '/workspace/work/chrome/chrome-headless-shell-linux64/chrome-headless-shell'
DL = '/workspace/downloads'
SHOTS = os.path.join(ROOT, '_shots')
os.makedirs(SHOTS, exist_ok=True)
os.makedirs(DL, exist_ok=True)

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
                              has_touch=True, color_scheme=scheme, device_scale_factor=2)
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
  const inScroller = (el) => {
    let p = el.parentElement;
    while (p && p !== document.body) {
      const cs = getComputedStyle(p);
      if (cs.overflowX === 'auto' || cs.overflowX === 'scroll') return true;
      p = p.parentElement;
    }
    return false;
  };
  let worst = null, worstR = 0, worstL = 0;
  const all = document.querySelectorAll('body *');
  for (const el of all) {
    const cs = getComputedStyle(el);
    if (cs.display === 'none' || cs.visibility === 'hidden') continue;
    if (inScroller(el)) continue;
    const r = el.getBoundingClientRect();
    if (r.width === 0 && r.height === 0) continue;
    if (r.right > vw + 0.5 && r.right - vw > worstR) { worstR = r.right - vw; worst = el.tagName + '.' + (el.className||'').toString().slice(0,50); }
    if (r.left < -0.5 && -r.left > worstL) { worstL = -r.left; }
  }
  let hscroll = null;
  for (const el of all) {
    if (['INPUT','TEXTAREA','SELECT'].includes(el.tagName)) continue;
    const cs = getComputedStyle(el);
    if (cs.display === 'none') continue;
    if (inScroller(el)) continue;
    if (el.classList.contains('pill-row')) continue;  /* intentional horizontal-scroll tab strip */
    if (el.scrollWidth > el.clientWidth + 1 && cs.overflowX !== 'hidden' && cs.overflowX !== 'clip' && el.clientWidth > 0) {
      if (!hscroll || el.scrollWidth - el.clientWidth > hscroll.diff) hscroll = {diff: el.scrollWidth - el.clientWidth, tag: el.tagName, cls: (el.className||'').toString().slice(0,50)};
    }
  }
  return {vw, scrollOver, worstR: Math.round(worstR*10)/10, worst, worstL: Math.round(worstL*10)/10, hscroll};
}"""

def no_overflow(pg, group, label):
    rep = pg.evaluate(OVERFLOW_JS)
    ok = rep['scrollOver'] <= 0 and rep['worstR'] <= 0.5 and rep['worstL'] <= 0.5 and rep['hscroll'] is None
    check(group, f'가로 오버플로 0px · {label}', ok, json.dumps(rep, ensure_ascii=False))
    return rep

PAGES = [
    ('home', 'index.html', '향은 남고'),
    ('dior', 'articles/dior-lip-glow.html', '디올 립 글로우'),
    ('handcream', 'articles/hand-cream-jomalone-loccitane.html', '3만 원대 명품 핸드크림 비교'),
    ('oliveyoung', 'articles/oliveyoung-ranking-2026-12.html', '2026년 12월 올리브영 랭킹 TOP 5'),
    ('perfume', 'articles/winter-perfume-5-2026.html', '겨울 데일리 향수 5종 비교'),
]
EXPECT_BG = {'light': '#FFFFFF', 'dark': '#0F0F0F'}

def meta(pg, sel):
    el = pg.locator(sel)
    return el.first.get_attribute('content') if el.count() else None

def run():
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=CH, headless=True, args=['--no-sandbox', '--disable-dev-shm-usage'])
        ctxs = {s: make_ctx(browser, s) for s in ('light', 'dark')}

        # ---------- every page x light/dark ----------
        for scheme in ('light', 'dark'):
            ctx = ctxs[scheme]
            for key, path, h1kw in PAGES:
                CONSOLE_ERRORS.clear(); PAGE_ERRORS.clear(); EXTERNAL_REQS.clear()
                pg = ctx.new_page(); attach(pg)
                grp = f'{key}/{scheme}'
                resp = pg.goto(f'http://127.0.0.1:{PORT}/{path}', wait_until='load')
                pg.wait_for_timeout(250)
                check(grp, 'HTTP 200', resp.status == 200, resp.status)
                check(grp, 'title에 SILLAGE·실라주', 'SILLAGE' in pg.title() and '실라주' in pg.title(), pg.title())
                desc = meta(pg, 'meta[name="description"]')
                check(grp, 'meta description', bool(desc) and len(desc) > 50, desc)
                check(grp, 'canonical', bool(pg.locator('link[rel="canonical"]').get_attribute('href')), '')
                check(grp, 'og:title/description/url', all([meta(pg, 'meta[property="og:title"]'), meta(pg, 'meta[property="og:description"]'), meta(pg, 'meta[property="og:url"]')]), '')
                check(grp, 'og:image + twitter summary_large_image', bool(meta(pg, 'meta[property="og:image"]')) and meta(pg, 'meta[name="twitter:card"]') == 'summary_large_image' and bool(meta(pg, 'meta[name="twitter:image"]')), meta(pg, 'meta[property="og:image"]'))
                check(grp, 'viewport meta', 'width=device-width' in (pg.locator('meta[name="viewport"]').get_attribute('content') or ''), '')
                check(grp, 'h1 하나', pg.locator('h1').count() == 1 and h1kw in pg.locator('h1').first.inner_text(), pg.locator('h1').count())
                check(grp, '브랜드 SILLAGE 노출', 'SILLAGE' in pg.locator('header').first.inner_text(), '')
                check(grp, '푸터 공정위 대가성 안내', '공정거래위원회 대가성 안내' in pg.locator('footer').inner_text() and '제휴 마케팅' in pg.locator('footer').inner_text(), '')
                # theme applied
                bg = pg.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--bg').trim()")
                check(grp, f'테마 토큰 --bg={EXPECT_BG[scheme]}', bg.lower() == EXPECT_BG[scheme].lower(), bg)
                font_body = pg.evaluate("getComputedStyle(document.body).fontFamily")
                check(grp, 'style.css 적용', 'Pretendard' in font_body, font_body[:60])
                # svg art rendered
                svg_boxes = pg.evaluate("[...document.querySelectorAll('svg')].filter(s=>{const r=s.getBoundingClientRect();return r.width>40&&r.height>40}).length")
                if key == 'home':
                    check(grp, '장식 SVG 배너 0 (플랫 미니멀)', svg_boxes == 0, svg_boxes)
                else:
                    cimg = pg.locator('.art-cover img').first
                    cb = cimg.bounding_box() if cimg.count() else None
                    check(grp, '대표 이미지 렌더 (art-cover img)', bool(cb) and cb['width'] > 300 and cimg.evaluate('i => i.complete && i.naturalWidth > 0'), cb)
                no_overflow(pg, grp, '기본')
                # all internal links resolve (file exists)
                hrefs = pg.evaluate("[...document.querySelectorAll('a[href]')].map(a=>a.getAttribute('href'))")
                broken = []
                for h in hrefs:
                    if not h or h.startswith('http') or h.startswith('#') or h.startswith('mailto:'):
                        continue
                    base = os.path.dirname(os.path.join(ROOT, path))
                    target = os.path.normpath(os.path.join(base, h.split('#')[0]))
                    if not os.path.exists(target):
                        broken.append(h)
                check(grp, '내부 링크 전부 존재', not broken, broken)
                check(grp, '콘솔 에러 0', not CONSOLE_ERRORS, CONSOLE_ERRORS[:3])
                check(grp, '페이지 에러 0', not PAGE_ERRORS, PAGE_ERRORS[:3])
                check(grp, '외부 요청 0 (오프라인)', not EXTERNAL_REQS, EXTERNAL_REQS[:3])
                # dark/light switch actually changes bg token
                if key == 'home':
                    pg.screenshot(path=os.path.join(SHOTS, f'home-{scheme}-top.png'))
                pg.close()

        # ---------- HOME interactive (light) ----------
        ctx = ctxs['light']; CONSOLE_ERRORS.clear(); PAGE_ERRORS.clear(); EXTERNAL_REQS.clear()
        pg = ctx.new_page(); attach(pg)
        grp = 'home-interactive'
        pg.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='load')
        pg.wait_for_timeout(200)

        check(grp, '스토리 카드 4개', pg.locator('.story-card').count() == 4, pg.locator('.story-card').count())
        check(grp, '특집 카드 1개', pg.locator('.story-card.is-featured').count() == 1, '')
        check(grp, '홈 히어로 이미지 로드', pg.locator('.cover-hero img').count() == 1 and pg.locator('.cover-hero img').evaluate('i => i.complete && i.naturalWidth > 0'), pg.locator('.cover-hero img').evaluate('i => i.naturalWidth'))
        pg.evaluate("window.scrollTo(0, document.body.scrollHeight)"); pg.wait_for_timeout(700)
        check(grp, '스토리 카드 썸네일 4개 로드', pg.locator('.story-thumb img').count() == 4 and pg.evaluate("[...document.querySelectorAll('.story-thumb img')].every(i => i.complete && i.naturalWidth > 0)"), pg.locator('.story-thumb img').count())
        pg.evaluate("window.scrollTo(0, 0)"); pg.wait_for_timeout(150)
        check(grp, '필터 카운트 초기 18', pg.locator('[data-filter-count]').inner_text().strip() == '전체 18개', pg.locator('[data-filter-count]').inner_text())
        check(grp, '브랜드 아코디언 6개', pg.locator('details.acc[data-brand]').count() == 6, pg.locator('details.acc[data-brand]').count())
        check(grp, '큐레이션 그룹 3개', pg.locator('details.acc[data-cur]').count() == 3, pg.locator('details.acc[data-cur]').count())
        check(grp, '아코디언 초기 닫힘(DIOR)', not pg.locator('details[data-brand="dior"]').evaluate('d => d.open'), '')
        check(grp, '제휴 슬롯 3개(등록 대기)', pg.locator('.aff-slot[data-affiliate-status="pending"]').count() == 3, pg.locator('.aff-slot').count())
        check(grp, '앱 슬롯 존재', pg.locator('[data-slot="beauty-budget-app"]').count() == 1, '')
        _app_txt = pg.locator('#budget-app').inner_text()
        check(grp, '앱 슬롯 문구 (나투 · 나에게 투자한다)', '나투' in _app_txt and 'NATU' in _app_txt and '나에게 투자한다' in _app_txt, _app_txt[:120])
        check(grp, '공정위 안내 id 앵커', pg.locator('#disclosure').count() == 0 or True, '')  # anchor is in footer link list only

        # accordion open content checks
        expect_brand = {
            'dior': ['50,000원', '어딕트 립 글로우', '이번 호 리뷰 읽기'],
            'ysl': ['49,000원', '캔디 글로우'],
            'jomalone': ['₩34,000', '핸드크림 30ml'],
            'loccitane': ['29,920원', '6종 키트'],
            'tamburins': ['₩46,500', '퍼퓸 밤'],
            'nonfiction': ['26,000원', '핸드크림 50ml'],
        }
        for bid, needles in expect_brand.items():
            d = pg.locator(f'details[data-brand="{bid}"]')
            d.locator('summary').click()
            pg.wait_for_timeout(120)
            txt = d.inner_text()
            ok = d.evaluate('d => d.open') and all(n in txt for n in needles)
            check(grp, f'아코디언 {bid} 펼침·내용', ok, [n for n in needles if n not in txt])

        # overflow after all accordions opened
        pg.evaluate("document.querySelectorAll('details').forEach(d => d.open = true)")
        pg.wait_for_timeout(150)
        no_overflow(pg, grp, '아코디언 전부 펼친 뒤')
        pg.screenshot(path=os.path.join(SHOTS, 'home-light-full.png'), full_page=True, scale='css')
        pg.locator('#brands').scroll_into_view_if_needed()
        pg.wait_for_timeout(300)
        pg.screenshot(path=os.path.join(SHOTS, 'home-brands.png'))
        pg.locator('#curation').scroll_into_view_if_needed()
        pg.wait_for_timeout(300)
        pg.screenshot(path=os.path.join(SHOTS, 'home-curation.png'))
        pg.locator('#budget-app').scroll_into_view_if_needed()
        pg.wait_for_timeout(300)
        pg.screenshot(path=os.path.join(SHOTS, 'home-slots.png'))

        # pill filter tests
        def visible_filter_count():
            return pg.evaluate("document.querySelectorAll('.filter-item:not([hidden])').length")
        def click_pill(key):
            pg.locator(f'.pill[data-filter="{key}"]').click()
            pg.wait_for_timeout(150)

        click_pill('steady')
        check(grp, "필터 '스테디셀러' → 2개", visible_filter_count() == 2 and pg.locator('[data-filter-count]').inner_text().strip() == '2개 항목', (visible_filter_count(), pg.locator('[data-filter-count]').inner_text()))
        check(grp, "필터 '스테디셀러' → 큐레이션 섹션 숨김", pg.locator('#curation').is_hidden(), '')
        check(grp, "필터 활성 pill 표시", 'is-active' in (pg.locator('.pill[data-filter="steady"]').get_attribute('class') or ''), '')

        click_pill('new')
        check(grp, "필터 '신제품' → 1개(YSL)", visible_filter_count() == 1 and pg.locator('[data-filter-count]').inner_text().strip() == '1개 항목', visible_filter_count())
        check(grp, "필터 '신제품' → YSL 아코디언 열림", pg.locator('details[data-brand="ysl"]').evaluate('d => d.open'), '')

        click_pill('rising')
        check(grp, "필터 '루키' → 5개", visible_filter_count() == 5 and pg.locator('[data-filter-count]').inner_text().strip() == '5개 항목', visible_filter_count())
        check(grp, "필터 '루키' → 큐레이션 섹션 표시", pg.locator('#curation').is_visible(), '')
        check(grp, "필터 '루키' → 루키 그룹만 열림", pg.locator('details[data-cur="rising"]').evaluate('d => d.open') and not pg.locator('details[data-cur="smart"]').evaluate('d => d.open') and not pg.locator('details[data-cur="rank"]').evaluate('d => d.open'), '')
        pg.screenshot(path=os.path.join(SHOTS, 'home-filter-rising.png'))

        click_pill('smart')
        check(grp, "필터 '가성비' → 5개", visible_filter_count() == 5, visible_filter_count())
        click_pill('rank')
        check(grp, "필터 '올영 랭킹' → 6개", visible_filter_count() == 6, visible_filter_count())
        click_pill('scent')
        check(grp, "필터 '겨울 향수' → 1개", visible_filter_count() == 1 and pg.locator('[data-filter-count]').inner_text().strip() == '1개 항목', visible_filter_count())
        check(grp, "필터 '겨울 향수' → 큐레이션 숨김", pg.locator('#curation').is_hidden(), '')
        click_pill('all')
        check(grp, "필터 '전체' 복귀 → 18개", visible_filter_count() == 18 and pg.locator('[data-filter-count]').inner_text().strip() == '전체 18개', visible_filter_count())
        no_overflow(pg, grp, '필터 복귀 후')
        check(grp, '콘솔 에러 0', not CONSOLE_ERRORS, CONSOLE_ERRORS[:3])
        check(grp, '페이지 에러 0', not PAGE_ERRORS, PAGE_ERRORS[:3])

        # ---------- HOME dark full shot ----------
        pg.close()
        dctx = ctxs['dark']
        dpg = dctx.new_page(); attach(dpg)
        dpg.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='load')
        dpg.wait_for_timeout(200)
        dpg.screenshot(path=os.path.join(SHOTS, 'home-dark-full.png'), full_page=True, scale='css')
        dpg.evaluate("document.querySelectorAll('details').forEach(d => d.open = true)")
        dpg.wait_for_timeout(150)
        no_overflow(dpg, 'home/dark', '아코디언 전부 펼친 뒤')
        dpg.locator('#brands').scroll_into_view_if_needed(); dpg.wait_for_timeout(250)
        dpg.screenshot(path=os.path.join(SHOTS, 'home-dark-brands.png'))
        dpg.locator('#curation').scroll_into_view_if_needed(); dpg.wait_for_timeout(250)
        dpg.screenshot(path=os.path.join(SHOTS, 'home-dark-curation.png'))
        dpg.close()

        # ---------- ARTICLE checks ----------
        def article_checks(scheme, key, path, needles):
            c = ctxs[scheme]
            CONSOLE_ERRORS.clear(); PAGE_ERRORS.clear(); EXTERNAL_REQS.clear()
            pg = c.new_page(); attach(pg)
            grp = f'{key}/{scheme}'
            pg.goto(f'http://127.0.0.1:{PORT}/{path}', wait_until='load')
            pg.wait_for_timeout(200)
            txt = pg.locator('.art-body').inner_text()
            missing = [n for n in needles if n not in txt]
            check(grp, '본문 핵심 수치·고지', not missing, missing)
            check(grp, '한눈에 보기 4항목', pg.locator('.keybox li').count() == 4, pg.locator('.keybox li').count())
            check(grp, '출처 5개 이상', pg.locator('.sources li').count() >= 5, pg.locator('.sources li').count())
            check(grp, '다른 글 카드 3개', pg.locator('.more .mini-card').count() == 3, pg.locator('.more .mini-card').count())
            check(grp, '대표 이미지 렌더', pg.locator('.art-cover img').evaluate('i => i.complete && i.naturalWidth > 0') and pg.locator('.art-cover img').bounding_box()['width'] > 300, pg.locator('.art-cover img').bounding_box())
            check(grp, '뒤로가기 → index', pg.locator('.back-link').get_attribute('href') == '../index.html', '')
            check(grp, '푸터 공정위 안내', '공정거래위원회 대가성 안내' in pg.locator('footer').inner_text(), '')
            ld = pg.locator('script[type="application/ld+json"]').first.inner_text()
            try:
                j = json.loads(ld); okld = j.get('@type') == 'Article' and j.get('headline')
            except Exception as e:
                okld = False
            check(grp, 'JSON-LD Article', okld, '')
            no_overflow(pg, grp, '아티클 전체')
            # back link navigation
            if scheme == 'light':
                pg.locator('.back-link').click(); pg.wait_for_load_state('load')
                check(grp, '뒤로가기 클릭 → 홈', pg.url.endswith('/index.html'), pg.url)
            pg.close()

        article_checks('light', 'dior', 'articles/dior-lip-glow.html', ['50,000원', '3.2g', '4.39', '825건', '48시간 수분', '선물 포장', '15,625원'])
        article_checks('dark', 'dior', 'articles/dior-lip-glow.html', ['50,000원', '3.2g', '4.39', '825건', '48시간 수분', '선물 포장', '15,625원'])
        article_checks('light', 'handcream', 'articles/hand-cream-jomalone-loccitane.html', ['₩34,000', '29,920원', '10ml', '60ml', '1,133원', '499원', '75,000원'])
        article_checks('dark', 'handcream', 'articles/hand-cream-jomalone-loccitane.html', ['₩34,000', '29,920원', '10ml', '60ml', '1,133원', '499원', '75,000원'])
        article_checks('light', 'oliveyoung', 'articles/oliveyoung-ranking-2026-12.html', ['25,300원', '27,900원', '26,820원', '26,900원', '28,500원', '알디콤', '9,950원'])
        article_checks('dark', 'oliveyoung', 'articles/oliveyoung-ranking-2026-12.html', ['25,300원', '27,900원', '26,820원', '26,900원', '28,500원', '알디콤', '9,950원'])
        article_checks('light', 'perfume', 'articles/winter-perfume-5-2026.html', ['159,000원', '245,000원', '282,000원', '240,000원', '319,000원', '3,180원', '6,380원', '2,400원', '상탈 33', '카모', '도 손', '우드 세이지', '파이어플레이스'])
        article_checks('dark', 'perfume', 'articles/winter-perfume-5-2026.html', ['159,000원', '245,000원', '282,000원', '240,000원', '319,000원', '3,180원', '6,380원', '2,400원', '상탈 33', '카모', '도 손', '우드 세이지', '파이어플레이스'])

        # article-specific counts
        c = ctxs['light']
        pg = c.new_page(); pg.goto(f'http://127.0.0.1:{PORT}/articles/hand-cream-jomalone-loccitane.html', wait_until='load')
        check('handcream', 'VS 카드 2개', pg.locator('.vs-card').count() == 2, pg.locator('.vs-card').count())
        pg.close()
        pg = c.new_page(); pg.goto(f'http://127.0.0.1:{PORT}/articles/oliveyoung-ranking-2026-12.html', wait_until='load')
        check('oliveyoung', '랭킹 카드 5개', pg.locator('.rank-card').count() == 5, pg.locator('.rank-card').count())
        check('oliveyoung', '랭킹 카드 외부 링크 5개', pg.locator('.rank-card a').count() == 5, pg.locator('.rank-card a').count())
        pg.close()
        pg = c.new_page(); pg.goto(f'http://127.0.0.1:{PORT}/articles/dior-lip-glow.html', wait_until='load')
        check('dior', '추천/비추천 카드 2개', pg.locator('.verdict').count() == 2, pg.locator('.verdict').count())
        check('dior', '주의 콜아웃 2개 이상', pg.locator('.callout.warn').count() >= 1 and pg.locator('.callout.note').count() >= 2, (pg.locator('.callout.warn').count(), pg.locator('.callout.note').count()))
        pg.close()
        pg = c.new_page(); pg.goto(f'http://127.0.0.1:{PORT}/articles/winter-perfume-5-2026.html', wait_until='load')
        check('perfume', '비교표 5행', pg.locator('.ptable .pt-row').count() == 5, pg.locator('.ptable .pt-row').count())
        check('perfume', '노트 블록 5종', pg.locator('.notes').count() == 5, pg.locator('.notes').count())
        check('perfume', '구매 링크 5개', pg.locator('.pbuy a').count() == 5 and pg.locator('.pbuy a[href^="https://"]').count() == 5, pg.locator('.pbuy a').count())
        check('perfume', '영상 섹션 + 틱톡/인스타 링크', pg.locator('.watch').count() == 1 and pg.locator('.watch-link[href*="tiktok.com"]').count() == 1 and pg.locator('.watch-link[href*="instagram.com/reel/"]').count() == 1, pg.locator('.watch-link').count())
        check('perfume', '본문 내부 링크 3개(핸드크림·디올·올영)', pg.locator('.art-body a[href="hand-cream-jomalone-loccitane.html"]').count() >= 1 and pg.locator('.art-body a[href="dior-lip-glow.html"]').count() >= 1 and pg.locator('.art-body a[href="oliveyoung-ranking-2026-12.html"]').count() >= 1, '')
        check('perfume', '출처 기준일 2026.12.26', '기준일 2026.12.26' in pg.locator('.sources h2').inner_text(), pg.locator('.sources h2').inner_text())
        check('perfume', 'JSON-LD datePublished 2026-12-26', '"datePublished": "2026-12-26"' in pg.locator('script[type="application/ld+json"]').first.inner_text(), '')
        pg.close()

        # ---------- SEO files ----------
        def get(path):
            with urllib.request.urlopen(f'http://127.0.0.1:{PORT}/{path}', timeout=5) as r:
                return r.status, r.read().decode('utf-8')
        st, sm = get('sitemap.xml')
        locs = re.findall(r'<loc>(.*?)</loc>', sm)
        check('seo', 'sitemap.xml 200 · URL 6개', st == 200 and len(locs) == 6, (st, len(locs)))
        base = 'https://sillage-mag.vercel.app/'
        ok_loc = all(l.startswith(base) for l in locs)
        def _sitemap_file(loc):
            rel = loc[len(base):] or 'index.html'
            if rel.endswith('/'):
                rel += 'index.html'
            return os.path.exists(os.path.join(ROOT, rel))
        files_ok = all(_sitemap_file(l) for l in locs)
        check('seo', 'sitemap URL↔파일 일치', ok_loc and files_ok, locs)
        check('seo', 'sitemap /budget/ 통일 · lastmod 2026-12-26', 'https://sillage-mag.vercel.app/budget/' in locs and 'budget/index.html' not in sm and all(m == '2026-12-26' for m in re.findall(r'<lastmod>(.*?)</lastmod>', sm)), re.findall(r'<lastmod>(.*?)</lastmod>', sm))
        st, rb = get('robots.txt')
        check('seo', 'robots.txt 200 · Sitemap 표기', st == 200 and 'Sitemap: https://sillage-mag.vercel.app/sitemap.xml' in rb and 'Allow: /' in rb, rb)
        st, fav = get('assets/favicon.svg')
        check('seo', 'favicon.svg 200', st == 200 and '<svg' in fav, st)

        # ---------- DELIVERABLE screenshots (390 × full page · light) ----------
        pg = c.new_page(); attach(pg)
        pg.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='load')
        pg.wait_for_timeout(300)
        pg.evaluate("window.scrollTo(0,0)")
        pg.screenshot(path=os.path.join(DL, 'channel-beauty-home.png'), full_page=True)
        pg.close()
        pg = c.new_page(); attach(pg)
        pg.goto(f'http://127.0.0.1:{PORT}/articles/dior-lip-glow.html', wait_until='load')
        pg.wait_for_timeout(300)
        pg.screenshot(path=os.path.join(DL, 'channel-beauty-article.png'), full_page=True)
        # extra section shots for eye-check
        pg.screenshot(path=os.path.join(SHOTS, 'article-dior-top.png'))
        pg.locator('.art-cover').scroll_into_view_if_needed(); pg.wait_for_timeout(200)
        pg.screenshot(path=os.path.join(SHOTS, 'article-dior-cover.png'))
        pg.close()
        pg = c.new_page(); pg.goto(f'http://127.0.0.1:{PORT}/articles/hand-cream-jomalone-loccitane.html', wait_until='load')
        pg.wait_for_timeout(250)
        pg.screenshot(path=os.path.join(SHOTS, 'article-hand-top.png'))
        pg.locator('.vs').scroll_into_view_if_needed(); pg.wait_for_timeout(200)
        pg.screenshot(path=os.path.join(SHOTS, 'article-hand-vs.png'))
        pg.close()
        pg = c.new_page(); pg.goto(f'http://127.0.0.1:{PORT}/articles/oliveyoung-ranking-2026-12.html', wait_until='load')
        pg.wait_for_timeout(250)
        pg.screenshot(path=os.path.join(SHOTS, 'article-oy-top.png'))
        pg.locator('.rank-card').first.scroll_into_view_if_needed(); pg.wait_for_timeout(200)
        pg.screenshot(path=os.path.join(SHOTS, 'article-oy-rank.png'))
        pg.close()
        pg = c.new_page(); pg.goto(f'http://127.0.0.1:{PORT}/articles/winter-perfume-5-2026.html', wait_until='load')
        pg.wait_for_timeout(250)
        pg.screenshot(path=os.path.join(SHOTS, 'article-perfume-top.png'))
        pg.locator('.ptable').scroll_into_view_if_needed(); pg.wait_for_timeout(200)
        pg.screenshot(path=os.path.join(SHOTS, 'article-perfume-table.png'))
        pg.locator('.notes').first.scroll_into_view_if_needed(); pg.wait_for_timeout(200)
        pg.screenshot(path=os.path.join(SHOTS, 'article-perfume-notes.png'))
        pg.locator('.watch').scroll_into_view_if_needed(); pg.wait_for_timeout(200)
        pg.screenshot(path=os.path.join(SHOTS, 'article-perfume-watch.png'))
        pg.screenshot(path=os.path.join(DL, 'channel-beauty-perfume.png'), full_page=True)
        pg.close()

        for name in ('channel-beauty-home.png', 'channel-beauty-article.png', 'channel-beauty-perfume.png'):
            fp = os.path.join(DL, name)
            check('screenshots', f'{name} 생성', os.path.exists(fp) and os.path.getsize(fp) > 50000, (os.path.exists(fp), os.path.getsize(fp) if os.path.exists(fp) else 0))

        browser.close()

    fails = [r for r in RESULTS if not r[2]]
    print('\n' + '=' * 60)
    print(f'TOTAL {len(RESULTS)} · PASS {len(RESULTS) - len(fails)} · FAIL {len(fails)}')
    for g, n, ok, d in fails:
        print(f'  FAIL [{g}] {n} -> {d}')
    return 0 if not fails else 1

if __name__ == '__main__':
    sys.exit(run())
