package com.astramonitor.backend;

import java.io.IOException;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.boot.context.event.ApplicationReadyEvent;
import org.springframework.context.event.EventListener;
import org.springframework.core.io.ClassPathResource;
import org.springframework.stereotype.Component;
import jakarta.annotation.PreDestroy;

@Component
public class DemoSimulator {
    private static final Logger log = LoggerFactory.getLogger(DemoSimulator.class);
    private Process worker;

    @EventListener
    public void start(ApplicationReadyEvent event) {
        if (System.getenv("RAILWAY_PROJECT_ID") == null ||
            !"true".equalsIgnoreCase(System.getenv().getOrDefault("ASTRA_DEMO_ENABLED", "true"))) return;
        var env = event.getApplicationContext().getEnvironment();
        String port = env.getRequiredProperty("local.server.port");
        var builder = new ProcessBuilder("python3", "-u", "-")
                .redirectOutput(ProcessBuilder.Redirect.INHERIT)
                .redirectError(ProcessBuilder.Redirect.INHERIT);
        var vars = builder.environment();
        vars.put("ASTRA_API_BASE", "http://127.0.0.1:" + port);
        vars.putIfAbsent("ASTRA_ROUNDS", "60");
        vars.keySet().removeIf(key -> !key.startsWith("ASTRA_") && !key.equals("PATH"));
        try (var script = new ClassPathResource("Simulator.py").getInputStream()) {
            worker = builder.start();
            try (var input = worker.getOutputStream()) {
                script.transferTo(input);
            }
            worker.onExit().thenAccept(p -> log.info("ASTRA simulator exit code {}", p.exitValue()));
        } catch (IOException ex) {
            log.error("Cannot start ASTRA demo simulator", ex);
        }
    }

    @PreDestroy
    public void stop() {
        if (worker != null && worker.isAlive()) worker.destroy();
    }
}
