package com.astramonitor.backend.ml;

import com.astramonitor.backend.dto.request.HealthReadingRequestDto;
import org.springframework.stereotype.Component;
import org.springframework.web.client.RestClient;

@Component
public class MLClient {

        private final RestClient restClient;

    public MLClient() {
        this.restClient = RestClient.builder()
                .baseUrl("http://127.0.0.1:8000")
                .build();
    }

    public MLPredictionResponse predict(HealthReadingRequestDto request, java.time.LocalDateTime timestamp) {
        System.out.println("Calling ASTRA ML API...");

        MLPredictionResponse response = restClient.post()
                .uri("/predict")
                .body(java.util.Map.of(
                        "astronautId", request.getAstronautId(),
                        "heartRate", request.getHeartRate(),
                        "spo2", request.getSpo2(),
                        "temperature", request.getTemperature(),
                        "stressLevel", request.getStressLevel() * 10,
                        "recordedAt", timestamp.atOffset(java.time.ZoneOffset.UTC).toString(),
                        "dataSource", "simulated"))
                .retrieve()
                .body(MLPredictionResponse.class);

        System.out.println("ML Prediction received: " + response);

        return response;
    }
}
