package com.xenova.backend.vision.infrastructure;

import java.time.Duration;
import org.springframework.boot.context.properties.ConfigurationProperties;

/**
 * Jetson read-only camera HTTP (vehicle/Jetson docs/runtime-video.md).
 * An empty base URL means the camera is not configured and the API answers 503.
 */
@ConfigurationProperties(prefix = "xenova.vision")
public record VisionProperties(
        String baseUrl,
        Duration connectTimeout,
        Duration requestTimeout,
        Duration minInterval) {

    public VisionProperties {
        baseUrl = baseUrl == null ? "" : baseUrl.trim().replaceAll("/+$", "");
        connectTimeout = connectTimeout == null ? Duration.ofSeconds(1) : connectTimeout;
        requestTimeout = requestTimeout == null ? Duration.ofSeconds(1) : requestTimeout;
        // Jetson serves at most 5 frames/s per client (200 ms); never ask faster than that.
        minInterval = minInterval == null || minInterval.compareTo(Duration.ofMillis(200)) < 0
                ? Duration.ofMillis(200) : minInterval;
    }

    public boolean configured() {
        return !baseUrl.isEmpty();
    }
}
