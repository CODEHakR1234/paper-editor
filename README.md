PDF 문단 이미지 추출기

PDF 논문을 업로드하면 페이지의 문단(문단처럼 보이는 텍스트 블록)을 잘라 이미지(PNG)로 저장합니다. PyMuPDF의 블록 정보를 이용한 간단한 휴리스틱으로 동작합니다.

설치 및 실행

1) 가상환경 생성 및 활성화

```bash
cd "/Users/ihagmyeong/Documents/production/paperEditor"
python3 -m venv .venv
source .venv/bin/activate
```

2) 의존성 설치

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

3) 앱 실행

```bash
python app.py
```

macOS에서 첫 실행 시 GUI가 뜹니다.

사용법
- PDF 파일을 선택하고 출력 폴더를 지정합니다.
- DPI(해상도), 최소 글자수, 최소 블록 높이(pt), 패딩 확장(pt)을 필요에 따라 조정합니다.
- 헤더/푸터 무시 옵션을 켜면 페이지 상/하단의 짧은 블록을 배제합니다.
- 실행을 누르면 `PDF이름_p페이지_b블록.png` 형식으로 이미지가 저장됩니다.

참고
- 이 도구는 블록 단위(문단처럼 보이는 텍스트 박스)를 기준으로 잘라냅니다. 논문 레이아웃에 따라 완벽하지 않을 수 있습니다.
- 너무 짧은 텍스트(기본 20자 미만)나 매우 얇은 블록은 제외합니다.
- 필요 시 휴리스틱(예: 헤더/푸터 비율, 최소/최대 크) 값을 조정해보세요.

