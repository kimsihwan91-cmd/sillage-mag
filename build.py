# -*- coding: utf-8 -*-
"""
SILLAGE (실라주) · 뷰티 & 향수 매거진 — 정적 사이트 빌더
================================================================
채널명/도메인을 바꿀 때는 아래 SITE 설정만 수정한 뒤 `python3 build.py` 한 번 실행.
  → index.html, articles/*.html, sitemap.xml, robots.txt 재생성
"""
import os
import json
import re


def _amp(s):
    """Escape bare ampersands for HTML attribute / title contexts."""
    return re.sub(r'&(?!(amp|lt|gt|quot|#\d+|#x[0-9a-fA-F]+);)', '&amp;', str(s))

ROOT = os.path.dirname(os.path.abspath(__file__))

# ------------------------------ SITE CONFIG ------------------------------
SITE_NAME = "SILLAGE"
SITE_NAME_KO = "실라주"
SITE_SUB = "실라주 · 뷰티 & 향수 매거진"
SITE_TAGLINE = "BEAUTY & SCENT EDITORIAL"
SITE_DESC = ("실라주(SILLAGE) — 뷰티·향수·스킨케어를 확인된 가격과 실제 후기로 정리하는 "
             "20~30대 여성용 웹 매거진. 이번 호: 디올 립 글로우, 조말론 vs 록시땅 핸드크림, "
             "2026년 12월 올리브영 랭킹 TOP 5, 겨울 데일리 향수 5종 비교.")
# 배포 도메인 확정 시 아래 한 줄만 교체 (sitemap.xml · canonical · og:url 에 반영)
SITE_URL = "https://sillage-mag.vercel.app"
# 검색엔진 소유확인용 메타 (Google Search Console · Naver Search Advisor)
GOOGLE_SITE_VERIFICATION = "5RvsvsR64VHCj_TL8sM86ozY5esU7T32fuI7zP2XYZs"
NAVER_SITE_VERIFICATION = "2885c4e2ec670c94d570bec1daf6ad9f86d9c3d1"
ISSUE = "VOL.01 — DECEMBER 2026"
DATE_HUMAN = "2026.12.24"
DATE_ISO = "2026-12-24"
PRICE_NOTE = "가격 확인 기준일 2026.12.24"

# ------------------------------ EDITORIAL IMAGES ------------------------------
# AI로 생성한 개념 스틸라이프(1248×832 · 3:2). 실제 제품 사진이 아니다.
IMG_DIR = "assets/img"
IMG_W, IMG_H = 1248, 832
IMG_HOME = ("home-hero", "아이보리 배경 위 유리 향수병과 드롭퍼, 세라믹 접시 — 실라주 2026년 12월호 대표 이미지")


def img_url(name):
    return f"{SITE_URL.rstrip('/')}/{IMG_DIR}/{name}.jpg"


def picture(name, alt, loading="lazy", fetchpriority=None, cls="", depth=0):
    """WebP 우선 + 최적화 JPG 폴백 <picture>. width/height로 레이아웃 시프트 방지."""
    prefix = "../" * depth
    fp = f' fetchpriority="{fetchpriority}"' if fetchpriority else ""
    c = f' class="{cls}"' if cls else ""
    return (f'<picture><source srcset="{prefix}{IMG_DIR}/{name}.webp" type="image/webp">'
            f'<img{c} src="{prefix}{IMG_DIR}/{name}.jpg" width="{IMG_W}" height="{IMG_H}" '
            f'loading="{loading}" decoding="async"{fp} alt="{_amp(alt)}"></picture>')


# 공통 CSS(글레어) — 아티클 경로 깊이에 맞춰 상대 경로를 붙인다

def head(title, desc, path, og_type="website", jsonld=None, depth=0, og_image=None, og_image_alt=""):
    """path: 사이트 루트 기준 파일 경로 (index.html, articles/xxx.html)"""
    prefix = "../" * depth
    canonical = SITE_URL.rstrip("/") + "/" + ("" if path == "index.html" else path)
    full_title = title if title.startswith(SITE_NAME) else f"{title} | {SITE_NAME} {SITE_NAME_KO}"
    og_name = og_image or IMG_HOME[0]
    og_default_alt = IMG_HOME[1] if og_name == IMG_HOME[0] else f"{SITE_NAME} {SITE_NAME_KO} 대표 이미지"
    og_url = _amp(img_url(og_name))
    og_alt = _amp(og_image_alt or og_default_alt)
    ld = ""
    if jsonld:
        ld = '<script type="application/ld+json">' + json.dumps(jsonld, ensure_ascii=False) + "</script>\n"
    ft = _amp(full_title)
    tt = _amp(title)
    dd = _amp(desc)
    cc = _amp(canonical)
    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="color-scheme" content="light dark">
<meta name="theme-color" content="#FFFFFF" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#0F0F0F" media="(prefers-color-scheme: dark)">
<title>{ft}</title>
<meta name="description" content="{dd}">
<meta name="author" content="{SITE_NAME} 편집부">
<meta name="robots" content="index, follow, max-image-preview:large">
<meta name="google-site-verification" content="{GOOGLE_SITE_VERIFICATION}">
<meta name="naver-site-verification" content="{NAVER_SITE_VERIFICATION}">
<link rel="canonical" href="{cc}">
<link rel="icon" type="image/svg+xml" href="{prefix}assets/favicon.svg">
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="{SITE_NAME} · {SITE_NAME_KO}">
<meta property="og:locale" content="ko_KR">
<meta property="og:title" content="{tt}">
<meta property="og:description" content="{dd}">
<meta property="og:url" content="{cc}">
<meta property="og:image" content="{og_url}">
<meta property="og:image:type" content="image/jpeg">
<meta property="og:image:width" content="{IMG_W}">
<meta property="og:image:height" content="{IMG_H}">
<meta property="og:image:alt" content="{og_alt}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{tt}">
<meta name="twitter:description" content="{dd}">
<meta name="twitter:image" content="{og_url}">
<meta name="twitter:image:alt" content="{og_alt}">
<link rel="stylesheet" href="{prefix}assets/style.css">
{ld}</head>
<body data-page="{path}">
"""

FOOTER_TMPL = """
<footer class="footer">
  <div class="wrap foot-in">
    <div class="foot-brand">{name}<small>{sub}</small></div>
    <div class="foot-links">
      <a href="{prefix}index.html">홈</a>
      <a href="{prefix}index.html#stories">이번 호</a>
      <a href="{prefix}index.html#brands">브랜드 인덱스</a>
      <a href="{prefix}index.html#curation">큐레이션</a>
      <a href="{prefix}index.html#budget-app">나투</a>
    </div>
    <div class="disclosure" id="disclosure" data-disclosure="fair-trade">
      <strong>공정거래위원회 대가성 안내</strong>
      <p>본 사이트는 올리브영·지그재그·쿠팡 등 판매처의 제휴 마케팅 프로그램을 통해 일정 수수료를 받을 수 있습니다. 현재 제휴 링크 슬롯은 ‘등록 대기’ 상태이며, 링크가 활성화되면 각 글과 상품 카드 하단에 대가성 문구를 표기합니다.</p>
      <p>가격·구성은 2026년 12월 24일 판매처 페이지 기준으로 확인했으며 판매처 사정에 따라 변동될 수 있습니다. 리뷰 요약과 브랜드 평가는 공개된 소비자 리뷰 및 공식 판매 페이지를 인용·요약한 편집부 작성 내용이며, 해당 브랜드와 협찬 관계가 없습니다.</p>
    </div>
    <p class="copyright">© 2026 {name} ({ko}) · oors</p>
  </div>
</footer>
<script src="{prefix}assets/app.js" defer></script>
</body>
</html>
"""


def footer(depth=0):
    return FOOTER_TMPL.format(
        name=SITE_NAME, sub=SITE_SUB, ko=SITE_NAME_KO,
        prefix="../" * depth,
    )


# ==========================================================================
# Inline SVG artworks (no external images · theme-aware via CSS vars)
# ==========================================================================

def art_hero():
    return """<svg viewBox="0 0 360 300" role="img" aria-label="실라주 창간호 커버 일러스트 — 향수병과 잔향의 곡선">
<defs>
<linearGradient id="h-rose" x1="0" y1="0" x2="1" y2="1"><stop offset="0" class="s1"/><stop offset="1" class="s2"/></linearGradient>
<linearGradient id="h-gold" x1="0" y1="0" x2="1" y2="1"><stop offset="0" class="s3"/><stop offset="1" class="s4"/></linearGradient>
<linearGradient id="h-glass" x1="0" y1="0" x2="1" y2="1"><stop offset="0" class="sg1"/><stop offset=".55" class="sg2"/><stop offset="1" class="sg3"/></linearGradient>
<linearGradient id="h-wave" x1="0" y1="0" x2="1" y2="0"><stop offset="0" class="s2"/><stop offset="1" class="s4"/></linearGradient>
</defs>
<rect width="360" height="300" fill="var(--art-bg)"/>
<circle cx="292" cy="66" r="58" fill="url(#h-gold)" opacity=".36"/>
<circle cx="292" cy="66" r="36" fill="url(#h-rose)" opacity=".82"/>
<path d="M0 236 C70 196 132 258 206 236 C268 218 314 240 360 222 L360 300 L0 300 Z" fill="var(--art-bg-2)" opacity=".85"/>
<path d="M0 262 C84 236 150 280 232 262 C290 250 330 264 360 254 L360 300 L0 300 Z" fill="var(--st-stop-1)" opacity=".45"/>
<path d="M166 104 C214 52 262 96 348 62" fill="none" stroke="url(#h-wave)" stroke-width="1.8" stroke-linecap="round" opacity=".75"/>
<path d="M160 126 C226 92 268 148 352 120" fill="none" stroke="url(#h-wave)" stroke-width="1.4" stroke-linecap="round" opacity=".55"/>
<path d="M142 208 C214 262 282 196 360 236" fill="none" stroke="url(#h-wave)" stroke-width="2.2" stroke-linecap="round" opacity=".6"/>
<rect x="126" y="108" width="62" height="18" rx="4" fill="url(#h-gold)"/>
<rect x="140" y="86" width="34" height="26" rx="5" fill="url(#h-rose)"/>
<rect x="146" y="76" width="22" height="14" rx="5" fill="url(#h-gold)"/>
<rect x="108" y="124" width="98" height="128" rx="22" fill="url(#h-glass)" stroke="var(--line-2)" stroke-width="1.2"/>
<rect x="120" y="138" width="10" height="54" rx="5" fill="var(--st-glass-1)" opacity=".6"/>
<rect x="128" y="168" width="58" height="52" rx="6" fill="var(--card)" opacity=".82"/>
<text x="157" y="190" text-anchor="middle" class="svg-label" font-size="7.5" font-weight="700">SILLAGE</text>
<line x1="140" y1="197" x2="174" y2="197" stroke="var(--gold)" stroke-width=".8"/>
<text x="157" y="208" text-anchor="middle" font-family="Georgia,serif" font-size="4.4" letter-spacing="1.4" fill="var(--art-ink)" opacity=".65">EAU DE PARFUM</text>
<path d="M74 64 l4.2 10.8 10.8 4.2 -10.8 4.2 -4.2 10.8 -4.2 -10.8 -10.8 -4.2 10.8 -4.2z" fill="var(--gold)" opacity=".85"/>
<path d="M318 176 l2.8 7.2 7.2 2.8 -7.2 2.8 -2.8 7.2 -2.8 -7.2 -7.2 -2.8 7.2 -2.8z" fill="var(--rose)" opacity=".7"/>
<circle cx="60" cy="150" r="3" fill="var(--rose)" opacity=".55"/>
<circle cx="330" cy="70" r="2.4" fill="var(--card)" opacity=".7"/>
<path d="M66 214 C84 200 104 204 114 218 C98 232 76 230 66 214Z" fill="var(--rose)" opacity=".35"/>
<path d="M250 162 C264 150 282 152 290 164 C278 176 260 176 250 162Z" fill="var(--gold)" opacity=".4"/>
</svg>"""


def art_dior():
    return """<svg viewBox="0 0 360 190" role="img" aria-label="디올 립 글로우 기사 커버 일러스트 — 로즈 립스틱과 001">
<defs>
<linearGradient id="a1-rose" x1="0" y1="0" x2="1" y2="1"><stop offset="0" class="s1"/><stop offset="1" class="s2"/></linearGradient>
<linearGradient id="a1-gold" x1="0" y1="0" x2="1" y2="1"><stop offset="0" class="s3"/><stop offset="1" class="s4"/></linearGradient>
</defs>
<rect width="360" height="190" fill="var(--art-bg)"/>
<circle cx="66" cy="66" r="46" fill="var(--st-stop-2)" opacity=".10"/>
<text x="18" y="118" font-family="Georgia,'Times New Roman',serif" font-size="112" font-weight="700" fill="var(--st-stop-2)" opacity=".16">001</text>
<ellipse cx="264" cy="170" rx="58" ry="8" fill="var(--art-bg-2)"/>
<rect x="238" y="98" width="50" height="70" rx="10" fill="url(#a1-gold)" stroke="var(--line-2)" stroke-width="1"/>
<rect x="241" y="88" width="44" height="14" rx="4" fill="url(#a1-rose)"/>
<path d="M247 88 L247 52 C247 34 258 24 272 20 C282 34 283 62 278 88 Z" fill="url(#a1-rose)"/>
<path d="M254 80 L254 48 C254 40 259 32 266 27" fill="none" stroke="var(--st-glass-1)" stroke-width="3" stroke-linecap="round" opacity=".55"/>
<rect x="252" y="114" width="22" height="40" rx="3" fill="var(--card)" opacity=".3"/>
<circle cx="30" cy="160" r="9" fill="var(--rose)" stroke="var(--line-2)" stroke-width="1"/>
<circle cx="58" cy="160" r="9" fill="var(--gold)" stroke="var(--line-2)" stroke-width="1"/>
<circle cx="86" cy="160" r="9" fill="var(--st-stop-1)" stroke="var(--line-2)" stroke-width="1"/>
<circle cx="114" cy="160" r="9" fill="var(--rose-soft-2)" stroke="var(--line-2)" stroke-width="1"/>
<circle cx="142" cy="160" r="9" fill="var(--st-stop-3)" stroke="var(--line-2)" stroke-width="1"/>
<path d="M312 40 l3.4 8.6 8.6 3.4 -8.6 3.4 -3.4 8.6 -3.4 -8.6 -8.6 -3.4 8.6 -3.4z" fill="var(--gold)" opacity=".85"/>
<path d="M198 38 l2.4 6 6 2.4 -6 2.4 -2.4 6 -2.4 -6 -6 -2.4 6 -2.4z" fill="var(--rose)" opacity=".7"/>
<path d="M196 128 C210 116 228 118 236 130 C224 142 206 142 196 128Z" fill="var(--rose)" opacity=".28"/>
</svg>"""


def art_handcream():
    minis = ""
    colors = ["var(--rose)", "var(--gold)", "var(--st-stop-1)", "var(--st-stop-3)", "var(--rose-soft-2)", "var(--st-stop-2)"]
    pos = [(192, 44), (224, 44), (256, 44), (192, 98), (224, 98), (256, 98)]
    for (x, y), c in zip(pos, colors):
        minis += (f'<rect x="{x + 4}" y="{y - 9}" width="14" height="11" rx="3" fill="var(--card)" stroke="var(--line-2)" stroke-width=".8"/>'
                  f'<rect x="{x}" y="{y}" width="22" height="48" rx="8" fill="{c}" stroke="var(--line-2)" stroke-width=".8"/>'
                  f'<rect x="{x + 5}" y="{y + 18}" width="12" height="14" rx="2" fill="var(--card)" opacity=".55"/>')
    return f"""<svg viewBox="0 0 360 190" role="img" aria-label="핸드크림 비교 기사 커버 일러스트 — 30ml 튜브 하나와 10ml 미니 여섯 개">
<defs>
<linearGradient id="a2-glass" x1="0" y1="0" x2="1" y2="1"><stop offset="0" class="sg1"/><stop offset=".55" class="sg2"/><stop offset="1" class="sg3"/></linearGradient>
<linearGradient id="a2-gold" x1="0" y1="0" x2="1" y2="1"><stop offset="0" class="s3"/><stop offset="1" class="s4"/></linearGradient>
</defs>
<rect width="360" height="190" fill="var(--art-bg)"/>
<circle cx="292" cy="44" r="40" fill="var(--st-stop-3)" opacity=".28"/>
<ellipse cx="120" cy="166" rx="46" ry="7" fill="var(--art-bg-2)"/>
<rect x="112" y="22" width="20" height="24" rx="5" fill="url(#a2-gold)"/>
<rect x="100" y="44" width="44" height="120" rx="14" fill="url(#a2-glass)" stroke="var(--line-2)" stroke-width="1"/>
<rect x="110" y="90" width="24" height="36" rx="3" fill="var(--card)" opacity=".75"/>
<line x1="116" y1="100" x2="128" y2="100" stroke="var(--gold)" stroke-width="1.2"/>
<line x1="116" y1="107" x2="128" y2="107" stroke="var(--gold)" stroke-width=".8" opacity=".6"/>
<line x1="116" y1="113" x2="124" y2="113" stroke="var(--gold)" stroke-width=".8" opacity=".6"/>
<text x="120" y="182" text-anchor="middle" font-family="Georgia,serif" font-size="8" letter-spacing="2" fill="var(--muted)">30 ml</text>
<line x1="172" y1="24" x2="172" y2="166" stroke="var(--line-2)" stroke-dasharray="3 5"/>
{minis}
<text x="237" y="182" text-anchor="middle" font-family="Georgia,serif" font-size="8" letter-spacing="2" fill="var(--muted)">10 ml × 6</text>
<path d="M306 100 l3.2 8 8 3.2 -8 3.2 -3.2 8 -3.2 -8 -8 -3.2 8 -3.2z" fill="var(--gold)" opacity=".85"/>
<path d="M52 44 l2.6 6.6 6.6 2.6 -6.6 2.6 -2.6 6.6 -2.6 -6.6 -6.6 -2.6 6.6 -2.6z" fill="var(--rose)" opacity=".7"/>
</svg>"""


def art_ranking():
    bars = [
        (42, 112, 56, "5", "var(--st-stop-1)"),
        (92, 92, 76, "4", "var(--st-stop-3)"),
        (142, 72, 96, "3", "var(--rose)"),
        (192, 48, 120, "2", "var(--st-stop-2)"),
        (242, 22, 146, "1", "url(#a3-top)"),
    ]
    b = ""
    for x, y, h, n, fill in bars:
        b += f'<rect x="{x}" y="{y}" width="42" height="{h}" rx="8" fill="{fill}"/>'
        b += f'<text x="{x + 21}" y="{y + 30}" text-anchor="middle" font-family="Georgia,serif" font-size="18" font-weight="700" fill="var(--art-ink)" opacity=".82">{n}</text>'
    return f"""<svg viewBox="0 0 360 190" role="img" aria-label="올리브영 랭킹 기사 커버 일러스트 — 1위부터 5위까지 오르는 막대">
<defs>
<linearGradient id="a3-top" x1="0" y1="0" x2="0" y2="1"><stop offset="0" class="s4"/><stop offset="1" class="s2"/></linearGradient>
</defs>
<rect width="360" height="190" fill="var(--art-bg)"/>
<circle cx="308" cy="44" r="36" fill="var(--rose)" opacity=".22"/>
<line x1="26" y1="168" x2="334" y2="168" stroke="var(--line-2)" stroke-width="1"/>
{b}
<text x="30" y="34" font-family="Georgia,serif" font-size="12" letter-spacing="3" fill="var(--gold-deep)">TOP 5</text>
<path d="M318 118 l3.4 8.6 8.6 3.4 -8.6 3.4 -3.4 8.6 -3.4 -8.6 -8.6 -3.4 8.6 -3.4z" fill="var(--gold)" opacity=".9"/>
<path d="M34 58 l2.4 6 6 2.4 -6 2.4 -2.4 6 -2.4 -6 -6 -2.4 6 -2.4z" fill="var(--rose)" opacity=".7"/>
</svg>"""


def art_perfume():
    return """<svg viewBox="0 0 360 190" role="img" aria-label="겨울 데일리 향수 5종 비교 커버 일러스트 — 다섯 개의 향수병">
<defs>
<linearGradient id="a4-rose" x1="0" y1="0" x2="1" y2="1"><stop offset="0" class="s1"/><stop offset="1" class="s2"/></linearGradient>
<linearGradient id="a4-gold" x1="0" y1="0" x2="1" y2="1"><stop offset="0" class="s3"/><stop offset="1" class="s4"/></linearGradient>
<linearGradient id="a4-glass" x1="0" y1="0" x2="1" y2="1"><stop offset="0" class="sg1"/><stop offset=".55" class="sg2"/><stop offset="1" class="sg3"/></linearGradient>
</defs>
<rect width="360" height="190" fill="var(--art-bg)"/>
<circle cx="306" cy="42" r="38" fill="var(--st-stop-3)" opacity=".26"/>
<circle cx="40" cy="46" r="26" fill="var(--rose)" opacity=".12"/>
<line x1="22" y1="164" x2="338" y2="164" stroke="var(--line-2)" stroke-width="1"/>
<rect x="44" y="86" width="40" height="78" rx="8" fill="url(#a4-glass)" stroke="var(--line-2)" stroke-width="1"/>
<rect x="58" y="72" width="12" height="14" rx="2" fill="url(#a4-gold)"/>
<rect x="54" y="64" width="20" height="10" rx="3" fill="url(#a4-rose)"/>
<rect x="52" y="104" width="24" height="30" rx="2" fill="var(--card)" opacity=".6"/>
<ellipse cx="124" cy="128" rx="24" ry="36" fill="url(#a4-glass)" stroke="var(--line-2)" stroke-width="1"/>
<rect x="118" y="78" width="12" height="16" rx="2" fill="url(#a4-gold)"/>
<rect x="111" y="68" width="26" height="11" rx="3" fill="url(#a4-rose)"/>
<rect x="114" y="112" width="20" height="26" rx="2" fill="var(--card)" opacity=".55"/>
<rect x="172" y="94" width="44" height="70" rx="4" fill="url(#a4-glass)" stroke="var(--line-2)" stroke-width="1"/>
<rect x="190" y="80" width="8" height="14" fill="var(--line-2)"/>
<rect x="182" y="68" width="24" height="13" rx="4" fill="url(#a4-gold)"/>
<rect x="180" y="110" width="28" height="28" rx="2" fill="var(--card)" opacity=".6"/>
<rect x="244" y="82" width="30" height="82" rx="12" fill="url(#a4-glass)" stroke="var(--line-2)" stroke-width="1"/>
<rect x="253" y="66" width="12" height="16" rx="2" fill="url(#a4-gold)"/>
<rect x="250" y="58" width="18" height="9" rx="3" fill="url(#a4-rose)"/>
<rect x="250" y="104" width="18" height="32" rx="2" fill="var(--card)" opacity=".55"/>
<rect x="300" y="92" width="34" height="72" rx="3" fill="url(#a4-glass)" stroke="var(--line-2)" stroke-width="1"/>
<rect x="311" y="78" width="12" height="14" rx="2" fill="url(#a4-gold)"/>
<rect x="307" y="68" width="20" height="11" rx="2" fill="url(#a4-rose)"/>
<rect x="305" y="112" width="24" height="30" rx="2" fill="var(--card)" opacity=".55"/>
<text x="24" y="34" font-family="Georgia,serif" font-size="11" letter-spacing="3" fill="var(--gold-deep)">WINTER 5</text>
<path d="M332 38 l3.4 8.6 8.6 3.4 -8.6 3.4 -3.4 8.6 -3.4 -8.6 -8.6 -3.4 8.6 -3.4z" fill="var(--gold)" opacity=".85"/>
<path d="M58 44 l2.4 6 6 2.4 -6 2.4 -2.4 6 -2.4 -6 -6 -2.4 6 -2.4z" fill="var(--rose)" opacity=".7"/>
</svg>"""


def mini_art(kind):
    if kind == "dior":
        return """<svg viewBox="0 0 82 82" aria-hidden="true"><rect width="82" height="82" fill="var(--art-bg)"/><rect x="42" y="42" width="16" height="26" rx="4" fill="var(--gold)"/><rect x="43" y="37" width="14" height="5" rx="2" fill="var(--rose)"/><path d="M45 37 L45 26 C45 19 50 16 53 14 C57 19 57 30 55 37 Z" fill="var(--rose)"/><circle cx="22" cy="58" r="5" fill="var(--rose)" opacity=".55"/><circle cx="22" cy="44" r="5" fill="var(--gold)" opacity=".7"/><circle cx="22" cy="30" r="5" fill="var(--rose-soft-2)"/></svg>"""
    if kind == "hand":
        return """<svg viewBox="0 0 82 82" aria-hidden="true"><rect width="82" height="82" fill="var(--art-bg)"/><rect x="14" y="26" width="14" height="40" rx="5" fill="var(--st-glass-2)" stroke="var(--line-2)" stroke-width=".8"/><rect x="18" y="18" width="6" height="9" rx="2" fill="var(--gold)"/><rect x="36" y="26" width="10" height="20" rx="4" fill="var(--rose)"/><rect x="49" y="26" width="10" height="20" rx="4" fill="var(--gold)"/><rect x="36" y="50" width="10" height="20" rx="4" fill="var(--st-stop-1)"/><rect x="49" y="50" width="10" height="20" rx="4" fill="var(--st-stop-2)"/></svg>"""
    return """<svg viewBox="0 0 82 82" aria-hidden="true"><rect width="82" height="82" fill="var(--art-bg)"/><rect x="12" y="44" width="14" height="22" rx="4" fill="var(--st-stop-1)"/><rect x="30" y="36" width="14" height="30" rx="4" fill="var(--st-stop-3)"/><rect x="48" y="26" width="14" height="40" rx="4" fill="var(--st-stop-2)"/><text x="55" y="22" text-anchor="middle" font-family="Georgia,serif" font-size="12" font-weight="700" fill="var(--gold-deep)">1</text></svg>"""


# ==========================================================================
# HOME CONTENT DATA
# ==========================================================================

BRANDS = [
    {
        "id": "dior", "mono": "D", "mono_cls": "", "en": "DIOR", "ko": "디올",
        "tag": ("steady", "스테디셀러"),
        "intro": "1946년 파리에서 시작한 프랑스 럭셔리 뷰티 하우스. 컬러 립밤의 대명사 ‘어딕트 립 글로우’가 대표 스테디셀러로, 5만 원대 선물의 기본값처럼 쓰인다.",
        "products": [
            {"tag": "스테디셀러", "new": False, "name": "어딕트 립 글로우 3.2g",
             "note": "001 핑크 포함 17개 쉐이드(제품 페이지 표기) · 체리 추출물·시어버터", "price": "50,000원", "src": "디올 공식몰 · 2026.12.23"},
        ],
        "links": {"article": ("articles/dior-lip-glow.html", "이번 호 리뷰 읽기 →")},
    },
    {
        "id": "ysl", "mono": "Y", "mono_cls": "ink", "en": "YSL", "ko": "입생로랑",
        "tag": ("new", "신제품"),
        "intro": "1961년 설립된 프랑스 하우스. 공식몰 ‘이 달의 신제품’에 캔디 글로우 립밤을 올렸다. 이번 호에서는 신제품으로만 짧게 기록한다.",
        "products": [],
        "new_pick": {
            "label": "이 달의 신제품", "brand": "YSL BEAUTY",
            "name": "캔디 글로우 립밤 (캔디 글로우 버터밤)",
            "price": "49,000원", "drop": "6 쉐이드",
            "note": "입생로랑 공식몰 ‘이 달의 신제품’ 등록. 공식몰 표시가 49,000원, 6개 쉐이드(12B 스윗 탠저린·3B 로즈우드 블러쉬·7B 누드 플레져 등).",
        },
        "links": {"soon": "상세 리뷰 · 다음 호 예정"},
    },
    {
        "id": "jomalone", "mono": "J", "mono_cls": "gold", "en": "JO MALONE", "ko": "조말론 런던",
        "tag": ("steady", "스테디셀러"),
        "intro": "런던발 프래그런스 하우스. 핸드크림 30ml는 공식몰 정가가 34,000원으로 고정돼 있고, 향 이름이 선명해 선물용으로 찾기 쉽다.",
        "products": [
            {"tag": "스테디셀러", "new": False, "name": "핸드크림 30ml",
             "note": "라임 바질 앤 만다린·블랙베리 앤 베이·우드 세이지 앤 씨 솔트·잉글리쉬 페어 앤 프리지아 등 · 피오니 앤 블러쉬 스웨이드 베스트셀러", "price": "₩34,000", "src": "조말론 공식몰 · 2026.12.24"},
        ],
        "links": {"article": ("articles/hand-cream-jomalone-loccitane.html", "이번 호 비교 읽기 →")},
    },
    {
        "id": "loccitane", "mono": "L", "mono_cls": "", "en": "L'OCCITANE", "ko": "록시땅",
        "tag": ("steady", "스테디셀러"),
        "intro": "프로방스에서 시작한 프랑스 바디케어 브랜드. 시어버터 핸드크림이 시그니처며, 카카오 선물하기 단독 미니 키트가 3만 원대 선물로 자주 오른다.",
        "products": [
            {"tag": "스테디셀러", "new": False, "name": "[카카오단독] 홀리데이 미니 핸드 크림 6종 키트",
             "note": "10ml × 6 · 배송비 무료 · 정가 34,000원", "price": "29,920원", "src": "카카오 선물하기 · 2026.12.24 · 12%↓"},
        ],
        "links": {"article": ("articles/hand-cream-jomalone-loccitane.html", "이번 호 비교 읽기 →")},
    },
    {
        "id": "tamburins", "mono": "T", "mono_cls": "ink", "en": "TAMBURINS", "ko": "탬버린즈",
        "tag": ("steady", "스테디셀러"),
        "intro": "향을 조각처럼 다루는 국내 프래그런스 브랜드(아이아이컴바인드). 고체 향인 퍼퓸 밤 6.5g이 브랜드 진입선 역할을 한다.",
        "products": [
            {"tag": "스테디셀러", "new": False, "name": "퍼퓸 밤 6.5g (카모·이브닝글로우·보타리·버가샌달)",
             "note": "손목·귀밑에 발라 체온으로 퍼지는 고체 향수", "price": "₩46,500", "src": "탬버린즈 공식몰 · 2026.12.24"},
        ],
        "links": {"soon": "상세 리뷰 · 다음 호 예정"},
    },
    {
        "id": "nonfiction", "mono": "N", "mono_cls": "gold", "en": "NONFICTION", "ko": "논픽션",
        "tag": ("steady", "스테디셀러"),
        "intro": "차분한 우디·플로럴 향을 기반으로 한 국내 프래그런스 하우스. 50ml 핸드크림이 2만 원대 중반으로, 조말론·록시땅과 다른 선택지를 만든다.",
        "products": [
            {"tag": "스테디셀러", "new": False, "name": "핸드크림 50ml (상탈 크림·젠틀 나잇·가이악 플라워 등)",
             "note": "시어버터·비타민E·아보카도오일 베이스 · PETA 비건 인증", "price": "26,000원", "src": "논픽션 공식몰 · 2026.12.24"},
        ],
        "links": {"soon": "상세 리뷰 · 다음 호 예정"},
    },
]

CURATION = [
    {
        "key": "rising", "emoji": "✨", "title": "요즘 뜨는 루키", "en": "Rising Pick", "open": False,
        "intro": "12월 올리브영 판매랭킹 20위 안에 새로 올라온 루키 브랜드. 가격은 2026.12.24 오전 공식몰 판매랭킹(전체) 기준입니다.",
        "picks": [
            {"tags": "rising", "rank": "전체 16위", "rank_cls": "soft", "brand": "아누아 ANUA",
             "name": "어성초 포어 컨트롤 클렌징오일 350ml 포차코 기획 (+리무버 패드)",
             "was": "29,900원", "now": "19,500원", "drop": "35%↓",
             "note": "산리오 캐릭터즈 포차코 콜라보 기획. 어성초 클렌징오일 라인.",
             "href": "https://www.oliveyoung.co.kr/store/goods/getGoodsDetail.do?goodsNo=A000000262620"},
            {"tags": "rising", "rank": "전체 18위", "rank_cls": "soft", "brand": "바닐라코 BANILA CO",
             "name": "스킨 베리어 리포 세라마이드 글로우 미스트 100ml",
             "was": "27,000원", "now": "17,900원", "drop": "34%↓",
             "note": "‘속광착붙/화잘먹’ 문구로 18위. 세라마이드 글로우 미스트.",
             "href": "https://www.oliveyoung.co.kr/store/goods/getGoodsDetail.do?goodsNo=A000001006573"},
            {"tags": "rising", "rank": "전체 19위", "rank_cls": "soft", "brand": "에스네이처 S.NATURE",
             "name": "아쿠아 스쿠알란 수분크림 60ml 더블기획 (+10ml+세럼10ml)",
             "was": "43,000원", "now": "21,500원", "drop": "50%↓",
             "note": "2026 어워즈 6일 특가·4년 연속 수상. 수분크림 더블기획.",
             "href": "https://www.oliveyoung.co.kr/store/goods/getGoodsDetail.do?goodsNo=A000001003698"},
            {"tags": "rising", "rank": "전체 22위", "rank_cls": "soft", "brand": "메디필 MEDI-PEEL",
             "name": "물톡스 펩타이드 글로우 캡슐 세럼 30ml 기획 (+10ml+화장솜 5매)",
             "was": "24,900원", "now": "16,490원", "drop": "34%↓",
             "note": "에이티즈 산 PICK 한정특가. 글로우 캡슐 세럼 기획.",
             "href": "https://www.oliveyoung.co.kr/store/goods/getGoodsDetail.do?goodsNo=A000001002587"},
        ],
    },
    {
        "key": "smart", "emoji": "💎", "title": "가성비 숨은 보석", "en": "Smart Pick", "open": False,
        "intro": "판매랭킹 20위 안에 들면서 2만 원 이하로 떨어진 품목만 골랐습니다. 1만 원 아래도 셋.",
        "picks": [
            {"tags": "smart", "rank": "전체 4위", "rank_cls": "", "brand": "메디힐 MEDIHEAL",
             "name": "에센셜 마스크팩 10+1매·10매 7종 골라담기",
             "was": "20,000원~", "now": "9,950원~", "drop": "50%↓",
             "note": "15년 연속 1위 마스크팩. 랭킹 4위인데 1만 원 아래로 유일하게 든 상위권 품목.",
             "href": "https://www.oliveyoung.co.kr/store/goods/getGoodsDetail.do?goodsNo=A000000223414"},
            {"tags": "smart", "rank": "전체 8위", "rank_cls": "", "brand": "더샘 THE SAEM",
             "name": "스킨 프렙 밸런싱 밀크 로션 155ml",
             "was": "14,900원", "now": "8,940원", "drop": "40%↓",
             "note": "베이스 메이크업 전 프렙 로션. 8,940원으로 5개 중 최저가.",
             "href": "https://www.oliveyoung.co.kr/store/goods/getGoodsDetail.do?goodsNo=A000000255383"},
            {"tags": "smart", "rank": "전체 17위 · 12/24 하루특가", "rank_cls": "", "brand": "아벤느 AVÈNE",
             "name": "이드랑스 리치 크림 40ml 2입 기획",
             "was": "25,000원", "now": "16,900원", "drop": "32%↓",
             "note": "12/24 하루특가 품목. 40ml 크림 2입 기획.",
             "href": "https://www.oliveyoung.co.kr/store/goods/getGoodsDetail.do?goodsNo=A000000242839"},
            {"tags": "smart", "rank": "전체 20위", "rank_cls": "", "brand": "코링코 CORINGCO",
             "name": "톡톡하라 노글루 속눈썹 20종 택1",
             "was": "20,000원~", "now": "14,900원~", "drop": "26%↓",
             "note": "2026 어워즈 속눈썹 1등. 글루 없이 붙이는 속눈썹 20종.",
             "href": "https://www.oliveyoung.co.kr/store/goods/getGoodsDetail.do?goodsNo=A000000213569"},
        ],
    },
    {
        "key": "rank", "emoji": "🏆", "title": "올영 실시간 랭킹", "en": "Rank Pick", "open": False,
        "intro": "2026.12.24 오전 공식몰 판매랭킹(전체)에서 1만~3만 원대 뷰티 품목만 추려 전체 순위 상위 5개. 자세한 분석은 이번 호 3번 글에 있습니다.",
        "picks": [
            {"tags": "rank", "rank": "1위 · 전체 5위", "rank_cls": "", "brand": "에스트라 AESTURA",
             "name": "아토베리어365 크림 80ml 어워즈 한정기획 (+립밤 본품 10g)",
             "was": "33,000원", "now": "25,300원", "drop": "23%↓",
             "note": "2026 어워즈 크림 1등. 본품 80ml에 립밤 10g 증정.",
             "href": "https://www.oliveyoung.co.kr/store/goods/getGoodsDetail.do?goodsNo=A000001004778"},
            {"tags": "rank", "rank": "2위 · 전체 6위", "rank_cls": "", "brand": "하아르 HAAR",
             "name": "닥터란 탈모증상완화 샴푸 500ml + 300ml 리필 기획",
             "was": "32,000원", "now": "27,900원", "drop": "13%↓",
             "note": "올영단독·증량기획. 본품 500ml + 리필 300ml, 총 800ml.",
             "href": "https://www.oliveyoung.co.kr/store/goods/getGoodsDetail.do?goodsNo=A000000208492"},
            {"tags": "rank", "rank": "3위 · 전체 9위", "rank_cls": "", "brand": "아비브 Abib",
             "name": "어성초 테카 캡슐 세럼 카밍 드롭 50ml 더블기획",
             "was": "48,000원", "now": "26,820원", "drop": "44%↓",
             "note": "진정 세럼 더블기획. TOP 5 가운데 할인율이 가장 큽니다.",
             "href": "https://www.oliveyoung.co.kr/store/goods/getGoodsDetail.do?goodsNo=A000001002035"},
            {"tags": "rank", "rank": "4위 · 전체 10위", "rank_cls": "", "brand": "메디큐브 MEDICUBE",
             "name": "제로 모공 패드 170매 한정기획",
             "was": "33,000원", "now": "26,900원", "drop": "19%↓",
             "note": "1등 모공각질패드의 대용량 한정기획. 170매.",
             "href": "https://www.oliveyoung.co.kr/store/goods/getGoodsDetail.do?goodsNo=A000000255682"},
            {"tags": "rank", "rank": "5위 · 전체 11위", "rank_cls": "", "brand": "메디힐 MEDIHEAL",
             "name": "더마 토너패드 100+100매 기획 7종 골라담기",
             "was": "39,900원~", "now": "28,500원~", "drop": "29%↓",
             "note": "2026 어워즈·3년 연속 1위. 100매+100매 리필, 7종 선택.",
             "href": "https://www.oliveyoung.co.kr/store/goods/getGoodsDetail.do?goodsNo=A000001004450"},
        ],
    },
]

STORIES = [
    {"slug": "dior-lip-glow.html", "featured": True, "tags": "steady", "badge": "DIOR",
     "chips": [("rose", "스테디셀러"), ("", "대기업 · 명품")],
     "img": "dior-lip-glow", "img_alt": "화이트 대리석 위 로즈 핑크 립밤과 선 스워치 — 디올 립 글로우 기사 대표 이미지(개념 이미지)",
     "title": "디올 립 글로우 50,000원, ‘선물 실패 0%’인 이유 &amp; 주의할 점 2가지",
     "excerpt": "5만 원짜리 립밤이 6천 건 넘는 후기에서도 4.8점대를 유지하는 이유가 있다. 다만 ‘실패 0%’는 우스갯소리다. 사기 전에 꼭 봐야 할 두 가지를 먼저 적는다.",
     "mins": "6분"},
    {"slug": "hand-cream-jomalone-loccitane.html", "featured": False, "tags": "steady", "badge": "JO MALONE · L'OCCITANE",
     "chips": [("rose", "스테디셀러"), ("gold", "향 · 핸드크림")],
     "img": "hand-cream", "img_alt": "자연광 아래 놓인 무지 화이트 핸드크림 튜브와 크림 한 점 — 조말론 vs 록시땅 핸드크림 비교 대표 이미지(개념 이미지)",
     "title": "3만 원대 명품 핸드크림 비교: 조말론 30ml vs 록시땅 6종 키트",
     "excerpt": "정가는 둘 다 34,000원. 그런데 손에 남는 양은 30ml와 60ml로 두 배다. 선물용으로 하나만 고른다면 어느 쪽이 맞을까.",
     "mins": "5분"},
    {"slug": "oliveyoung-ranking-2026-12.html", "featured": False, "tags": "rank rising smart", "badge": "OLIVE YOUNG",
     "chips": [("rose", "올영 랭킹"), ("gold", "12월 실시간")],
     "img": "oliveyoung-ranking", "img_alt": "화이트 대리석 위 세럼·토너·크림·펌프를 정렬한 데일리 스킨케어 플랫레이 — 12월 올리브영 랭킹 대표 이미지(개념 이미지)",
     "title": "2026년 12월 올리브영 랭킹 TOP 5: 1만~3만 원대 진짜 팔리는 것만",
     "excerpt": "12월 올리브영은 ‘2026 어워즈’ 기획이 판을 깔았다. 공식몰 판매랭킹에서 1만~3만 원대 뷰티 품목만 추려 상위 5개를 골랐다.",
     "mins": "6분"},
    {"slug": "winter-perfume-5-2026.html", "featured": False, "tags": "scent", "badge": "WINTER SCENT", "date": "2026.12.26",
     "chips": [("rose", "겨울 향수"), ("gold", "5종 비교"), ("", "정가 · 노트")],
     "img": "winter-perfume-5", "img_alt": "햇살 드는 린넨 테이블 위 무지 향수병 5종 — 겨울 데일리 향수 5종 비교 대표 이미지(개념 이미지)",
     "title": "겨울 데일리 향수 5종 비교: 159,000원 탬버린즈 카모부터 319,000원 상탈 33까지",
     "excerpt": "겨울에 무겁지 않게 하루를 버텨줄 향 5종을 공식 정가·노트·ml당 가격·글로우픽 리뷰로 맞세웠다. ml당 2,400원 마르지엘라부터 6,380원 르 라보까지.",
     "mins": "9분"},
]


def story_card(s):
    chips = "".join(
        f'<span class="chip{" chip-" + c if c else ""}">{t}</span>' for c, t in s["chips"]
    )
    cls = "story-card is-featured filter-item" if s["featured"] else "story-card filter-item"
    thumb = ""
    if s.get("img"):
        thumb = f'<figure class="story-thumb">{picture(s["img"], s["img_alt"], loading="lazy")}</figure>\n    '
    return f"""<article class="{cls}" data-tags="{s['tags']}">
  <a class="story-link" href="articles/{s['slug']}">
    {thumb}<div class="story-kicker"><span class="story-badge">{s['badge']}</span><span class="chips">{chips}</span></div>
    <h3 class="story-title">{s['title']}</h3>
    <p class="story-excerpt">{s['excerpt']}</p>
    <div class="story-meta"><span>{s.get('date', DATE_HUMAN)}</span><span>읽는 시간 {s['mins']}</span><span class="arrow">읽기 →</span></div>
  </a>
</article>"""


def brand_accordion(b):
    tag_cls = "chip-rose" if b["tag"][0] == "steady" else "chip-gold"
    products_html = ""
    for p in b["products"]:
        tcls = "tag-inline new" if p["new"] else "tag-inline"
        products_html += f"""<div class="prod-row">
  <div class="prod-info"><span class="{tcls}">{p['tag']}</span><strong>{p['name']}</strong><small>{p['note']}</small></div>
  <div class="prod-price"><b>{p['price']}</b><small>{p['src']}</small></div>
</div>"""
    new_pick_html = ""
    if b.get("new_pick"):
        p = b["new_pick"]
        new_pick_html = f"""<article class="pick-card filter-item" data-tags="new">
  <div class="pick-top"><span class="pick-rank soft">{p['label']}</span><span class="pick-brand">{p['brand']}</span></div>
  <h4>{p['name']}</h4>
  <p class="pick-price"><b>{p['price']}</b><span class="drop">{p['drop']}</span></p>
  <p class="pick-note">{p['note']}</p>
</article>"""
    links_html = ""
    if b.get("links", {}).get("article"):
        href, label = b["links"]["article"]
        links_html += f'<a class="text-link" href="{href}">{label}</a>'
    if b.get("links", {}).get("soon"):
        links_html += f'<span class="soon">{b["links"]["soon"]}</span>'
    group_cls = " filter-group" if b.get("new_pick") else ""
    return f"""<details class="acc{group_cls}" data-brand="{b['id']}">
  <summary>
    <span class="mono {b['mono_cls']}">{b['mono']}</span>
    <span class="acc-title"><b>{b['en']}</b><small>{b['ko']}</small></span>
    <span class="acc-tags"><span class="chip {tag_cls}">{b['tag'][1]}</span></span>
    <span class="chev" aria-hidden="true">＋</span>
  </summary>
  <div class="acc-body">
    <p class="acc-intro">{b['intro']}</p>
    {products_html}
    {new_pick_html}
    <div class="acc-links">{links_html}</div>
  </div>
</details>"""


def curation_group(c):
    picks = ""
    for p in c["picks"]:
        rcls = "pick-rank " + p["rank_cls"] if p["rank_cls"] else "pick-rank"
        picks += f"""<article class="pick-card filter-item" data-tags="{p['tags']}">
  <div class="pick-top"><span class="{rcls}">{p['rank']}</span><span class="pick-brand">{p['brand']}</span></div>
  <h4>{p['name']}</h4>
  <p class="pick-price"><s>{p['was']}</s><b>{p['now']}</b><span class="drop">{p['drop']}</span></p>
  <p class="pick-note">{p['note']}</p>
  <div class="pick-actions"><a href="{p['href']}" target="_blank" rel="noopener noreferrer">올리브영 상품 페이지 ↗</a></div>
</article>"""
    opened = " open" if c["open"] else ""
    return f"""<details class="acc filter-group" data-cur="{c['key']}"{opened}>
  <summary>
    <span class="acc-title"><b>{c['title']}</b><small>{c['en']}</small></span>
    <span class="acc-count" data-group-count>{len(c['picks'])}</span>
    <span class="chev" aria-hidden="true">＋</span>
  </summary>
  <div class="acc-body">
    <p class="acc-intro">{c['intro']}</p>
    <div class="pick-list">{picks}</div>
  </div>
</details>"""


def build_index():
    stories = "\n".join(story_card(s) for s in STORIES)
    brands = "\n".join(brand_accordion(b) for b in BRANDS)
    curation = "\n".join(curation_group(c) for c in CURATION)
    total = len(STORIES) + sum(len(c["picks"]) for c in CURATION) + sum(1 for b in BRANDS if b.get("new_pick"))

    desc = SITE_DESC
    title = f"{SITE_NAME} {SITE_NAME_KO} — 뷰티 & 향수 매거진"
    jsonld = {
        "@context": "https://schema.org",
        "@type": "WebSite",
        "name": f"{SITE_NAME} ({SITE_NAME_KO})",
        "alternateName": SITE_SUB,
        "url": SITE_URL.rstrip("/") + "/",
        "description": desc,
        "inLanguage": "ko-KR",
        "publisher": {"@type": "Organization", "name": SITE_NAME},
    }
    html_doc = head(title, desc, "index.html", jsonld=jsonld, depth=0,
                    og_image=IMG_HOME[0], og_image_alt=IMG_HOME[1])
    html_doc += f"""
<header class="masthead">
  <div class="masthead-in wrap">
    <a class="logo" href="index.html" aria-label="{SITE_NAME} 홈">{SITE_NAME}</a>
    <nav class="top-nav" aria-label="주요 섹션">
      <a href="#stories">이번 호</a>
      <a href="#brands">인덱스</a>
      <a href="#budget-app">나투</a>
    </nav>
  </div>
</header>

<main class="wrap">
  <section class="cover" aria-labelledby="cover-title">
    <p class="eyebrow">BEAUTY &amp; SCENT — ISSUE 01 · DEC 2026</p>
    <h1 class="cover-title" id="cover-title">향은 남고,<br><em>빛은 겹친다.</em></h1>
    <p class="cover-lede">5만 원 이하 스몰 럭셔리부터 12월 올리브영 랭킹, 겨울 데일리 향수 5종까지. 확인된 가격과 실제 후기로만 골랐습니다.</p>
    <figure class="cover-hero">{picture(IMG_HOME[0], IMG_HOME[1], loading="eager", fetchpriority="high")}</figure>
    <a class="cover-link" href="budget/">나투 열기 → <span class="cover-link-sub">나에게 투자한다</span></a>
  </section>

  <section class="section" id="stories" aria-labelledby="stories-title">
    <header class="sec-head">
      <p class="eyebrow">THIS ISSUE</p>
      <h2 id="stories-title">이번 호의 네 가지 이야기</h2>
    </header>
    <div class="pill-row" role="group" aria-label="태그 필터">
      <button class="pill is-active" type="button" data-filter="all" aria-pressed="true">전체</button>
      <button class="pill" type="button" data-filter="steady" aria-pressed="false">스테디셀러</button>
      <button class="pill" type="button" data-filter="new" aria-pressed="false">신제품</button>
      <button class="pill" type="button" data-filter="rising" aria-pressed="false">요즘 뜨는 루키</button>
      <button class="pill" type="button" data-filter="smart" aria-pressed="false">가성비 숨은 보석</button>
      <button class="pill" type="button" data-filter="rank" aria-pressed="false">올영 랭킹</button>
      <button class="pill" type="button" data-filter="scent" aria-pressed="false">겨울 향수</button>
    </div>
    <p class="filter-count" data-filter-count aria-live="polite">전체 {total}개</p>
    <div class="story-grid">
{stories}
    </div>
  </section>

  <section class="section" id="brands" aria-labelledby="brands-title">
    <header class="sec-head">
      <p class="eyebrow">THE INDEX</p>
      <h2 id="brands-title">브랜드 인덱스</h2>
      <p class="sec-sub">대기업·명품 브랜드관 6곳. 이름을 누르면 확인된 가격과 이번 호 글이 펼쳐집니다.</p>
    </header>
    <div class="accordion">
{brands}
    </div>
  </section>

  <section class="section" id="curation" data-filter-section aria-labelledby="curation-title">
    <header class="sec-head">
      <p class="eyebrow">CURATION</p>
      <h2 id="curation-title">중소·인디 큐레이션</h2>
      <p class="sec-sub">2026.12.24 오전 올리브영 공식몰 판매랭킹 기준. 지금 팔리는 순위로만 골랐습니다.</p>
    </header>
    <div class="cur-grid">
{curation}
    </div>
  </section>

  <section class="section budget-band" id="budget-app" aria-labelledby="app-title">
    <p class="eyebrow">NATU — 나에게 투자한다</p>
    <h2 id="app-title">나투 <span class="app-name-en">NATU</span></h2>
    <p class="app-desc">오늘의 나투, 예산 안에서 딱 맞게. 3만·5만·7만 원 예산으로 뷰티·스몰 럭셔리·향수 쇼핑을 끝내는 토너먼트형 앱. {SITE_NAME}의 리뷰 카드가 추천 결과와 연결됩니다.</p>
    <a class="slot-link" data-slot="beauty-budget-app" data-status="live" href="budget/">나투 열기 → <span class="slot-sub">나에게 투자한다</span></a>
    <p class="aff-line">제휴 링크 슬롯 — <span class="aff-slot" data-affiliate-provider="oliveyoung" data-affiliate-status="pending">올리브영</span> · <span class="aff-slot" data-affiliate-provider="zigzag" data-affiliate-status="pending">지그재그</span> · <span class="aff-slot" data-affiliate-provider="coupang" data-affiliate-status="pending">쿠팡</span> <span class="aff-state">등록 대기</span></p>
  </section>
</main>

{footer(0)}
"""
    return html_doc


# ==========================================================================
# ARTICLE PAGES
# ==========================================================================

def more_cards(current_slug):
    out = ""
    for s in STORIES:
        if s["slug"] == current_slug:
            continue
        chip = s["chips"][0][1]
        out += f"""<a class="mini-card" href="{s['slug']}">
  <div class="mini-body"><span class="chip chip-rose">{chip}</span><h3>{s['title']}</h3><small>{s.get('date', DATE_HUMAN)} · {s['mins']}</small></div>
</a>"""
    return out


def article_page(slug, title, meta_title, desc, crumb, chips, lede, meta_bits, cover_img,
                 cover_caption, keybox, body, sources, depth=1, watch_html="", source_date="2026.12.24", date_iso=None):
    date_val = date_iso or DATE_ISO
    cover_name, cover_alt = cover_img
    cover_html = picture(cover_name, cover_alt, loading="eager", fetchpriority="high", depth=depth)
    chips_html = "".join(
        f'<span class="chip{" chip-" + c if c else ""}">{t}</span>' for c, t in chips
    )
    meta_html = "".join(f"<span>{m}</span>" for m in meta_bits)
    keys = "".join(f"<li>{k}</li>" for k in keybox)
    srcs = "".join(f'<li>{s}</li>' for s in sources)
    crumb_parts = ['<a href="../index.html">홈</a>']
    for label, href in crumb:
        if href:
            crumb_parts.append(f'<span class="sep">/</span><a href="{href}">{label}</a>')
        else:
            crumb_parts.append(f'<span class="sep">/</span><span>{label}</span>')
    crumb_html = "".join(crumb_parts)

    jsonld = {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": title.replace("&amp;", "&"),
        "description": desc,
        "datePublished": date_val,
        "dateModified": date_val,
        "inLanguage": "ko-KR",
        "articleSection": chips[0][1],
        "author": {"@type": "Organization", "name": f"{SITE_NAME} 편집부"},
        "publisher": {"@type": "Organization", "name": SITE_NAME},
        "image": [img_url(cover_name)],
        "mainEntityOfPage": SITE_URL.rstrip("/") + "/articles/" + slug,
    }
    html_doc = head(meta_title, desc, "articles/" + slug, og_type="article", jsonld=jsonld, depth=depth,
                    og_image=cover_name, og_image_alt=cover_alt)
    html_doc += f"""
<header class="art-masthead">
  <div class="art-topbar masthead-in wrap">
    <a class="back-link" href="../index.html"><i aria-hidden="true">←</i>{SITE_NAME}</a>
    <span class="art-issue">ISSUE 01 · 2026.12</span>
  </div>
</header>

<main class="wrap article">
  <nav class="crumb" aria-label="현재 위치">{crumb_html}</nav>

  <header class="art-head-block">
    <div class="art-cat">{chips_html}</div>
    <h1 class="art-title">{title}</h1>
    <p class="art-lede">{lede}</p>
    <div class="art-meta">{meta_html}</div>
  </header>

  <figure class="art-cover">
    {cover_html}
    <figcaption>{cover_caption}</figcaption>
  </figure>

  <div class="keybox">
    <h2>한눈에 보기</h2>
    <ul>{keys}</ul>
  </div>

  <div class="art-body">
{body}
  </div>

  <section class="sources" aria-label="출처">
    <h2>확인한 출처 · 기준일 {source_date}</h2>
    <ol>{srcs}</ol>
  </section>
{watch_html}
  <section class="more" aria-labelledby="more-title">
    <h2 id="more-title">이번 호의 다른 글</h2>
    <div class="more-grid">{more_cards(slug)}</div>
  </section>
</main>

{footer(depth)}
"""
    return html_doc


# --------------------------------------------------------------------------
# Article 1 — DIOR Lip Glow
# --------------------------------------------------------------------------

def build_dior():
    title = "디올 립 글로우 50,000원, ‘선물 실패 0%’인 이유 &amp; 주의할 점 2가지"
    desc = ("디올 어딕트 립 글로우 3.2g 50,000원. 글로우픽 평점 4.39·리뷰 825건, "
            "선물로 통하는 이유와 보습·발색·선물 포장에서 실수하는 2가지 주의점을 실제 후기와 공식 스펙으로 정리.")
    keybox = [
        "<b>정가 50,000원 / 3.2g</b> (g당 15,625원) · 디올 공식몰 2026.12.23 기준",
        "<b>글로우픽 평점 4.39/5 · 리뷰 825건 · 재구매 의향 75%</b> (2026.12.24 확인)",
        "공식 포지션은 ‘개개인의 입술 pH에 반응하는 컬러 립밤’, <b>48시간 수분</b>(31명 기기 테스트)",
        "선물 만족도는 높지만 <b>보습·발색 기대치</b>와 <b>선물 포장 옵션</b>이 변수",
    ]
    body = """
<section>
  <h2><span class="h-num">01</span>왜 선물로 통하는가 — “0%”는 통계가 아니다</h2>
  <p>먼저 사실부터. <b>디올이 ‘선물 실패 0%’라는 조사를 발표한 적은 없다.</b> 제목의 문장은 편집부가 붙인 표현이다. 그런데도 이 립밤이 선물 목록 맨 위에 오르는 이유는 따로 있다.</p>
  <p>디올 공식몰(2026.12.23 기준)의 스펙은 <b>3.2g·50,000원</b>, 체리 추출물과 시어버터가 들어간 립 케어 베이스, 쿨·웜 언더톤 <b>17개 쉐이드</b>(제품 페이지 표기), 쉬어 글로우 피니시다. 색이 진하게 올라오지 않아 취향 갈등이 적고, 케이스가 예뻐서 “무난한 5만 원 선물”로 쓰기 좋다.</p>
  <p>실제 평가도 괜찮다. 글로우픽(2026.12.24 확인)에서 <b>평점 4.39/5, 리뷰 825건, 재구매 의향 75%, 추천 78%</b>로 컬러립밤 카테고리 5위에 올라 있다. 후기 곳곳에 “선물받아 쓴다”, “선물하기 좋다”는 말이 반복된다.</p>
  <p>네이버 스마트스토어 한 판매처(뷰티룩)의 025 서울스칼렛 상품은 후기 6,151건에 평균 4.84점(딜노트, 2026.11.15 정리)이지만, 이 수치는 판매처·옵션 후기가 섞인 값이라 브랜드 전체 지표로 쓰지는 않는다.</p>
  <div class="callout note">
    <span class="c-label">편집부 기준</span>
    <p>선물 실패 확률을 낮추는 조건은 ① 누구나 무난하게 바를 수 있는 컬러 ② 브랜드 인지도 ③ 포장이다. 립 글로우는 셋 다 만족한다. 다만 <b>보습만 기대하고 보내면 실패할 수 있다.</b></p>
  </div>
</section>

<section>
  <h2><span class="h-num">02</span>주의할 점 1 — ‘립밤’보다 촉촉한 컬러 립스틱에 가깝다</h2>
  <p>디올 공식 문구는 “<b>48시간 수분</b>”(31명 대상 기기 테스트)에 이어 “8시간 매끈함”(여성 20명 기기 테스트)이다. 사람이 체감하는 보습 지속력과는 다른 값이다.</p>
  <p>글로우픽의 AI 리뷰 분석에서 반복되는 아쉬움 키워드는 <b>가격이 비싸요 · 보습감이 별로예요 · 가성비가 안 좋아요 · 지속력이 떨어져요 · 발색이 약해요</b>다. 개별 후기에는 “시간 지나면 라인만 남아요”, “바르고 나면 더 건조해요”, “각질이 올라오고 뭉쳐요”, “촉촉함이 부족해 손이 잘 안 가요” 같은 말도 보인다.</p>
  <p>반대로 “자연스럽게 생기가 올라와 쌩얼에도 좋다”, “광택이 예쁘다”, “케이스가 예뻐서 결국 돌아오게 된다”는 평도 많다. 즉, <b>발색·광택용으로는 만족도가 높고, 보습용으로는 기대 이하</b>라는 평가가 갈린다.</p>
  <p>성분 민감자는 한 번 더 확인하자. 글로우픽 후기 중 입술이 가렵고 포진처럼 올라와 피부과에서 립 글로우를 언급했다는 사례가 1건 있다. 단일 사례이고 인과가 확인된 것은 아니지만, 민감한 입술이라면 테스트 후 쓰는 편이 안전하다.</p>
  <div class="callout warn">
    <span class="c-label">사기 전 체크</span>
    <p>보습이 목적이면 립 오일·밤을 따로 쓰고, 색과 광택이 목적이면 립 글로우를 고른다. 입술 각질이 있는 날은 가볍게 정리한 뒤 얇게 여러 번 바르는 편이 낫다는 후기가 많다.</p>
  </div>
</section>

<section>
  <h2><span class="h-num">03</span>주의할 점 2 — 5만 원·3.2g, 그리고 ‘선물 포장’ 함정</h2>
  <p><b>용량 단가</b>부터 보자. 50,000원 ÷ 3.2g = <b>g당 15,625원</b>. 립밤으로 보기에는 비싼 편이고, 리뷰에서 가장 많이 나오는 불만도 가격이다.</p>
  <p><b>가격 차이</b>도 있다. 디올 공식몰·백화점·카카오 선물하기는 정가 50,000원. 일부 백화점 상품 판매처는 43,800원(12% 할인)에 배송비 3,000원을 붙여 46,800원(2026.11.15 기준, 딜노트)에 판다. 차이는 3,200원이다.</p>
  <p>문제는 그 3,200원을 아끼려다 생긴다. 딜노트가 정리한 뷰티룩 025 상품의 <b>낮은 평점 후기 20건 중 9건이 ‘선물 포장 누락’</b>, 3건이 ‘오배송’, 3건이 ‘발색 약함’이었다. “쇼핑백 증정이 옵션인 줄 몰랐다”는 내용이 많고, 정품 의심 후기도 2건 있다. (특정 판매처의 후기 분석이며 디올 전체의 문제로 일반화할 수는 없다.)</p>
  <div class="callout note">
    <span class="c-label">선물용이라면</span>
    <p>공식몰·카카오 선물하기·백화점에서 구매하고, <b>결제 전에 선물 포장 옵션을 직접 선택</b>하자. 직접 쓰는 용도라면 할인처를 봐도 되지만, 선물은 정가라도 채널이 안전하다.</p>
  </div>
</section>

<section>
  <h2><span class="h-num">04</span>컬러, 뭐가 무난한가 — 후기 기준</h2>
  <ul class="plain">
    <li><b>001 핑크</b> — 가장 많이 언급되는 기본. 여쿨·봄웜 모두 “무난하다”는 평이 많고, 발색이 약해 여러 번 발라야 한다는 후기가 따른다.</li>
    <li><b>025 서울스칼렛</b> — 코랄. “예쁘다”는 평이 많지만 025 옵션에서 “발색이 약하다”는 낮은 평점이 3건 있었다. 웜톤·다홍이 잘 받는 타입에게.</li>
    <li><b>012 로즈우드</b> — 핑크브라운. 가을웜에게 어울린다는 후기.</li>
    <li><b>033 코랄핑크</b> — 봄웜 추천 후기. 보습감이 아쉽다는 언급.</li>
    <li><b>212 튀튀</b> — 미세펄. 001이 지겹다면 대안이라는 2026년 2월 후기.</li>
  </ul>
  <p style="font-size:12px;color:var(--muted)">※ 위 컬러 평가는 공개된 소비자 후기를 요약한 것이며, 발색은 입술 pH와 피부톤에 따라 달라집니다.</p>
</section>

<section>
  <h2><span class="h-num">05</span>이런 사람에게</h2>
  <div class="verdict-grid">
    <div class="verdict ok">
      <h4>추천</h4>
      <ul>
        <li>실패 확률 낮은 3만~5만 원대 선물 1순위가 필요할 때</li>
        <li>쌩얼에 생기만 더하고 싶을 때</li>
        <li>브랜드·케이스의 만족감을 원할 때</li>
        <li>립 오일 위에 얹어 쓸 베이스로</li>
      </ul>
    </div>
    <div class="verdict no">
      <h4>비추천</h4>
      <ul>
        <li>보습 하나로 하루를 버티려는 사람</li>
        <li>진한 발색과 긴 지속력을 기대하는 사람</li>
        <li>5만 원대 가성비를 따지는 사람</li>
        <li>입술이 민감해 새 제품에 바로 반응하는 사람</li>
      </ul>
    </div>
  </div>
</section>
"""
    sources = [
        '디올 코리아 공식몰 — 디올 어딕트 립 글로우 (₩50,000 · 3.2g · 17쉐이드 · 48시간 수분 테스트 문구) <a href="https://www.dior.com/ko_kr/beauty/products/%EB%94%94%EC%98%AC-%EC%96%B4%EB%94%95%ED%8A%B8-%EB%A6%BD-%EA%B8%80%EB%A1%9C%EC%9A%B0-Y0457000.html" target="_blank" rel="noopener noreferrer">dior.com</a>',
        '글로우픽 — 디올 어딕트 립 글로우 (평점 4.39 · 리뷰 825건 · 재구매 의향 75% · 컬러립밤 5위) <a href="https://www.glowpick.com/products/177760" target="_blank" rel="noopener noreferrer">glowpick.com</a>',
        '글로우픽 — 디올 어딕트 립 글로우 리뷰 모음 <a href="https://www.glowpick.com/products/147329/reviews" target="_blank" rel="noopener noreferrer">glowpick.com/reviews</a>',
        '딜노트 — 디올 어딕트 립 글로우 025 서울스칼렛 후기와 단점, 발림·용량당 가격 (2026-11-15) <a href="https://dealnotes.kr/p/lip-dior-glow/" target="_blank" rel="noopener noreferrer">dealnotes.kr</a>',
        '네이버 블로그 — 디올 어딕트 립글로우 전색상 가격 001 발색 후기 (2025-01-14) <a href="https://m.blog.naver.com/hungry2star/223725847685" target="_blank" rel="noopener noreferrer">blog.naver.com</a>',
        '네이버 블로그 — 디올 어딕트 립글로우 튀튀(212) 발색 후기 (2026-02-07) <a href="https://m.blog.naver.com/aimei96/224175249649" target="_blank" rel="noopener noreferrer">blog.naver.com</a>',
        '언파 — 디올 어딕트 립 글로우 소비자 후기 (2026.12) <a href="https://unpa.me/products/215099-addict-lip-glow" target="_blank" rel="noopener noreferrer">unpa.me</a>',
    ]
    return article_page(
        slug="dior-lip-glow.html",
        title=title,
        meta_title="디올 립 글로우 50,000원, ‘선물 실패 0%’인 이유 & 주의할 점 2가지",
        desc=desc,
        crumb=[("대기업 · 명품", ""), ("DIOR", "")],
        chips=[("rose", "스테디셀러"), ("", "대기업 · 명품"), ("gold", "DIOR")],
        lede="5만 원짜리 립밤이 6천 건 넘는 후기에서 평균 4.8점대를 유지하는 이유가 있다. 다만 ‘실패 0%’는 우스갯소리다. 사기 전에 알아야 할 두 가지를 먼저 적는다.",
        meta_bits=["발행 2026.12.24", "가격 확인 2026.12.24", "읽는 시간 6분", "편집부 작성"],
        cover_img=("dior-lip-glow", "화이트 대리석 위 로즈 핑크 립밤과 선 스워치 — 디올 립 글로우 기사 대표 이미지(개념 이미지)"),
        cover_caption="대표 이미지: SILLAGE 편집부 제작 개념 스틸라이프(AI 생성). 실제 제품 사진이 아닙니다.",
        keybox=keybox, body=body, sources=sources,
    )


# --------------------------------------------------------------------------
# Article 2 — JO MALONE vs L'OCCITANE hand cream
# --------------------------------------------------------------------------

def build_handcream():
    title = "3만 원대 명품 핸드크림 비교: 조말론 30ml vs 록시땅 6종 키트"
    desc = ("조말론 런던 핸드크림 30ml 34,000원과 록시땅 [카카오단독] 홀리데이 미니 핸드크림 6종 키트 "
            "29,920원(정가 34,000원, 2026.12.24 확인)을 용량·ml당 가격·선물 상황별로 비교.")
    keybox = [
        "<b>조말론 핸드크림 30ml</b> — 공식몰 정가 ₩34,000 · ml당 약 <b>1,133원</b> · 단일 향",
        "<b>록시땅 [카카오단독] 홀리데이 미니 6종 키트</b> — 정가 34,000원 → <b>29,920원</b>(12%↓) · 10ml×6(60ml) · ml당 약 <b>499원</b>",
        "정가는 둘 다 34,000원, 손에 남는 양은 30ml vs 60ml로 <b>두 배</b>",
        "포장·향·용량 철학이 정반대 — ‘한 향을 오래’ vs ‘여섯 향을 탐색’",
    ]
    body = """
<section>
  <h2><span class="h-num">01</span>가격표부터 — 정가가 같다는 함정</h2>
  <div class="vs">
    <div class="vs-card">
      <p class="vs-brand">JO MALONE LONDON</p>
      <h3>핸드크림 30ml</h3>
      <div class="vs-price"><b>₩34,000</b><span class="vs-sub">정가 · 공식몰</span></div>
      <ul>
        <li>30ml · ml당 약 1,133원</li>
        <li>단일 향 1종</li>
        <li>영국산 · 이엘씨에이한국 수입</li>
        <li>히알루론산+글리세린, 최대 8시간 보습 표기</li>
      </ul>
    </div>
    <div class="vs-card win">
      <p class="vs-brand">L'OCCITANE</p>
      <h3>홀리데이 미니 핸드크림 6종 키트</h3>
      <div class="vs-price"><b>29,920원</b><span class="vs-sub">정가 34,000원 · 12%↓</span></div>
      <ul>
        <li>10ml × 6 = 60ml · ml당 약 499원</li>
        <li>6가지 향을 한 번에</li>
        <li>프랑스 · 록시땅코리아 정품 수입</li>
        <li>카카오 선물하기 단독 · 배송비 무료</li>
      </ul>
    </div>
  </div>
  <dl class="fact-list">
    <div class="fact-row"><dt>가격 확인</dt><dd>2026.12.24 · 조말론 공식몰 / 카카오 선물하기</dd></div>
    <div class="fact-row"><dt>록시땅 가격 흐름</dt><dd>2026.11.10~12.24 기록 45회에서 29,920~34,000원 사이 변동<small>현재 29,920원은 관측 최저가(바라두르)</small></dd></div>
    <div class="fact-row"><dt>용량당 가격차</dt><dd>조말론이 록시땅 키트보다 약 2.3배 비쌈</dd></div>
  </dl>
  <div class="callout note">
    <span class="c-label">숫자로 보면</span>
    <p>같은 34,000원을 내고 조말론은 30ml 한 통, 록시땅은 10ml 여섯 통(60ml)을 받는다. ‘브랜드 한 방’을 살 것인지 ‘양과 선택지’를 살 것인지의 문제다.</p>
  </div>
</section>

<section>
  <h2><span class="h-num">02</span>조말론 30ml — 향 하나를 오래, 브랜드 한 방</h2>
  <p>조말론 런던 공식몰의 핸드크림 30ml는 <b>₩34,000</b>으로, 라임 바질 앤 만다린·블랙베리 앤 베이·잉글리쉬 페어 앤 프리지아·우드 세이지 앤 씨 솔트·잉글리쉬 오크 앤 헤이즐넛·피오니 앤 블러쉬 스웨이드(베스트셀러 표기) 등 여러 향으로 나온다.</p>
  <p>공식 설명은 “히알루론산과 자연에서 찾은 글리세린이 함유된 부드럽고 빠르게 흡수되는 포뮬러”이며 <b>최대 8시간 수분 유지</b>를 표기한다. 원산지는 영국, 수입·판매는 이엘씨에이한국이다.</p>
  <p><b>강점</b>은 브랜드 인지도와 패키지, 향 이름이 선명해 취향을 맞추기 쉽다는 점, 30ml면 파우치에 넣고 다니기 좋다는 점이다. <b>아쉬움</b>은 한 가지 향만 들어 있어 향이 맞지 않으면 남는다는 것, 그리고 ml당 1,133원으로 이번 비교에서 두 배 이상 비싸다는 것이다.</p>
  <div class="callout warn">
    <span class="c-label">선물 팁</span>
    <p>상대가 이미 조말론을 쓰거나 좋아하는 향이 뚜렷할 때 가장 안전하다. 처음 주는 향이라면 시향 없이 고르지 말고, 상대가 평소 좋아하는 향을 먼저 확인하는 게 낫다.</p>
  </div>
</section>

<section>
  <h2><span class="h-num">03</span>록시땅 6종 키트 — 3만 원으로 여섯 가지 향</h2>
  <p>카카오 선물하기에서 파는 <b>[카카오단독] 록시땅 홀리데이 미니 핸드 크림 6종 키트</b>는 정가 34,000원, 2026.12.24 확인가 <b>29,920원</b>(12% 할인)이다. 배송비 무료, 록시땅코리아가 수입한 정품이라고 페이지에 표기돼 있다.</p>
  <p>구성은 <b>10ml 미니 6종</b>이다. 2026년 1월 언박싱 후기는 “생각보다 작아서 깜짝 놀랐다. 그래도 10ml”이라고 적는다. 과거 구성은 체리블라썸·시어버터 드라이스킨·로즈·버베나·아몬드 딜리셔스·피브완 플로라 등이었고, 홀리데이 키트는 시즌마다 구성이 바뀔 수 있어 결제 전 상품 상세를 확인해야 한다.</p>
  <p>이름이 비슷한 <b>30ml×6 ‘해피 핸즈 키트(5+1)’</b>는 W컨셉에서 75,000원(30ml*6)에 판매한다. ml당 1,250원으로 오히려 조말론보다 비싸다. ‘6종 키트’라는 이름만 보고 같은 제품으로 착각하면 안 된다.</p>
  <p><b>강점</b>은 여섯 가지 향을 다 써보고 좋은 걸 고를 수 있다는 것, 사무실·여럿에게 나눠 주기 좋다는 것, 3만 원 아래로 문턱이 낮다는 것이다. <b>아쉬움</b>은 10ml가 금방 끝난다는 점. 참고로 록시땅 퍼퓸드 핸드 크림 30ml 단품 컬렉션은 롯데ON에서 17,000원(택1)이라, 한 향만 원하면 그쪽이 싸다.</p>
</section>

<section>
  <h2><span class="h-num">04</span>한눈에 비교</h2>
  <dl class="fact-list">
    <div class="fact-row"><dt>향 선택지</dt><dd>조말론 = 30ml 단일 향 / 록시땅 = 10ml × 6종</dd></div>
    <div class="fact-row"><dt>총 용량</dt><dd>조말론 30ml / 록시땅 60ml</dd></div>
    <div class="fact-row"><dt>ml당 가격</dt><dd>조말론 약 1,133원 / 록시땅 약 499원</dd></div>
    <div class="fact-row"><dt>패키지</dt><dd>조말론 브랜드 튜브·박스 / 록시땅 미니 6종 키트 박스</dd></div>
    <div class="fact-row"><dt>가격 변동</dt><dd>조말론 공식몰 정가 고정 / 록시땅 키트는 29,920~34,000원 사이 변동</dd></div>
    <div class="fact-row"><dt>구매처</dt><dd>조말론 공식몰·백화점 / 록시땅 카카오 선물하기 단독</dd></div>
  </dl>
</section>

<section>
  <h2><span class="h-num">05</span>결론 — 이럴 때 이쪽</h2>
  <div class="verdict-grid">
    <div class="verdict ok">
      <h4>조말론 30ml가 맞을 때</h4>
      <ul>
        <li>한 가지 향을 오래 쓰는 사람에게</li>
        <li>브랜드·패키지 포인트가 중요한 선물</li>
        <li>3만 원대 한 개로 깔끔하게 끝내고 싶을 때</li>
      </ul>
    </div>
    <div class="verdict ok">
      <h4>록시땅 6종 키트가 맞을 때</h4>
      <ul>
        <li>향을 이것저것 탐색하는 사람에게</li>
        <li>여럿이 나눠 쓰거나 사무실 선물</li>
        <li>같은 예산에 양과 선택지를 원할 때</li>
      </ul>
    </div>
  </div>
  <div class="callout warn">
    <span class="c-label">공통 주의</span>
    <p>가격은 2026.12.24 확인 기준이며 카카오 선물하기 가격은 수시로 바뀐다. 향은 호불호가 크므로 가능하면 시향 후 구매하자.</p>
  </div>
</section>
"""
    sources = [
        '조말론 런던 공식몰 — 핸드크림 라인 (30ml · ₩34,000) <a href="https://www.jomalone.co.kr/bath-body/body-care/hand-cream" target="_blank" rel="noopener noreferrer">jomalone.co.kr</a>',
        '조말론 런던 공식몰 — Lime Basil & Mandarin Hand Cream (₩34,000 · 최대 8시간 수분 표기) <a href="https://www.jomalone.co.kr/product/25956/131190/bathbody/lime-basil-mandarin-hand-cream" target="_blank" rel="noopener noreferrer">jomalone.co.kr</a>',
        '카카오 선물하기 — [카카오단독] 록시땅 홀리데이 미니 핸드 크림 6종 키트 (정가 34,000원 → 29,920원) <a href="https://gift.kakao.com/product/14155148" target="_blank" rel="noopener noreferrer">gift.kakao.com</a>',
        '바라두르 — 록시땅 홀리데이 미니 핸드 크림 6종 키트 가격 이력 (2026-12-24 확인) <a href="https://baradur.app/product/14155148/%EC%B9%B4%EC%B9%B4%EC%98%A4%EB%8B%A8%EB%8F%85-%EB%A1%9D%EC%8B%9C%EB%95%85-%ED%99%80%EB%A6%AC%EB%8D%B0%EC%9D%B4-%EB%AF%B8%EB%8B%88-%ED%95%B8%EB%93%9C-%ED%81%AC%EB%A6%BC-6%EC%A2%85-%ED%82%A4%ED%8A%B8?platform=gift" target="_blank" rel="noopener noreferrer">baradur.app</a>',
        "W컨셉 — 록시땅 [기프트] 해피 핸즈 키트 (5+1) 75,000원 (30ml*6) <a href=\"https://www.wconcept.co.kr/Product/301993440\" target=\"_blank\" rel=\"noopener noreferrer\">wconcept.co.kr</a>",
        '티스토리 — 록시땅 미니 핸드크림 6종 키트 언박싱 후기 (2026-01-16) <a href="https://sonkolee22.tistory.com/151" target="_blank" rel="noopener noreferrer">sonkolee22.tistory.com</a>',
        '롯데ON — 록시땅 퍼퓸드 핸드 크림 30ml 컬렉션 (17,000원) <a href="https://www.lotteon.com/product/LE1221145430?mall_no=1&sitmNo=LE1221145430_1327718104" target="_blank" rel="noopener noreferrer">lotteon.com</a>',
    ]
    # 함께 보기 — 제품 오답노트(@odapnote_kr) 향수 사용법 1분 영상 (Muse 향수 편, T02↔T03)
    watch_html = """
  <section class="watch" aria-labelledby="watch-title">
    <h2 id="watch-title">함께 보기 — 1분 영상 (오답노트)</h2>
    <p class="watch-lead">향수 뿌리고 손목을 비비면 탑노트가 빨리 날아갑니다. 15~20cm 거리에서 맥박 부위 2~3곳에 뿌리고 비비지 말고 그대로 말리기, 오래 가려면 EDT·EDP 농도 표기부터. <b>향수 올바른 사용법</b>을 1분으로 정리한 영상입니다.</p>
    <div class="watch-links"><a class="watch-link" href="https://www.tiktok.com/@odapnote_kr/video/7723129417169669377" target="_blank" rel="noopener noreferrer">틱톡에서 보기 ↗</a><a class="watch-link" href="https://www.instagram.com/reel/DhXJ7vwPn9J/" target="_blank" rel="noopener noreferrer">인스타그램에서 보기 ↗</a></div>
    <p class="watch-meta">제품 오답노트 (@odapnote_kr) · 향수 올바른 사용법 편 · SILLAGE와 별도로 제작된 외부 1분 영상입니다.</p>
  </section>
"""
    return article_page(
        slug="hand-cream-jomalone-loccitane.html",
        title=title,
        meta_title="3만 원대 명품 핸드크림 비교: 조말론 30ml vs 록시땅 6종 키트",
        desc=desc,
        crumb=[("대기업 · 명품", ""), ("JO MALONE · L'OCCITANE", "")],
        chips=[("rose", "스테디셀러"), ("gold", "향 · 핸드크림"), ("", "선물 비교")],
        lede="정가는 둘 다 34,000원. 그런데 손에 남는 양은 30ml와 60ml로 두 배다. 선물용으로 하나만 고른다면 어느 쪽이 맞을까.",
        meta_bits=["발행 2026.12.24", "가격 확인 2026.12.24", "읽는 시간 5분", "편집부 작성"],
        cover_img=("hand-cream", "자연광 아래 놓인 무지 화이트 핸드크림 튜브와 크림 한 점 — 조말론 vs 록시땅 핸드크림 비교 대표 이미지(개념 이미지)"),
        cover_caption="대표 이미지: SILLAGE 편집부 제작 개념 스틸라이프(AI 생성). 실제 제품 사진이 아닙니다.",
        keybox=keybox, body=body, sources=sources,
        watch_html=watch_html,
    )


# --------------------------------------------------------------------------
# Article 3 — Olive Young December ranking TOP 5
# --------------------------------------------------------------------------

def build_oliveyoung():
    title = "2026년 12월 올리브영 랭킹 TOP 5: 1만~3만 원대 진짜 팔리는 것만"
    desc = ("2026년 12월 24일 오전 올리브영 공식몰 판매랭킹(전체)에서 1만~3만 원대 뷰티 품목 "
            "상위 5개를 추렸다. 에스트라 25,300원, 하아르 27,900원, 아비브 26,820원, 메디큐브 26,900원, 메디힐 28,500원.")
    keybox = [
        "<b>기준</b>: 2026.12.24 오전 · 올리브영 공식몰 판매랭킹(전체)",
        "<b>구간</b>: 1만~3만 원대·뷰티 품목 → 전체 순위 기준 상위 5개",
        "5개 중 4개가 <b>어워즈 한정기획</b> — 증정·리필이 붙은 세트가 판을 이끈다",
        "가격은 실시간 변동. 결제 전 <b>쿠폰 적용가</b> 확인",
    ]
    body = """
<section>
  <h2><span class="h-num">01</span>기준과 제외 규칙</h2>
  <p>올리브영 공식몰 랭킹은 시간 단위로 바뀐다. 이 글은 <b>2026년 12월 24일 오전에 확인한 공식몰 판매랭킹(전체)</b> 목록을 기준으로 했다.</p>
  <ul class="plain">
    <li><b>제외 ① 건강식품</b> — 1위 알디콤 Plus 16포(36,900→29,610원)는 숙취해소제, 7위 정관장 에브리타임(26,000→13,000원)은 건강식품이라 뺐다.</li>
    <li><b>제외 ② 3만 원 초과</b> — 2위 쏘내추럴 픽서 31,920원, 3위 구달 세럼 36,900원.</li>
    <li><b>제외 ③ 1만 원 미만</b> — 4위 메디힐 에센셜 마스크팩 9,950원. 4위인데도 1만 원 아래라 아깝게 빠졌다.</li>
  </ul>
  <p>그 결과 남은 1만~3만 원 구간의 상위 5개는 <b>에스트라·하아르·아비브·메디큐브·메디힐</b>이다. 10위 안에 국내 브랜드가 대부분 자리 잡았다는 점도 눈에 띈다.</p>
  <div class="callout warn">
    <span class="c-label">읽기 전에</span>
    <p>이 랭킹은 온라인몰 판매랭킹 기준이라 오프라인 매장 판매량·재고와 다를 수 있다. 가격은 2026.12.24 오전 확인값이며 실시간으로 변한다.</p>
  </div>
</section>

<section>
  <h2><span class="h-num">02</span>1만~3만 원대 TOP 5</h2>

  <article class="rank-card">
    <div class="rank-head"><span class="rank-num">1</span><span class="rank-overall">전체 5위</span></div>
    <p class="rank-brand">에스트라 AESTURA</p>
    <h3>아토베리어365 크림 80ml 어워즈 한정기획 (+립밤 본품 10g)</h3>
    <div class="rank-price"><s>33,000원</s><b>25,300원</b><span class="drop">23%↓</span></div>
    <p class="rank-note">2026 어워즈 크림 1등. 본품 80ml에 립밤 10g이 붙는 한정기획이다. 겨울 장벽 보습 수요로 세일이 끝난 뒤에도 상위권을 유지해 온 품목이다.</p>
    <div class="rank-foot"><span class="tag-inline">어워즈 한정기획</span><a href="https://www.oliveyoung.co.kr/store/goods/getGoodsDetail.do?goodsNo=A000001004778" target="_blank" rel="noopener noreferrer">올리브영 상품 페이지 ↗</a></div>
  </article>

  <article class="rank-card">
    <div class="rank-head"><span class="rank-num r2">2</span><span class="rank-overall">전체 6위</span></div>
    <p class="rank-brand">하아르 HAAR</p>
    <h3>닥터란 탈모증상완화 샴푸 500ml + 300ml 리필 기획</h3>
    <div class="rank-price"><s>32,000원</s><b>27,900원</b><span class="drop">13%↓</span></div>
    <p class="rank-note">‘올영단독/증량기획’. 본품 500ml에 리필 300ml가 붙어 총 800ml다. TOP 5 가운데 할인율은 가장 낮지만 용량이 가장 크다.</p>
    <div class="rank-foot"><span class="tag-inline">증량기획 · 800ml</span><a href="https://www.oliveyoung.co.kr/store/goods/getGoodsDetail.do?goodsNo=A000000208492" target="_blank" rel="noopener noreferrer">올리브영 상품 페이지 ↗</a></div>
  </article>

  <article class="rank-card">
    <div class="rank-head"><span class="rank-num r3">3</span><span class="rank-overall">전체 9위</span></div>
    <p class="rank-brand">아비브 Abib</p>
    <h3>어성초 테카 캡슐 세럼 카밍 드롭 50ml 더블기획</h3>
    <div class="rank-price"><s>48,000원</s><b>26,820원</b><span class="drop">44%↓</span></div>
    <p class="rank-note">진정 세럼 더블기획. TOP 5 가운데 할인율이 가장 크다(44%). 정가 48,000원이 2만 원대 중반으로 내려왔다.</p>
    <div class="rank-foot"><span class="tag-inline">더블기획</span><a href="https://www.oliveyoung.co.kr/store/goods/getGoodsDetail.do?goodsNo=A000001002035" target="_blank" rel="noopener noreferrer">올리브영 상품 페이지 ↗</a></div>
  </article>

  <article class="rank-card">
    <div class="rank-head"><span class="rank-num">4</span><span class="rank-overall">전체 10위</span></div>
    <p class="rank-brand">메디큐브 MEDICUBE</p>
    <h3>제로 모공 패드 170매 한정기획</h3>
    <div class="rank-price"><s>33,000원</s><b>26,900원</b><span class="drop">19%↓</span></div>
    <p class="rank-note">‘1등 모공각질패드’ 대용량 한정기획. 170매 들어 있다.</p>
    <div class="rank-foot"><span class="tag-inline">대용량 · 170매</span><a href="https://www.oliveyoung.co.kr/store/goods/getGoodsDetail.do?goodsNo=A000000255682" target="_blank" rel="noopener noreferrer">올리브영 상품 페이지 ↗</a></div>
  </article>

  <article class="rank-card">
    <div class="rank-head"><span class="rank-num">5</span><span class="rank-overall">전체 11위</span></div>
    <p class="rank-brand">메디힐 MEDIHEAL</p>
    <h3>더마 토너패드 100+100매 기획 7종 골라담기</h3>
    <div class="rank-price"><s>39,900원~</s><b>28,500원~</b><span class="drop">29%↓</span></div>
    <p class="rank-note">2026 어워즈·3년 연속 1위. 100매+100매 리필 구성이고 7종 중 고를 수 있다.</p>
    <div class="rank-foot"><span class="tag-inline">어워즈 · 3년 연속 1위</span><a href="https://www.oliveyoung.co.kr/store/goods/getGoodsDetail.do?goodsNo=A000001004450" target="_blank" rel="noopener noreferrer">올리브영 상품 페이지 ↗</a></div>
  </article>
</section>

<section>
  <h2><span class="h-num">03</span>랭킹만 보고 사면 손해 보는 법 3가지</h2>
  <h3>① 기획 세트와 단품을 비교한다</h3>
  <p>같은 제품이라도 기획 세트와 단품은 상품 번호가 달라 랭킹에 두 번 오를 수 있다(아지자기한, 2026.12.16 분석). 증정·리필을 다 쓸 사람이면 기획이 이득이지만, 아니라면 단품 가격과 비교하는 편이 낫다.</p>
  <h3>② 할인율 숫자보다 ‘평소가’를 본다</h3>
  <p>표시정가가 평소 판매가보다 30% 이상 높고 그 가격에 실제로 팔린 날이 드물면 ‘부풀림 신호’로 보는 분석도 있다(더마릭 기준). 12월 어워즈 시즌에는 기획 상품이 대부분이라, 같은 상품의 직전 주 가격을 떠올려 두자.</p>
  <h3>③ 쿠폰 적용가를 확인한다</h3>
  <p>12월 랭킹 상위 품목 대부분에 쿠폰 태그가 붙어 있다(공식몰). 찜해 두고 쿠폰을 적용한 뒤 결제 금액을 확인하자.</p>
  <div class="callout note">
    <span class="c-label">편집부 우선순위</span>
    <p>겨울 보습 1개만 → <b>1위 에스트라 25,300원</b> / 진정 세럼 → <b>3위 아비브 26,820원(44%↓)</b> / 각질·모공 패드 → <b>4위 메디큐브 26,900원</b> 또는 <b>5위 메디힐 28,500원</b> / 두피·헤어 → <b>2위 하아르 27,900원</b>.</p>
  </div>
</section>
"""
    sources = [
        '올리브영 공식몰 — 오늘의 랭킹 (2026-12-24 오전 확인) <a href="https://www.oliveyoung.co.kr/store/main/getBestList.do" target="_blank" rel="noopener noreferrer">oliveyoung.co.kr</a>',
        '아지자기한 — 2026년 12월 올리브영 최고 인기템: 어워즈 시즌 랭킹 1위부터 단가로 다시 줄 세우기 (2026-12-16) <a href="https://agijagihan.tistory.com/409" target="_blank" rel="noopener noreferrer">agijagihan.tistory.com</a>',
        '화장품 BM — 2026년 12월 올영세일 & 어워즈 Top 100 리포트 (2026-12-14) <a href="https://cosmebm.tistory.com/712" target="_blank" rel="noopener noreferrer">cosmebm.tistory.com</a>',
        '더마릭 — 오늘의 올영 Top 30 실제 가격 (2026-12-24 관측) <a href="https://themaric.kr/price.html" target="_blank" rel="noopener noreferrer">themaric.kr</a>',
        '뷰틱스랩 — 올리브영 주간 베스트 (2026.12.7~13) <a href="https://beauticslab.com/marketing/weekly-rankings/2026/50" target="_blank" rel="noopener noreferrer">beauticslab.com</a>',
        '올리브영 상품 페이지 — 에스트라 A000001004778 · 하아르 A000000208492 · 아비브 A000001002035 · 메디큐브 A000000255682 · 메디힐 A000001004450 (각 상품 카드 링크)',
    ]
    return article_page(
        slug="oliveyoung-ranking-2026-12.html",
        title=title,
        meta_title="2026년 12월 올리브영 랭킹 TOP 5: 1만~3만 원대 진짜 팔리는 것만",
        desc=desc,
        crumb=[("중소 · 인디 큐레이션", ""), ("올영 실시간 랭킹", "")],
        chips=[("rose", "올영 랭킹"), ("gold", "12월 실시간"), ("", "1만~3만 원대")],
        lede="12월 올리브영은 ‘2026 어워즈’ 기획이 판을 깔았다. 공식몰 판매랭킹(전체)에서 1만~3만 원대 뷰티 품목만 추려 상위 5개를 골랐다. 건강식품과 3만 원 초과, 1만 원 미만은 뺐다.",
        meta_bits=["발행 2026.12.24", "랭킹 확인 2026.12.24 오전", "읽는 시간 6분", "편집부 작성"],
        cover_img=("oliveyoung-ranking", "화이트 대리석 위 세럼·토너·크림·펌프를 정렬한 데일리 스킨케어 플랫레이 — 12월 올리브영 랭킹 대표 이미지(개념 이미지)"),
        cover_caption="대표 이미지: SILLAGE 편집부 제작 개념 스틸라이프(AI 생성). 실제 제품 사진이 아닙니다.",
        keybox=keybox, body=body, sources=sources,
    )


# --------------------------------------------------------------------------
# Article 4 — Winter daily perfume 5 picks (2026.12.26)
# --------------------------------------------------------------------------

def build_perfume():
    title = "겨울 데일리 향수 5종 비교: 159,000원 탬버린즈 카모부터 319,000원 상탈 33까지"
    desc = ("겨울에 쓰기 좋은 향수 5종(탬버린즈 퍼퓸 카모 · 조말론 우드 세이지 앤 씨 솔트 · 딥티크 도 손 · "
            "메종 마르지엘라 바이 더 파이어플레이스 · 르 라보 상탈 33)의 공식 정가·용량·ml당 가격·노트·"
            "글로우픽 리뷰를 2026.12.26 기준으로 비교.")
    keybox = [
        "<b>공식 정가(대표 용량)</b> — 탬버린즈 카모 50ml 159,000원 · 마르지엘라 바이 더 파이어플레이스 100ml 240,000원 · 조말론 우드 세이지 앤 씨 솔트 100ml 245,000원 · 딥티크 도 손 100ml 282,000원 · 르 라보 상탈 33 50ml 319,000원",
        "<b>ml당</b> — 마르지엘라 2,400원 &lt; 조말론 2,450원 &lt; 딥티크 2,820원 &lt; 탬버린즈 3,180원 &lt; 르 라보 6,380원 (가장 비싼 쪽이 <b>2.7배</b>)",
        "<b>농도</b> — 코롱 1종 · 오 드 뚜왈렛 2종 · 오 드 퍼퓸 1종 · 퍼퓸 1종. 지속력은 농도보다 <b>리뷰에서 더 많이 갈린다</b>",
        "<b>먼저 시향</b> — 탬버린즈 11ml 43,000원 · 조말론 30ml 110,000원 · 마르지엘라 30ml 129,000원 · 르 라보 15ml 140,000원",
    ]
    body = """
<section>
  <h2><span class="h-num">01</span>숫자로 먼저 줄 세우기</h2>
  <p>가격은 2026년 12월 26일 각 브랜드 공식몰과 국내 백화점 정상가 기준이다. 판매처 할인·쿠폰에 따라 실제 결제가는 달라질 수 있어, 정가로만 비교했다. 후기 지표는 글로우픽 평점(2026.12.26 확인)이다.</p>
  <div class="ptable" role="table" aria-label="겨울 데일리 향수 5종 가격 비교">
    <div class="pt-head" role="row"><span>향수</span><span>정가 · 용량</span><span>ml당</span><span>글로우픽</span></div>
    <div class="pt-row" role="row"><span class="pt-name"><b>마르지엘라 바이 더 파이어플레이스</b><small>EDT · 100ml</small></span><span>240,000원</span><span>2,400원</span><span>4.41<small>35건</small></span></div>
    <div class="pt-row" role="row"><span class="pt-name"><b>조말론 우드 세이지 앤 씨 솔트</b><small>코롱 · 100ml</small></span><span>245,000원</span><span>2,450원</span><span>4.28<small>669건</small></span></div>
    <div class="pt-row" role="row"><span class="pt-name"><b>딥티크 도 손</b><small>EDT · 100ml</small></span><span>282,000원</span><span>2,820원</span><span>4.00<small>274건</small></span></div>
    <div class="pt-row" role="row"><span class="pt-name"><b>탬버린즈 퍼퓸 카모</b><small>퍼퓸 · 50ml</small></span><span>159,000원</span><span>3,180원</span><span>4.42<small>38건</small></span></div>
    <div class="pt-row" role="row"><span class="pt-name"><b>르 라보 상탈 33</b><small>EDP · 50ml</small></span><span>319,000원</span><span>6,380원</span><span>4.25<small>162건</small></span></div>
  </div>
  <p>100ml를 기준으로 줄 세우면 <b>마르지엘라 2,400원 → 조말론 2,450원 → 딥티크 2,820원 → 탬버린즈 3,180원 → 르 라보 6,380원</b> 순이다. 가장 비싼 르 라보 상탈 33(50ml)은 가장 싼 마르지엘라(100ml)보다 ml당 <b>2.7배</b>다.</p>
  <dl class="fact-list">
    <div class="fact-row"><dt>최소 용량</dt><dd>탬버린즈 11ml 43,000원(ml당 3,909원) · 르 라보 15ml 140,000원(9,333원) · 조말론 30ml 110,000원(3,667원) · 마르지엘라 30ml 129,000원(4,300원) · 딥티크 50ml 203,000원(4,060원)</dd></div>
    <div class="fact-row"><dt>100ml</dt><dd>마르지엘라 240,000원 · 조말론 245,000원 · 딥티크 282,000원 · 르 라보 462,000원<small>탬버린즈 카모는 공식몰 기준 11ml·50ml로만 판매</small></dd></div>
    <div class="fact-row"><dt>농도</dt><dd>코롱(조말론) · 오 드 뚜왈렛(딥티크·마르지엘라) · 오 드 퍼퓸(르 라보) · 퍼퓸(탬버린즈)</dd></div>
  </dl>
  <div class="callout note">
    <span class="c-label">읽는 법</span>
    <p>ml당 가격이 낮다고 내 향이 되는 건 아니다. 5종은 노트·후기·계절감이 서로 달라서, 표는 “예산 폭”을 정하는 용도로 보고 원하는 향부터 고르면 된다. 지속력은 브랜드가 공개한 수치가 없어 <b>글로우픽 리뷰에서 반복되는 말</b>을 기준으로 적었다.</p>
  </div>
</section>

<section>
  <h2><span class="h-num">02</span>탬버린즈 퍼퓸 카모 50ml — 꿀처럼 진한 카모마일</h2>
  <p class="p-lead"><b>159,000원</b> · 퍼퓸 · 50ml · ml당 3,180원 · 글로우픽 4.42/5 (38건)</p>
  <dl class="notes">
    <div><dt>탑</dt><dd>클라리세이지 · 카모마일</dd></div>
    <div><dt>미들</dt><dd>워터 · 사이프리올</dd></div>
    <div><dt>베이스</dt><dd>앰버 · 머스크 · 블론드우드</dd></div>
  </dl>
  <p>탬버린즈 공식몰 설명은 이렇다. “꿀처럼 진득하고 달콤한 카모마일과 쓸쓸한 클라리세이지의 허브 향이 오묘한 조화를 이루어 중독성 있는 향을 선사합니다.” 여기에 촉촉한 이끼, 블론드 우드, 따뜻한 머스크를 겹쳤다고 적는다.</p>
  <p>이 5종 가운데 가장 가볍게 시작할 수 있는 병이다. <b>50ml 159,000원</b>, <b>11ml 43,000원</b>도 있어서 큰 병 전에 시향 겸 써볼 수 있다. 글로우픽 리뷰 38건의 평점은 4.42/5로 5종 가운데 가장 높다. “가을겨울에 잘 어울린다”, “중성적이고 포근한 머스크”가 반복된다.</p>
  <p>다만 <b>지속력은 리뷰가 갈린다.</b> “저녁까지 향이 남아 있다”, “지속력이 좋다”는 말과 함께 “지속력이 짧다”, “금방 사라진다”는 말도 꾸준히 보인다. 첫 향의 허브·스파이시함을 어떻게 느끼느냐도 호불호를 가른다.</p>
  <div class="callout note">
    <span class="c-label">이런 사람에게</span>
    <p>15만 원대 첫 니치, 사무실에서 무겁지 않으면서 중성적인 우디·머스크를 원하는 사람. 반대로 첫 향의 허브·스파이시함을 싫어하거나, 하루 종일 확실히 남는 지속력을 기대하면 시향부터.</p>
  </div>
  <div class="pbuy"><a href="https://www.tamburins.com/kr/item/S12500111/" target="_blank" rel="noopener noreferrer">탬버린즈 공식몰에서 보기 ↗</a><span>공식 정가 159,000원 · 2026.12.26 확인</span></div>
</section>

<section>
  <h2><span class="h-num">03</span>조말론 우드 세이지 앤 씨 솔트 코롱 100ml — 소금기 머금은 해안 우디</h2>
  <p class="p-lead"><b>245,000원</b> · 코롱 · 100ml · ml당 2,450원 · 글로우픽 4.28/5 (669건)</p>
  <dl class="notes">
    <div><dt>탑</dt><dd>암브레트 시드</dd></div>
    <div><dt>하트</dt><dd>씨 솔트</dd></div>
    <div><dt>베이스</dt><dd>세이지</dd></div>
  </dl>
  <p>“바람 부는 해안을 따라 걸으며 일상을 벗어나보세요.” 조말론 공식몰의 문장이다. 짠 바다 공기와 세이지의 흙 내음이 만나는 <b>담백한 우디 코롱</b>이다. 100ml 245,000원, 30ml 110,000원.</p>
  <p>글로우픽에는 리뷰 <b>669건</b>이 쌓였다. 평점 4.28/5, 재구매 의향 78%, 추천 72%, 우디향수 1위(어워드 7회). “중성적이고 은은하다”, “남녀노소 쓰기 좋다”는 말이 가장 많다.</p>
  <p>아쉬움 키워드 1순위는 <b>지속력</b>이다. “여름에 잘 어울린다”는 평가가 많아 겨울에 단독으로 뿌리면 가볍게 느껴질 수 있다. 리뷰에서는 바디크림과 함께 쓰거나 머플러·니트에 한 번 얹는 레이어링을 권한다. 공식몰은 12월 31일까지 15만 원 이상 구매 시 프레그런스 기프트 2종과 파우치, 23만 원 이상 구매 시 시즌 한정 센트 1.5ml 트리오와 지퍼 파우치를 준다(2026.12.26 확인).</p>
  <div class="callout note">
    <span class="c-label">이런 사람에게</span>
    <p>향수 냄새가 과하게 퍼지는 게 싫은 사무실 출근용, 남녀가 같이 써도 무난한 우디를 원하는 사람. 겨울에 한 병으로 무거운 존재감을 내고 싶다면 다른 향이 맞다.</p>
  </div>
  <div class="pbuy"><a href="https://www.jomalone.co.kr/product/25946/32241/colognes/wood-sage-sea-salt-cologne" target="_blank" rel="noopener noreferrer">조말론 공식몰에서 보기 ↗</a><span>공식 정가 245,000원 · 2026.12.26 확인</span></div>
</section>

<section>
  <h2><span class="h-num">04</span>딥티크 도 손 오 드 뚜왈렛 100ml — 바닷바람에 실린 튜베로즈</h2>
  <p class="p-lead"><b>282,000원</b> · 오 드 뚜왈렛 · 100ml · ml당 2,820원 · 글로우픽 4.00/5 (274건)</p>
  <dl class="notes">
    <div><dt>공식 노트</dt><dd>튜베로즈 · 오렌지 블로썸 · 자스민 · 마린 어코드</dd></div>
    <div><dt>계열</dt><dd>화이트 플로럴</dd></div>
  </dl>
  <p>딥티크는 도 손을 “파도 물보라에 실려 오는 튜베로즈”로 소개한다. 100ml 282,000원, 50ml 203,000원. 탑·미들·베이스 구분 없이 공식 노트 4개를 표기한다.</p>
  <p>글로우픽 274건, 평점 4.00/5. 평가가 극명하게 갈리는 향이다. 좋아하는 쪽은 “고급스러운 비누·티슈 향”, “포근한 화이트 플로럴”이라 하고, 아쉬운 쪽은 “튜베로즈가 느끼하다”, “향이 무겁다”고 적는다. “겨울에 특히 좋다”, “가을·겨울에 자주 뿌린다”는 후기도 많아서 여름 전용으로만 보기는 아깝다.</p>
  <p>지속력은 오 드 뚜왈렛답게 후기가 엇갈린다. “오래 남는다”는 말과 “생각보다 빨리 사라진다”가 함께 보인다. 같은 이름의 오 드 퍼퓸(75ml)은 “더 강하고 오래가는 잔향”으로 소개된다.</p>
  <div class="callout note">
    <span class="c-label">이런 사람에게</span>
    <p>화이트 플로럴과 파우더리한 비누 향을 좋아하는 사람, 겨울에도 꽃 향을 포기하고 싶지 않은 사람. 튜베로즈를 처음 맡는다면 시향 없이 큰 병은 피하자.</p>
  </div>
  <div class="pbuy"><a href="https://us.diptyqueparis.com/en-us/products/eau-de-toilette-do-son-doson100v2" target="_blank" rel="noopener noreferrer">딥티크 도 손 제품 정보 ↗</a><span>정상가 282,000원 · 2026.12.26 확인</span></div>
</section>

<section>
  <h2><span class="h-num">05</span>메종 마르지엘라 바이 더 파이어플레이스 100ml — 장작불 위에 구운 밤</h2>
  <p class="p-lead"><b>240,000원</b> · 오 드 뚜왈렛 · 100ml · ml당 2,400원 · 글로우픽 4.41/5 (35건)</p>
  <dl class="notes">
    <div><dt>탑</dt><dd>핑크 페퍼 에센스 · 오렌지 플라워 앱솔루트 · 클로브 오일</dd></div>
    <div><dt>미들</dt><dd>체스트넛 어코드 · 가이악우드 · 주니퍼</dd></div>
    <div><dt>베이스</dt><dd>바닐라 어코드 · 페루 발삼 · 캐시메란</dd></div>
  </dl>
  <p>메종 마르지엘라 공식몰은 “한겨울 벽난로의 감싸안는 감각”이라 소개한다. 100ml 240,000원, 30ml 129,000원. 5종 가운데 ml당 가격이 가장 낮다.</p>
  <p>글로우픽 리뷰 35건의 평점은 4.41/5. “군밤”, “군고구마”, “모닥불”이라는 표현이 반복된다. 겨울·크리스마스에 잘 어울린다는 말이 많고, “여름에는 뿌리기 어렵다”는 말도 함께 나온다. 지속력은 “괜찮다·오래 간다”와 “짧다”가 갈리지만, 스모키한 첫 향이 시간이 지나며 바닐라·캐시메란의 단 향으로 바뀐다는 후기가 많다.</p>
  <p>호불호는 분명하다. “음식 냄새 같다”, “단 향이 부담스럽다”는 리뷰도 있어 단 향과 훈연을 좋아하지 않으면 시향이 필수다. 밝은 옷에 직접 뿌리면 얼룩질 수 있다는 주의도 후기에 있다.</p>
  <div class="callout note">
    <span class="c-label">이런 사람에게</span>
    <p>한겨울 저녁, 코트와 니트에 어울리는 따뜻한 스모키 향을 찾는 사람. 사무실 데일리로 하루 종일 은은하게 쓰려면 다른 향이 맞다.</p>
  </div>
  <div class="pbuy"><a href="https://www.maisonmargiela.com/ko-kr/replica-by-the-fireplace-eau-de-toilette-%7C-maison-margiela-S33YX0024S11331961.html" target="_blank" rel="noopener noreferrer">메종 마르지엘라 공식몰에서 보기 ↗</a><span>공식 정가 240,000원 · 2026.12.26 확인</span></div>
</section>

<section>
  <h2><span class="h-num">06</span>르 라보 상탈 33 오 드 퍼퓸 50ml — 모닥불과 가죽, 샌달우드</h2>
  <p class="p-lead"><b>319,000원</b> · 오 드 퍼퓸 · 50ml · ml당 6,380원 · 글로우픽 4.25/5 (162건)</p>
  <dl class="notes">
    <div><dt>공식 노트</dt><dd>카다멈 · 아이리스 · 바이올렛 · 암브록스 · 샌달우드 · 시더우드 · 가죽 머스크</dd></div>
    <div><dt>계열</dt><dd>우디 스파이시</dd></div>
  </dl>
  <p>르 라보 공식몰 설명은 “타오르는 모닥불과 스모키하게 날리는 연기, 빛이 사라지고 난 뒤의 센슈얼한 무드”다. 15ml 140,000원, 50ml 319,000원, 100ml 462,000원. 5종 가운데 가장 비싸고, ml당으로는 최저가인 마르지엘라의 2.7배다.</p>
  <p>글로우픽 162건, 평점 4.25/5, 재구매 의향 53%, 스파이시향수 4위. “지속력이 좋아요”, “잔향이 오래가요”가 긍정 키워드 상위에 오른다. 가을·겨울 최애로 꼽는 후기가 많고, “1~2번만 뿌려도 충분하다”는 말도 자주 보인다.</p>
  <p>아쉬움 1순위는 <b>가격</b>, 그다음이 <b>호불호</b>다. “가죽·스모키 향이 강하다”, “주변이 맡기 쉽다”는 평가가 있어서 첫 향보다 1~2시간 뒤의 잔향을 꼭 확인하고 사는 게 좋다. 15ml 미니가 있어 시향 대신 써보기 좋다.</p>
  <div class="callout note">
    <span class="c-label">이런 사람에게</span>
    <p>한 병 제대로, 지속력과 존재감을 우선하는 사람. 플로럴·달콤한 향을 좋아하거나 가벼운 데일리 향을 원하면 이 향은 맞지 않다.</p>
  </div>
  <div class="pbuy"><a href="https://www.lelabofragrances.co.kr/santal-33-987.html" target="_blank" rel="noopener noreferrer">르 라보 공식몰에서 보기 ↗</a><span>공식 정가 319,000원 · 2026.12.26 확인</span></div>
</section>

<section>
  <h2><span class="h-num">07</span>결론 — 오늘의 예산과 상황으로 고르기</h2>
  <dl class="fact-list">
    <div class="fact-row"><dt>첫 니치 · 15만 원</dt><dd>탬버린즈 퍼퓸 카모 50ml — 159,000원</dd></div>
    <div class="fact-row"><dt>한겨울 밤</dt><dd>메종 마르지엘라 바이 더 파이어플레이스 100ml — 240,000원</dd></div>
    <div class="fact-row"><dt>사무실 · 사계절</dt><dd>조말론 우드 세이지 앤 씨 솔트 코롱 100ml — 245,000원</dd></div>
    <div class="fact-row"><dt>화이트 플로럴</dt><dd>딥티크 도 손 오 드 뚜왈렛 100ml — 282,000원</dd></div>
    <div class="fact-row"><dt>한 병 제대로</dt><dd>르 라보 상탈 33 오 드 퍼퓸 50ml — 319,000원</dd></div>
  </dl>
  <div class="callout warn">
    <span class="c-label">사기 전 체크</span>
    <p>① 정가는 2026.12.26 기준이다. 백화점·온라인몰에서 5~30% 할인하는 경우가 있으니 결제 전에 비교하자. ② 시향이 어렵다면 작은 용량(탬버린즈 11ml · 르 라보 15ml · 조말론 30ml · 마르지엘라 30ml)부터. ③ 겨울에는 평소보다 1~2회 적게, 맥박이 뛰는 곳 2~3곳에 15~20cm 거리로. 손목을 비비면 탑노트가 빨리 날아간다.</p>
  </div>
  <p>3만 원대 선물용 핸드크림 비교가 필요하면 <a href="hand-cream-jomalone-loccitane.html">조말론 30ml vs 록시땅 6종 키트</a>를, 컬러 립밤은 <a href="dior-lip-glow.html">디올 립 글로우 리뷰</a>를, 12월 올리브영 순위는 <a href="oliveyoung-ranking-2026-12.html">올영 랭킹 TOP 5</a>를 이어서 보면 된다.</p>
</section>
"""
    sources = [
        '탬버린즈 공식몰 — 퍼퓸 카모 50mL (₩159,000 · 클라리세이지·카모마일 / 워터·사이프리올 / 앰버·머스크·블론드우드) <a href="https://www.tamburins.com/kr/item/S12500111/" target="_blank" rel="noopener noreferrer">tamburins.com</a>',
        '조말론 런던 공식몰 — 우드 세이지 앤 씨 솔트 코롱 (₩245,000 · 탑 암브레트 시드 / 하트 씨 솔트 / 베이스 세이지 · 12월 31일까지 크리스마스 혜택) <a href="https://www.jomalone.co.kr/product/25946/32241/colognes/wood-sage-sea-salt-cologne" target="_blank" rel="noopener noreferrer">jomalone.co.kr</a>',
        '딥티크 공식(US) — Do Son Eau de toilette (튜베로즈 · 오렌지 블로썸 · 자스민 · 마린 어코드) <a href="https://us.diptyqueparis.com/en-us/products/eau-de-toilette-do-son-doson100v2" target="_blank" rel="noopener noreferrer">diptyqueparis.com</a>',
        '메종 마르지엘라 공식몰 — 레플리카 바이 더 파이어플레이스 오 드 뚜왈렛 (₩240,000 · 100ml · 탑 노트 핑크 페퍼·오렌지 플라워·클로브 오일) <a href="https://www.maisonmargiela.com/ko-kr/replica-by-the-fireplace-eau-de-toilette-%7C-maison-margiela-S33YX0024S11331961.html" target="_blank" rel="noopener noreferrer">maisonmargiela.com</a>',
        '르 라보 공식몰 — 상탈 33 오 드 퍼퓸 (카다멈·아이리스·바이올렛·암브록스·샌달우드·시더우드·가죽 머스크) <a href="https://www.lelabofragrances.co.kr/santal-33-987.html" target="_blank" rel="noopener noreferrer">lelabofragrances.co.kr</a>',
        '글로우픽 — 탬버린즈 퍼퓸 [카모] (4.42 · 리뷰 38건 · 159,000원/50ml) <a href="https://www.glowpick.com/products/160455" target="_blank" rel="noopener noreferrer">glowpick.com</a>',
        '글로우픽 — 조말론 우드 세이지 앤 씨 솔트 코롱 (4.28 · 리뷰 669건 · 재구매 의향 78% · 추천 72% · 어워드 7회) <a href="https://www.glowpick.com/products/16805" target="_blank" rel="noopener noreferrer">glowpick.com</a>',
        '글로우픽 — 딥티크 도 손 오 드 뚜왈렛 (4.00 · 리뷰 274건) <a href="https://www.glowpick.com/products/8950" target="_blank" rel="noopener noreferrer">glowpick.com</a>',
        '글로우픽 — 메종 마르지엘라 레플리카 바이 더 파이어플레이스 오 드 뚜왈렛 (4.41 · 리뷰 35건 · 재구매 의향 60%) <a href="https://www.glowpick.com/products/126950" target="_blank" rel="noopener noreferrer">glowpick.com</a>',
        '글로우픽 — 르 라보 상탈 33 오 드 퍼퓸 (4.25 · 리뷰 162건 · 재구매 의향 53% · 스파이시향수 4위) <a href="https://www.glowpick.com/products/17308" target="_blank" rel="noopener noreferrer">glowpick.com</a>',
        '향수픽 — 탬버린즈 퍼퓸 카모 공식몰 가격 11ml 43,000원 · 50ml 159,000원 (2026-12-01 확인) <a href="https://perfume.imch.app/perfume/tamburins-perfume-chamo" target="_blank" rel="noopener noreferrer">perfume.imch.app</a>',
        '신세계백화점몰 — 딥티크 오 드 뚜왈렛 50ml 203,000원 · 100ml 282,000원 <a href="https://m-deptmall.shinsegae.com/brandStore/diptyqueparis/sub.ssg?ctgId=6000276139" target="_blank" rel="noopener noreferrer">m-deptmall.shinsegae.com</a>',
        '신세계백화점몰 — 조말론 우드 세이지 앤 씨 솔트 코롱 30ml 110,000원 · 100ml 245,000원 <a href="https://deptmall.shinsegae.com/brandStore/jomalonelondon/best.ssg" target="_blank" rel="noopener noreferrer">deptmall.shinsegae.com</a>',
        '갤러리아몰 — 메종 마르지엘라 바이 더 파이어플레이스 EDT 30ml 129,000원 · 100ml 240,000원 <a href="https://www.galleria.co.kr/shop/initPlanShopDtl.action?disp_ctg_no=2501112217" target="_blank" rel="noopener noreferrer">galleria.co.kr</a>',
        '노트향 — 르 라보 상탈 33 용량별 가격 15ml 140,000원 · 50ml 319,000원 · 100ml 462,000원 (공식 채널 기준, 2026-08-30) <a href="https://notehyang.com/lelabo/santal-33/" target="_blank" rel="noopener noreferrer">notehyang.com</a>',
        '글라모리 — 메종 마르지엘라 바이 더 파이어플레이스 EDT 노트 정리 (2026-11-13) <a href="https://blog.glamory.co.kr/maison-margiela-by-the-fireplace-edt-guide/" target="_blank" rel="noopener noreferrer">blog.glamory.co.kr</a>',
        '코스모폴리탄 코리아 — 겨울 향수 추천, 코트에 잘 어울리는 우디 향수 6 (2026-12-16) <a href="https://www.cosmopolitan.co.kr/article/1914955" target="_blank" rel="noopener noreferrer">cosmopolitan.co.kr</a>',
    ]
    watch_html = """
  <section class="watch" aria-labelledby="watch-title">
    <h2 id="watch-title">함께 보기 — 겨울 향수, 1분 사용법 (오답노트)</h2>
    <p class="watch-lead">향수 뿌리고 손목을 비비면 탑노트가 빨리 날아갑니다. 15~20cm 거리에서 맥박 부위 2~3곳에 뿌리고 비비지 말고 그대로 말리기, 겨울에는 평소보다 1~2회 적게. <b>향수 올바른 사용법</b>과 EDT·EDP 농도 차이를 1분으로 정리한 영상입니다.</p>
    <div class="watch-links"><a class="watch-link" href="https://www.tiktok.com/@odapnote_kr/video/7723129417169669377" target="_blank" rel="noopener noreferrer">틱톡에서 보기 ↗</a><a class="watch-link" href="https://www.instagram.com/reel/DhXJ7vwPn9J/" target="_blank" rel="noopener noreferrer">인스타그램에서 보기 ↗</a></div>
    <p class="watch-meta">제품 오답노트 (@odapnote_kr) · 향수 올바른 사용법 편 · SILLAGE와 별도로 제작된 외부 1분 영상입니다.</p>
  </section>
"""
    return article_page(
        slug="winter-perfume-5-2026.html",
        title=title,
        meta_title="겨울 데일리 향수 5종 비교: 159,000원 탬버린즈 카모부터 319,000원 상탈 33까지",
        desc=desc,
        crumb=[("향수", ""), ("겨울 데일리 5종", "")],
        chips=[("rose", "겨울 향수"), ("gold", "5종 비교"), ("", "정가 · 노트")],
        lede="겨울에는 같은 양을 뿌려도 향이 완만하게 퍼진다. 한겨울 코트 위에서는 묵직한 우디가 힘을 내고, 사무실처럼 오래 앉아 있는 날에는 가벼운 우디가 맞다. 정가 15만 원대 국내 니치부터 31만 원대 르 라보까지, 지금 공식몰에서 살 수 있는 5종을 숫자와 노트로 맞세웠다.",
        meta_bits=["발행 2026.12.26", "가격 확인 2026.12.26", "읽는 시간 9분", "편집부 작성"],
        cover_img=("winter-perfume-5", "햇살 드는 린넨 테이블 위 무지 향수병 5종 — 겨울 데일리 향수 5종 비교 대표 이미지(개념 이미지)"),
        cover_caption="대표 이미지: SILLAGE 편집부 제작 개념 스틸라이프(AI 생성). 실제 제품 사진이 아닙니다.",
        keybox=keybox, body=body, sources=sources,
        watch_html=watch_html,
        source_date="2026.12.26",
        date_iso="2026-12-26",
    )


# ==========================================================================
# SEO FILES
# ==========================================================================

def build_sitemap():
    urls = [
        ("", "1.0", "2026-12-26"),
        ("articles/dior-lip-glow.html", "0.9", "2026-12-26"),
        ("articles/hand-cream-jomalone-loccitane.html", "0.9", "2026-12-26"),
        ("articles/oliveyoung-ranking-2026-12.html", "0.9", "2026-12-26"),
        ("articles/winter-perfume-5-2026.html", "0.9", "2026-12-26"),
        ("budget/", "0.7", "2026-12-26"),
    ]
    base = SITE_URL.rstrip("/") + "/"
    items = ""
    for path, prio, mod in urls:
        items += (f"  <url>\n    <loc>{base}{path}</loc>\n"
                  f"    <lastmod>{mod}</lastmod>\n    <changefreq>weekly</changefreq>\n"
                  f"    <priority>{prio}</priority>\n  </url>\n")
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            + items + "</urlset>\n")


def build_robots():
    return ("User-agent: *\nAllow: /\n\n"
            f"Sitemap: {SITE_URL.rstrip('/')}/sitemap.xml\n")


def build_favicon():
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">'
            '<rect width="64" height="64" rx="2" fill="#111111"/>'
            '<text x="32" y="45" font-family="Georgia,serif" font-size="38" font-weight="700" '
            'text-anchor="middle" fill="#FFFFFF">S</text></svg>\n')


# ==========================================================================
# MAIN
# ==========================================================================

def main():
    os.makedirs(os.path.join(ROOT, "articles"), exist_ok=True)
    os.makedirs(os.path.join(ROOT, "assets"), exist_ok=True)

    pages = {
        "index.html": build_index(),
        "articles/dior-lip-glow.html": build_dior(),
        "articles/hand-cream-jomalone-loccitane.html": build_handcream(),
        "articles/oliveyoung-ranking-2026-12.html": build_oliveyoung(),
        "articles/winter-perfume-5-2026.html": build_perfume(),
    }
    for rel, content in pages.items():
        with open(os.path.join(ROOT, rel), "w", encoding="utf-8") as f:
            f.write(content)
        print("built", rel, len(content), "chars")

    with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write(build_sitemap())
    with open(os.path.join(ROOT, "robots.txt"), "w", encoding="utf-8") as f:
        f.write(build_robots())
    with open(os.path.join(ROOT, "assets", "favicon.svg"), "w", encoding="utf-8") as f:
        f.write(build_favicon())
    print("built sitemap.xml, robots.txt, assets/favicon.svg")


if __name__ == "__main__":
    main()
