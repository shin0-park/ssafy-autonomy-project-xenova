Interaction display audio asset

The demo track moved to:
  src/display/audio/interaction-theme.mp3

It is imported by src/display/music.ts, so the build emits it as
/assets/interaction-theme-<hash>.mp3 (the phone relay and the VM3 display app only serve /assets/).
Change the file, title and artist in src/display/music.ts. Keep the file under 2 MB.

Set VITE_DISPLAY_AUDIO_SRC at build time to use another URL.
Set VITE_DISPLAY_AUDIO_AUTOPLAY=1 only when the browser policy permits autoplay.
Without it the first playback starts from the play button (the HDMI kiosk has no input, so it stays silent).
