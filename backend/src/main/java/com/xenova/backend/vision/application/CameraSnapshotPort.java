package com.xenova.backend.vision.application;

/** One current JPEG from the Jetson camera, or an exception when none is available. */
public interface CameraSnapshotPort {

    boolean configured();

    byte[] fetchSnapshot() throws CameraUnavailableException;

    final class CameraUnavailableException extends Exception {
        public CameraUnavailableException(String message) {
            super(message);
        }
    }
}
