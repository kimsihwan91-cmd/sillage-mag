# SILLAGE (실라주) · 뷰티 & 향수 매거진 — MVP

> 전문 채널 1 · `뷰티 · 향수` 웹 매거진의 프리미엄 모바일 우선 정적 사이트 + 실제 데이터 기반 첫 글 3편
> 공개 배포 완료 (Vercel Hobby ₩0) · 라이브 https://sillage-mag.vercel.app · GitHub `kimsihwan91-cmd/sillage-mag`

## 1. 확정 브랜드
| 항목 | 값 |
|---|---|
| 채널명 | **SILLAGE** (실라주) |
| 서브 | 실라주 · 뷰티 & 향수 매거진 |
| 태그라인 | BEAUTY & SCENT EDITORIAL |
| 이슈 | VOL.01 — DECEMBER 2026 |
| 기준일 | 2026.12.24 |

임시 이름(`SCENT & GLOW` / `뷰티노트`)은 헤더·타이틀·메타·OG·푸터·문서 전체에서 제거하고 `SILLAGE`로 통일했다.

## 2. 폴더 구조
```
work/channel-beauty/
├─ build.py                 # 정적 사이트 빌더 (브랜드명·도메인·콘텐츠 데이터 전부 여기)
├─ assets/
│  ├─ style.css             # 매거진 테마 (라이트/다크 · #FCFAF8/#FFFFFF/#231C1E/#C97A7E/#B8926A)
│  ├─ app.js                # 알약 필터 + 아코디언 그룹 자동 열기/닫기 (의존성 0)
│  ├─ img/                  # 대표 이미지 5종 (AI 생성 개념 스틸라이프 · 1248×832 · jpg+webp)
│  └─ favicon.svg
├─ index.html               # 홈 (생성물)
├─ budget/index.html        # `뷰티 예산 꽉 채우기` 앱 → 라이브 /budget
├─ articles/
│  ├─ dior-lip-glow.html
│  ├─ hand-cream-jomalone-loccitane.html
│  ├─ oliveyoung-ranking-2026-12.html
│  └─ winter-perfume-5-2026.html
├─ sitemap.xml · robots.txt  # 생성물
├─ test_e2e.py              # Playwright E2E (390×844 · light/dark · 오프라인)
├─ _shots/                  # 검수용 스크린샷 (섹션별 · 다크 · 데스크톱)
└─ README.md
```
공개 산출물 스크린샷: `downloads/channel-beauty-home.png`, `downloads/channel-beauty-article.png`

## 3. 빌드 · 채널명/도메인 교체 (1분)
```bash
cd work/channel-beauty
python3 build.py          # index.html + articles/* + sitemap.xml + robots.txt 재생성
python3 test_e2e.py       # E2E 236개 체크
```
`build.py` 상단 `SITE CONFIG`만 고치면 전체에 반영된다.
- `SITE_NAME = "SILLAGE"`, `SITE_NAME_KO = "실라주"`, `SITE_SUB = "실라주 · 뷰티 & 향수 매거진"`
- `SITE_URL = "https://sillage-mag.vercel.app"` ← **배포 도메인 확정 시 이 한 줄만 교체** (canonical · og:url · sitemap · robots에 반영)
- 글 3편 본문·브랜드관·큐레이션 데이터도 `build.py` 안의 `BRANDS` / `CURATION` / `STORIES` / `build_*()`에 모여 있다.

## 4. 사이트 구성 (모바일 우선 390px)
- **마스트헤드**: VOL.01 · SILLAGE 워드마크 · 서브 · 앵커 내비(이번 호 / 브랜드 인덱스 / 큐레이션 / 예산 앱 / 대가성 안내)
- **커버**: 창간호 헤드라인 + 인라인 SVG 일러스트(향수병·잔향 곡선, 테마 연동)
- **이번 호의 세 가지 이야기**: 대표 1 + 2 카드, **알약 필터** 6종
  `전체 / 스테디셀러 / 신제품 / ✨ 요즘 뜨는 루키 / 💎 가성비 숨은 보석 / 🏆 올영 랭킹`
  → 기사 카드 + 브랜드·큐레이션 품목을 한 번에 필터링, 빈 섹션 자동 숨김, 아코디언 자동 열림/닫힘
- **브랜드 인덱스 (아코디언)**: 대기업·명품 브랜드관 6곳 — `DIOR`(스테디셀러) · `YSL`(신제품) · `JO MALONE`(스테디셀러) · `L'OCCITANE`(스테디셀러) · `TAMBURINS`(스테디셀러) · `NONFICTION`(스테디셀러)
  각 브랜드: 태그 · 확인된 대표 품목 가격 · 출처/확인일 · 이번 호 글 링크 또는 "다음 호 예정"
- **중소·인디 큐레이션관 (아코디언 3그룹)**: ✨ 요즘 뜨는 루키(Rising Pick 4) · 💎 가성비 숨은 보석(Smart Pick 4) · 🏆 올영 실시간 랭킹(Rank Pick TOP 5) — 전부 2026.12.24 오전 올리브영 공식몰 판매랭킹 실가격
- **연결 슬롯**: `뷰티 예산 꽉 채우기` 앱 슬롯(준비 중) + `올리브영 / 지그재그 / 쿠팡` 제휴 링크 슬롯(등록 대기, `data-affiliate-provider`, `data-affiliate-status="pending"`)
- **푸터**: 공정거래위원회 대가성 안내(현재 링크 미연결 상태·활성화 시 표기 원칙), 가격 기준일·리뷰 인용 고지, `© 2026 SILLAGE (실라주) · oors`

### 기사 페이지 공통
- 브레드크럼 + 뒤로가기 → 홈, 카테고리 칩, 세리프 H1, 리드, 메타(발행/가격 확인/읽는 시간/편집부 작성)
- 인라인 SVG 커버 + 캡션(제품 사진이 아닌 개념 일러스트임을 명시)
- `한눈에 보기` 키박스 → 번호 매긴 섹션 → 콜아웃(확인한 사실/주의) → 추천·비추천 카드 → `확인한 출처` → 이번 호 다른 글 2장
- SEO: 고유 title/description, canonical, OG/Twitter, JSON-LD(`Article`), 모바일 테마컬러 light/dark

## 5. 첫 글 3편 — 실제 데이터 (가짜 후기·가짜 수치 0, 2026-12-24 확인)
| # | 글 | 핵심 확인 데이터 |
|---|---|---|
| 1 | 디올 립 글로우 50,000원, ‘선물 실패 0%’인 이유 & 주의할 점 2가지 | 디올 공식몰 ₩50,000·3.2g·17쉐이드·48시간 수분(31명 기기 테스트) / 글로우픽 4.39·리뷰 825건·재구매 의향 75%·컬러립밤 5위 / 스마트스토어 판매처 025 후기 6,151건 평균 4.84·낮은 평점 20건 중 선물포장 누락 9건(딜노트 2026-11-15) / g당 15,625원 / **‘선물 실패 0%’는 디올 공식 통계가 아니라 편집부 표현이라고 본문에 명시** |
| 2 | 3만 원대 명품 핸드크림 비교: 조말론 30ml vs 록시땅 6종 키트 | 조말론 공식몰 30ml ₩34,000(ml당 1,133원, 최대 8시간 보습 표기) / 록시땅 [카카오단독] 홀리데이 미니 6종 키트 정가 34,000 → 29,920원(12%↓, 10ml×6=60ml, ml당 499원, 배송비 무료) / 가격 이력 45회 29,920~34,000원(바라두르) / 30ml×6 해피 핸즈 키트 75,000원(W컨셉) / 30ml 단품 17,000원(롯데ON) |
| 3 | 2026년 12월 올리브영 랭킹 TOP 5: 1만~3만 원대 진짜 팔리는 것만 | 공식몰 판매랭킹(전체) 2026-12-24 오전: 5위 에스트라 아토베리어365 크림 80ml 기획 33,000→25,300원 · 6위 하아르 닥터란 샴푸 500+300ml 32,000→27,900원 · 9위 아비브 어성초 세라 카밍 드롭 50ml 더블기획 48,000→26,820원 · 10위 메디큐브 제로 모공 패드 170매 33,000→26,900원 · 11위 메디힐 더마 토너패드 100+100매 39,900→28,500원 / 제외: 1위 알디콤·7위 정관장(건강식품), 2·3위(3만 원 초과), 4위 메디힐 마스크팩 9,950원(1만 원 미만) |

각 글 하단 `확인한 출처`에 공식몰·글로우픽·딜노트·카카오 선물하기·바라두르·W컨셉·롯데ON·올리브영 공식몰·아지자기한·화장품 BM·더마릭·뷰틱스랩 링크를 원문 URL로 걸어 두었다.

## 6. 디자인 토큰
| 역할 | 라이트 | 다크 |
|---|---|---|
| 배경 | `#FCFAF8` 밀크 화이트 | `#151112` |
| 카드 | `#FFFFFF` | `#211B1D` |
| 잉크 | `#231C1E` 에스프레소 차콜 | `#F6F0EA` |
| 로즈 | `#C97A7E` 뮤티드 로즈 | `#E39AA0` |
| 샴페인 | `#B8926A` | `#D4B088` |

- 세리프(AppleMyungjo/Noto Serif KR) 디스플레이 + Pretendard 본문, 넉넉한 여백, 24~28px 라운드 카드
- 인라인 SVG 9종(커버·기사 3·미니 3)은 CSS 변수로 라이트/다크 자동 전환, 외부 이미지·웹폰트 요청 0
- `prefers-color-scheme` 라이트/다크, `prefers-reduced-motion` 대응, 키보드 포커스 링

## 7. 검증 결과 (2026-12-24)
- `test_e2e.py`: **236 / 236 PASS**
  - 홈 + 기사 3편 × 라이트/다크: HTTP 200, title/description/canonical/OG, h1 1개, 테마 토큰, 내부 링크 전부 존재, 콘솔·페이지 에러 0, 외부 요청 0, **가로 오버플로 0px**
  - 홈 인터랙션: 아코디언 6곳 펼침 내용(가격 포함), 필터 6종 전환·카운트(전체 17 / 스테디셀러 2 / 신제품 1 / 루키 5 / 가성비 5 / 올영 랭킹 6), 빈 섹션 숨김, 아코디언 자동 열림
  - 기사별: 한눈에 보기 4항목, 출처 5+, 다른 글 2카드, 커버 SVG 렌더, JSON-LD Article, 뒤로가기 동작
  - sitemap.xml(URL 4 ↔ 실제 파일 일치), robots.txt, favicon
- 추가 뷰포트 360 / 430 / 768 × 라이트/다크 × 4페이지 = 24/24 오버플로 0 (아코디언 전부 펼친 상태)
- 산출 스크린샷 눈검수 완료: 홈·기사 풀페이지, 커버, 브랜드관, 큐레이션, 슬롯/푸터, 다크 모드, 데스크톱

## 8. 배포 상태 (2026-12-24)
- **공개 배포 완료** — https://sillage-mag.vercel.app (Vercel Hobby ₩0, 배포 `dpl_E3tTBPgC7tuUzHWrRzVhyP13Tjq7`)
- **`뷰티 예산 꽉 채우기` 앱 연결 완료** — 홈 `#budget-app` 슬롯 → `/budget` (`budget/index.html`, `work/beauty-budget-mvp/index.html` 최종본)
- GitHub 소스: https://github.com/kimsihwan91-cmd/sillage-mag

### 남은 것
1. **제휴 링크 등록** — 올리브영·지그재그·쿠팡 파트너스 승인/ID를 받으면 `.aff-slot`을 `<a>`로 교체하고 각 카드 하단에 공정위 대가성 문구를 활성화. (현재 슬롯은 `등록 대기` 표기, 외부로 나가는 제휴 링크 없음)
3. **OG 이미지** — ✅ 2026-12-26 해결: 5개 페이지 모두 `og:image` 1248×832 JPG + `twitter:card=summary_large_image` 설정(§10).
4. **도메인·사업자 정보** — 도메인/사업자등록번호·통신판매업 신고 등 공개용 정보는 확정 후 푸터에 추가.
5. **다음 호 콘텐츠** — YSL·탬버린즈·논픽션 상세 리뷰, 2027년 1월 첫 주 올리브영 랭킹 갱신(랭킹은 시간 단위로 변동).

## 9. 나투(NATU) v2 — 마지막 1m 개선 (2026-12-26 · Muse T05 반영)

Muse T05 크로스 검수 지적: *"예쁘고 빠름, 근데 상품 사진 없고 구매가 올리브영 검색결과로 던져져 결정이 원점."*

### 바뀐 것 (`budget/index.html`)
1. **직링크 28/28 — 검색결과 링크 0** — 기존 검색 링크(`getSearchMain.do?query=`, 11개)를 전부 실제 상품 상세로 교체. 올리브영 19개 `getGoodsDetail.do?goodsNo=A…` · 카카오 선물하기 8개 `gift.kakao.com/product/…` · 탬버린즈 공식 1개 `tamburins.com/kr/item/S12001167/`. (2026-12-26 올리브영 상품 페이지 스니펫·가격 이력으로 goodsNo 대조 확인 — 2026-12-24 기준가와 일치하는 상품으로 매칭)
2. **상품 유형·용량 시각화** — 유형별 일러스트 10종(퍼퓸·에그퍼퓸·립·튜브·드로퍼·자·시트마스크·컴팩트·속눈썹·박스) + 유형 칩(예: `진정 세럼`) + 용량 배지(예: `80ml`, `11매`). 외부 이미지 0(`<img>` 0 · 외부 요청 0) — 판매처 사진 저작권·핫링크 깨짐 없이 한눈에 상품 인식. 푸터·추천 하단에 "상품 사진은 판매처 저작권 보호 대상이라 싣지 않고 일러스트 카드로 표시" 고지.
3. **비교 요약(모든 카드)** — 4강 VS 카드·취향 추천 카드·결과 메인 픽 카드 전부에 `정가(취소선) · 용량 · ml/g/매당 단가` + `추천 이유` 한 줄 + **`공식몰·상세 보기 ↗`** 직링크 버튼(`target=_blank rel=noopener`). 4강 카드는 링크를 눌러도 선택되지 않게 클릭 핸들러 분리 + Enter/Space 키보드 선택 지원.
4. **정직 표기** — 가격은 2026.12.24 기준가 유지, 직링크는 2026.12.26 확인 명시. 용량 미표기 2개(논픽션 미니 세트·코링코 속눈썹 1팩)는 단가 생략. 정가(`was`)는 올리브영 페이지 표시 정가로 보강(라로슈포제 41,000 · 프레시안 23,000 · 토리든 마스크 30,000 · 헤라 글로스 40,000).

### 직링크 검증표 (28/28)
| id | 상품 | 판매처 | 직링크 | 용량 | 단가(2026-12-24 기준가) |
|---|---|---|---|---|---|
| loc | 록시땅 홀리데이 미니 핸드 크림 6종 키트 | 카카오 선물하기 | gift.kakao.com/product/14155148 | 10ml×6 (60ml) | 499원/ml |
| lrp | 라로슈포제 시카플라스트 밤 B5+ 100ml 어워즈 기획 | 올리브영 | goodsNo=A000001004805 | 100ml | 293원/ml |
| fresh | 프레시안 에그라이크 크림 블러쉬 어워즈 한정기획 | 올리브영 | goodsNo=A000001005101 | 6.5g (일부 5g) | 3,031원/g |
| one | 원씽 병풀 수분 세럼 80ml | 올리브영 | goodsNo=A000000162783 | 80ml | 186원/ml |
| dior | 디올 어딕트 립 글로우 3.2g (각인) | 카카오 선물하기 | gift.kakao.com/product/2259144 | 3.2g | 15,625원/g |
| ysl | 입생로랑 캔디글로우 립밤 | 카카오 선물하기 | gift.kakao.com/product/9623909 | 3.1g | 15,806원/g |
| hera | 헤라 NEW 누드 립밤 | 카카오 선물하기 | gift.kakao.com/product/13873329 | 3.5g | 10,286원/g |
| jm | 조말론 런던 핸드 크림 30ml (선물포장) | 카카오 선물하기 | gift.kakao.com/product/9245998 | 30ml | 1,020원/ml |
| prada | 프라다 뷰티 립 밤 3.8g (각인/선물포장) | 카카오 선물하기 | gift.kakao.com/product/10163868 | 3.8g | 15,789원/g |
| tambu | 탬버린즈 에그 퍼퓸 14ml | 탬버린즈 공식 | tamburins.com/kr/item/S12001167/ | 14ml | 3,429원/ml |
| nonfic | 논픽션 바디로션 & 핸드크림 미니 세트 (3종 택1) | 카카오 선물하기 | gift.kakao.com/product/7105045 | 미니 세트 (용량 미표기) | — |
| obge | 오브제 퍼퓸 4종 50ml | 올리브영 | goodsNo=A000000263781 | 50ml | 738원/ml |
| nfhand | 논픽션 핸드크림 50ml (홀리데이 6종 택1) | 카카오 선물하기 | gift.kakao.com/product/2089506 | 50ml | 520원/ml |
| p912 | 912 니치향수 오드퍼퓸 40ml (8종 택1) | 올리브영 | goodsNo=A000000267687 | 40ml | 390원/ml |
| etlier | 에틀리에 오 드 퍼퓸 바닐라앤라벤더 30ml | 올리브영 | goodsNo=A000000248076 | 30ml | 563원/ml |
| prime | 프리메이 진정한 수분 세럼 50ml (+크림 30ml) | 올리브영 | goodsNo=A000000251844 | 50ml (+크림 30ml) | 196원/ml |
| mediheal | 메디힐 에센셜 마스크팩 10+1매 (7종 골라담기) | 올리브영 | goodsNo=A000000223414 | 24ml×11매 (10+1) | 905원/매 |
| toriden_m | 토리든 다이브인 마스크 10매 어워즈 기획 | 올리브영 | goodsNo=A000001005441 | 24ml×12매 (10+1+1) | 1,217원/매 |
| esnature | 에스네이처 아쿠아 스쿠알란 수분크림 60ml 더블기획 | 올리브영 | goodsNo=A000001003698 | 130ml (60ml×2+20ml) | 165원/ml |
| abib | 아비브 어성초 테카 캡슐 세럼 50ml 더블기획 | 올리브영 | goodsNo=A000001002035 | 100ml (50ml×2) | 268원/ml |
| anua | 아누아 TXA 나이아신 흔적 세럼 30ml 더블기획 | 올리브영 | goodsNo=A000000226201 | 60ml (30ml×2) | 448원/ml |
| toriden_s | 토리든 다이브인 저분자 히알루론산 세럼 50ml 한정기획 | 올리브영 | goodsNo=A000001005333 | 150ml (50ml+리필 50ml×2) | 230원/ml |
| gudal | 구달 청귤 비타C 잡티케어 세럼 알파 50ml 기획 | 올리브영 | goodsNo=A000001005459 | 150ml (50ml×3) | 246원/ml |
| amuse | 어뮤즈 듀 세럼 리퀴드 블러쉬 (9종 택1) | 올리브영 | goodsNo=A000000263020 | 7ml | 2,186원/ml |
| romand | 롬앤 글래스팅 멜팅 밤 | 올리브영 | goodsNo=A000000175795 | 3.5g | 2,829원/g |
| hera_gloss | 헤라 센슈얼 누드 글로스 17 Colors | 올리브영 | goodsNo=A000000177984 | 5g | 6,460원/g |
| koringko | 코링코 톡톡하라 노글루 속눈썹 20종 택1 | 올리브영 | goodsNo=A000000213569 | 1팩 (20종 택1) | — |
| bringgreen | 브링그린 대나무 히알루 립 에센스 2입 기획 (보습+컬러) | 올리브영 | goodsNo=A000000247982 | 11g×2 (22g) | 291원/g |

- 올리브영 직링크는 봇 차단(Cloudflare 403) 때문에 curl로 직접 열리지 않지만, 2026-12-26 검색 스니펫에 노출된 올리브영 상품 페이지(제목·goodsNo·가격·용량·10ml당 표시가)로 대조 확인. 카카오 선물 product URL·탬버린즈 공식 URL은 HTTP 200 + og:title/상품명 직접 확인.
- 검증: `python3 test_budget_e2e.py` → **205/205 PASS** (직링크 28/28 · 판매처 분포 19/8/1 · 용량·단가 26/28 · 비교 요약 전 카드 · 390px 넘침 0 · pageerror 0 · 외부 요청 0 · 다크 대비 통과).

## 10. 대표 이미지 5종 제작·적용 (2026-12-26)

시환 지시 "다른거도 이미지 넣을수있는건 다 넣어" → 홈 + 대표 글 4편에 에디토리얼 대표 이미지 5종을 생성·적용.

| 파일 (`assets/img/`) | 사용처 | 내용 |
|---|---|---|
| `home-hero.jpg/.webp` | 홈 히어로(`.cover-hero`) · 홈 `og:image` | 아이보리 배경 위 유리 향수병·드롭퍼·세라믹 접시 (프렌치 뷰티 에디토리얼) |
| `winter-perfume-5.jpg/.webp` | 겨울 향수 5종 글 · 홈 카드 4 | 햇살 드는 린넨 테이블 위 무지 향수병 5종 (앰버 빛·우드) |
| `dior-lip-glow.jpg/.webp` | 디올 립 글로우 글 · 홈 카드 1(특집) | 화이트 대리석 위 로즈 립밤 + 선 스워치 매크로 |
| `hand-cream.jpg/.webp` | 조말론 vs 록시땅 글 · 홈 카드 2 | 무지 화이트·크림 튜브 핸드크림 + 자연광 그림자 |
| `oliveyoung-ranking.jpg/.webp` | 12월 올리브영 랭킹 글 · 홈 카드 3 | 세럼·토너·크림·펌프 정렬 플랫레이 |

- 스펙: 1248×832(3:2) · JPG q84 progressive(63~142KB) + WebP q80(18~71KB) · `<picture>` WebP 우선/JPG 폴백 · `width`/`height` · `aspect-ratio:3/2` + `object-fit:cover` · 히어로·글 커버 `loading="eager" fetchpriority="high"`, 카드 썸네일 `loading="lazy"`.
- 저작권: AI 생성(images CLI) 개념 스틸라이프 · 로고·브랜드 텍스트 0 · 각 글 캡션에 "개념 스틸라이프(AI 생성). 실제 제품 사진이 아닙니다." 명시.
- OG: 5개 페이지 `og:image`(절대 URL `https://sillage-mag.vercel.app/assets/img/*.jpg`) + `og:image:width/height/alt` + `twitter:card=summary_large_image` + `twitter:image` + Article JSON-LD `image`.
- SEO 수정: `sitemap.xml` `/budget/index.html` → **`/budget/`** 통일, 전 URL `lastmod 2026-12-26`, `budget/index.html`에 `<link rel="canonical" href="https://sillage-mag.vercel.app/budget/">` 추가. 홈의 `/budget` 내부 링크도 `budget/`로 통일.
- 검증(2026-12-26): `test_e2e.py` **312/312 PASS** · `test_budget_e2e.py` **205/205 PASS** · `work/sillage_img_verify_1226.py`(390px 모바일 + 1280px 데스크톱 × 5페이지) **130/130 PASS** — pageerror 0 · 콘솔 에러 0 · 가로 넘침 0px · 이미지 전부 `naturalWidth>0` · 깨진 내부 링크 0 · og:image 파일 존재.
- 산출 스크린샷: `downloads/sillage-img-1226-home.png`, `downloads/sillage-img-1226-perfume.png` (390px 풀페이지)
- 참고: `test_e2e.py`의 아코디언 전부 펼친 홈 풀페이지 스크린샷은 페이지 높이가 8,201px(DSF2 = 16,402px > Chromium 16,384 한도)이라 `scale='css'`로 촬영하도록 수정.
