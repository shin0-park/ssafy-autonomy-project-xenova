package com.xenova.backend.vision.application;

import static org.assertj.core.api.Assertions.assertThat;

import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.time.ZoneOffset;
import java.util.concurrent.atomic.AtomicInteger;
import org.junit.jupiter.api.Test;

class VisionSnapshotServiceTest {

    static final byte[] JPEG = {(byte) 0xff, (byte) 0xd8, 1, 2};

    static class FakeCamera implements CameraSnapshotPort {
        boolean configured = true;
        boolean fail;
        final AtomicInteger calls = new AtomicInteger();

        @Override
        public boolean configured() {
            return configured;
        }

        @Override
        public byte[] fetchSnapshot() throws CameraUnavailableException {
            calls.incrementAndGet();
            if (fail) throw new CameraUnavailableException("down");
            return JPEG;
        }
    }

    static class MutableClock extends Clock {
        Instant now = Instant.parse("2026-11-16T00:00:00Z");

        @Override
        public ZoneOffset getZone() {
            return ZoneOffset.UTC;
        }

        @Override
        public Clock withZone(java.time.ZoneId zone) {
            return this;
        }

        @Override
        public Instant instant() {
            return now;
        }
    }

    @Test
    void browsersWithinTheJetsonIntervalShareOneUpstreamRequest() {
        FakeCamera camera = new FakeCamera();
        MutableClock clock = new MutableClock();
        VisionSnapshotService service = new VisionSnapshotService(camera, Duration.ofMillis(200), clock);

        assertThat(service.current().jpeg()).isEqualTo(JPEG);
        clock.now = clock.now.plusMillis(150);
        assertThat(service.current().status()).isEqualTo(VisionSnapshotService.Status.OK);
        assertThat(camera.calls).hasValue(1);

        clock.now = clock.now.plusMillis(60);
        service.current();
        assertThat(camera.calls).hasValue(2);
    }

    @Test
    void missingAddressAndUnreachableCameraAreReportedSeparately() {
        FakeCamera camera = new FakeCamera();
        MutableClock clock = new MutableClock();
        VisionSnapshotService service = new VisionSnapshotService(camera, Duration.ofMillis(200), clock);

        camera.configured = false;
        assertThat(service.current().status()).isEqualTo(VisionSnapshotService.Status.NOT_CONFIGURED);
        assertThat(camera.calls).hasValue(0);

        camera.configured = true;
        camera.fail = true;
        assertThat(service.current().status()).isEqualTo(VisionSnapshotService.Status.UNAVAILABLE);
        assertThat(service.current().jpeg()).isNull();

        camera.fail = false;
        clock.now = clock.now.plusMillis(200);
        assertThat(service.current().status()).isEqualTo(VisionSnapshotService.Status.OK);
    }
}
