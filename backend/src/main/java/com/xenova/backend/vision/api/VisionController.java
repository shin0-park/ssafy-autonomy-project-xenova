package com.xenova.backend.vision.api;

import com.xenova.backend.common.error.ApiException;
import com.xenova.backend.vision.application.VisionSnapshotService;
import com.xenova.backend.vision.application.VisionSnapshotService.Snapshot;
import org.springframework.http.CacheControl;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

/** Browser JWT -> latest Jetson camera JPEG. Read-only; the Jetson address never reaches the browser. */
@RestController
@RequestMapping("/api/v1/vision")
public class VisionController {

    private final VisionSnapshotService snapshots;

    public VisionController(VisionSnapshotService snapshots) {
        this.snapshots = snapshots;
    }

    // No `produces`: errors keep the common JSON error body; success sets image/jpeg itself.
    @GetMapping("/snapshot")
    public ResponseEntity<byte[]> snapshot() {
        Snapshot snapshot = snapshots.current();
        switch (snapshot.status()) {
            case NOT_CONFIGURED -> throw new ApiException(HttpStatus.SERVICE_UNAVAILABLE, "VISION_NOT_CONFIGURED",
                    "Jetson 카메라 주소가 설정되지 않았습니다.");
            case UNAVAILABLE -> throw new ApiException(HttpStatus.SERVICE_UNAVAILABLE, "VISION_UNAVAILABLE",
                    "Jetson 카메라 영상을 받을 수 없습니다.");
            default -> {
            }
        }
        return ResponseEntity.ok()
                .cacheControl(CacheControl.noStore())
                .header("X-Content-Type-Options", "nosniff")
                .contentType(MediaType.IMAGE_JPEG)
                .body(snapshot.jpeg());
    }
}
