# 보도 페이지 만들기
# 사용: python3 tools/build_press.py
#   press/press-data.json → press/index.html (목록), press/<글주소>/index.html (기사마다 상세), press/press.css
# 기사를 더하거나 고칠 때는 press-data.json만 고치고 이 스크립트를 다시 돌린다.
import hashlib, html, json, os, re, shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PRESS = os.path.join(ROOT, "press")
DATA = os.environ.get("PRESS_DATA") or os.path.join(PRESS, "press-data.json")  # 시험용으로 다른 파일을 줄 수 있음
SITE = "https://highconceptpictures.co.kr"
FORM = "https://docs.google.com/forms/d/e/1FAIpQLSdHlw72tSIOhrxBj22HjPMzvwzlWi1sMqtTPsggptynfUnPhw/viewform?usp=send_form"
PER_PAGE = 15

# 분류 탭: press-data.json의 cat 값 → 탭 이름. 중요한 순서대로.
CATS = [("공정사회", "공정사회"), ("섬", "섬. 사라진 사람들"), ("여타짜", "여타짜"), ("하이컨셉픽쳐스", "하이컨셉픽쳐스"),
        ("프로듀서 작품", "프로듀서 작품"), ("금연 캠페인 영화", "금연 캠페인 영화"), ("영화제·교육 활동", "영화제·교육 활동"),
        ("그 밖의 기사", "그 밖의 기사")]
OTHER = "그 밖의 기사"


def e(s):
    return html.escape(str(s or ""), quote=True)


def slug(it):
    h = hashlib.md5((it.get("url") or it.get("title", "")).encode("utf-8")).hexdigest()[:6]
    return "%s-%s" % (it.get("date") or "0000-00-00", h)


def nw(t):
    # 화면용: <작품명>·《작품명》이 줄 끝에서 갈라지지 않게 묶기 (글자는 그대로)
    return re.sub(r'(&lt;[^&<>]{1,24}&gt;|《[^《》]{1,24}》|「[^「」]{1,24}」|[가-힣A-Za-z0-9]{1,8}(?:·[가-힣A-Za-z0-9]{1,8}){1,4})',
                  r'<span class="nw">\1</span>', e(t))


def dot(d):
    return d.replace("-", ".") if d else ""


items = json.load(open(DATA, encoding="utf-8"))
items.sort(key=lambda x: (x.get("date") or "0000", x.get("title", "")), reverse=True)
for i, it in enumerate(items):
    it["_slug"] = slug(it)
    it["_no"] = len(items) - i
total = len(items)

# ---------------------------------------------------------------- 스타일
CSS = """/* 보도 페이지 공통 (tools/build_press.py가 만듦, 손으로 고치지 말 것) */
:root { --ink: #141414; --ink2: #3a3a3a; --mute: #6e6e6e; --soft: #9b9b9b; --line: #e6e6e6; --line2: #d4d4d4; --gold: #c5a059; --gold-t: #8a6a2f; }
body { background: #fff; color: var(--ink); word-break: keep-all; overflow-wrap: break-word; }
body, .font-sans, button, input { font-family: "Pretendard Variable", Pretendard, -apple-system, BlinkMacSystemFont, "Apple SD Gothic Neo", "Malgun Gothic", sans-serif; }
.sr-only { position: absolute; width: 1px; height: 1px; padding: 0; margin: -1px; overflow: hidden; clip: rect(0,0,0,0); white-space: nowrap; border: 0; }
#navbar { top: 0; left: 0; }
.nav-scrolled { background-color: rgba(17,17,17,.96); backdrop-filter: blur(10px); border-bottom: 1px solid rgba(255,255,255,.06); }
.hover-underline { position: relative; }
.hover-underline::after { content: ""; position: absolute; width: 0; height: 1px; bottom: -4px; left: 0; background: var(--gold); transition: width .3s ease; }
.hover-underline:hover::after, .hover-underline[aria-current]::after { width: 100%; }
.hover-underline[aria-current] { color: #fff; }
#mobile-menu a[aria-current] { color: #e9d5a8; }
:focus-visible { outline: 2px solid var(--gold); outline-offset: 2px; }

/* 맨 위 사진 띠 */
.pr-banner { position: relative; margin-top: 72px; height: 320px; display: flex; align-items: center; justify-content: center; text-align: center;
  background: #2a2a2a url(/press/press-banner.jpg) center 6% / cover no-repeat; }
.pr-banner::before { content: ""; position: absolute; inset: 0; background: rgba(12,12,12,.34); }
.pr-banner-t { position: relative; font-weight: 700; font-size: 44px; line-height: 1.2; color: #fff; letter-spacing: -.02em; text-shadow: 0 2px 20px rgba(0,0,0,.35); }
.pr-banner.is-small { height: 220px; }
.pr-banner.is-small .pr-banner-t { font-size: 34px; }

.pr-wrap { max-width: 1200px; margin: 0 auto; padding: 0 48px; }

/* 목록 */
.pr-list-main { padding-top: 72px; padding-bottom: 150px; }
.pr-tabs { display: flex; flex-wrap: wrap; justify-content: center; gap: 8px; }
.pr-tab { font-size: 15px; font-weight: 500; color: #555; padding: 11px 18px; border: 1px solid var(--line2); border-radius: 999px; background: #fff;
  white-space: nowrap; letter-spacing: -.01em; transition: color .2s, border-color .2s, background .2s; }
.pr-tab:hover { color: var(--ink); border-color: var(--ink); }
.pr-tab.is-on { background: var(--ink); border-color: var(--ink); color: #fff; font-weight: 600; }
.pr-tools { display: flex; align-items: center; justify-content: space-between; gap: 24px; margin-top: 64px; margin-bottom: 16px; }
.pr-count { font-size: 15px; color: var(--mute); }
.pr-count b { font-weight: 700; color: var(--ink); margin: 0 1px 0 3px; font-variant-numeric: tabular-nums; }
.pr-search { display: flex; }
.pr-search input { width: 280px; height: 46px; padding: 0 16px; font-size: 15px; color: var(--ink); background: #fff;
  border: 1px solid var(--line2); border-right: 0; border-radius: 0; outline: none; transition: border-color .2s; -webkit-appearance: none; }
.pr-search input::placeholder { color: var(--soft); }
.pr-search input:focus { border-color: var(--ink); }
.pr-search button { height: 46px; padding: 0 24px; font-size: 15px; font-weight: 600; color: #fff; background: var(--ink); transition: background .2s; }
.pr-search button:hover { background: #333; }

.pr-table { width: 100%; border-collapse: collapse; table-layout: fixed; border-top: 2px solid var(--ink); }
.pr-table th { height: 58px; font-size: 15px; font-weight: 600; color: var(--ink); border-bottom: 1px solid var(--line2); }
.pr-table td { height: 80px; border-bottom: 1px solid var(--line); font-size: 15px; color: var(--mute); text-align: center; font-variant-numeric: tabular-nums; }
.pr-c-src { width: 170px; }
.pr-c-date { width: 140px; }
.pr-table th.pr-c-title { text-align: left; padding-left: 8px; }
.pr-table td.pr-c-title { text-align: left; padding: 20px 36px 20px 8px; }
.pr-c-title a { font-size: 17px; font-weight: 500; line-height: 1.55; color: var(--ink); letter-spacing: -.015em; transition: color .2s;
  display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }
.pr-c-title a::after { content: ""; position: absolute; inset: 0; }
.pr-r { position: relative; transition: background .2s; }
.pr-r:hover { background: #fafaf8; }
.pr-r:hover .pr-c-title a { color: var(--gold-t); }
td.pr-c-src { color: var(--ink2); }
.pr-r-m { display: none; }
.pr-empty { padding: 100px 0; text-align: center; font-size: 16px; color: var(--mute); border-bottom: 1px solid var(--line); }
.pr-pager { display: flex; justify-content: center; align-items: center; gap: 4px; margin-top: 60px; }
.pr-pager:empty { display: none; }
.pr-pager button { min-width: 40px; height: 40px; padding: 0 6px; font-size: 15px; color: var(--mute); border-radius: 999px; font-variant-numeric: tabular-nums; transition: color .2s, background .2s; }
.pr-pager button:hover:not(:disabled) { color: var(--ink); background: #f3f3f1; }
.pr-pager button[aria-current] { color: #fff; background: var(--ink); font-weight: 600; }
.pr-pager .pr-pg-e { font-size: 18px; color: var(--ink2); }
.pr-pager button:disabled { color: #cfcfcf; cursor: default; }

/* 상세 */
.pr-view { max-width: 976px; padding-top: 88px; padding-bottom: 150px; }
.nw { white-space: nowrap; }
.pr-v-head { padding-bottom: 36px; border-bottom: 1px solid var(--line2); }
.pr-v-title { font-weight: 700; font-size: 34px; line-height: 1.45; color: var(--ink); letter-spacing: -.03em; text-wrap: pretty; max-width: 32em; }
.pr-v-meta { display: flex; flex-wrap: wrap; gap: 6px 0; margin-top: 20px; font-size: 15px; color: var(--mute); font-variant-numeric: tabular-nums; }
.pr-v-meta > * + * { margin-left: 14px; padding-left: 14px; border-left: 1px solid var(--line2); }
.pr-v-meta .is-outlet { color: var(--ink); font-weight: 600; }
.pr-v-body { padding: 52px 0 64px; }
.pr-v-body .pr-p { font-size: 17px; line-height: 1.9; color: var(--ink2); letter-spacing: -.01em; }
.pr-v-body .pr-p + .pr-p { margin-top: 1.15em; }
.pr-v-body .pr-q { margin-top: 2.2em; font-size: 17px; line-height: 1.75; font-weight: 700; color: var(--ink); letter-spacing: -.015em; }
.pr-v-body .pr-q + .pr-p { margin-top: .7em; }
.pr-v-body .pr-p:first-child, .pr-v-body .pr-q:first-child { margin-top: 0; }
.pr-v-sub { margin-top: 12px; font-size: 18px; font-weight: 500; line-height: 1.6; color: var(--ink2); letter-spacing: -.015em; }
.pr-box { margin: 2em 0; padding: 22px 26px; background: #f6f6f4; border-left: 3px solid var(--gold); }
.pr-box p { font-size: 16px; font-weight: 600; line-height: 1.75; color: var(--ink); letter-spacing: -.015em; }
.pr-v-body .pr-box:first-child { margin-top: 0; }
.pr-src { margin-top: 52px; padding-top: 28px; border-top: 1px solid var(--line); }
.pr-origin { display: inline-flex; align-items: center; gap: 8px; height: 48px; padding: 0 22px; font-size: 15px; font-weight: 600; color: var(--ink);
  border: 1px solid var(--ink); transition: background .2s, color .2s; }
.pr-origin svg { transition: transform .2s; }
.pr-origin:hover { background: var(--ink); color: #fff; }
.pr-origin:hover svg { transform: translate(2px,-2px); }
.pr-origin.is-gone { display: block; height: auto; padding: 0; border: 0; font-weight: 400; color: var(--mute); }
.pr-v-note { margin-top: 18px; font-size: 13.5px; line-height: 1.8; color: var(--soft); }
.pr-adjs { border-top: 1px solid var(--ink); }
.pr-adj { display: flex; align-items: center; min-height: 80px; border-bottom: 1px solid var(--line); position: relative; transition: background .2s; }
.pr-adj-k { flex: 0 0 132px; display: flex; align-items: center; gap: 14px; padding-left: 24px; font-size: 15px; font-weight: 600; color: var(--ink); }
.pr-adj-k::before { content: ""; width: 8px; height: 8px; border-left: 1.5px solid var(--ink); border-top: 1.5px solid var(--ink); transform: translateY(2px) rotate(45deg); }
.pr-adj.is-next .pr-adj-k::before { transform: translateY(-3px) rotate(225deg); }
.pr-adj a { flex: 1; min-width: 0; padding: 20px 24px 20px 0; font-size: 16px; line-height: 1.6; color: var(--ink2); letter-spacing: -.01em;
  white-space: nowrap; overflow: hidden; text-overflow: ellipsis; transition: color .2s; }
.pr-adj a::after { content: ""; position: absolute; inset: 0; }
.pr-adj:hover { background: #fafaf8; }
.pr-adj:hover a { color: var(--gold-t); }
.pr-adj-d { flex: 0 0 auto; padding-right: 24px; font-size: 15px; color: var(--soft); font-variant-numeric: tabular-nums; }
.pr-adj-none { flex: 1; font-size: 15px; color: var(--soft); }
.pr-back { margin-top: 72px; text-align: center; }
.pr-back a { display: inline-flex; align-items: center; justify-content: center; gap: 10px; min-width: 210px; height: 58px; padding: 0 32px;
  font-size: 16px; font-weight: 600; color: #fff; background: var(--ink); border-radius: 999px; transition: background .2s; }
.pr-back a::before { content: ""; width: 14px; height: 10px; border-top: 1.5px solid currentColor; border-bottom: 1.5px solid currentColor;
  background: linear-gradient(currentColor, currentColor) center / 100% 1.5px no-repeat; }
.pr-back a:hover { background: #333; }

@media (max-width: 1023px) {
  .pr-wrap { padding-left: 28px; padding-right: 28px; }
  .pr-c-src { width: 130px; }
  .pr-c-date { width: 110px; }
}
@media (max-width: 767px) {
  .pr-wrap { padding-left: 20px; padding-right: 20px; }
  .pr-banner { margin-top: 68px; height: 200px; }
  .pr-banner-t { font-size: 30px; }
  .pr-banner.is-small { height: 150px; }
  .pr-banner.is-small .pr-banner-t { font-size: 24px; }
  .pr-list-main { padding-top: 32px; padding-bottom: 100px; }
  .pr-tabs { flex-wrap: nowrap; justify-content: flex-start; overflow-x: auto; scrollbar-width: none; margin: 0 -20px; padding: 0 20px; gap: 8px; }
  .pr-tabs::-webkit-scrollbar { display: none; }
  .pr-tab { padding: 9px 18px; font-size: 14px; }
  .pr-tools { flex-direction: column-reverse; align-items: stretch; gap: 22px; margin-top: 26px; margin-bottom: 12px; }
  .pr-search input { flex: 1; width: auto; min-width: 0; }
  .pr-count { font-size: 14px; }
  .pr-table thead { display: none; }
  .pr-c-src, .pr-c-date { display: none; }
  .pr-table td.pr-c-title { padding: 20px 2px; height: auto; }
  .pr-c-title a { font-size: 16px; }
  .pr-r-m { display: flex; gap: 0; margin-top: 8px; font-size: 13.5px; color: var(--mute); font-variant-numeric: tabular-nums; }
  .pr-r-m span + span { margin-left: 10px; padding-left: 10px; border-left: 1px solid var(--line2); }
  .pr-pager { margin-top: 40px; gap: 2px; }
  .pr-pager button { min-width: 32px; height: 34px; padding: 0 4px; font-size: 14px; }
  .pr-view { padding-top: 40px; padding-bottom: 100px; }
  .pr-v-head { padding-bottom: 22px; }
  .pr-v-title { font-size: 23px; line-height: 1.5; }
  .pr-v-meta { margin-top: 14px; font-size: 13.5px; }
  .pr-v-meta > * + * { margin-left: 10px; padding-left: 10px; }
  .pr-v-body { padding: 32px 0 44px; }
  .pr-v-body .pr-p, .pr-v-body .pr-q { font-size: 16px; }
  .pr-v-sub { font-size: 16px; }
  .pr-box { padding: 18px 18px; }
  .pr-box p { font-size: 15px; }
  .pr-src { margin-top: 40px; padding-top: 24px; }
  .pr-origin { height: 46px; padding: 0 18px; font-size: 14.5px; }
  .pr-adj { flex-wrap: wrap; min-height: 0; padding: 18px 0; }
  .pr-adj-k { flex: 0 0 100%; padding-left: 2px; font-size: 14px; margin-bottom: 8px; }
  .pr-adj a { flex: 1 1 100%; padding: 0 2px; font-size: 15px; white-space: normal; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; }
  .pr-adj-d { display: none; }
  .pr-adj-none { padding-left: 2px; font-size: 14px; }
  .pr-back { margin-top: 48px; }
  .pr-back a { min-width: 180px; height: 52px; font-size: 15px; }
}
@media (max-width: 359px) {
  .pr-pager button[aria-label="처음 페이지"], .pr-pager button[aria-label="마지막 페이지"] { display: none; }
}
@media (prefers-reduced-motion: reduce) { * { transition: none !important; } }
"""

# ---------------------------------------------------------------- 공통 부분
HEAD = """<!doctype html>
<html lang="ko">
  <head>
    <!-- 방문자 분석 (Google Analytics 4) -->
    <script async src="https://www.googletagmanager.com/gtag/js?id=G-JGXLW0TPQN"></script>
    <script>
      window.dataLayer = window.dataLayer || [];
      function gtag() { dataLayer.push(arguments); }
      gtag("js", new Date());
      gtag("config", "G-JGXLW0TPQN");
    </script>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>@@TITLE@@</title>
    <meta name="description" content="@@DESC@@" />
    <link rel="canonical" href="@@URL@@" />@@ROBOTS@@
    <link rel="icon" href="/hcp_logo_circle.png" type="image/png" />
    <link rel="apple-touch-icon" href="/apple-touch-icon.png" />
    <meta property="og:type" content="@@OGTYPE@@" />
    <meta property="og:site_name" content="하이컨셉픽쳐스 High Concept Pictures" />
    <meta property="og:locale" content="ko_KR" />
    <meta property="og:url" content="@@URL@@" />
    <meta property="og:title" content="@@TITLE@@" />
    <meta property="og:description" content="@@DESC@@" />
    <meta property="og:image" content="https://highconceptpictures.co.kr/og-hcp.jpg" />
    <meta name="twitter:card" content="summary_large_image" />
    <script type="application/ld+json">@@LD@@</script>
    <link rel="preconnect" href="https://fonts.googleapis.com" />
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
    <link rel="stylesheet" crossorigin href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css" />
    <link href="https://fonts.googleapis.com/css2?family=Cinzel:wght@400&family=Noto+Serif+KR:wght@400&display=swap" rel="stylesheet" />
    <link rel="stylesheet" href="/tailwind.css" />
    <link rel="stylesheet" href="/press/press.css" />
  </head>
  <body class="font-sans antialiased">
"""

NAV_ITEMS = [("/#about", "대표"), ("/#filmography", "작품"), ("/#awards", "수상"), ("/press/", "보도"),
             ("/#academy", "워크샵"), ("/#contact", "문의")]


def nav():
    desk = "".join('<a href="%s" class="hover-underline hover:text-brand-light transition-colors"%s>%s</a>'
                   % (h, ' aria-current="page"' if t == "보도" else "", t) for h, t in NAV_ITEMS)
    mob = "".join('<a href="%s" class="text-brand-light/80 hover:text-brand-gold"%s>%s</a>'
                  % (h, ' aria-current="page"' if t == "보도" else "", t) for h, t in NAV_ITEMS)
    return """    <nav id="navbar" class="fixed w-full z-40 py-4 nav-scrolled" aria-label="주 메뉴">
      <div class="max-w-7xl mx-auto px-6 md:px-12 flex justify-between items-center">
        <a href="/" class="block" aria-label="하이컨셉픽쳐스 처음으로"><img src="/hcp_logo_lineart@4x.png" alt="High Concept Pictures" class="h-9 md:h-10 w-auto" /></a>
        <div class="hidden md:flex items-center space-x-8 text-sm font-sans tracking-wider text-brand-light/80">
          %s
          <a href="%s" target="_blank" rel="noopener noreferrer" class="border border-brand-gold/70 text-brand-gold px-4 py-2 rounded-sm hover:bg-brand-gold/10 transition-colors">워크샵 신청</a>
        </div>
        <button id="mobile-menu-btn" class="md:hidden text-brand-light focus:outline-none" aria-label="메뉴 열기" aria-expanded="false">
          <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="square" stroke-linejoin="miter" stroke-width="1.5" d="M4 6h16M4 12h16M4 18h16"></path></svg>
        </button>
      </div>
      <div id="mobile-menu" class="hidden absolute top-full left-0 w-full bg-brand-black/95 backdrop-blur-md border-t border-white/10 py-4 px-6 flex flex-col space-y-4 font-sans tracking-wide text-sm">
        %s
        <a href="%s" target="_blank" rel="noopener noreferrer" class="text-brand-gold">워크샵 신청</a>
      </div>
    </nav>
""" % (desk, e(FORM), mob, e(FORM))


def banner(small=False):
    tag = "p" if small else "h1"
    return """    <header class="pr-banner%s"><%s class="pr-banner-t">언론 보도</%s></header>
""" % (" is-small" if small else "", tag, tag)


FOOTER = """    <footer class="w-full bg-[#111111] py-12 text-center relative z-20 border-t border-white/5">
      <h2 class="font-cinzel text-xl text-brand-light tracking-[0.2em] mb-2">HIGH CONCEPT PICTURES</h2>
      <p class="font-serif text-sm text-brand-muted mb-8">(주)하이컨셉픽쳐스 <span class="whitespace-nowrap">High Concept Pictures</span><span class="hidden sm:inline"> · </span><span class="block sm:inline">대표 이지승</span></p>
      <address class="not-italic mb-6 flex flex-col sm:flex-row justify-center gap-x-10 gap-y-3 font-sans text-[13px] text-brand-light/65 break-keep">
        <span><span class="font-cinzel text-[10.5px] tracking-[0.2em] text-brand-gold/70 mr-2">Head Office</span>서울특별시 강남구 <span class="whitespace-nowrap">선릉로141길 18-8, 2층</span></span>
        <span><span class="font-cinzel text-[10.5px] tracking-[0.2em] text-brand-gold/70 mr-2">Production Office</span>서울특별시 중구 <span class="whitespace-nowrap">동호로8가길 39, 1층</span></span>
      </address>
      <p class="mb-6 px-6 font-sans text-[12px] leading-[1.9] text-brand-light/50 break-keep">
        <span class="block md:inline whitespace-nowrap">사업자등록번호 478-81-01517</span><span class="hidden md:inline mx-2 text-white/20">|</span><span class="block md:inline whitespace-nowrap">이메일 <a href="mailto:highconceptworkshop@gmail.com" class="hover:text-brand-gold transition-colors">highconceptworkshop@gmail.com</a></span>
      </p>
      <p class="font-sans text-xs text-brand-light/30 tracking-wider">&copy; 2026 High Concept Pictures. All Rights Reserved.</p>
    </footer>
"""

COMMON_JS = r"""
      (function () {
        var btn = document.getElementById("mobile-menu-btn"), menu = document.getElementById("mobile-menu");
        btn.addEventListener("click", function () { var open = !menu.classList.toggle("hidden"); btn.setAttribute("aria-expanded", open); });
        document.addEventListener("click", function (ev) {
          var a = ev.target.closest("a[href]"); if (!a || !window.gtag) return;
          var href = a.getAttribute("href");
          if (a.classList.contains("pr-origin")) gtag("event", "press_origin", { outlet: a.dataset.outlet });
          else if (a.closest(".pr-r")) gtag("event", "press_open", { outlet: a.closest(".pr-r").querySelector(".pr-c-src").textContent, location: "press_list" });
          else if (/docs\.google\.com\/forms|forms\.gle/.test(href)) gtag("event", "apply_click", { location: "press_nav", link_url: href });
        });
      })();
"""


def page(title, desc, url, ld, body, ogtype="website", extra_js="", noindex=False):
    h = HEAD
    # 상세(원문 전재) 페이지는 검색에서 빼서 복사 콘텐츠로 사이트 평가가 깎이지 않게, 링크는 따라가게
    robots = '\n    <meta name="robots" content="noindex, follow" />' if noindex else ""
    for k, v in {"@@ROBOTS@@": robots, "@@TITLE@@": e(title), "@@DESC@@": e(desc), "@@URL@@": e(url),
                 "@@LD@@": json.dumps(ld, ensure_ascii=False).replace("</", "<\\/"), "@@OGTYPE@@": ogtype}.items():
        h = h.replace(k, v)
    return h + nav() + body + FOOTER + "    <script>" + COMMON_JS + extra_js + "    </script>\n  </body>\n</html>\n"


# ---------------------------------------------------------------- 목록
cat_n = {}
for it in items:
    cat_n[it.get("cat") or OTHER] = cat_n.get(it.get("cat") or OTHER, 0) + 1

tabs = ['<button type="button" class="pr-tab is-on" data-cat="all" aria-pressed="true">전체보기</button>']
for k, label in CATS:
    if cat_n.get(k):
        tabs.append('<button type="button" class="pr-tab" data-cat="%s" aria-pressed="false">%s</button>' % (e(k), e(label)))

rows = []
for it in items:
    rows.append(
        '<tr class="pr-r" data-cat="%s">'
        '<td class="pr-c-date"><time datetime="%s">%s</time></td>'
        '<td class="pr-c-title"><a href="/press/%s/">%s</a><span class="pr-r-m"><span>%s</span><span>%s</span></span></td>'
        '<td class="pr-c-src">%s</td></tr>\n'
        % (e(it.get("cat") or OTHER), e(it.get("date")), e(dot(it.get("date"))),
           e(it["_slug"]), e(it.get("title")), e(it.get("outlet")), e(dot(it.get("date"))),
           e(it.get("outlet"))))

list_body = banner() + """    <main class="pr-wrap pr-list-main">
      <div class="pr-tabs" role="group" aria-label="분류별로 보기">%s</div>
      <div class="pr-tools">
        <p class="pr-count" aria-live="polite">전체 <b id="pr-n">%d</b>건</p>
        <form class="pr-search" role="search" id="pr-search">
          <input type="search" id="pr-q" placeholder="제목, 매체로 검색" aria-label="제목이나 매체로 검색" />
          <button type="submit">검색</button>
        </form>
      </div>
      <table class="pr-table">
        <thead><tr><th class="pr-c-date" scope="col">날짜</th><th class="pr-c-title" scope="col">제목</th><th class="pr-c-src" scope="col">매체</th></tr></thead>
        <tbody id="pr-rows">
%s</tbody>
      </table>
      <p class="pr-empty" id="pr-empty" hidden>찾는 기사가 없습니다. 다른 검색어를 넣거나 전체보기를 눌러 주세요.</p>
      <nav class="pr-pager" id="pr-pager" aria-label="페이지"></nav>
    </main>
""" % ("".join(tabs), total, "".join(rows))

LIST_JS = r"""
      (function () {
        var PER = @@PER@@;
        var rows = [].slice.call(document.querySelectorAll(".pr-r"));
        rows.forEach(function (r) { r._q = r.querySelector(".pr-c-title a").textContent.toLowerCase() + " " + r.querySelector(".pr-c-src").textContent.toLowerCase(); });
        var tabs = [].slice.call(document.querySelectorAll(".pr-tab"));
        var qIn = document.getElementById("pr-q"), nEl = document.getElementById("pr-n");
        var pager = document.getElementById("pr-pager"), empty = document.getElementById("pr-empty");
        var narrow = window.matchMedia("(max-width: 767px)");
        var st = { cat: "all", q: "", page: 1 };
        var u = new URLSearchParams(location.search);
        if (u.get("cat") && tabs.some(function (t) { return t.dataset.cat === u.get("cat"); })) st.cat = u.get("cat");
        if (u.get("q")) { st.q = u.get("q"); qIn.value = st.q; }
        if (u.get("page")) st.page = Math.max(1, parseInt(u.get("page"), 10) || 1);

        function save() {
          var p = new URLSearchParams();
          if (st.cat !== "all") p.set("cat", st.cat);
          if (st.q) p.set("q", st.q);
          if (st.page > 1) p.set("page", st.page);
          var s = p.toString();
          history.replaceState(null, "", location.pathname + (s ? "?" + s : ""));
        }
        function pbtn(label, page, o) {
          var b = document.createElement("button");
          b.type = "button"; b.innerHTML = label;
          if (o.cls) b.className = o.cls;
          if (o.aria) b.setAttribute("aria-label", o.aria);
          if (o.current) b.setAttribute("aria-current", "page");
          if (o.disabled) b.disabled = true;
          b.addEventListener("click", function () {
            st.page = page; render();
            var top = document.querySelector(".pr-tools").getBoundingClientRect().top + scrollY - 100;
            if (scrollY > top) scrollTo(0, top);
          });
          return b;
        }
        function render() {
          var q = st.q.trim().toLowerCase();
          var hit = rows.filter(function (r) {
            return (st.cat === "all" || r.dataset.cat === st.cat) && (!q || r._q.indexOf(q) !== -1);
          });
          var pages = Math.max(1, Math.ceil(hit.length / PER));
          if (st.page > pages) st.page = pages;
          rows.forEach(function (r) { r.hidden = true; });
          hit.slice((st.page - 1) * PER, st.page * PER).forEach(function (r) { r.hidden = false; });
          nEl.textContent = hit.length;
          empty.hidden = hit.length !== 0;
          tabs.forEach(function (t) { var on = t.dataset.cat === st.cat; t.classList.toggle("is-on", on); t.setAttribute("aria-pressed", on); });
          pager.innerHTML = "";
          if (pages > 1) {
            var G = narrow.matches ? 5 : 10;  // 휴대폰은 번호 5개씩 (화살표까지 한 줄에 들어가게)
            var start = Math.floor((st.page - 1) / G) * G + 1, end = Math.min(pages, start + G - 1);
            pager.appendChild(pbtn("&laquo;", 1, { cls: "pr-pg-e", aria: "처음 페이지", disabled: st.page === 1 }));
            pager.appendChild(pbtn("&lsaquo;", Math.max(1, st.page - 1), { cls: "pr-pg-e", aria: "이전 페이지", disabled: st.page === 1 }));
            for (var i = start; i <= end; i++) pager.appendChild(pbtn(String(i), i, { current: i === st.page, aria: i + "페이지" }));
            pager.appendChild(pbtn("&rsaquo;", Math.min(pages, st.page + 1), { cls: "pr-pg-e", aria: "다음 페이지", disabled: st.page === pages }));
            pager.appendChild(pbtn("&raquo;", pages, { cls: "pr-pg-e", aria: "마지막 페이지", disabled: st.page === pages }));
          }
          save();
        }
        tabs.forEach(function (t) { t.addEventListener("click", function () { st.cat = t.dataset.cat; st.page = 1; render(); }); });
        document.getElementById("pr-search").addEventListener("submit", function (ev) { ev.preventDefault(); st.q = qIn.value.trim(); st.page = 1; render(); });
        qIn.addEventListener("input", function () { if (!qIn.value && st.q) { st.q = ""; st.page = 1; render(); } });
        if (narrow.addEventListener) narrow.addEventListener("change", render);
        render();
      })();
""".replace("@@PER@@", str(PER_PAGE))

desc_list = ("영화감독·프로듀서 이지승과 하이컨셉픽쳐스를 다룬 인터뷰, 리뷰, 보도 %d건. "
             "《공정사회》《섬. 사라진 사람들》《여타짜》 연출부터 프로듀서 시절까지." % total)
ld_list = {"@context": "https://schema.org", "@graph": [
    {"@type": "CollectionPage", "@id": SITE + "/press/#page", "url": SITE + "/press/", "name": "언론 보도", "inLanguage": "ko",
     "description": desc_list, "about": {"@id": SITE + "/#person"}, "publisher": {"@id": SITE + "/#hcp"}},
    {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "하이컨셉픽쳐스", "item": SITE + "/"},
        {"@type": "ListItem", "position": 2, "name": "언론 보도", "item": SITE + "/press/"}]}]}

# 데이터에서 빠진 기사의 예전 상세 폴더 지우기 (이름이 날짜-해시 꼴인 것만)
keep = {it["_slug"] for it in items}
for name in os.listdir(PRESS):
    p = os.path.join(PRESS, name)
    if os.path.isdir(p) and len(name) == 17 and name[4] == "-" and name[10] == "-" and name not in keep:
        shutil.rmtree(p)

open(os.path.join(PRESS, "press.css"), "w", encoding="utf-8").write(CSS)
open(os.path.join(PRESS, "index.html"), "w", encoding="utf-8").write(
    page("언론 보도 | 이지승 감독 · 하이컨셉픽쳐스", desc_list, SITE + "/press/", ld_list, list_body, extra_js=LIST_JS))

# ---------------------------------------------------------------- 상세
EXT = ('<svg viewBox="0 0 14 14" width="12" height="12" fill="none" stroke="currentColor" stroke-width="1.4" '
       'aria-hidden="true"><path d="M4 10L10 4M5 4h5v5"/></svg>')
BACK_JS = r"""
      (function () {
        document.getElementById("pr-back").addEventListener("click", function (ev) {
          try {
            var r = new URL(document.referrer);
            if (r.origin === location.origin && r.pathname === "/press/" && history.length > 1) { ev.preventDefault(); history.back(); }
          } catch (x) {}
        });
      })();
"""


def adj(label, cls, x):
    if not x:
        return ('<li class="pr-adj %s"><span class="pr-adj-k">%s</span><span class="pr-adj-none">%s이 없습니다.</span></li>'
                % (cls, label, label))
    return ('<li class="pr-adj %s"><span class="pr-adj-k">%s</span><a href="/press/%s/">%s</a>'
            '<span class="pr-adj-d">%s</span></li>') % (cls, label, e(x["_slug"]), e(x.get("title")), e(dot(x.get("date"))))


for i, it in enumerate(items):
    older = items[i + 1] if i + 1 < len(items) else None
    newer = items[i - 1] if i > 0 else None
    # 본문: 원문 기사 전문을 글자 그대로. 문자열은 문단, {"q": ...}는 인터뷰 질문, {"box": [...]}는 원문의 요약 상자
    blocks = []
    for blk in it.get("content") or []:
        if isinstance(blk, dict) and "q" in blk:
            blocks.append('<p class="pr-q">%s</p>' % nw(blk["q"]))
        elif isinstance(blk, dict) and "box" in blk:
            blocks.append('<div class="pr-box">%s</div>' % "".join("<p>%s</p>" % nw(x) for x in blk["box"]))
        else:
            blocks.append('<p class="pr-p">%s</p>' % nw(blk))
    body_html = "\n          ".join(blocks)
    paras = [blk for blk in it.get("content") or [] if isinstance(blk, str)]
    who = " ".join(x for x in [it.get("outlet"), it.get("reporter")] if x)
    # link: 전문을 실제로 가져온(살아 있는) 원문 주소. 네이버·다음에 실린 사본이면 그 이름으로 안내
    url = it.get("link") or it.get("url") or ""
    dead = it.get("link_status") == "dead" and not it.get("link")
    if dead and it.get("alt_urls"):
        url, dead = it["alt_urls"][0], False
    host = url.split("/")[2] if url.count("/") >= 2 else ""
    where = "네이버 뉴스" if host.endswith("naver.com") else ("다음 뉴스" if host.endswith("daum.net") else it.get("outlet"))
    if url and not dead:
        origin = ('<a class="pr-origin" href="%s" target="_blank" rel="noopener noreferrer" data-outlet="%s">'
                  '%s에서 기사 원문 보기%s<span class="sr-only">(새 창에서 열림)</span></a>') % (
            e(url), e(it.get("outlet")), e(where), EXT)
    else:
        origin = '<p class="pr-origin is-gone">언론사 사이트에서 원문 기사가 내려가 링크를 걸 수 없습니다.</p>'

    view = banner(small=True) + """    <main class="pr-wrap pr-view">
      <article>
        <header class="pr-v-head">
          <h1 class="pr-v-title">%s</h1>%s
          <p class="pr-v-meta"><span class="is-outlet">%s</span>%s<time datetime="%s">%s</time></p>
        </header>
        <div class="pr-v-body">
          %s
          <div class="pr-src">
            %s
            <p class="pr-v-note">출처: %s %s. 이 기사의 저작권은 %s에 있습니다.</p>
          </div>
        </div>
      </article>
      <ul class="pr-adjs" aria-label="다른 기사">
        %s
        %s
      </ul>
      <div class="pr-back"><a href="/press/" id="pr-back">목록으로</a></div>
    </main>
""" % (e(it.get("title")), ('\n          <p class="pr-v-sub">%s</p>' % e(it["subtitle"])) if it.get("subtitle") else "", e(it.get("outlet")), ("<span>%s</span>" % e(it["reporter"])) if it.get("reporter") else "",
       e(it.get("date")), e(dot(it.get("date"))),
       body_html, origin, e(who), e(dot(it.get("date"))), e(it.get("outlet")),
       adj("이전글", "is-prev", older), adj("다음글", "is-next", newer))

    durl = "%s/press/%s/" % (SITE, it["_slug"])
    lead = " ".join(paras)
    desc = it.get("summary") or ((lead[:147] + "...") if len(lead) > 150 else lead) or it.get("title")
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebPage", "url": durl, "name": it.get("title"), "inLanguage": "ko", "description": desc,
         "about": {"@id": SITE + "/#person"}, "publisher": {"@id": SITE + "/#hcp"},
         "isPartOf": {"@id": SITE + "/press/#page"},
         "isBasedOn": {"@type": "NewsArticle", "headline": it.get("title"), "url": it.get("link") or it.get("url"),
                       "datePublished": it.get("date"), "publisher": {"@type": "Organization", "name": it.get("outlet")}}},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "하이컨셉픽쳐스", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": "언론 보도", "item": SITE + "/press/"},
            {"@type": "ListItem", "position": 3, "name": it.get("title"), "item": durl}]}]}
    d = os.path.join(PRESS, it["_slug"])
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(
        page("%s | %s | 하이컨셉픽쳐스 언론 보도" % (it.get("title"), it.get("outlet")), desc, durl, ld, view,
             ogtype="article", extra_js=BACK_JS, noindex=True))

# ---------------------------------------------------------------- 사이트맵
# /press/ 의 lastmod 를 가장 최근 기사 날짜로 맞춘다 (매주 자동 업데이트 때 같이 바뀜, 다시 돌려도 그대로)
SITEMAP = os.path.join(ROOT, "sitemap.xml")
newest = max((it.get("date") or "") for it in items)
if os.path.exists(SITEMAP) and re.match(r"\d{4}-\d{2}-\d{2}$", newest) and not os.environ.get("PRESS_DATA"):
    sm = open(SITEMAP, encoding="utf-8").read()
    sm2 = re.sub(r"(<loc>%s/press/</loc>\s*<lastmod>)[^<]*(</lastmod>)" % re.escape(SITE), r"\g<1>%s\2" % newest, sm)
    if sm2 != sm:
        open(SITEMAP, "w", encoding="utf-8").write(sm2)
        print("사이트맵 /press/ 날짜를 %s 로 바꿨습니다." % newest)

print("목록 1개, 상세 %d개를 만들었습니다." % total)
