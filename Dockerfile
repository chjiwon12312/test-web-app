# Python 3.12 기반 이미지 사용
FROM python:3.12-slim

# 컨테이너 내부 작업 디렉터리
WORKDIR /app

# 패키지 설치 파일 복사
COPY requirements.txt .

# Python 패키지 설치
RUN pip install --no-cache-dir -r requirements.txt

# 프로젝트 파일 전체 복사
COPY . .

# Flask 애플리케이션 포트
EXPOSE 5000

# Gunicorn으로 웹 애플리케이션 실행
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "app:app"]
