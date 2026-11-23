# R45 Zephyr 1.0.52 재빌드

R45 시험에 준비한 Zephyr A/B 공용 ARM 펌웨어의 빌드 입력이다. 빌드는 `warm-lattice-lab`과 차량 프로필 `r45-forward`를 선택한다. `source-lock.json`에 고정한 Git 커밋에 `sources.patch`와 `profiles/`를 합치면 당시 입력 475개를 복원할 수 있다. `xenova-rc-1-r45` 프로필과 `lattice_input.c.orig`는 당시 입력 목록에 포함됐으며 컴파일 대상에서는 제외된다.

## 빌드

Linux 또는 WSL에서 Git 전체 이력과 Python 3.11 이상을 준비한다. [빌드 가이드](../../../../../docs/platform/build-guide.md)의 Zephyr 빌드 도구 준비 절차를 따른다. Zephyr는 `684c9e8f32e4373a21098559f748f06915f950c9`(v4.4.0), AArch64 Zephyr SDK는 1.0.0을 사용한다. `ZEPHYR_SOURCE`와 `ZEPHYR_TOOLS`에 각각 Zephyr 소스와 SDK·CMake·Ninja를 준비한 경로를 지정한다.

저장소 루트에서 실행한다.

```bash
out=$(mktemp -d)
python3 platform/apps/drive/repro/r45-1.0.52/build-zephyr.py \
  --zephyr-source "$ZEPHYR_SOURCE" \
  --tools "$ZEPHYR_TOOLS" \
  --output "$out/r45-1.0.52"
```

빌드 스크립트는 모든 입력 파일의 크기와 SHA-256을 검증하고, ARM 교차 빌드 후 원본 Kconfig 값과 `zephyr.bin` 해시를 대조한다. 진단 코드에 포함되는 소스 경로는 원래 빌드 경로로 매핑한다. 같은 경로를 로컬에 만들 필요는 없다.

완성된 번들은 `$out/r45-1.0.52/release/`, 빌드 기록은 `$out/r45-1.0.52/arm/BUILD_RECEIPT.json`에 생긴다. `zephyr.bin`의 빌드 ID에는 절대 경로를 주석에 포함하는 Kconfig 파일의 해시가 간접 반영된다. 해시가 다르면 비교할 때만 빌드 ID 한 곳을 원본으로 바꿔 전체 바이너리를 대조한다. 생성된 바이너리와 매니페스트는 새 빌드 ID를 유지한다.

이 디렉터리의 `firmware.json`은 당시 번들의 원본 매니페스트다. 재빌드한 번들을 배포할 때는 그 번들과 함께 생성된 매니페스트와 해시를 등록한다.

원본 `zephyr.bin` SHA-256은 `eea08398db43ce53a072f21a65be043c5520715a6bd31f91fcec32c196c44eeb`이다.
