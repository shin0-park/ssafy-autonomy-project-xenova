package com.xenova.backend.vision.infrastructure;

import com.xenova.backend.vision.application.CameraSnapshotPort;
import java.io.IOException;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import org.springframework.boot.context.properties.EnableConfigurationProperties;
import org.springframework.stereotype.Component;

/** GET {base}/camera/snapshot.jpg on the Jetson. No credentials are sent; the link is private (Tailscale). */
@Component
@EnableConfigurationProperties(VisionProperties.class)
public class JetsonCameraClient implements CameraSnapshotPort {

    static final int MAX_JPEG_BYTES = 512 * 1024; // Jetson caps one frame at 256 KiB

    private final VisionProperties properties;
    private final HttpClient http;

    public JetsonCameraClient(VisionProperties properties) {
        this.properties = properties;
        this.http = HttpClient.newBuilder()
                .connectTimeout(properties.connectTimeout())
                .followRedirects(HttpClient.Redirect.NEVER)
                .build();
    }

    @Override
    public boolean configured() {
        return properties.configured();
    }

    @Override
    public byte[] fetchSnapshot() throws CameraUnavailableException {
        if (!configured()) throw new CameraUnavailableException("camera not configured");
        HttpRequest request = HttpRequest.newBuilder(URI.create(properties.baseUrl() + "/camera/snapshot.jpg"))
                .timeout(properties.requestTimeout())
                .header("Accept", "image/jpeg")
                .GET()
                .build();
        try {
            HttpResponse<byte[]> response = http.send(request, HttpResponse.BodyHandlers.ofByteArray());
            byte[] body = response.body();
            if (response.statusCode() != 200 || body == null || body.length < 4 || body.length > MAX_JPEG_BYTES
                    || (body[0] & 0xff) != 0xff || (body[1] & 0xff) != 0xd8) {
                throw new CameraUnavailableException("camera returned no current JPEG");
            }
            return body;
        } catch (IOException error) {
            throw new CameraUnavailableException("camera unreachable");
        } catch (InterruptedException error) {
            Thread.currentThread().interrupt();
            throw new CameraUnavailableException("interrupted");
        } catch (IllegalArgumentException error) {
            throw new CameraUnavailableException("invalid camera address");
        }
    }
}
