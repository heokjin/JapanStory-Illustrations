# Japan Story 그림 학습

앱은 그림 학습에 들어올 때 main 브랜치의 최상위 폴더를 검색합니다. 공개 저장소이므로 파일 자체는 누구나 볼 수 있습니다.

각 항목에 `"free": true`를 지정하면 무료로 내려받아 모든 연습에 사용합니다. `false` 또는 생략한 항목은 일본어 문법 이용권에 포함됩니다. 앱 내장 32장과 별도로 신규 주제의 약 15~20%를 체험으로 권장합니다. 비교할 단어는 한 묶음으로 열고, 선택 퀴즈를 위해 서로 다른 읽기의 단어를 최소 2개 포함하세요.

1. 주제 폴더를 만들거나 기존 폴더를 선택합니다. 폴더명은 영문 소문자로 시작하는 영문 소문자, 숫자, 밑줄, 하이픈 조합으로 48자 이내입니다. move, daily의 그림은 앱 내장 전용이며 텍스트 원본은 아래 매니페스트 방식으로 관리합니다.
2. WebP와 같은 폴더의 lessons.json을 함께 커밋합니다. 아래 예시의 items에 그림마다 한 항목을 넣습니다. 파일명은 영문 소문자, 숫자, 밑줄, 하이픈을 사용합니다. 학습 기록은 폴더명과 파일명으로 연결되므로 기존 이름을 유지하세요.
3. order는 주제 순서, items 배열은 학습 순서입니다. title과 meaning의 ko와 en은 필수입니다. 앱은 등록된 언어별 번역을 우선 사용합니다. 지역 언어 코드(예: es-ES, es-419, zh-CN)가 있으면 해당 값을 우선 사용하며, 없으면 기본 언어 코드(예: es, zh)를 사용합니다. 두 키 모두 누락되거나 비어 있으면 영어를 기존 기기 내 ML Kit로 번역합니다. meaning에는 그림의 상황과 화자 관점이 드러나는 뜻을 적습니다. parts는 조사까지 붙인 문장 조각으로, 이어 붙이면 끝의 。를 제외한 sentence와 같아야 합니다. unit과 wordId는 앱 단어 학습에 해당 항목이 있을 때만 함께 넣습니다.

```json
{
  "schema": 1,
  "order": 8,
  "title": {"ko": "날씨", "en": "Weather", "ja": "天気", "fr": "Météo"},
  "items": [
    {
      "image": "weather_01_hareru.webp",
      "free": true,
      "word": "晴れる",
      "reading": "はれる",
      "meaning": {"ko": "하늘이 개다", "en": "The sky clears", "ja": "空が晴れる", "fr": "Le ciel se dégage"},
      "sentence": "空が晴れる。",
      "parts": ["空が", "晴れる"]
    }
  ]
}
```

같은 주제에서 비교할 항목에는 동일한 문자열 값의 `compare`를 넣습니다. 문장 조립에서 허용할 다른 어순은 마침표 없이 `alsoAccept` 문자열 배열로 추가합니다. 두 필드는 선택 사항입니다.

한 주제에 표기와 읽기가 서로 다른 단어를 2개 이상 넣으면 선택 퀴즈도 열립니다. 이미지 단독 추가분은 학습 정보가 생길 때까지 표시되지 않습니다. 한 장은 4 MiB, 가로·세로 각각 4096px 이하로 준비합니다. 업데이트가 실패하면 앱은 직전 다운로드를 사용합니다.

지원 언어 기본 코드는 en, ko, ar, zh, cs, nl, fi, fr, he, hi, hu, id, it, ja, nb, pl, pt, ro, ru, sk, es, th, tr, uk, vi입니다. 실제 앱에는 스페인어 지역 2개를 포함해 언어 선택 26개와 시스템 설정 옵션이 있습니다. 스페인어의 두 지역 선택은 공통 es 번역을 사용할 수 있습니다. 위 JSON 예시에는 구조 설명을 위해 번역 일부만 표시되어 있습니다. 학습 자료를 추가할 때 주제명과 뜻의 번역을 함께 등록하세요. 번역 수정은 동일한 이미지와 학습 ID를 유지하고 텍스트만 변경하면 됩니다.

## 콘텐츠 관리 기반 (reader 1)

기존 공개 앱은 Git 트리에서 최상위 `<topic>/lessons.json`만 찾아 읽습니다.
기존 5개 원격 주제는 계속 그 경로의 schema 1 파일을 단일 원본으로 사용합니다.
`move`, `daily`의 32개 WebP는 앱에 내장되어 있습니다.

신형 앱도 같은 주제 탐색 규칙을 사용하며, 선택적으로 루트의 `manifest.json`을 읽습니다.
매니페스트가 없으면 기존 운영 파일과 내장 텍스트를 사용합니다.
매니페스트가 있는 커밋에서는 지원 언어의 번역이 모두 있어야 하며, `bundled/move.json`, `bundled/daily.json`의 텍스트를
내장 그림에 적용합니다. 파일명 전체 집합이 앱 내장 ID와 같아야 합니다.
Git에는 이 두 주제의 WebP를 추가하지 않습니다.

- `schema`: 매니페스트 형식 버전(1).
- `contentId`: 고정값 `japan-story-pictures`.
- `minReader`: 필요한 콘텐츠 리더 버전(현재 1, 앱 버전 코드와 별개).
- `bundled`: 두 내장 주제 ID와 고정 JSON 경로의 매핑.
- `extensions`: 확장 파일 목록. 빈 배열도 유효하며 현재 복습 힌트 2개, 비교 그룹 48개, 그림 문법 주제 7개, 그림 이야기 3편을 선언합니다.

확장 디렉터리는 `extensions/review/`, `extensions/comparison/`,
`extensions/grammar/`, `extensions/stories/`입니다. 현재 복습 힌트, 비교 그룹, 그림 문법과 그림 이야기를 등록하며,
확장 항목을 추가할 때 매니페스트에 다음 형식으로 선언합니다.

```json
{"id":"review-example","type":"review","schema":1,"minReader":1,"path":"extensions/review/review-example.json"}
```

선언 파일의 공통 필드는 `schema: 1`, 동일한 `id`, 25개 언어의 `title`,
그리고 `pictureRefs`(예: `["move/move_01_hairu.webp"]`)입니다.
확장 ID는 영문 소문자로 시작하는 소문자, 숫자, 하이픈, 밑줄 최대 96자이며
전체 확장 목록에서 유일해야 합니다. 문제와 이야기의 영구 ID와 각 유형의
구체적인 데이터 및 실행 로직은 해당 기능을 구현하는 단계에서 정의합니다.
제목·번역·배열 순서·파일 해시 변경으로 ID를 바꾸지 마세요.
정답·선택지·해설·이야기가 참조하는 모든 그림 ID를 pictureRefs에 포함해야 하며,
앱에서 해당 참조 전체에 현재 구매 권한을 확인합니다. 각 기능 리더는 실제 정답·선택지·해설·이야기 필드의 참조 집합이 선언과 일치하는지 추가로 검증해야 합니다.
지원하지 않는 종류와 버전의 확장 항목은 앱이 건너뜁니다.
최상위 `extensions/lessons.json` 및 `bundled/lessons.json`은 만들지 마세요.

### 추가·갱신과 로컬 검사

기존 텍스트를 수정하거나 원격 주제를 추가할 때는 해당 주제의 schema 1 파일을
편집하고 25개 언어의 제목·뜻을 준비합니다. 기존 그림 키와 영구 ID를 유지하세요.
새 유형의 실제 학습 화면에는 별도의 앱 구현이 필요합니다. 원격 파일은 데이터로만 읽습니다.

Python 3.9 이상과 Pillow가 필요합니다. 저장소 루트에서 실행합니다.

```sh
python3 -m pip install Pillow
python3 tools/validate.py --app ../StudioJa
python3 tools/validate.py --app ../StudioJa --baseline
python3 tools/validate.py --app ../StudioJa --sync-bundled
```

일반 검사는 향후 정상적인 원격 주제 추가를 허용합니다. `--baseline`은 초기 7개
주제의 112장, 무료 49장을 재확인할 때만 사용합니다. `--sync-bundled`는 검증
통과 후 두 내장 JSON 사본을 갱신하므로 앱 저장소 diff도 확인하세요.
검증 도구는 ID, 경로, 파일, WebP 실제 디코딩 및 크기, 번역 존재, 문장 조각,
대체 정답의 조립 가능 여부, 단어장 링크, 확장 참조를 검사합니다.
번역 의미·자연스러움 및 교육적 정답 여부는 언어 검수가 필요합니다.

앱은 한 커밋의 Git 트리와 blob 해시를 사용하며 검증된 JSON과 WebP를 해시별로
재사용합니다. 구매 권한에 따라 필요한 이미지 파일만 다운로드합니다. 잠긴 그림은 Git 트리의 경로·크기를 먼저 검사하고, 실제 WebP 형식은 다운로드 시 확인합니다. 갱신 실패
시 마지막 정상 카탈로그와 내장 학습을 유지합니다. 공개 저장소에는 공개 가능한
학습 콘텐츠와 검증 코드만 저장합니다. 사용자 학습 상태와 구매 정보는 앱 내부에
보관합니다.

### 복습 확장 (reader 1)

복습 힌트는 기존 그림 한 장과 연습 유형 하나(`choose`, `listen`, `build`)를 참조합니다.
추가 필드는 `pictureId`(`pictureRefs`의 유일한 원소), `exercise`, 25개 언어의 `hint` 객체입니다.
그림과 연습 유형의 조합별로 힌트를 하나만 등록할 수 있습니다.
확장 ID는 부가 콘텐츠의 영구 ID입니다. 힌트 추가·수정·삭제 시 일반 복습 문제의 그림/유형 ID와 개인 일정은 유지됩니다.

일반 복습 문제는 기존 lessons.json에서 구성하고 정답 및 모든 후보의 현재 접근 권한을 확인합니다.
개인별 정오답, 제출 기록 및 복습 일정은 앱 내부에 저장합니다.

무료 단어 선택 예시는 `move-entry-hint`, 이용권 문장 조립 예시는 `give-borrow-hint`입니다.
그림 파일과 일본어 원문은 기존 학습 파일에서 참조합니다.

### 비교 학습 확장 (reader 1)

현재 48개 비교 그룹을 `extensions/comparison/`에 등록합니다. 그룹의 식별자는
`topicId`와 `compare`의 조합이며, 다른 주제의 같은 compare 값은 독립적입니다.
각 그룹 파일은 다음 필드를 추가합니다.

- `topicId`, `compare`: 기존 주제와 해당 그룹의 값(문자열).
- `pictureRefs`: 그룹 전체의 기존 그림 키. 부분 그룹은 허용하지 않습니다.
- `title`: 장면별 기존 뜻을 활용한 25개 언어의 비교 제목.
- `scenes`: 그림 키 `pictureId`와 원문에서 강조할 문자열 배열 `highlight`.
  일본어 문장, 읽기, 뜻은 기존 주제 파일에서 조회합니다.
- `explanation`: 핵심 차이와 문제 선택 근거 또는 설명형 활동의 이유를 담은 25개 언어 객체.
- `mode`: `listen`(듣고 그림 선택), `sentence`(맥락에 맞는 일본어 문장 선택),
  `explain`(그림과 예문 비교, 채점 없음).
- `question`: 채점형에서만 사용. 영구 문제 `id`, 고유한 그림 키 배열
  `options`, 그 안의 `answerId`. 보기 위치와 순서에 관계없이 ID로 채점합니다.

예를 들어 `compare-give-ageru`는 같은 전달에 대한 3가지 시점을 다루고
`compare-give-ageru-practice`는 받는 사람을 주어로 한 문장을 고르는 문제입니다.
`compare-move-hairu`는 정지 그림으로 방향을 확정하기 어려워 설명형으로 둡니다.
대체 답을 허용해야 하는 그림은 시각 선택 문제로 강제하지 말고, 의미·주어 등 충분한
문맥이 있는 문장 문제 또는 설명형을 선택합니다.

한 그룹의 그림 모두를 실제로 내려받을 수 있고 이용 권한이 있는 경우에만 비교
학습을 개방합니다. 현재는 48그룹 중 17그룹(채점형 12개)이 무료로 완결 가능합니다.
기존 두 내장 주제의 9그룹은 `--sync-bundled`로 앱의
`illustrations/comparisons.json`에 동기화합니다. 이 사본은 네트워크에 연결되지
않거나 운영 콘텐츠에 아직 비교 확장이 없을 때 사용합니다.
그림 원본 파일명, 예문 또는 번역을 수정해도 기존 확장 및 문제 ID는 유지하세요.
검증기는 그룹 전체 참조, 중복 장면·보기·문제 ID, 누락 정답, 일본어 강조 문자열,
25개 언어 및 내장 사본의 일치를 검사합니다.

### 그림 문법 확장 (reader 1)

`extensions/grammar/grammar-<topic>.json`의 7개 payload에 초기 112문제를 등록한다.
기존 lessons.json과 그림 키는 그대로 사용한다. 공통 필드 이외에 다음 필드를 둔다.

- `rules`: 영구 문법 항목 ID별 객체. `instruction`, `explanation`은 각각 25개 언어 객체다.
  문제에서 같은 ruleId를 재사용하며 여러 주제에서 같은 ID의 내용은 일치해야 한다.
- `questions`: 각 문제의 영구 `id`, `pictureId`, `ruleId`, `format`, `context`,
  `prompt`, `options`, `parts`, `accepted`, `sentence`, `reading`, `translation`을 포함한다.
  context와 translation은 25개 언어 객체다. 원본 그림 의미는 문맥으로 재사용할 수 있고,
  시제·희망·가능·의지처럼 의미가 변하는 문장은 해당 번역을 작성한다.
- blank/choice는 prompt에 한 개의 전각 빈칸(`＿`)을 두고 options로 채운다. build는
  parts의 각 위치를 한 번씩 사용한다. 사용하지 않는 배열은 빈 배열이며 build의 prompt는 빈 문자열이다.
  accepted는 종결 마침표 없이 완성된 모든 허용 문장, sentence와 reading은 대표 정답과 전체 읽기다.
  대표 정답의 마침표를 제외한 문장은 반드시 accepted에 포함한다.
- 모든 문제는 한 장만 참조하며 그룹의 pictureRefs는 실제 question.pictureId 집합과 일치해야 한다.
  앱은 각 문제의 그림 접근 가능 여부와 파일 존재를 따로 확인하므로 무료/유료가 섞인 주제에서도
  접근 가능한 문제를 풀 수 있다. 보기와 해설은 텍스트이며 추가 그림을 참조하지 않는다.
- 예: `grammar-move-03-noru`, `grammar-give-03-ageru`. ID는 번역·배열 순서와 독립적이며
  파일명을 유지한다. 개인 복습 키는 그림 ID, grammar 유형, 영구 문제 ID를 사용한다.
  문항 형식 변경에도 개인 일정 키는 유지된다.

내장 move/daily 문법 payload는 검증기의 `--sync-bundled`로 앱의 grammars.json에 반영한다.
원격 문법 파일이 없거나 미지원일 때도 내장 문법을 제공한다. 일반/기준 검사는 문제 ID, 참조,
공통 규칙의 일치, 실제 보기/조각을 통한 허용 답안 구성, 번역 존재와 영어 복제 여부를 확인한다.
일본어 의미·자연스러움과 현지 언어 표현은 별도의 언어 검수 대상이다.

### 연속 그림 이야기 확장 (reader 1)

현재 `extensions/stories/story-morning.json`, `story-train.json`,
`story-friend.json`을 등록합니다. 각 편은 기존 WebP 4장을 사용합니다.
아침 준비와 전철 이야기는 내장 무료 그림만 사용하며 친구 이야기는 전체
참조가 현재 이용권으로 열리고 파일이 준비된 경우 이용할 수 있습니다.

- 공통 `id`, `schema`, `title`, `pictureRefs` 외에 `introduction`(25개 언어의
  줄거리), `scenes`, `orderQuestionId`, `questions`을 사용합니다.
- `scenes` 배열은 이야기 순서입니다. 각 객체의 영구 `id`, 기존 `pictureId`,
  이야기 전용 일본어 `sentence`, `reading`, 25개 언어의 `meaning`을 등록합니다.
  `pictureRefs`는 장면의 그림 집합과 일치해야 합니다. 기본 lessons 원문은 유지합니다.
- `questions`에는 최소 두 개의 영구 `id`, 일본어 `prompt`, 정답 장면 `answerId`,
  근거 문장의 25개 언어 `evidence`를 둡니다. 모든 장면이 보기 후보입니다.
  순서 문제는 명시된 시간 연결 표현을 근거로 scenes 배열과 비교합니다.
- 예를 들어 `story-morning`의 장면 `story-morning-okiru`는
  `daily/daily_01_okiru.webp`를 참조합니다. `story-morning-after-waking`의
  정답은 `story-morning-migaku`입니다. 텍스트 수정이나 순서 변경에도 ID를 유지합니다.
- 현지화와 실제 장면 연결, 일본어 문체, 의미상 유일한 정답은 작성자와 언어 검수자가 확인합니다.

관리자는 원본 JSON과 매니페스트를 함께 수정하고 다음 명령을 실행합니다.

```sh
python3 tools/validate.py --app ../StudioJa --sync-bundled
python3 tools/validate.py --app ../StudioJa --baseline
```

내장 그림만 참조하는 이야기의 사본은 앱의 `illustrations/stories.json`에 동기화됩니다.
신규 콘텐츠를 추가하는 경우 기준 수량 검사 대신 일반 검사를 사용합니다.
공개 전에는 앱의 로컬 Git 응답 통합 테스트부터 통과시키고, 구형 앱이 읽는
최상위 주제 lessons.json의 schema 1과 파일 경로를 유지합니다. 이후 검증한
콘텐츠 전체와 manifest를 동일한 커밋으로 공개하고 해당 내장 사본을 포함한 앱을
준비합니다. 실패 시 새 콘텐츠를 제거하는 임의 변경 대신 직전 정상 커밋의
manifest 및 해당 payload를 함께 복원하여 새 정상 커밋으로 공개합니다.
앱은 검증되지 않은 갱신을 적용하지 않으며 기존 이미지 blob과 개인 영구 ID 기록을 재사용합니다.
