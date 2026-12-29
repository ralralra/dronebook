# AI 드론 코딩 학생용 실습 폴더

이 폴더를 그대로 학생에게 나누어 줍니다. 파이참에서 **이 `학생용` 폴더를 열면** 1권과 2권 실습을 모두 할 수 있습니다.

## 폴더 구성

```
학생용/
├─ README.md          ← 지금 읽는 파일
├─ requirements.txt   ← 설치할 라이브러리 목록
├─ 1권/               ← AI 드론 데이터 코딩
│   ├─ 실습/          ← 단원별 실습 노트 (AI드론데이터코딩_1~4단원_실습.ipynb, 부록7_실습.ipynb)
│   ├─ 저장/          ← 노트가 만든 파일(그래프, CSV, 지도)이 저장되는 곳
│   └─ data/          ← 수업에 쓰는 실제 데이터(드론 민원, 비행 기록, 부록 7의 titanic.xls 등)
└─ 2권/               ← AI 드론 지능형 제어
    ├─ 실습/          ← 단원별 실습 노트 (AI드론지능형제어_1~4단원_실습.ipynb, 부록6_실습.ipynb)
    ├─ 저장/
    └─ data/
```

노트는 `실습` 폴더에서 실행되므로, 코드에서는 데이터를 `../data/`에서 읽고 결과를 `../저장/`에 씁니다. 폴더 이름이나 위치를 바꾸지 않습니다.

## 처음 한 번만: 설치

1. 파이썬 3.11을 설치합니다(python.org). 3.12 이상에서 `pkg_resources` 오류가 나면 `pip install setuptools`를 실행합니다.
2. 파이참을 설치하고, 파일(File) → 열기(Open)로 이 `학생용` 폴더를 엽니다.
3. 파이참 아래쪽 **터미널(Terminal)** 에 다음 한 줄을 입력합니다.

```
pip install jupyter codrone-sim font-setup pandas openpyxl xlrd matplotlib folium scikit-learn
```

`pip install -r requirements.txt`로 설치해도 같습니다. 실기체(코드론에듀)를 날릴 때는 `pip install codrone-edu`를 더 설치합니다.

| 설치하는 이름 | 코드에서 불러오는 이름 | 하는 일 |
|---|---|---|
| codrone-sim | `from drone_sim import *` | 가상 드론 |
| font-setup | `import font_setup` | 그래프 한글 글꼴 |
| codrone-edu | `from codrone_edu.drone import *` | 실기체 드론 |
| scikit-learn | `import sklearn` | 기계학습 |

## 수업 시간에

1. `1권/실습`(또는 `2권/실습`)에서 오늘 단원의 노트를 엽니다.
2. 맨 위 **설치 확인 셀**부터 위에서 차례로 실행합니다(▶ 단추 또는 Shift + Enter).
3. 소단원마다 **◆ 함수 익히기**에서 새 문법을 먼저 연습하고, 교재 예제로 넘어갑니다. `____` 자리와 빈칸을 채워 실행합니다.
4. 멈추지 않는 셀은 노트 위쪽의 ■(Interrupt) 단추로 멈춥니다.
5. 만든 파일은 `저장` 폴더에 남습니다. 노트를 다시 열면 변수는 사라지므로 설치 확인 셀부터 다시 실행합니다.
