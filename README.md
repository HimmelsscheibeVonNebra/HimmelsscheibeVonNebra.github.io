# HimmelsscheibeVonNebra.github.io

[컴퓨터공학 강의·실습 안내](https://himmelsscheibevonnebra.github.io/)를 제공하는 GitHub Pages 저장소입니다.

과목별 자료, 브라우저 실습실, 조직의 공개 저장소 목록은 `index.html`에서 관리합니다.

`courses/` 의 과목 페이지는 과목 폴더의 Markdown 원고에서 `tools/build_course.py` 로 만듭니다(목록은 `tools/courses.json`, 원고 형식은 `tools/AUTHORING.md`). 디자인은 [인공지능 개론](https://himmelsscheibevonnebra.github.io/introduction-of-artificial-intelligence/)과 같고, 실습 페이지는 Python Language·C Language의 v86 게스트를 부팅해 주차별 예제를 터미널에서 실행합니다.

`index.html`은 한국어와 영어를 함께 담고 있습니다. 모든 글은 `<span lang="ko">`와 `<span lang="en">`의 쌍으로 들어 있고, `<html data-lang>`이 보일 쪽을 고릅니다(우측 상단 EN / 한국어 스위치, 선택은 브라우저에 저장). 글을 고칠 때는 두 쪽을 함께 고칩니다. JavaScript가 없으면 한국어로 보입니다.
