package com.xenova.backend.vision.application;

import com.xenova.backend.vision.infrastructure.VisionProperties;
import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

/**
 * Shares one Jetson connection among all browsers: at most one upstream request per
 * minInterval (200 ms = the Jetson's 5 Hz limit), however many people watch the page.
 */
@Service
public class VisionSnapshotService {

    public enum Status { OK, NOT_CONFIGURED, UNAVAILABLE }

    public record Snapshot(Status status, byte[] jpeg, Instant capturedAt) {
    }

    private final CameraSnapshotPort camera;
    private final Duration minInterval;
    private final Clock clock;
    private Snapshot last;
    private Instant lastAttempt;

    @Autowired
    public VisionSnapshotService(CameraSnapshotPort camera, VisionProperties properties) {
        this(camera, properties.minInterval(), Clock.systemUTC());
    }

    VisionSnapshotService(CameraSnapshotPort camera, Duration minInterval, Clock clock) {
        this.camera = camera;
        this.minInterval = minInterval;
        this.clock = clock;
    }

    public synchronized Snapshot current() {
        if (!camera.configured()) return new Snapshot(Status.NOT_CONFIGURED, null, null);
        Instant now = clock.instant();
        if (lastAttempt != null && Duration.between(lastAttempt, now).compareTo(minInterval) < 0 && last != null) {
            return last; // reuse: callers within the same 200 ms window share one Jetson request
        }
        lastAttempt = now;
        try {
            last = new Snapshot(Status.OK, camera.fetchSnapshot(), now);
        } catch (CameraSnapshotPort.CameraUnavailableException error) {
            last = new Snapshot(Status.UNAVAILABLE, null, null);
        }
        return last;
    }
}
