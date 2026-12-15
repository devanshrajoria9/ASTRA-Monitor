FROM maven:3.9-eclipse-temurin-21 AS build
WORKDIR /src
COPY pom.xml .
COPY src ./src
RUN mvn -B -ntp -DskipTests package && cp target/*.jar /api.jar

FROM eclipse-temurin:21-jre-jammy AS jre
FROM python:3.12-slim-bookworm
ENV JAVA_HOME=/opt/java/openjdk PATH="/opt/java/openjdk/bin:${PATH}" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
WORKDIR /app
COPY ml/requirements.txt ./ml/
RUN pip install --no-cache-dir --only-binary=:all: -r ml/requirements.txt
COPY ml ./ml
COPY --from=jre /opt/java/openjdk /opt/java/openjdk
COPY --from=build /api.jar .
COPY start.py .
USER 10001:10001
RUN java -version && cd ml && python -c "import app; r=app.predict(app.HealthData(astronautId=1,heartRate=80,spo2=99,temperature=36.8,stressLevel=30)); assert r['anomalyDetected']==(r['anomalyScore'] < r['threshold'])"
CMD ["python3","-u","start.py"]
