#!/usr/bin/env python3
"""묵경당 사이트 빌드 스크립트.

content/books.json, content/posts.json, content/site.json 을 읽어
index.html, posts/*.html, sitemap.xml, robots.txt, feed.xml(RSS 2.0),
llms.txt(AI 검색·답변 서비스용 안내) 를 만든다.

사용법:
    python3 build.py

새 글을 더할 때: content/posts.json 에 항목을 하나 더하고 build.py 를 실행한다.
새 책을 더할 때: content/books.json 에 항목을 하나 더하고 build.py 를 실행한다.
(출간 도서는 권 번호 내림차순으로, 출간 예정 도서는 따로 표시된다.)
"""
import html
import json
import re
from datetime import date, datetime, timedelta, timezone
from email.utils import format_datetime
from pathlib import Path

ROOT = Path(__file__).parent
CONTENT = ROOT / "content"

SITE = json.loads((CONTENT / "site.json").read_text(encoding="utf-8"))
BOOKS = json.loads((CONTENT / "books.json").read_text(encoding="utf-8"))
POSTS = json.loads((CONTENT / "posts.json").read_text(encoding="utf-8"))

BASE = SITE.get("base_url", "").rstrip("/")
SITE_NAME = SITE["title"]                 # 묵경당 · 김석용의 서재
AUTHOR = SITE["author"]                   # 김석용


def esc(text):
    return html.escape(text or "", quote=True)


def url_for(path):
    return f"{BASE}/{path}" if BASE else path


def fmt_date(iso):
    y, m, d = iso.split("-")
    return f"{y}.{m}.{d}"


KST = timezone(timedelta(hours=9))


def iso_date(value):
    """글 날짜를 YYYY-MM-DD 로 맞춘다. content/posts.json 에는 '2026.12.25' 와
    '2026-12-28' 두 표기가 섞여 있어 둘 다 받아들인다."""
    return (value or "").replace(".", "-")


def sort_date(post):
    return iso_date(post["date"])


def rss_date(post):
    """RFC 822 형식(KST +0900). 글 날짜만 있으므로 시각은 00:00:00 으로 둔다."""
    day = datetime.strptime(iso_date(post["date"]), "%Y-%m-%d").replace(tzinfo=KST)
    return format_datetime(day)


def plain(text):
    """검색에 쓰려고 **굵게** 와 [이름](주소) 표기를 걷어낸 글자만 남긴다."""
    text = re.sub(r"\[([^\]]+)\]\((https://[^ )]+)\)", r"\1", text or "")
    return (text or "").replace("**", "")


def rich(text):
    """**굵게** 와 [이름](주소) 표기를 HTML 로 바꾼다. 나머지는 이스케이프."""
    out = esc(text)
    out = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", out)
    out = re.sub(
        r"\[([^\]]+)\]\((https://[^ )]+)\)",
        r'<a href="\2" target="_blank" rel="noopener">\1</a>',
        out,
    )
    return out


# ---------------------------------------------------------------- 공통 조각
def head(title, description, canonical=None, og_type="website", og_image=None, extra=""):
    tags = [
        f'<meta name="description" content="{esc(description)}">',
        f'<meta name="author" content="{esc(AUTHOR)}">',
        '<meta name="robots" content="index,follow">',
        '<meta name="naver-site-verification" content="d4203f2225c69a521c12d6964ba9f2c4e12a9b93" />',
        '<meta name="theme-color" content="#f8f4ea">',
        f'<meta property="og:type" content="{og_type}">',
        f'<meta property="og:site_name" content="{esc(SITE_NAME)}">',
        f'<meta property="og:title" content="{esc(title)}">',
        f'<meta property="og:description" content="{esc(description)}">',
        '<meta property="og:locale" content="ko_KR">',
        '<meta name="twitter:card" content="summary_large_image">',
    ]
    if canonical is not None and BASE:
        canon_url = f"{BASE}/{canonical}".rstrip("/") + ("/" if not canonical else "")
        tags.append(f'<link rel="canonical" href="{esc(canon_url)}">')
        tags.append(f'<meta property="og:url" content="{esc(canon_url)}">')
    if BASE:
        tags.append(
            f'<link rel="alternate" type="application/rss+xml" title="{esc(SITE_NAME)}" '
            f'href="{esc(BASE)}/feed.xml">'
        )
    if og_image:
        tags.append(f'<meta property="og:image" content="{esc(url_for(og_image))}">')
        tags.append(f'<meta name="twitter:image" content="{esc(url_for(og_image))}">')
    return (
        "<!doctype html>\n<html lang=\"ko\">\n<head>\n"
        '<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        f"<title>{esc(title)}</title>\n"
        + "\n".join(tags)
        + '\n<link rel="preconnect" href="https://fonts.googleapis.com">\n'
        '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
        '<link href="https://fonts.googleapis.com/css2?family=Gowun+Batang:wght@400;700&display=swap" rel="stylesheet">\n'
        '<link rel="stylesheet" href="{css}">\n'
        '<link rel="icon" href="{icon}" type="image/svg+xml">\n'
        + extra
        + "\n</head>\n"
    )


def header(prefix=""):
    return f"""
<a class="skip" href="#main">본문 바로가기</a>
<header class="site-head">
  <div class="bar">
    <a class="brand" href="{prefix}index.html">
      <span class="seal" aria-hidden="true">墨</span>
      <span class="brand-text"><strong>묵경당</strong><small>김석용의 서재</small></span>
    </a>
    <nav class="nav" aria-label="주 메뉴">
      <a href="{prefix}index.html#library">서재</a>
      <a href="{prefix}index.html#books">출간 도서</a>
      <a href="{prefix}index.html#essays">에세이</a>
      <a href="{prefix}index.html#travels">여행기</a>
      <a href="{prefix}index.html#poems">시</a>
      <a href="{prefix}index.html#about">작가 소개</a>
    </nav>
    <button class="search-open" type="button" aria-label="서재 검색 열기">
      <svg class="ico" viewBox="0 0 24 24" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6.5"/><path d="m15.6 15.6 4.4 4.4"/></svg>
      <span class="search-open-text">찾기</span>
    </button>
  </div>
</header>
"""


def footer(prefix=""):
    return f"""
<footer class="site-foot">
  <div class="foot-inner">
    <span class="seal seal-sm" aria-hidden="true">墨</span>
    <p class="foot-title">묵경당 · 김석용의 서재</p>
    <p class="foot-note">이 서재에 실린 글과 사진은 김석용 작가의 것입니다. &copy; 2026 {esc(AUTHOR)}</p>
    <p class="foot-links">
      <a href="{prefix}index.html#books">출간 도서</a>
      <a href="{prefix}index.html#essays">에세이</a>
      <a href="{prefix}index.html#travels">여행기</a>
      <a href="{prefix}index.html#poems">시</a>
      <a href="{prefix}index.html#about">작가 소개</a>
      <a href="{prefix}index.html#faq">자주 묻는 질문</a>
      <a href="{prefix}feed.xml" type="application/rss+xml">RSS</a>
    </p>
  </div>
</footer>
"""


def search_dialog(prefix=""):
    return f"""
<dialog id="search" class="search-dialog" aria-label="서재 검색">
  <form method="dialog" class="search-head">
    <h2>서재에서 찾기</h2>
    <button class="search-close" value="close" aria-label="검색 닫기">&times;</button>
  </form>
  <label class="visually-hidden" for="search-input">찾을 낱말</label>
  <input id="search-input" type="search" placeholder="책 제목이나 글 속 문장을 적어 보세요" autocomplete="off">
  <ul id="search-results" class="search-results" aria-live="polite"></ul>
  <p class="search-hint">예: 손톱, 겨울, 요양, 여행</p>
</dialog>
"""


# ---------------------------------------------------------------- 도서 카드
CATEGORY_HUE = {
    "돌봄": "cover-care",
    "에세이": "cover-essay",
    "AI·글쓰기": "cover-ai",
    "여행": "cover-travel",
}

POST_OF_BOOK = {"haruui-kkeut": ("haru-ui-kkeut", "이 책 이야기 읽기")}


def book_card(b, prefix=""):
    status = b.get("status")
    badge = ""
    if status == "new":
        badge = '<span class="badge">신간</span>'
    elif status == "upcoming":
        badge = '<span class="badge badge-wait">출간 예정</span>'

    sub = f'<p class="book-sub">{esc(b["subtitle"])}</p>' if b.get("subtitle") else ""
    note = f'<p class="book-note">{esc(b["note"])}</p>' if b.get("note") else ""
    stores = "".join(
        f'<a class="store" href="{esc(s["url"])}" target="_blank" rel="noopener">'
        f'{esc(s["name"])} <span aria-hidden="true">↗</span></a>'
        for s in b["stores"]
    )
    reading = ""
    if b["slug"] in POST_OF_BOOK:
        pid, label = POST_OF_BOOK[b["slug"]]
        reading = f'<p class="book-reading"><a href="{prefix}posts/{pid}.html">{label} &rarr;</a></p>'

    if status == "upcoming":
        scheduled = b.get("scheduled_submission") or b.get("published") or ""
        meta_rows = [
            f'<div><dt>지은이</dt><dd>{esc(b["author"])}</dd></div>',
            '<div><dt>상태</dt><dd>출간 예정 · 아직 출간 전</dd></div>',
        ]
        if scheduled:
            meta_rows.append(
                f'<div><dt>제출 예정</dt><dd>{fmt_date(scheduled)} · {esc(b["publisher"])} 출판사</dd></div>'
            )
    else:
        meta_rows = [f'<div><dt>지은이</dt><dd>{esc(b["author"])}</dd></div>']
        if b.get("published"):
            meta_rows.append(f'<div><dt>발행</dt><dd>{fmt_date(b["published"])} · {esc(b["publisher"])}</dd></div>')
        elif b.get("registered"):
            meta_rows.append(f'<div><dt>출판 등록</dt><dd>{fmt_date(b["registered"])} · {esc(b["publisher"])}</dd></div>')
    if b.get("price"):
        meta_rows.append(f'<div><dt>정가</dt><dd>{esc(b["price"])} · {esc(b["format"])}</dd></div>')
    if b.get("isbn"):
        meta_rows.append(f'<div><dt>ISBN</dt><dd>{esc(b["isbn"])}</dd></div>')
    meta = "\n            ".join(meta_rows)
    cover_class = CATEGORY_HUE.get(b["category"], "cover-essay")
    if status == "upcoming":
        number = f'<p class="book-no">출간 예정 · {esc(b["category"])} {badge}</p>'
        imprint = "출간 예정"
    else:
        number = f'<p class="book-no">제{b["no"]}권 · {esc(b["category"])} {badge}</p>'
        imprint = "작가와"
    stores_block = f'<div class="stores">{stores}</div>' if stores else ""

    return f"""
      <li class="book" id="book-{esc(b['slug'])}" data-cat="{esc(b["category"])}"
          data-search="{esc(' '.join([b['title'], b.get('subtitle',''), b['author'], b['category']]))}">
        <div class="book-cover {cover_class}" aria-hidden="true">
          <span class="cover-kicker">김석용</span>
          <span class="cover-title">{esc(b["title"])}</span>
          <span class="cover-imprint">{imprint}</span>
        </div>
        <div class="book-body">
          {number}
          <h3>{esc(b["title"])}</h3>
          {sub}
          <dl class="book-meta">
            {meta}
          </dl>
          {note}
          {stores_block}
          {reading}
        </div>
      </li>"""


# ---------------------------------------------------------------- 글 카드
def post_card(p, prefix=""):
    return f"""
      <article class="post">
        <a class="post-link" href="{prefix}posts/{p['id']}.html">
          <span class="post-figure"><img src="{prefix}{p['cover']}" alt="{esc(p.get('coverAlt') or '')}" loading="lazy" decoding="async"></span>
          <span class="post-body">
            <span class="tag">{esc(p['genre'])}</span>
            <h3>{esc(p['title'])}</h3>
            <span class="excerpt">{esc(p['excerpt'])}</span>
            <time datetime="{p['date'].replace('.', '-')}">{p['date']}</time>
          </span>
        </a>
      </article>"""


# ---------------------------------------------------------------- 검색 색인
POSTS_SORTED = sorted(POSTS, key=sort_date, reverse=True)


def search_json(prefix):
    """모든 페이지가 같은 검색 색인을 쓰도록 JSON 을 만든다.
    prefix 는 글 페이지에서 '../', 색인 페이지에서 빈 문자열."""
    upcoming_books = [b for b in BOOKS if b.get("status") == "upcoming"]
    published_books = sorted(
        (b for b in BOOKS if b.get("status") != "upcoming"),
        key=lambda b: b["no"],
        reverse=True,
    )
    items = [
        {
            "type": "출간 예정" if b.get("status") == "upcoming" else "책",
            "title": b["title"],
            "desc": (
                ("출간 예정 · " + b["subtitle"])
                if b.get("status") == "upcoming" and b.get("subtitle")
                else (b.get("subtitle") or (b["author"] + " · " + b["category"]))
            ),
            "url": f'{prefix}index.html#book-{b["slug"]}',
            "text": " ".join(
                [b["title"], b.get("subtitle", ""), b["author"], b["category"]]
                + (["출간 예정"] if b.get("status") == "upcoming" else [])
            ),
        }
        for b in upcoming_books + published_books
    ] + [
        {
            "type": p["genre"],
            "title": p["title"],
            "desc": p["excerpt"],
            "url": (p["id"] + ".html") if prefix else f'posts/{p["id"]}.html',
            "text": " ".join([p["title"], p["genre"]] + [plain(t) for t in p["body"]]),
        }
        for p in POSTS_SORTED
    ]
    return json.dumps(items, ensure_ascii=False)


# ---------------------------------------------------------------- 자주 묻는 질문
# 홈의 FAQ 본문과 FAQPage JSON-LD 가 같은 문구를 쓰도록 한곳에 둔다.
# 신간 권 번호는 books.json 의 상태(출판 등록 직후·서점 링크 없음)를 그대로 따라간다.
def faq_items():
    new_nos = sorted(
        b["no"] for b in BOOKS if b.get("status") == "new" and not b.get("stores")
    )
    new_label = ("·".join(f"제{n}권" for n in new_nos) + " 등") if new_nos else "신간"
    return [
        (
            "김석용 작가의 책은 어디서 구매할 수 있나요?",
            "출간 도서 각 책 아래 서점 단추(예스24·교보문고·알라딘·리디북스·북큐브·원스토리 등 실제 유통 확인된 서점)를 통해 전자책(ePub)으로 바로 만나실 수 있습니다. 서점마다 유통 여부가 달라 판매 중인 서점만 연결했습니다.",
        ),
        (
            "어떤 주제의 책과 글을 쓰시나요?",
            "요양원 돌봄 현장과 가족의 마음, 예순 이후의 삶과 관계, AI 시대의 글쓰기와 독서, 남도 여행기를 씁니다.",
        ),
        (
            "묵경당의 글은 얼마나 자주 올라오나요?",
            "매일 아침 새 에세이 또는 여행기가 한 편씩 올라오며, feed.xml(RSS)을 통해 새 글을 받아 보실 수 있습니다.",
        ),
        (
            "서점에 아직 보이지 않는 신간은 언제 볼 수 있나요?",
            f"출판 등록 직후의 신간({new_label})은 서점 검수·유통 반영이 끝나는 대로 이 서재에 구매 단추를 연결합니다.",
        ),
    ]


# ---------------------------------------------------------------- 색인 페이지
def build_index():
    upcoming_books = [b for b in BOOKS if b.get("status") == "upcoming"]
    books_sorted = sorted(
        (b for b in BOOKS if b.get("status") != "upcoming"),
        key=lambda b: b["no"],
        reverse=True,
    )
    published_count = len(books_sorted)
    upcoming_count = len(upcoming_books)
    posts_sorted = POSTS_SORTED
    essays = [p for p in posts_sorted if p["genre"] == "에세이"]
    travels = [p for p in posts_sorted if p["genre"] == "여행기"]
    poems = [p for p in posts_sorted if p["genre"] == "시"]

    cats = ["전체", "돌봄", "에세이", "AI·글쓰기", "여행"]
    chips = "".join(
        f'<button class="chip" type="button" data-filter="{esc(c)}" aria-pressed="{"true" if c == "전체" else "false"}">{esc(c)}</button>'
        for c in cats
    )

    book_items = "".join(book_card(b) for b in books_sorted)
    upcoming_items = "".join(book_card(b) for b in upcoming_books)
    upcoming_block = ""
    if upcoming_books:
        upcoming_block = f"""
    <div class="books-group" data-books-group>
      <h3 class="books-subtitle">출간 예정 {upcoming_count}권</h3>
      <p class="books-group-lead">아직 출간되지 않은 책입니다. 서점 구매 링크는 출간 뒤에 연결합니다.</p>
      <ul class="book-grid">{upcoming_items}
      </ul>
    </div>"""
    books_count_label = f"출간 도서 {published_count}권"
    if upcoming_books:
        books_count_label += f" · 출간 예정 {upcoming_count}권"
    essay_cards = "".join(post_card(p) for p in essays)
    travel_cards = "".join(post_card(p) for p in travels)
    poem_cards = "".join(post_card(p) for p in poems)


    ld_books = {
        "@context": "https://schema.org",
        "@type": "ItemList",
        "name": "김석용 출간 도서",
        "itemListElement": [
            {
                "@type": "ListItem",
                "position": i + 1,
                "item": {
                    "@type": "Book",
                    "name": b["title"],
                    "author": {"@type": "Person", "name": AUTHOR},
                    "publisher": {"@type": "Organization", "name": b["publisher"]},
                    **({"isbn": b["isbn"]} if b.get("isbn") else {}),
                    "bookFormat": "https://schema.org/EBook",
                    "inLanguage": "ko",
                    **({"datePublished": b["published"]} if b.get("published") else {}),
                },
            }
            for i, b in enumerate(books_sorted)
        ],
    }
    ld_site = {
        "@context": "https://schema.org",
        "@type": "WebSite",
        "name": SITE_NAME,
        "inLanguage": "ko",
        "author": {"@type": "Person", "name": AUTHOR, "jobTitle": "작가, 요양보호사"},
        "description": SITE["description"],
    }
    faq = faq_items()
    ld_faq = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {
                "@type": "Question",
                "name": q,
                "acceptedAnswer": {"@type": "Answer", "text": a},
            }
            for q, a in faq
        ],
    }
    faq_html = "".join(
        f'\n      <article class="faq-item">\n        <h3 class="faq-q">{esc(q)}</h3>\n        <p class="faq-a">{esc(a)}</p>\n      </article>'
        for q, a in faq
    )

    doc = head(
        SITE_NAME,
        SITE["description"],
        canonical="",
        og_image="images/og.jpg",
        extra='<script type="application/ld+json">'
        + json.dumps([ld_site, ld_books], ensure_ascii=False)
        + "</script>\n"
        + '<script type="application/ld+json">'
        + json.dumps(ld_faq, ensure_ascii=False)
        + "</script>",
    ).replace("{css}", "style.css").replace("{icon}", "images/seal.svg")
    doc = doc.replace("</head>", '<script defer src="script.js"></script>\n</head>', 1)

    body = f"""{header()}
<main id="main">
  <section class="hero" id="library">
    <div class="hero-inner">
      <p class="eyebrow">MUKGYEONGDANG</p>
      <h1>묵경당</h1>
      <p class="hero-sub">김석용의 서재</p>
      <p class="hero-lead">책을 덮고 난 저녁부터 남도로 떠난 아침까지,<br>일상에서 길어 올린 에세이와 여행기를 모았습니다.</p>
      <div class="hero-actions">
        <a class="btn btn-solid" href="#books">{books_count_label}</a>
        <a class="btn btn-line" href="#essays">글 읽기</a>
      </div>
    </div>
  </section>

  <section class="intro section" aria-labelledby="intro-title">
    <div class="intro-grid">
      <div>
        <p class="eyebrow">ABOUT THIS LIBRARY</p>
        <h2 id="intro-title">한 사람의 서재</h2>
      </div>
      <div class="intro-text">
        <p>묵경당은 제 글을 모아두는 서재입니다. 책을 덮은 뒤에도 남는 질문, 아내와 함께 걸은 남도의 길을 이곳에 한 편씩 놓아둡니다.</p>
        <p>낮에는 요양보호사로 일하고, 새벽에는 책을 읽고 글을 씁니다. 돌봄 현장에서 만난 사람들과 그 가족의 마음, 늙어가는 일에 대한 생각, 읽고 난 뒤의 질문이 이 서재의 책과 글이 되었습니다.</p>
        <details class="guide">
          <summary>서재 이용 안내</summary>
          <div class="guide-body">
            <h3>책 사기</h3>
            <p>‘출간 도서’에서 책을 고르고, 책 아래 서점 단추를 누르면 그 서점의 책 페이지로 이동합니다. 서점마다 판매 여부가 달라 없는 서점은 단추를 두지 않았습니다. ‘출간 예정’ 도서는 아직 출간 전이라 구매 단추가 없습니다.</p>
            <h3>글 읽기</h3>
            <p>‘에세이’와 ‘여행기’에서 글을 고르면 본문을 읽으실 수 있습니다. 글 아래에는 함께 읽을 책을 적어 두었습니다.</p>
            <h3>찾기</h3>
            <p>화면 위 ‘찾기’를 누르고 책 제목이나 기억나는 문장을 적으면, 그 낱말이 들어 있는 책과 글을 모아 보여 드립니다.</p>
          </div>
        </details>
      </div>
    </div>
  </section>

  <section class="section" id="books" aria-labelledby="books-title">
    <div class="section-head">
      <p class="eyebrow">BOOKS</p>
      <h2 id="books-title">출간 도서</h2>
      <p class="section-lead">돌봄과 요양, AI 시대의 글쓰기, 마음과 여행에 대해 쓴 출간 도서 {published_count}권입니다. 서점 링크가 확인된 책은 아래 서점 단추로 바로 사실 수 있습니다.{" 출간 예정 " + str(upcoming_count) + "권은 출간 도서 수에 넣지 않고 따로 표시했습니다." if upcoming_books else ""}</p>
    </div>
    <div class="filters" role="group" aria-label="도서 분류">{chips}</div>{upcoming_block}
    <div class="books-group" data-books-group>
      <h3 class="books-subtitle">출간 도서 {published_count}권</h3>
      <ul class="book-grid" id="book-grid">{book_items}
      </ul>
    </div>
    <p class="filter-empty" id="filter-empty" hidden>이 갈래의 책이 아직 없습니다.</p>
  </section>

  <section class="section" id="essays" aria-labelledby="essays-title">
    <div class="section-head">
      <p class="eyebrow">ESSAYS</p>
      <h2 id="essays-title">에세이</h2>
      <p class="section-lead">요양원의 저녁, 책을 덮은 자리, 겨울을 기다리는 마음에서 길어 올린 글입니다.</p>
    </div>
    <div class="post-grid">{essay_cards}
    </div>
  </section>

  <section class="section" id="travels" aria-labelledby="travels-title">
    <div class="section-head">
      <p class="eyebrow">TRAVELS</p>
      <h2 id="travels-title">여행기</h2>
      <p class="section-lead">아내와 함께 떠난 2박 3일 남도 여행의 기록입니다.</p>
    </div>
    <div class="post-grid post-grid--wide">{travel_cards}
    </div>
  </section>

  <section class="section" id="poems" aria-labelledby="poems-title">
    <div class="section-head">
      <p class="eyebrow">POEMS</p>
      <h2 id="poems-title">시</h2>
      <p class="section-lead">짧은 시편을 모아 두는 자리입니다.</p>
    </div>
    <div class="post-grid">{poem_cards}
    </div>
  </section>

  <section class="section about" id="about" aria-labelledby="about-title">
    <div class="about-grid">
      <figure class="about-photo">
        <img src="images/author.jpg" alt="서재의 책장을 배경으로 앉아 있는 김석용 작가" width="900" height="1200" loading="lazy" decoding="async">
        <figcaption>김석용</figcaption>
      </figure>
      <div class="about-text">
        <p class="eyebrow">THE AUTHOR</p>
        <h2 id="about-title">작가 김석용</h2>
        <p>경북 영덕의 바닷가 마을에서 자랐습니다. 영남대학교에서 국어국문학을 공부하고, 열다섯 해를 해외에서 보냈습니다. 미국과 호주, 일본을 오가며 일했고, 인도네시아 공장과 베트남 선발대의 현장에도 있었습니다. 그 시절 현지 직원들과 나눈 점심 한 끼의 기억이 지금도 남아 있습니다.</p>
        <p>지금은 남양주 별내에 살며 낮에는 요양보호사로 일합니다. 새벽에는 책을 읽고 글을 씁니다. 돌봄 현장에서 배운 것은, 대부분의 돌봄이 손톱을 깎고 물 한 잔을 건네는 작은 일이라는 점이었습니다.</p>
        <p>그 작은 일들이 남긴 이야기를 에세이로 써서 지금까지 전자책 {published_count}권을 냈습니다. 아내와 함께 떠난 남도의 길, 읽고 난 뒤에 남는 질문, 늙어가는 일에 대한 생각도 이 서재에 한 편씩 놓아둡니다.</p>
        <p>예순을 넘어서도 일하고, 사랑하고, 배우며 살아가는 일. 그 기록이 이곳 묵경당에 있습니다.</p>
        <ul class="elsewhere">
          <li><a href="https://brunch.co.kr/@km800690" target="_blank" rel="noopener">브런치 · 화려한명사 김석용</a></li>
          <li><a href="https://idea7033.tistory.com" target="_blank" rel="noopener">티스토리 · 슬기로운 시니어 생활백서</a></li>
          <li><a href="https://blog.naver.com/kimsukyong-no1" target="_blank" rel="noopener">네이버 블로그 · 돌봄인생학교</a></li>
          <li><a href="https://blog.naver.com/ibin0130" target="_blank" rel="noopener">네이버 블로그 · 화려한명사 김석용</a></li>
          <li><a href="https://www.youtube.com/@김석용-m9f" target="_blank" rel="noopener">유튜브 · 김석용</a></li>
        </ul>
      </div>
    </div>
  </section>

  <section class="section faq" id="faq" aria-labelledby="faq-title">
    <div class="section-head">
      <p class="eyebrow">FAQ</p>
      <h2 id="faq-title">자주 묻는 질문</h2>
      <p class="section-lead">서재와 책에 대하여 자주 묻는 네 가지입니다.</p>
    </div>
    <div class="faq-list">{faq_html}
    </div>
    <p class="faq-more"><a href="feed.xml" type="application/rss+xml">새 글을 RSS(feed.xml)로 받아 보기 &rarr;</a></p>
  </section>
</main>
{search_dialog()}
{footer()}
<script type="application/json" id="search-data">{search_json('')}</script>
</body>
</html>
"""
    (ROOT / "index.html").write_text(doc + body, encoding="utf-8")


# ---------------------------------------------------------------- 글 페이지
RELATED = {
    "haru-ui-kkeut": (
        "이 책에 대하여",
        ["《하루의 끝은 당신》은 아픈 시간을 지나며 사랑과 위로를 다시 배우는 마음의 기록입니다.",
         "[예스24에서 책 보기](https://www.yes24.com/product/goods/186956776) · [교보문고](https://ebook-product.kyobobook.co.kr/dig/epd/ebook/E000012848656) · [알라딘](https://www.aladin.co.kr/shop/wproduct.aspx?ItemId=391026169) · [리디북스](https://ridibooks.com/books/5273014016)"],
    ),
    "ibal-so-ui-ja": (
        "이 글과 함께 읽기",
        ["《흔들려도 품위 있게》 — 흔들리는 삶 앞에서도 끝내 사람다움을 지키는 마음의 기록, 김석용 지음",
         "[예스24에서 책 보기](https://www.yes24.com/product/goods/189499002) · [교보문고](https://ebook-product.kyobobook.co.kr/dig/epd/ebook/E000012984833) · [알라딘](https://www.aladin.co.kr/shop/wproduct.aspx?ItemId=408756446) · [리디북스](https://ridibooks.com/books/5273014236)"],
    ),
    "trimming-nails": (
        "함께 읽기",
        ["《천천히 끝까지》 — 요양보호사가 쓴 노인돌봄 에세이, 김석용 지음",
         "[예스24](https://www.yes24.com/product/goods/184637590) · [교보문고](https://ebook-product.kyobobook.co.kr/dig/epd/ebook/E000012785261) · [알라딘](https://www.aladin.co.kr/shop/wproduct.aspx?ItemId=390039350) · [리디북스](https://ridibooks.com/books/5273013916)"],
    ),
}


def build_post(p, prev_post, next_post):
    body_parts = []
    # 사진은 inlineImages(여러 장) 또는 inlineImage(한 장)로 적는다.
    # after 는 "몇 번째 문단 뒤에 놓을지"이다.
    inline_images = list(p.get("inlineImages") or [])
    if p.get("inlineImage"):
        inline_images.append(p["inlineImage"])
    for i, para in enumerate(p["body"], start=1):
        body_parts.append(f"        <p>{rich(para)}</p>")
        for inline in inline_images:
            if inline["after"] == i:
                body_parts.append(
                    f'        <figure class="prose-figure"><img src="../{inline["src"]}" '
                    f'alt="{esc(inline["alt"])}" loading="lazy" decoding="async"></figure>'
                )
    prose = "\n".join(body_parts)

    related = ""
    if p["id"] in RELATED:
        heading, lines = RELATED[p["id"]]
        related = (
            f'\n      <section class="related"><h2>{heading}</h2>'
            + "".join(f"<p>{rich(l)}</p>" for l in lines)
            + "</section>"
        )

    nav_prev = (
        f'<a class="pn prev" href="{prev_post["id"]}.html"><span>이전 글</span>{esc(prev_post["title"])}</a>'
        if prev_post else '<span></span>'
    )
    nav_next = (
        f'<a class="pn next" href="{next_post["id"]}.html"><span>다음 글</span>{esc(next_post["title"])}</a>'
        if next_post else '<span></span>'
    )

    ld = {
        "@context": "https://schema.org",
        "@type": "BlogPosting",
        "headline": p["title"],
        "description": p["excerpt"],
        "datePublished": p["date"].replace(".", "-"),
        "inLanguage": "ko",
        "author": {"@type": "Person", "name": AUTHOR},
        "publisher": {"@type": "Organization", "name": "묵경당"},
        "mainEntityOfPage": url_for(f'posts/{p["id"]}.html'),
        "image": url_for(p["cover"]),
    }

    title = f'{p["title"]} · 묵경당'
    doc = head(
        title,
        p["excerpt"],
        canonical=f'posts/{p["id"]}.html',
        og_type="article",
        og_image=p["cover"],
        extra='<script type="application/ld+json">'
        + json.dumps(ld, ensure_ascii=False)
        + "</script>",
    ).replace("{css}", "../style.css").replace("{icon}", "../images/seal.svg")
    doc = doc.replace("</head>", '<script defer src="../script.js"></script>\n</head>', 1)

    body = f"""{header(prefix="../")}
<main id="main" class="reader-wrap">
  <article class="reader">
    <a class="back" href="../index.html#{"essays" if p["genre"] == "에세이" else "poems" if p["genre"] == "시" else "travels"}">&larr; 서가로 돌아가기</a>
    <header class="reader-head">
      <p class="tag">{esc(p["genre"])}</p>
      <h1>{esc(p["title"])}</h1>
      <p class="reader-meta"><span>글 / {esc(AUTHOR)}</span><time datetime="{p["date"].replace(".", "-")}">{p["date"]}</time></p>
    </header>
    <figure class="reader-cover">
      <img src="../{p["cover"]}" alt="{esc(p.get("coverAlt") or "")}" decoding="async">
    </figure>
    <div class="prose">
{prose}
    </div>{related}
    <nav class="post-nav" aria-label="글 이동">
      {nav_prev}
      {nav_next}
    </nav>
    <a class="back back-bottom" href="../index.html#{"essays" if p["genre"] == "에세이" else "poems" if p["genre"] == "시" else "travels"}">&larr; 서가로 돌아가기</a>
  </article>
</main>
{search_dialog(prefix="../")}
{footer(prefix="../")}
<script type="application/json" id="search-data">{search_json("../")}</script>
</body>
</html>
"""
    out = ROOT / "posts" / f'{p["id"]}.html'
    out.parent.mkdir(exist_ok=True)
    out.write_text(doc + body, encoding="utf-8")


def build_posts():
    posts_sorted = sorted(POSTS, key=sort_date, reverse=True)
    for i, p in enumerate(posts_sorted):
        prev_post = posts_sorted[i + 1] if i + 1 < len(posts_sorted) else None
        next_post = posts_sorted[i - 1] if i > 0 else None
        build_post(p, prev_post, next_post)


def build_seo_files():
    (ROOT / "robots.txt").write_text(
        "User-agent: *\nAllow: /\n" + (f"\nSitemap: {BASE}/sitemap.xml\n" if BASE else ""),
        encoding="utf-8",
    )
    if not BASE:
        (ROOT / "sitemap.xml").unlink(missing_ok=True)
        return
    today = date.today().isoformat()
    urls = [(f"{BASE}/", today)] + [
        (f"{BASE}/posts/{p['id']}.html", p["date"].replace(".", "-")) for p in POSTS
    ]
    items = "".join(
        f"  <url><loc>{esc(u)}</loc><lastmod>{d}</lastmod></url>\n" for u, d in urls
    )
    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + items
        + "</urlset>\n",
        encoding="utf-8",
    )


def build_feed():
    """표준 RSS 2.0 피드(feed.xml)를 만든다. 글 전체를 최신순으로 담는다."""
    feed_path = ROOT / "feed.xml"
    if not BASE:
        feed_path.unlink(missing_ok=True)
        return
    posts_sorted = sorted(POSTS, key=sort_date, reverse=True)
    items = []
    for p in posts_sorted:
        link = f"{BASE}/posts/{p['id']}.html"
        items.append(
            "    <item>\n"
            f"      <title>{esc(p['title'])}</title>\n"
            f"      <link>{esc(link)}</link>\n"
            f'      <guid isPermaLink="true">{esc(link)}</guid>\n'
            f"      <category>{esc(p['genre'])}</category>\n"
            f"      <pubDate>{rss_date(p)}</pubDate>\n"
            f"      <description>{esc(plain(p['excerpt']))}</description>\n"
            "    </item>\n"
        )
    last_build = (
        f"    <lastBuildDate>{rss_date(posts_sorted[0])}</lastBuildDate>\n" if posts_sorted else ""
    )
    xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">\n'
        "  <channel>\n"
        f"    <title>{esc(SITE_NAME)}</title>\n"
        f"    <link>{esc(BASE)}/</link>\n"
        f"    <description>{esc(SITE['description'])}</description>\n"
        "    <language>ko</language>\n"
        f'    <atom:link href="{esc(BASE)}/feed.xml" rel="self" type="application/rss+xml"/>\n'
        + last_build
        + "".join(items)
        + "  </channel>\n"
        "</rss>\n"
    )
    feed_path.write_text(xml, encoding="utf-8")


def md_text(text):
    """llms.txt 한 줄에 넣을 글자. **굵게**·링크 표기를 걷고 줄바꿈을 하나로 펴며 대괄호를 막는다."""
    flat = " ".join(plain(text or "").split())
    return flat.replace("[", "\\[").replace("]", "\\]")


def book_llms_line(b):
    """books.json 한 권을 llms.txt 한 줄로. 값은 데이터에 있는 그대로만 적는다."""
    line = f'제{b["no"]}권 《{md_text(b["title"])}》'
    if b.get("subtitle"):
        line += f' — {md_text(b["subtitle"])}'
    meta = [b["category"], f'지은이 {str(b["author"]).replace(" 지음", "").strip()}', b["publisher"]]
    if b.get("published"):
        meta.append(f'{fmt_date(b["published"])} 발행')
    elif b.get("registered"):
        meta.append(f'{fmt_date(b["registered"])} 출판 등록')
    if b.get("format"):
        meta.append(b["format"])
    if b.get("price"):
        meta.append(f'정가 {b["price"]}')
    meta.append(f'ISBN {b["isbn"]}' if b.get("isbn") else "ISBN 미발급")
    stores = " · ".join(f'[{s["name"]}]({s["url"]})' for s in (b.get("stores") or []))
    if stores:
        tail = "서점: " + stores
    elif b.get("status") == "upcoming":
        tail = "출간 예정, 아직 출간 전"
    elif b.get("status") == "new":
        tail = "출판 등록 완료, 서점 판매 링크 준비 중"
    else:
        tail = "서점 판매 링크 준비 중"
    return f'- {line} | {" · ".join(meta)} | {tail}'


def build_llms_txt():
    """AI 검색·답변 서비스(챗GPT·제미나이·퍼플렉시티 등)가 서재를 정확히 읽고 인용하도록
    안내하는 llms.txt 를 만든다. 연락처·주소·내부 계정처럼 공개할 필요 없는 정보는 넣지 않는다."""
    path = ROOT / "llms.txt"
    if not BASE:
        path.unlink(missing_ok=True)
        return
    books_sorted = sorted(
        (b for b in BOOKS if b.get("status") != "upcoming"), key=lambda b: b["no"], reverse=True
    )
    upcoming_books = sorted(
        (b for b in BOOKS if b.get("status") == "upcoming"), key=lambda b: b["no"], reverse=True
    )
    posts_sorted = sorted(POSTS, key=sort_date, reverse=True)
    essays = [p for p in posts_sorted if p["genre"] == "에세이"]
    travels = [p for p in posts_sorted if p["genre"] == "여행기"]
    poems = [p for p in posts_sorted if p["genre"] == "시"]

    def post_line(p):
        return (
            f'- {fmt_date(iso_date(p["date"]))} · {p["genre"]} · '
            f'[{md_text(p["title"])}]({BASE}/posts/{p["id"]}.html) — {md_text(p["excerpt"])}'
        )

    L = []
    L.append(f"# {SITE_NAME}")
    L.append("")
    L.append(
        "> 김석용 작가의 공식 서재 묵경당입니다. 낮에는 요양보호사로 일하고 새벽에는 책을 읽고 글을 씁니다. "
        "돌봄 현장에서 만난 사람들과 그 가족의 마음, 늙어가는 일에 대한 생각, 읽고 난 뒤의 질문을 "
        "에세이와 전자책으로 씁니다. 이 파일은 AI 검색과 답변 서비스가 서재의 책과 글을 정확히 읽고 인용할 수 있도록 정리한 안내입니다."
    )
    L.append("")
    L.append("## 서재")
    L.append("")
    L.append(f"- [묵경당 · 김석용의 서재]({BASE}/): 출간 도서 {len(books_sorted)}권과 에세이·여행기 글 {len(posts_sorted)}편을 모은 공식 홈페이지")
    L.append(f"- [출간 도서 목록]({BASE}/#books): 책별 부제·ISBN·발행일·구매 가능한 서점 링크")
    L.append(f"- [작가 소개]({BASE}/#about): 김석용 작가와 이 서재의 이야기")
    L.append(f"- [자주 묻는 질문]({BASE}/#faq): 구매 방법, 주제, 발행 주기, 신간 안내")
    L.append("")
    L.append("## 작가")
    L.append("")
    L.append(
        "- 김석용: 경북 영덕의 바닷가 마을에서 자랐습니다. 영남대학교에서 국어국문학을 공부하고 "
        "열다섯 해를 해외에서 보냈습니다. 지금은 요양보호사로 일하며 새벽에는 책을 읽고 글을 씁니다. "
        "돌봄 현장에서 배운 것은 대부분의 돌봄이 손톱을 깎고 물 한 잔을 건네는 작은 일이라는 점이었습니다."
    )
    L.append(
        "- 주로 쓰는 주제: 요양원 돌봄 현장과 가족의 마음, 예순 이후의 삶과 관계, AI 시대의 글쓰기와 독서, 남도 여행기"
    )
    L.append("")
    L.append("## 공식 채널")
    L.append("")
    L.append("- [브런치 · 화려한명사 김석용](https://brunch.co.kr/@km800690)")
    L.append("- [티스토리 · 슬기로운 시니어 생활백서](https://idea7033.tistory.com)")
    L.append("- [네이버 블로그 · 돌봄인생학교](https://blog.naver.com/kimsukyong-no1)")
    L.append("- [네이버 블로그 · 화려한명사 김석용](https://blog.naver.com/ibin0130)")
    L.append("- [유튜브 · 김석용](https://www.youtube.com/@김석용-m9f)")
    L.append("")
    L.append(f"## 출간 도서 ({len(books_sorted)}권)")
    L.append("")
    for b in books_sorted:
        L.append(book_llms_line(b))
    if upcoming_books:
        L.append("")
        L.append(f"## 출간 예정 ({len(upcoming_books)}권)")
        L.append("")
        for b in upcoming_books:
            L.append(book_llms_line(b))
    L.append("")
    L.append(f"## 에세이 ({len(essays)}편)")
    L.append("")
    for p in essays:
        L.append(post_line(p))
    L.append("")
    L.append(f"## 여행기 ({len(travels)}편)")
    L.append("")
    for p in travels:
        L.append(post_line(p))
    L.append("")
    L.append(f"## 시 ({len(poems)}편)")
    L.append("")
    for p in poems:
        L.append(post_line(p))
    L.append("")
    L.append("## 자주 묻는 질문")
    L.append("")
    for q, a in faq_items():
        L.append(f"- Q. {md_text(q)} A. {md_text(a)}")
    L.append("")
    L.append("## 피드와 사이트맵")
    L.append("")
    L.append(f"- [RSS 피드 (feed.xml)]({BASE}/feed.xml): 새 글을 받아 보는 표준 RSS 2.0 피드")
    L.append(f"- [사이트맵 (sitemap.xml)]({BASE}/sitemap.xml): 서재의 모든 글 주소")
    L.append("")
    path.write_text("\n".join(L), encoding="utf-8")


if __name__ == "__main__":
    build_index()
    build_posts()
    build_seo_files()
    build_feed()
    build_llms_txt()
    print(f"built: index.html, {len(POSTS)} posts, {len(BOOKS)} books "
          f"({sum(1 for b in BOOKS if b.get('status') != 'upcoming')} published, "
          f"{sum(1 for b in BOOKS if b.get('status') == 'upcoming')} upcoming), "
          "feed.xml, llms.txt")
