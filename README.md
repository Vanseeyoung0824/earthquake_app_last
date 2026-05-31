# 🌍 세계 지진 위험도 분석 시스템

위도와 경도를 입력하면 USGS 실시간 지진 데이터를 기반으로 해당 지역의 지진 위험도를 분석해주는 웹 앱입니다.

## 주요 기능

- 📍 위도/경도 입력으로 원하는 지점 분석
- 📡 USGS Earthquake Catalog API로 최근 30일 실시간 데이터 수집
- 🗺️ Leaflet 기반 인터랙티브 지도 시각화 (색상별 규모 표시)
- 📊 총 횟수, 최대 규모, 평균 규모, 강진 횟수 통계 카드
- 📋 상세 지진 목록 테이블 제공

## 로컬 실행 방법

```bash
# 1. 저장소 클론
git clone https://github.com/<your-username>/earthquake-risk-analyzer.git
cd earthquake-risk-analyzer

# 2. 패키지 설치
pip install -r requirements.txt

# 3. 앱 실행
streamlit run app.py
```

## Streamlit Cloud 배포 방법

1. 이 저장소를 GitHub에 Push
2. [share.streamlit.io](https://share.streamlit.io) 접속 후 로그인
3. **New app** → 저장소 선택 → `app.py` 선택 → **Deploy**

## 데이터 출처

- [USGS Earthquake Hazards Program](https://earthquake.usgs.gov/fdsnws/event/1/)
- 지도: Leaflet / CartoDB Positron

## 기술 스택

| 항목 | 사용 기술 |
|------|----------|
| 프레임워크 | Streamlit |
| 지도 | Folium + streamlit-folium |
| 데이터 | USGS FDSN Web Services API |
| 언어 | Python 3.10+ |
