# Changelog

## 0.1.0-beta.24

- Refresh complete Maschine MK2 screens on changes and periodically while idle.
  Space out display reports and send pending LEDs between screens.
- Filter brief, weak cross-trigger signals after hard Maschine MK2 pad strikes.
  Strong second strikes can still play immediately.
- The Pi 4/5 SD image includes a fix for the updater handshake on shared exFAT storage.
  Existing cards with the old helper can use the one-time updater repair in the Beta 24 release.

## Beta 23 Pi image refresh — system update headroom

- Reserve 10 GiB for Linux and Machinista on new Pi 4/5 images. First boot uses
  the remaining space for the shared exFAT data volume.
- Use an SD card of at least 16 GB for the larger system layout.
- Existing cards can adopt the new layout by backing up their data, flashing
  the replacement image and restoring their files.

## 0.1.0-beta.23 — 7 December 2026

- Recall external synth patches with MIDI Program Change. Send a program from
  the Sound MIDI page or let the saved project recall it on load.
- Keep the transport in phase when switching scenes with Retrigger off.
  Patterns shared by two scenes no longer restart at that scene boundary.
- Song mode inserts scenes after the selection. Hold Shift to insert before it.
- The Pi 4/5 image creates a shared exFAT volume for samples, projects, exports
  and Sample Kits.

## Beta 22 Pi image refresh — shared SD storage (2026-11-30)

- Disable Raspberry Pi OS root expansion in the exFAT image so first boot can
  use the remaining SD space for the shared volume. Verified on a Pi 4B.
- On first boot, the Pi 4/5 exFAT image creates a `MACHINISTA` volume in the
  free space after the Linux system. Manage `Samples`, `Projects`, `Exports`
  and `Sample Kits` directly on macOS and Windows.
- Expansion folders keep their kit samples, previews, artwork and logos together.
  WebUI uploads and browsing use the same storage.
- The image includes the Song Arranger and APT transition fixes below.

## Unreleased — Song Arranger (2026-11-23)

- INSERT places the current scene after the selected song entry and selects the new entry. SHIFT + INSERT inserts before the selection.

## Unreleased — updater package transitions (2026-11-21)

- Update installable OS packages without removals, holding replacement transitions
  instead of aborting the signed application update (observed with libcamera).
- Keep application signature, busy checks, rollback and real APT-error handling.
  Existing privileged updater services require a separate trusted repair.

## 0.1.0-beta.22 — 20 November 2026

- PAD SENS now adjusts actual pad trigger thresholds on Maschine MK1/MK2 and
  Mikro MK1/MK2. Lower values reject weaker contacts; higher values admit lighter
  hits. The setting is saved separately per controller and applied without a
  reader or audio-engine restart, including reconnects.
- Calibrated the low-sensitivity range against measured MK2 strikes:25 selects
  a1600-count contact threshold,100 keeps the existing100-count default and200
  selects61counts. Existing release/retrigger timing guards are retained.
- PAD CURVE and FIX LEVEL control velocity response; PAD SENS no longer doubles
  as velocity gain on legacy controllers. MK3/Maschine+ firmware strikes now
  respect their controller-specific sensitivity threshold too.
- Controller diagnostics confirm the sensitivity applied by the native reader.
  The hardware-page curve now shows velocity response independently of sensitivity.
- Plus is the default MK3/Maschine+ color scheme (other schemes remain available).
  Editing previously assigned slices updates them immediately without another APPLY.
- Refreshed EN/DE PDF and HTML manuals, installation image and signed beta OTA.

MK2 pad response and the backlight comparison were confirmed on the development
unit. The backlight comparison used brightness100; other users' saved brightness
values are preserved. Other controller sensitivity changes have software-test
coverage; physical calibration across all units is not claimed.

The experimental desktop port remains separate from this Pi release.
