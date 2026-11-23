package com.xenova.backend.vision;

import static org.mockito.Mockito.when;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.content;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.header;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import com.xenova.backend.auth.domain.AccessTokenRevocationStore;
import com.xenova.backend.auth.infrastructure.JwtTokenService;
import com.xenova.backend.common.security.JwtAuthenticationFilter;
import com.xenova.backend.common.security.SecurityConfig;
import com.xenova.backend.vision.api.VisionController;
import com.xenova.backend.vision.application.VisionSnapshotService;
import com.xenova.backend.vision.application.VisionSnapshotService.Snapshot;
import com.xenova.backend.vision.application.VisionSnapshotService.Status;
import java.time.Instant;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.WebMvcTest;
import org.springframework.context.annotation.Import;
import org.springframework.http.MediaType;
import org.springframework.security.oauth2.jwt.Jwt;
import org.springframework.test.context.bean.override.mockito.MockitoBean;
import org.springframework.test.web.servlet.MockMvc;

@WebMvcTest(VisionController.class)
@Import({SecurityConfig.class, JwtAuthenticationFilter.class})
class VisionApiIntegrationTest {
    static final byte[] JPEG = {(byte) 0xff, (byte) 0xd8, 7, 7};

    @Autowired MockMvc mvc;
    @MockitoBean VisionSnapshotService snapshots;
    @MockitoBean JwtTokenService jwtTokens;
    @MockitoBean AccessTokenRevocationStore revoked;
    String token;

    @BeforeEach
    void login() {
        token = "browser-vision-token";
        when(jwtTokens.decode(token)).thenReturn(Jwt.withTokenValue(token).header("alg", "HS256")
                .subject("vision-user").claim("jti", "vision-token-id").issuedAt(Instant.now())
                .expiresAt(Instant.now().plusSeconds(300)).build());
    }

    @Test
    void snapshotNeedsLoginAndIsNeverCached() throws Exception {
        mvc.perform(get("/api/v1/vision/snapshot")).andExpect(status().isUnauthorized());
        when(snapshots.current()).thenReturn(new Snapshot(Status.OK, JPEG, Instant.now()));
        mvc.perform(get("/api/v1/vision/snapshot").header("Authorization", "Bearer " + token))
                .andExpect(status().isOk())
                .andExpect(content().contentType(MediaType.IMAGE_JPEG))
                .andExpect(content().bytes(JPEG))
                .andExpect(header().string("Cache-Control", "no-store"));
    }

    @Test
    void missingOrUnreachableCameraIsA503WithACode() throws Exception {
        when(snapshots.current()).thenReturn(new Snapshot(Status.NOT_CONFIGURED, null, null));
        mvc.perform(get("/api/v1/vision/snapshot").header("Authorization", "Bearer " + token)
                        .accept(MediaType.IMAGE_JPEG, MediaType.APPLICATION_JSON))
                .andExpect(status().isServiceUnavailable())
                .andExpect(jsonPath("$.code").value("VISION_NOT_CONFIGURED"));
        when(snapshots.current()).thenReturn(new Snapshot(Status.UNAVAILABLE, null, null));
        mvc.perform(get("/api/v1/vision/snapshot").header("Authorization", "Bearer " + token)
                        .accept(MediaType.IMAGE_JPEG, MediaType.APPLICATION_JSON))
                .andExpect(status().isServiceUnavailable())
                .andExpect(jsonPath("$.code").value("VISION_UNAVAILABLE"));
    }
}
