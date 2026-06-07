# PickFlix - Smart Recommendation System

영화와 음악을 장르, 감독, 가수 등 다양한 키워드로 검색하면 Top 5를 추천해주는 웹 앱입니다.

## Visual Studio 2022에서 실행하기

### 1. 프로젝트 열기
- Visual Studio 2022를 열고 `PickFlix.pyproj` 파일을 엽니다
- 또는 `File > Open > Project/Solution`에서 선택

### 2. Python 환경 설정
- Solution Explorer에서 "Python Environments"를 우클릭
- "Add Environment..." 선택
- "pip"를 선택하고 requirements.txt로 패키지 설치

또는 터미널에서:
```
pip install -r requirements.txt
```

### 3. API 키 설정
1. `env_example.txt` 파일을 복사하여 `.env` 파일로 이름 변경
2. 각 API 키를 입력:
   - **TMDB API Key**: https://www.themoviedb.org/settings/api 에서 발급
   - **Spotify Client ID/Secret**: https://developer.spotify.com/dashboard 에서 발급

### 4. 실행
- F5 (Debug) 또는 Ctrl+F5 (Run without debugging)
- 브라우저에서 http://127.0.0.1:5000 접속

## 기능
- 영화 장르별 추천 (액션, SF, 로맨스 등)
- 감독/배우 이름으로 영화 추천 (봉준호, Nolan 등)
- 음악 장르별 추천 (K-Pop, Jazz, Lo-Fi 등)
- 가수/아티스트 이름으로 음악 추천 (BTS, Coldplay 등)
- 자유 키워드 검색

## 기술 스택
- Backend: Python + Flask
- Frontend: HTML + CSS + JavaScript
- APIs: TMDB (영화), Spotify (음악)
