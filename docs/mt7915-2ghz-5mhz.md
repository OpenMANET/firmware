# MT7915 2.4 GHz 5 MHz bench results

The Raven's 2.4 GHz radio still transmits HE at one-eighth of the normal clock
when the host configures the radio for a 5 MHz mesh. The same RF path transmitted
complete quarter-rate HT and VHT test frames with 900-byte payloads. The 5 GHz
reference at 5240 MHz carried quarter-rate HE traffic and demonstrated explicit
transmit beamforming. The 5 GHz implementation is in commit `2922af23`.

## RF measurements

Two Ravens and a USRP B210 were used at 2447 MHz on channel 8. The clock was
identified from the on-air preamble and cyclic-prefix periodicity. At 20 MS/s,
the observed 2.4 GHz HE symbol period was 2,176 samples with a 0.8 µs guard
interval scaled to the transmit clock. The working 5 GHz quarter-rate HE
reference was 1,088 samples for the corresponding symbol.

Manet06 loaded matched WM, WA and ROM patch triplets for each firmware revision.
Manet05 ran the April 2024 receiver firmware throughout.

| WM build | Median RF duration for 900-byte HE probes | Received HE probes | 900-byte legacy mesh pings |
| --- | ---: | ---: | ---: |
| `20211222184052` | 4.951 ms | 0 | 4/4 |
| `20220929104145` | 4.941 ms | 0 | 4/4 |
| `20240429200752` | 4.982 ms | 0 | 4/4 |

All three builds produced eighth-rate HE. The April 2024 single-attempt 900-byte
probe occupied 4.936 ms. Its decoded L-SIG length predicted 7.872 ms at the
measured clock. Holding transmit mode for up to 9 ms after the PHY transmit
request ended did not extend the burst. The PHY transmit-request duration
tracked the RF duration, but the measurements did not identify which hardware
block imposed the cutoff.

A lab-only mac80211, mt7915 and wpa_supplicant configuration let the Ravens
negotiate HE on a protected 5 MHz 802.11s link. Both peers reached authorized
`ESTAB`. Manet05 captured 1,248 sounding announcements from manet06. Firmware
counters showed zero successful feedback reception and zero explicit
beamforming applied. With static neighbors and mesh paths, no tagged HE
payload arrived. The B210 still measured eighth-rate transmission.

## Direct firmware channel command

The existing host workaround asks WM to calibrate at 20 MHz and then changes
the PHY and MAC clocks. A separate test passed the 5 MHz width directly to
WM using `MCU_EXT_CMD_CHANNEL_SWITCH`. Enabling the WM RF calibration log for
module `0x4e` exposed this sequence on the April 2024 build:

1. The channel switch handler reported primary and center channel 8,
   bandwidth value 5, normal recalibration and DBDC index 0.
2. `halPhyCalSwChCal` started with center frequency 2,447,000 kHz and
   bandwidth value 5.
3. The RX CSD (cyclic shift diversity) lookup failed and firmware asserted at
   `hal_cal_bb.c:1377`. The subsequent host message timeout was for `0x08ed`.

In WM build `20240429200752`, the lookup at `0xe006349c` packs its input
fields as follows:

```text
key = band + (bw << 1) + (n_rx << 3) + (dbdc_en << 5) + (dbdc_idx << 6)
```

The logged tuple `band=0, bw=5, n_rx=1, dbdc_en=1, dbdc_idx=0` computes key
50. The log's `K[38]` is the lookup's failure index. Key 50 is absent from the
38 valid entries beginning at `0xe00888c4`. The equivalent 20 MHz key is 40,
at index 23. All 38 bytes matched in the December 2021 and September 2022
images.

Two temporary diagnostic WM builds attempted to use the 20 MHz CSD index for
that specific missing key. Both timed out during firmware initialization
before the PHYs registered. The unmodified April 2024 binary booted through the
same temporary loader path and passed all four 900-byte pings on the 20 MHz
control mesh. The diagnostic builds provided no calibration or RF result.

## Remaining verification

The missing RX CSD entry explains the direct firmware command failure. The
cause of the extra HE transmit clock division in the host-managed workaround
remains open. A candidate fix needs an on-air check for complete same-center
quarter-rate HE payloads and MAC ACKs, then protected mesh traffic, sounding,
feedback and explicit transmit beamforming. Regression coverage must include
legacy 2.4 GHz 5 MHz, ordinary 20 MHz and the working 5 GHz HE mesh.

After the experiments, manet06 was reachable over onboard Wi-Fi and HaLow.
Both Ravens were left on the 20 MHz control mesh. One earlier unload of the
native HE lab driver caused a kernel panic in the delayed-work path and rebooted
manet06. The final stock firmware control used the later recovered boot.
