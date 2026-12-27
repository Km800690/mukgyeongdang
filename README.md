# 묵경당 · 김석용의 서재 — 사이트 원본

김석용 작가님의 새 홈페이지입니다. 서버 없이도 열리는 **정적 HTML 사이트**라서 GitHub Pages 같은 무료 호스팅에 그대로 올릴 수 있습니다.
책 목록과 글 본문이 모두 HTML 안에 들어 있어 구글·네이버 검색 로봇이 내용을 읽을 수 있습니다.

## 폴더 구조

```
mukgyeongdang-site/
├─ index.html          ← 첫 화면 (서재 소개 · 출간 도서 13권 · 에세이 7편 · 여행기 2편 · 작가 소개)
├─ posts/              ← 글 9편의 낱장 페이지 (각각 고유 주소)
├─ images/
│   ├─ author.jpg      ← 작가 소개 사진 (author-small.jpg 는 작은 화면용)
│   ├─ seal.svg        ← 브라우저 탭 아이콘(墨)
│   └─ posts/          ← 글마다 쓰는 그림
├─ content/
│   ├─ site.json       ← 사이트 이름·소개글·기본 주소
│   ├─ books.json      ← 출간 도서 목록 (제목·부제·지은이·발행일·ISBN·서점 링크)
│   └─ posts.json      ← 글 목록 (제목·갈래·날짜·본문 문단)
├─ build.py            ← content/*.json 을 읽어 index.html 과 posts/*.html 을 다시 만든다
├─ feed.xml            ← build.py 가 만든 RSS 2.0 피드 (최신 글 전체)
├─ llms.txt            ← build.py 가 만든 AI 검색·답변 서비스용 서재 안내
├─ style.css
├─ script.js           ← 도서 갈래 고르기, 서재 검색
└─ robots.txt
```

## 고치는 방법

**글을 더할 때**

1. `content/posts.json` 에 기존 글과 같은 모양으로 항목을 하나 더합니다.
   (`id` 는 주소가 되므로 영문 소문자·하이픈, `genre` 는 `에세이` 또는 `여행기`)
2. 그림을 `images/posts/` 에 넣고 `cover` 에 경로를 적습니다.
3. `python3 build.py` 를 실행합니다.
   (index.html, posts/*.html, sitemap.xml, feed.xml, llms.txt 가 함께 다시 만들어집니다.
   홈의 ‘자주 묻는 질문’ 문구와 FAQPage JSON-LD 는 build.py 의 `faq_items()` 한곳에 있습니다.)

**책을 더할 때**

1. `content/books.json` 에 항목을 더합니다. `stores` 배열에 실제로 판매 중인 서점만 적습니다.
2. `python3 build.py` 를 실행합니다. (목록은 발행일 최신순으로 자동 정렬됩니다.)

**사이트 주소가 정해지면**

`content/site.json` 의 `base_url` 을 실제 주소로 적고 `python3 build.py` 를 다시 실행합니다.
그러면 canonical·Open Graph 주소와 `sitemap.xml` 이 그 주소로 만들어집니다.

## GitHub Pages 로 공개하는 순서 (아직 하지 않은 일)

1. GitHub 에 비공개 또는 공개 저장소를 하나 만듭니다(예: `mukgyeongdang`).
2. 이 폴더의 파일을 모두 올립니다.
3. 저장소 Settings → Pages → Source 를 `Deploy from a branch`, Branch 를 `main` / `/ (root)` 로 정합니다.
4. 잠시 뒤 `https://<계정>.github.io/<저장소>/` 주소로 열립니다.
5. 그 주소를 `content/site.json` 의 `base_url` 에 적고 `build.py` 를 다시 실행해 다시 올립니다.
6. 구글 서치 콘솔·네이버 서치어드바이저에 주소를 등록하고 `sitemap.xml` 을 제출합니다.

## 2026-12-12 확인한 사실 (책 링크)

- 12권 《어떤 어른으로 늙어갈 것인가》는 2026-12-10 발행되어 **예스24·리디북스에서 판매 중**입니다(ISBN 9791143839558). 교보문고·알라딘·원스토리는 아직 검색되지 않아 단추를 두지 않았습니다.
- 알라딘은 11권 《흔들려도 품위 있게》, 13권 《길 위에 마음을 두고 왔다》가 **새로 등록**되어 링크를 넣었습니다(2026-11-28 조사 때는 없었음).
- 원스토리는 1~3권만 살아 있고 4~11·13권은 `판매 중지된 상품`으로 나와 단추를 뺐습니다.
- 리디북스는 1권이 검색되지 않아 단추를 뺐습니다.
- 2026-12-13 에세이 「책문, 읽기 싫었던 책을 끝까지 읽었다」를 추가했습니다.
