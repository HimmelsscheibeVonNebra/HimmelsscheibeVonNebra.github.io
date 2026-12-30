# courses/ 과목 원고 작성 규칙

`courses/<slug>/` 의 HTML 은 과목 폴더의 Markdown 원고에서 `tools/build_course.py` 로 만든다.
페이지의 디자인은 인공지능 개론(introduction-of-artificial-intelligence)과 같고(`courses/_site/css/style.css`), 실습 페이지는 같은 도메인의
Python Lab 게스트를 v86 으로 부팅해 그 주차의 `lab.py` 를 `~/weekNN` 에 넣는다(`courses/_site/js/course-lab.js`).
과목과 원고 폴더의 짝은 `tools/courses.json` 에 적는다. 본보기 원고:

- `/home/mgkyung/lectures/computer_architecture/README.md` (강의계획서)
- `/home/mgkyung/lectures/computer_architecture/week03/` (`session1_theory.md`, `session2_lab.md`, `lab.py`)
- `/home/mgkyung/lectures/computer_network/week05/`, `/home/mgkyung/lectures/discrete_mathematics/week04/` (다른 분야의 예)

## 원고 폴더

```
<원고 폴더>/
  README.md                  강의계획서
  week01/ … weekNN/          주차마다
    session1_theory.md       이론 교안 (2시간)
    session2_lab.md          실습 교안 (2시간)
    lab.py                   실습 페이지의 가상 머신에서 실행되는 실습 코드
```

주차 폴더의 다른 `.py`·`.c` 파일도 같은 가상 머신의 예제가 된다(`.c` 가 있으면 C Lab 게스트). 같은 이름의 `.md`
(`experiment-01.md` ↔ `experiment-01.py`)는 그 예제의 안내가 되고, 그 밖의 `.md`(`README.md`)는 실습 페이지 아래에 붙는다.
▶ 단계를 직접 정하려면 `tools/courses.json` 의 그 과목에 `weeks.weekNN.examples[].steps` 를 적는다.

## 그림

생성기가 주차마다 그림을 그려 주차 폴더에 넣는다(`tools/figures.py`). 이론 교안에 `fig-concept.png`(개념 흐름)와
`fig-plan.png`(수업 지도), 실습 교안에 `fig-code.png`(첫 예제의 호출 그래프)와 `fig-run.png`(실행 결과)가 실린다.
그림의 글자는 원고·코드·실제 출력에서만 온다. 글자가 상자를 넘치면 빌드가 "그림 경고"를 낸다.

## README.md (강의계획서)

```
# 과목 이름

## 교재와 구성
(무엇을 바탕으로, 어떤 순서로 가르치는지 2~3문단. 실습 방식도 한 문장.)

## 강의계획
- 선수 지식 — …
- 수업 구성 — N주, 주당 이론 2시간과 실습 2시간
- 학습 목표 — …
- 평가 초안 — …

| 주차 | 주제 | 범위 | 이론 | 실습·평가 |
|---|---|---|---|---|
| 1 | [주제](week01/session1_theory.md) · [실습](week01/session2_lab.md) | 범위 | 이론에서 다루는 것 | 실습에서 하는 일 |
```

주차마다 표에 한 줄. 링크는 위 꼴 그대로 쓴다 (생성기가 `.md` → `.html` 로 바꾸고 "실행" 링크를 붙인다).

## session1_theory.md

```
<!-- concept: 라벨 = 값 | 라벨 = 값 | 라벨 = 값 :: 그림 아래에 붙는 설명 한 문장(…합니다 체). -->
# 3주차 · 주제

이론 2시간 · [실습 교안](session2_lab.md)

**범위** — (교재 장·절, 또는 읽을 문서·소스 파일)

## 학습 목표
- 2~3개, 관찰 가능한 동사로 ("설명한다", "계산한다", "추적한다")

## 이론 1교시 · 소제목
(2~3문단. 정의, 규칙, 왜 그런지. 필요하면 짧은 코드·표.)

## 이론 2교시 · 소제목
(2~3문단)

## 판서 예제
1. 구체적인 값이 들어간 예제 3~4개. lab.py 가 검산하는 값과 같은 예를 쓴다.

[← 2주차](../week02/session1_theory.md) · [강의계획서](../README.md) · [4주차 →](../week04/session1_theory.md)
```

- 첫 줄 concept: 그 주의 핵심을 "입력 → 처리 → 결과" 같은 세 칸 흐름으로 요약한다. 정확히 3칸,
  라벨 12자·값 26자 이내. 그림에 들어가는 글자이므로 짧고 구체적으로 (예: `명령어 = addi a0, a0, -1`).
  칸과 설명은 공백을 둔 ` :: ` 로 나눈다. 값 없이 라벨만 쓴 칸(`동치관계 | 동치류 | 합치기`)도 된다.
- 1주차에는 "←" 링크를, 마지막 주차에는 "→" 링크를 뺀다.

## session2_lab.md

```
# 3주차 실습 · 주제

실습 2시간 · [이론 교안](session1_theory.md)

## 따라 하기 · 30분
(무엇을 먼저 손으로 해 보고 무엇을 실행해 확인하는지. 위의 ▶ 버튼으로 lab.py 를 돌린다고 안내.)

```sh
python3 lab.py
```

## 개인 과제 · 70분
1. 3개. lab.py 의 값을 바꾸거나 함수를 고쳐서 확인하는 과제. 무엇을 기록할지 분명히.

## 풀이와 정리 · 20분
(과제의 답과 핵심 값. 실제 실행 결과와 맞아야 한다.)

## 제출물
(한두 문장)

[강의계획서](../README.md)
```

## lab.py

- 브라우저 안의 v86 가상 머신(Python Lab 게스트, Python 3.14)에서 **표준 라이브러리만으로** 실행된다. 파일·네트워크·
  스레드·프로세스·`sqlite3`·`input()` 을 쓰지 않는다. 20~70줄. 에뮬레이터는 실제 PC보다 수십 배 느리므로
  내 컴퓨터에서 0.1초 안에 끝나는 계산량으로 한다. 페이지의 "실행 결과"는 생성기가 원본을 실제로 실행해 싣는다.
- 과목의 대상이 파이썬이 아니어도(C, 어셈블리, Java, SQL, Docker, RTOS …) 실습은 그 **동작을 단순화한 파이썬 모형**으로
  한다: 작은 인터프리터, 상태 기계, 자료구조, 스케줄러 시뮬레이터, 페이지·B-트리 모형 등. 교안 본문에는 원래 언어의
  코드를 보여 주고, lab.py 는 그 동작을 추적·검산한다. 모형이 실제와 다른 점은 교안에 한 문장으로 밝힌다.
- 중간 과정을 `print` 로 보여 준다 (표·추적 로그 4줄 이상). 핵심 결과는 `assert` 로 검사하고, 마지막 줄에
  `print("PASS …한 줄 요약")` 을 찍는다.
- 학생이 값을 바꿔 다시 돌릴 수 있게 입력은 위쪽에 상수로 둔다. 주석과 출력은 한국어.

## 내용

- 과목 폴더에 이미 있는 강의계획·슬라이드·설계 문서를 **먼저 읽고** 그 주차 구성과 범위를 따른다. 없는 부분만 새로 짠다.
- 문체는 "~한다/~이다". 간결하게. 이모지 없음. 본보기 정도의 분량(이론 교안 35~60줄, 실습 교안 20~30줄)이면 된다.
- **사실만 쓴다.** 교재 쪽수, 소스 파일의 줄 번호, 버전별 세부 사항처럼 확인할 수 없는 것은 쓰지 않는다.
  폴더의 자료에 있는 것은 그대로 쓰고, 없으면 장·절 이름이나 파일·함수 이름 수준까지만 적는다.
- 판서 예제와 풀이의 숫자는 lab.py 의 실제 출력과 일치해야 한다. 쓰고 나서 실행 결과를 읽고 맞춘다.

## 확인과 생성

```sh
PY=/home/mgkyung/lectures/statistics/.venv/bin/python
cd /home/mgkyung/lectures/HimmelsscheibeVonNebra.github.io
$PY tools/check_course.py <원고 폴더>          # "문제 없음" 이 나올 때까지
$PY tools/build_course.py <slug>               # courses/<slug>/ 생성 (tools/courses.json 에 있는 과목)
$PY tools/build_course.py --all                # 모든 과목
node tools/guest_test.mjs <slug>               # 예제를 실습 페이지와 같은 v86 게스트에서 실제로 실행
```

로컬에서 볼 때는 `/python-language/`, `/c-language/` 이 같은 서버에 있어야 가상 머신이 뜬다 (실습실 저장소의 사본을 그 이름으로 둔다).
