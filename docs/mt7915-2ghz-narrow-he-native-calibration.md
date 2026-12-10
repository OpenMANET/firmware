# MT7915 native 2.4 GHz 5 MHz HE investigation

On the working 2447 MHz protected 5 MHz HT STBC mesh, a lab transmit
override alternated ordinary HE SU and HE Extended Range SU at MCS 0.
The B210 decoded all eight target HE-SIG-A headers with valid CRC at
the 2.5 MS/s waveform clock. Four used HE SU and four used ER SU.
Both of the bracketing 900-byte HT STBC pings passed. The eight
forced HE pings, spanning 96-byte and 900-byte payloads, received
no replies. The correct 5 MHz waveform clock is 5 MS/s.

## Native firmware channel command

The stock April 2024 WM accepted a 5 MHz channel-switch request at
2447 MHz when the command asked for one receive path and two
transmit paths. The earlier receive configuration failed at the
RX CSD lookup. The successful test bypassed host clock scaling,
left the firmware binary unchanged, and did not require the second
MT7915 radio. Both the monitor channel switch and the mesh group
start returned successfully.

The firmware left PHY modem selector 7 in use. The B210 capture
contained FCS-valid 5 MHz legacy beacons from the host-scaled Raven
and no decoded beacons from the native-calibrated Raven. Temporarily
selecting modem 6 yielded FCS-valid beacons from both radios at
5 MS/s. Selecting modem 0 yielded the native-calibrated Raven's
beacons at 20 MS/s while the host-scaled peer remained at 5 MS/s.
The native-calibrated Raven did not complete SAE peering with the
host-scaled peer in this test. Confirming the PHY clock and peer
decoding for complete HE frames remains a separate requirement.

An unassociated monitor-injection cross-check did not produce a
verified tagged control frame in the B210 captures. No conclusion
about the native-calibrated HE payload clock follows from that
injection test.

A follow-up set an explicit OFDM control rate on the injected frames.
On the working host-scaled mesh, the other Raven captured all five
controls without a bad FCS, at the scaled 1.5 Mb/s rate. Under native
5 MHz calibration with modem selector 6, the B210 decoded two HE SU
headers and one ER SU header at 2.5 MS/s. It decoded no target HE
header at 5 MS/s. The peer captured no tagged frames in this native
run. The extra division is therefore present even with the driver's
host clock scaling bypassed.

## Native channel clock and transmit descriptor controls

With stock firmware calibrated at 5 MHz, the bench swept modem selectors
0 through 7 at PLL selector 0 and also tested modem selector 6 with PLL
selectors 1 through 3. The registers read back as requested. The B210
decoded 27 CRC-valid target HE headers, all at 2.5 MS/s. No HE header decoded
at 5 MS/s. The short captures lasted close to their indicated airtime. Long
900-byte action frames with L-SIG length 667 ended after approximately
4.65 to 5.00 ms, compared with 7.328 ms indicated at the measured clock.
The B210 did not independently verify a tagged legacy transmit control in
every register setting.

A separate native 5 MHz test held modem selector 6 and crossed seven
transmit descriptor settings. These covered automatic width, all four
fixed width encodings, and dynamic width with and without the fixed-width
bit. All 21 HE transmissions decoded only at 2.5 MS/s. Each setting
produced a short HE SU, a short ER SU and a long HE SU header. These
results narrow the search beyond the tested host registers and transmit
descriptor fields.

The same decoder recovered MCS 0 headers at 5 MS/s from the preceding
working 5240 MHz captures. Two matching 380-byte transmissions lasted
2.032 ms, exactly the duration indicated by their L-SIG, and the recorded
peer run returned MAC ACKs. This provides a positive control for both
the waveform clock and the airtime measurement.

On the 2447 MHz HE20 control link, the normal modem selector 0 returned
all eight forced-mode pings and the B210 identified both HE formats at
20 MS/s. Switching only the modem selector to 6, with PLL selector 0
unchanged, returned zero of eight pings. The B210 identified one short
target HE header at 2.5 MS/s and none at 5 MS/s in that run. Changing
the calibration setting alone therefore did not make selector 6
produce quarter-rate HE.

The WM disassembly shows two paired clock profiles. One clears bit 31
of `0x830a3000` and sets the profile fields in `0x830a3004` to
`0x00003200`. The other sets bit 31 and programs `0x08cc5400` into
the same fields. With native 5 MHz calibration, modem selector 6 and
PLL selector 0, all four combinations read back and all 12 HE target
headers still decoded at 2.5 MS/s. At PLL selector 2 the decoder
found no target headers in the separate profile run, so that run
does not classify the emitted clock.

## Matched transmit traces at 2447 and 5240 MHz

One Raven injected matching HE SU and ER SU action frames at MCS 0
using each MT7915 radio. The baseband was calibrated with the native
5 MHz request and one RX path at 2447 MHz. The 5240 MHz control used
the existing host clock setup. All five target HE headers decoded at
2.5 MS/s on 2447 MHz and at 5 MS/s on 5240 MHz. Both bands reported
the same L-SIG length, HE format, MCS, DCM and BW values for each
matching packet. The driver's transmit descriptor word 6 was identical
by format. The other descriptor differences were the queue index, band
selection and spatial extension index. The transmit-vector register
also differed only in its low bit for these matched packets.

The 900-byte frames show the waveform clock and the burst length
diverging on 2447 MHz. Times are estimates from the B210 energy envelope.

| Center frequency | Format | Measured clock | L-SIG airtime | RF burst |
| --- | --- | --- | --- | --- |
| 2447 MHz | HE SU | 2.5 MS/s | 7.328 ms | 4.696 ms |
| 2447 MHz | HE ER SU | 2.5 MS/s | 7.392 ms | 4.712 ms |
| 5240 MHz | HE SU | 5 MS/s | 3.664 ms | 3.656 ms |
| 5240 MHz | HE ER SU | 5 MS/s | 3.696 ms | 3.688 ms |

With host clock scaling enabled on both bands, the 900-byte HE SU and
ER SU PHY transmit requests stayed high for 4.62 and 4.71 ms on 2447 MHz
and 3.75 and 3.68 ms on 5240 MHz. The durations agree with the respective
RF bursts within the precision of the register polling. The B210 still
decoded the 2447 MHz HE headers at 2.5 MS/s. These were injected action
frames and establish PHY timing only.

Setting bit 28 of `0x83081000` or selecting path profile 3 in
`0x8308b000` did not yield an attributable HE header at
either 5 or 2.5 MS/s. The baseline profile produced all five target
headers at 2.5 MS/s. The altered profiles therefore leave the clock
unclassified. Forcing a successful 40 MHz firmware calibration with
primary channel 6 and center channel 8, followed by host quarter-rate
clock scaling, produced all five HE headers at 2.5 MS/s. The measured
900-byte RF bursts were 4.680 ms for HE SU and 4.696 ms for HE ER SU.

The initial native 10 MHz request with two TX paths and one RX path
timed out in MCU command `0x08ed`, before transmitting test frames.
The follow-up firmware trace below identifies the calibration failure.
After loading the HT STBC test driver, both Ravens returned to
authorized 2447 MHz 5 MHz peering and passed three 900-byte pings in
each direction. The host boot IDs and independent management access
were retained.

## Active-radio baseband settings

The WM code near `0xe0083412` programs path selectors, shared clock
control and four per-chain registers. In live readbacks from the same
Raven, `0x8300d008`, `0x8301d008`, `0x8302d008` and `0x8303d008`
all read `0x00001c10` in both matched runs. The corresponding `d06c`
registers all read `0x000000c0`. Each active radio used path profile 1
(`0x44000000`). Path profile 3 (`0xcc000000`) was on the idle radio.

The active lane read `0x026d55d7` at `0x83088200` on 2447 MHz and
`0xa24d55d7` at `0x83098200` on 5240 MHz. The differing bits are
21, 29 and 31. A fresh positive control yielded all five target HE
headers at 5 MS/s on 5240 MHz. The 2447 MHz baseline yielded five at
2.5 MS/s. Changing bit 21 first yielded no attributable HE header,
and later settings and the final baseline readbacks also lacked a
target HE header. This first sequence could not isolate individual
bits because restoring the register values alone failed to reproduce
the original control.

Repeating native 5 MHz calibration before every case recovered the
controls. The calibrated modem register read `0x87000000` each time.
The run changed only the modem selector to 6 before applying the
case's register mask. The B210 decoded 39 target HE headers at
2.5 MS/s and zero at 5 MS/s. Ten were from the bracketing baselines
and 29 were from the six altered settings. Those settings covered the
three bits individually, all three together, and all three with the
5 GHz modem flag at each tested PLL setting. The 900-byte HE SU
bursts lasted approximately 4.68 to 4.71 ms. The L-SIG still indicated
7.328 ms at the measured clock.

The WM routine also pairs changes to bit 21 with writes to RFIC
offset `0x01f0`. Live reads via `RF_REG_ACCESS` on the restored
5 MHz HT STBC link returned `0x00105008` for chains 0 and 1 and
`0x00102408` for chains 2 and 3. Offsets `0x0064` and `0x00c0`
matched across all four chains in this readback.

## Coupled RFIC and baseband test

On the same Raven with 5240 MHz active, all four RFIC paths read
`0x00102408` at offset `0x01f0`. With 2447 MHz active under native
5 MHz calibration, paths 0 and 1 read `0x00105008`. No other values
differed in the sampled offsets `0x0064`, `0x00c0`, `0x0578` and
`0x0c38`. These values read back the same before and after capture.

The test used a fresh 2447 MHz calibration for each of three cases.
It set bits 15:8 of RFIC offset `0x01f0` to `0x24` on paths 0 and 1
by itself, with bit 21 cleared in `0x83088200`, and with all previously
identified active baseband differences plus PLL selector 2. The writes
read back before and after each capture. All 15 target HE headers from
the altered cases decoded at 2.5 MS/s. The 900-byte frames still had
2,176 B210 samples per data symbol at 20 MS/s and lasted approximately
4.66 to 4.73 ms. The matching 5240 MHz control had 1,088 samples per
symbol and the expected full airtime. The RFIC and baseband settings
tested together did not account for the extra division.

## HE modulation controls

In the first modulation run, a 96-byte HE SU probe with DCM decoded
at 2.5 MS/s at 2447 MHz and 5 MS/s at 5240 MHz. After the 900-byte
DCM attempt, the transmit-vector register retained the HE SU value
even though the driver queued other formats. The remaining captures
from that sequence did not establish what the other formats emit.
The follow-up used a fresh channel calibration before each short probe.

All nine 96-byte probes decoded on both bands. At 2447 MHz every
header decoded at 2.5 MS/s. At 5240 MHz every header decoded at
5 MS/s. The run included HE SU MCS 0 and MCS 1, HE SU with DCM,
an HE SU two-stream descriptor, and ER SU in both supported tone
configurations with and without DCM. The ER SU 106-tone DCM probe
lasted about 3.512 ms on 2447 MHz, compared with 4.992 ms indicated
by L-SIG at the measured clock. The same probe on 5240 MHz lasted
the expected 2.496 ms. The alternate ER SU format still showed the
extra division and early cutoff.

## 2.4 GHz center frequency controls

The Raven completed the stock firmware's native 5 MHz calibration
with one RX path at 2412, 2437, 2447 and 2462 MHz. At each center
the bench used modem selector 6 and PLL selector 0. Across the four
centers and a final repeat at 2447 MHz, the B210 decoded 24 target
HE headers at 2.5 MS/s and zero at 5 MS/s. A short ER SU header at
2437 MHz did not decode. The ten 900-byte HE SU and ER SU frames
had 2,176 B210 samples per data symbol. Their bursts lasted about
4.68 to 4.73 ms, compared with 7.328 and 7.392 ms indicated by
L-SIG at the measured clock.

After the bench tests, both Ravens returned to authorized, protected
2447 MHz 5 MHz HT STBC peering and passed three 900-byte pings in
each direction. Both host boot IDs were retained. The independent
management links were up and the workstation's default route still
used its onboard Wi-Fi.

## Native channel bandwidth fields

The WM routine at `0xe0062d74` groups the narrow widths with the
20 MHz RFIC bandwidth configuration. Live reads on the primary
radio confirmed that RFIC offsets `0x0160`, `0x0b00` and `0x0b04`
matched at native 5 MHz and 20 MHz. A 40 MHz channel centered on
2447 MHz changed bits 31:30 at `0x0160`, bits 29:24 at `0x0b00`,
and bits 7:6 at `0x0b04`. The working 5240 MHz setup used the 20 MHz
values for those fields. It also differed from 2447 MHz outside
those fields. RFIC bit 29 at offset `0x0160` was set on chains 2 and
3, and bit 15 at `0x0b04` was clear on the active 5 GHz chains.

After a fresh native 5 MHz calibration for each case, all eight
values of `0x83081000[22:20]` produced four identifiable HE headers
at 2.5 MS/s per setting. Clearing RFIC `0x0b04` bit 15 on the two
2.4 GHz chains yielded four additional headers at 2.5 MS/s, and the
repeated baseline yielded four. Setting RFIC `0x0160` bit 29 on those
chains yielded no attributable HE header at either 2.5 or 5 MS/s.
This held with that bit applied by itself and with the tested RFIC
and baseband settings copied from the 5240 MHz active path.

The reverse test on the active 5240 MHz radio set RFIC `0x0b04`
bit 15 on chains 2 and 3. All four probes still decoded at 5 MS/s.
Clearing RFIC `0x0160` bit 29 yielded no identifiable target at
either narrow waveform clock, with or without the `0x0b04` change.
Returning to the stock bits after calibration recovered the 5 MS/s
control. The `0x0160` change suppressed the target on both radios
and did not produce the other radio's waveform clock.

## Firmware image startup control

Two images used the temporary loader override on manet06. Each had
a unique build timestamp in the trailer and a valid file CRC.
[Connac2 trailer format](https://github.com/hauke/mtk-fw-re)

The trailer-only image preserved every downloaded byte. It registered
both PHYs and passed three protected 900-byte mesh pings. Adding a
single nonzero byte to the padding after the last routine of the
`0xe0022800` region caused initialization
to time out before the PHYs registered. The stock image recovered
through the same driver load, with the loader override cleared.

The failure is reproducible without changing executable instructions.
The file CRC check therefore does not demonstrate that a modified
region can start on this Raven. Connac firmware reverse-engineering
notes describe checks at the ends of downloaded regions on MT7981.
The corresponding MT7915 region words did not match the tested CRC
formulations, so this run does not establish which validation or
initialization check failed. [Firmware structure slides](https://nullcon.net/wp-content/uploads/2026/04/Unlock-hidden-Superpowers-in-MediaTek-WiFi-Chips.pdf#page=10)

## PHY assignment and boot recovery

The Raven's EEPROM selects 2.4 GHz for band index 0 and 5 GHz for
band index 1. The MCU channel command carries the band index and
the requested RF band as separate fields. A lab driver initially
advertised both frequencies on each PHY. The standard 2447 MHz
20 MHz control timed out before it could transmit, so the crossed
channel attempt in that run did not measure a waveform. The
firmware kept retrying and held the wireless configuration lock.
The Raven remained reachable over the independent management
network and was rebooted to recover the radio. [MT7915D band selection](https://lists.openwall.net/linux-kernel/2022/06/08/298)

After boot, the stock shared wireless stack passed three protected
900-byte mesh pings in each direction at 2447 MHz and 20 MHz. At
5 MHz the B210 decoded valid beacons from both Ravens, but SAE
peering did not establish. Reloading the existing lab mac80211,
mt76-connac and MT7915 modules on manet06 restored authorized
5 MHz HT STBC peering and all six reciprocal 900-byte pings. The
onboard management Wi-Fi and HaLow paths were restored without
changing the workstation's default route.

A second lab driver kept one band per PHY. With the stock assignment,
the B210 identified ordinary 20 MS/s HE SU and ER SU at 2447 MHz
on PHY 0. In the swapped configuration, the MCU acknowledged a
volatile EEPROM buffer with the two band assignments exchanged, and
Linux exposed 2447 MHz on PHY 1. Bringing that PHY's monitor up timed
out on MCU command `0x4eed`, the `SET_RX_PATH` initialization command.
The driver never reached the tagged transmit step. This reproduces
an initialization failure with one band per PHY and leaves the
crossed PHY's transmit clock unmeasured.

The existing lab driver brought both Ravens back to authorized
2447 MHz 5 MHz HT STBC peering without another host reboot. Both
directions again passed three 900-byte pings.

## Firmware trace on the swapped PHY

With the April 2024 WM RF calibration log enabled, the stock firmware
reached 2412 MHz during PHY 1 startup and asserted in
`hal_cal_bb.c:1377`. The preceding trace reports
`Search Key for CSD Rx Failed` for 2.4 GHz, 20 MHz, two receive chains,
and DBDC index 1. The computed lookup key is 104. The logged
`K[38]` is the failed search position at the end of the table.

The WM table has 38 keys. The relevant DBDC entries are:

| PHY and RF band | Width | One RX chain | Two RX chains |
| --- | ---: | --- | --- |
| PHY 0, 2.4 GHz | 20 MHz | 32 present | 40 present |
| PHY 0, 2.4 GHz | 5 MHz | 42 present | 50 absent |
| PHY 1, 5 GHz | 20 MHz | 97 present | 105 present |
| PHY 1, 2.4 GHz | 20 MHz | 96 absent | 104 absent |
| PHY 1, 2.4 GHz | 5 MHz | 106 absent | 114 absent |

The key packs the RF band, the firmware bandwidth code shifted by 1,
the zero-based receive-chain count shifted by 3, the DBDC enable bit
at bit 5, and the DBDC index at bit 6. The stock image contains the
table at `0xe00888c4`. The December 2021 and September 2022 WM images
contain the same 38 keys. MediaTek's public OpenWrt feed contains
byte-identical April 2024 WM firmware to the lab copy, as do the
three public branches of MediaTek’s softmac mt76 repo.
[MediaTek softmac firmware](https://github.com/mediatek/softmac_mt76/blob/f1ea401a7bed712db2d08286f9c6a030fde2fae7/firmware/mt7915_wm.bin) · [MediaTek public firmware](https://github.com/mediatek/mtk-openwrt-feeds/blob/dfc56591740c5d1ffa2f7a650d5ce77ba43be84f/autobuild/autobuild_5.4_mac80211_release/package/kernel/mt76/src/firmware/mt7915_wm.bin)

A second run initialized PHY 1 at 5240 MHz and 20 MHz using the same
swapped logical assignment. This passed `SET_RX_PATH` and brought
the test interface up. The following channel switch to 2412 MHz
reported the same CSD assertion and timed out. This rules out
initializing on 5 GHz first as a way to transmit on the swapped
2.4 GHz PHY with this firmware. No crossed-PHY 2.4 GHz waveform was
measured. The calibrated PHY 0 path remains available and its HE
transmit clock at native 5 MHz still needs to be resolved.

Both test runs ended without a host reboot. Each Raven re-established
authorized 2447 MHz 5 MHz HT STBC peering and passed three 900-byte
pings to its peer. Both HaLow management interfaces remained up and
the workstation kept its default route over onboard Wi-Fi.

## Single-band calibration on the native 2.4 GHz PHY

On manet06, the diagnostic driver disabled DBDC at `0x820c2008[31]`
before requesting native 5 MHz calibration. The stock WM reported
`BW[5]`, `DbdcEn[0]` and `DbdcIdx[0]` at 2447 MHz. It reported
two RX paths in single-band mode despite the one-path request. The
dual-band runs before and after it reported one RX path. The logged
tuples correspond to CSD key 18 in single-band mode and 42 in
dual-band mode. Both are present in the April 2024 WM.

The B210 decoded all four HE probes in each of the three phases at
2.5 MS/s. Each phase included two HE SU and two HE ER SU frames.
Zero probes decoded at 5 MS/s. The 900-byte HE SU burst lasted
about 4.68 ms in all three phases. HE ER SU lasted 4.70 to 4.71 ms.
The L-SIG airtimes at the measured clock were 7.328 and 7.392 ms.
Changing to single-band calibration left the sample clock and the
early end of the long frames in place.

The first 20 MHz capture did not exercise the HE override, which
was restricted to 5 MHz. A corrected run extended that override
to the single-band 20 MHz monitor case. The B210 identified both
HE SU probes at 20 MS/s. No target HE ER SU header was recovered
in that control. The protected 2447 MHz 5 MHz HT STBC baseline
passed three 900-byte pings in each direction after the tests.

## Firmware trace of the 10 MHz request

On the native 2.4 GHz PHY with DBDC enabled, the channel-switch
handler logged the incoming 10 MHz command width as `BW[4]`.
It entered `halPhyCalSwChCal` at 2447 MHz with the internal
`BW[6]` value, two TX paths and one RX path. That tuple computes
RX CSD key 44, which is absent from the April 2024 table. The
firmware logged the failed search and asserted in
`hal_cal_bb.c:1377`. MCU command `0x08ed` timed out before any
on-air transmit probe. The command width and the calibration
width differ here, so the command value cannot be used to infer
which CSD row was searched.

## Continuous RF test pattern on both PHYs

The stock WM accepted continuous RF test requests for OFDM and
HE SU. In the HE SU case, the active test-vector word was
`0x01248818`. The unmodified generator emitted a 1.25 MHz comb
on both PHYs. At 2447 MHz, asking the RF test command for width
code 5 left that same comb in place. In the firmware, the
continuous transmitter's width selector at `0xe00832f6` passes
codes 1 through 3 and gives code 5 the same selector as code 0.
The HE ER SU request also returned success, but its vector was
`0x01240018`, the fallback in the mode dispatch. At 2447 MHz
it emitted a single carrier. This test mode cannot validate an
ER SU packet.

Forcing modem selector 6 inside the active HE SU RF test changed
the spectral spacing. This test uses the pattern generator
without a queued packet or a MAC transmit deadline. The B210
sampled both RF bands at 20 MS/s.

| Center | Normal test pattern | Forced selector 6 | Relative pattern clock |
| --- | ---: | ---: | ---: |
| 2447 MHz | 1.25 MHz, 16 samples | 156.25 kHz, 128 samples | 1/8 |
| 5240 MHz | 1.25 MHz, 16 samples | 312.5 kHz, 64 samples | 1/4 |

The difference persisted with both PHYs calibrated at 20 MHz before
sending the same narrow RF test command. In this matched run, the
active values for the test vector, modem, PLL, stream clock map
and MAC clock were `0x01248818`, `0x86000000`, `0x80010008`,
`0x08cc5410` and `0x00000000`, respectively, on both PHYs.
Of the 15 registers read alongside the test vector, modem and
PLL, 14 matched. The remaining difference was `0x026d55d7` versus `0xa24d55d7`
at the active PHY's offset `0x8200`.

The RF test pattern reproduces the two-to-one clock difference
seen in packet captures. It isolates the difference from the
packet scheduler and from the initial choice of 5 MHz or 20 MHz
calibration. The comb repeat interval measures the test waveform
clock relative to its control. The test does not carry a PLCP, a
payload, or a peer response.

On both PHYs, modem selectors 4, 5 and 6 left the narrow comb
with the same 128- or 64-sample period as selector 6. PLL selectors
0, 1 and 2 with modem selector 6 also retained those periods,
though the spectral images changed on 5 GHz. Modem selectors 2,
3 and 7 and PLL selector 3 did not yield a usable centered comb
for this comparison.

With the transmitter already producing the narrow HE SU pattern,
the bench inverted bits 21, 29 and 31 of the PHY's offset
`0x8200` individually and then together. Each write read back in
the active period, and the combined write exchanged the two
PHYs' observed values. Every 2447 MHz capture still repeated
every 128 samples and every 5240 MHz capture every 64. The three
bits therefore do not account for the divide ratio in the
continuous transmitter.

After the runs, manet05 and manet06 re-established protected
2447 MHz 5 MHz HT STBC peering with the same boot IDs and
independent management interfaces.

## Per-chain settings and PHY transmit modes

On manet06 the lab driver requested each antenna bit individually,
then both antenna bits on the active PHY. These are firmware
antenna-mask requests. The bench did not independently identify the
physical antenna emitting each burst. All seven narrow HE SU
captures per band retained a repeat interval of 128 samples at
2447 MHz and 64 at 5240 MHz at the B210's 20 MS/s capture rate.

The active chains read `0x000000a0` at offset `0xd06c` on 2.4 GHz
and `0x000000c0` on 5 GHz. The firmware's channel setup writes the
field at bits [6:3] in its bandwidth branches. Requests for the
values 1, 2, 4 and 8 read back in that field during the active
test. They left the repeat interval unchanged on both bands.
The other measured difference, at per-chain offset `0xd0ac`,
is a coefficient derived from the RF center frequency. The WM
routine at `0xe0060066` scales it for some channel widths.
Exchanging the measured `0x00217a00` and `0x000fa200`
coefficients across bands, then halving the native coefficient,
also left the HE SU pattern period unchanged on both bands.

A separate comparison used the same RF test command width and
overrode both PHYs to modem selector 6 for each modulation.
The active vector words confirmed the requested firmware modes.
The B210 measured the following repeat intervals in samples at
20 MS/s. The ordinary unscaled pattern repeated every 16 samples
in the controls that produced an attributable comb.

| RF generator mode | manet06 at 2447 MHz | manet06 at 5240 MHz | manet05 at 2447 MHz |
| --- | ---: | ---: | ---: |
| OFDM | 64 | 64 | 64 |
| HT | 64 | 64 | 64 |
| VHT | 64 on repeat | 64 | 64 in both captures |
| HE SU | 128 | 64 | 128 in both captures |

Manet05 and manet06 used the same unmodified April 2024 WM
binary, and both cards reported PCI revision 0. The first manet06
VHT narrow capture lacked a sustained comb, so the comparison uses
the repeat. The first manet05 full-width OFDM control lacked an
attributable comb. Its narrow OFDM run showed 312.5 kHz spacing,
and the other full-width modes supplied the 16-sample controls. The additional
divide by two under matched PHY settings follows the HE SU
mode on both Ravens. The RF tests measure the test generator's
clock. Quarter-rate HE data and sounding on the 2.4 GHz mesh
remain to be verified.

The continuous HE SU setup sets bit 11 of the test vector at
PHY offset `0xa008`. Clearing it after starting the generator
changed `0x01248818` to `0x01248018` on both PHYs. The HE SU
repeat intervals stayed at 128 samples on 2.4 GHz and 64 on
5 GHz. The reverse change in the HT vector, from `0x01242018`
to `0x01242818`, altered both spectra. On 2.4 GHz the
HT pattern then repeated every 48 samples. On 5 GHz it retained
the 64-sample period but showed additional spectral images.
Bit 11 can affect the running HT test pattern. Clearing that
bit on the running HE SU pattern did not correct its clock.

After testing each Raven, the protected 2447 MHz 5 MHz HT STBC
mesh resumed and passed reciprocal 900-byte pings. Neither
Raven rebooted, and both independent management links were up.

## HE guard interval and training field controls

The test driver sent HE SU and HE ER SU MCS 0 frames at each
of four HE-LTF and guard-interval settings. The B210 decoded the
GI/LTF field from CRC-valid HE-SIG-A and independently measured
the cyclic prefix in the 900-byte probes.
[HE SU and HE ER SU timing parameters](https://jp.mathworks.com/help/wlan/ref/wlanhesuconfig.html)

| HE-LTF and nominal guard interval | HE-SIG-A code | Data symbol at 2447 MHz | Data symbol at 5240 MHz |
| --- | ---: | ---: | ---: |
| 1× and 0.8 µs | 0 | 2,176 samples | 1,088 samples |
| 2× and 0.8 µs | 1 | 2,176 samples | 1,088 samples |
| 2× and 1.6 µs | 2 | 2,304 samples | 1,152 samples |
| 4× and 3.2 µs | 3 | 2,560 samples | 1,280 samples |

The table uses 20 MS/s B210 captures. Each row recovered at least
one long probe on each band. In the 2× and 1.6 µs case the long
5 GHz ER SU probe did not decode, while the 5 GHz HE SU long probe
and both long 2.4 GHz probes decoded. In total, 18 of 20 target
headers decoded on 2.4 GHz, all at 2.5 MS/s. The 5 GHz controls
recovered 19 of 20 target headers at 5 MS/s. The inferred FFT
interval stayed at 2,048 samples on 2.4 GHz and 1,024 on 5 GHz.
The longer cyclic prefixes leave the HE clock division in place.

Both 900-byte frames at the longest guard interval still cut
off on 2.4 GHz. HE SU lasted approximately 5.320 ms of the
8.608 ms indicated by L-SIG at the measured clock. HE ER SU
lasted 5.352 ms of 8.672 ms. On 5 GHz the matching transmissions
lasted the indicated 4.304 ms and 4.336 ms.

The continuous RF test also exercised the HE trigger-based
mode, which takes a separate WM branch and uses vector
`0x0124a018` instead of `0x01248818`. Both unscaled
test patterns repeated every 16 samples on both PHYs. With
modem selector 6, both repeated every 128 samples on 2.4 GHz
and every 64 samples on 5 GHz. The asymmetric clock also occurs
in the HE trigger-based test generator.

The 4× HE-LTF request with a 0.8 µs guard interval automatically
set both the DCM and STBC signaling bits and GI/LTF code 3.
Together these signal the short guard interval without applying
DCM or STBC to the data field. The long 2.4 GHz SU and ER SU
probes both measured 2,176 samples per data symbol, and the long
5 GHz SU control measured 1,088. An actual STBC-only HE SU
request also decoded on both bands and kept those periods.
Explicitly setting both rate bits as well yielded only a short
HE SU header on each band. The 5 GHz ER SU long probe with 4×
HE-LTF and the short guard interval did not decode in this run.
[HE-SIG-A field definitions](https://data.epo.org/publication-server/rest/v1.2/publication-dates/2025-12-03/patents/EP4657975NWA2/document.pdf#page=23)

There was also a consistent timing relation in the long HE SU
traces. After subtracting the L-SIG airtime calculated at 5 MS/s
from the actual 2.4 GHz RF duration, all of the 900-byte SU
probes in the timing sweep had about 1.016 to 1.048 ms left.
The earlier 380-byte matched probe gave the same 1.048 ms
difference. The shorter 96-byte probes ended near their
L-SIG airtime at 2.5 MS/s. This relation identifies where the
observed truncation begins as airtime grows. The traces do
not identify the hardware rule that ends the transmission.

In a follow-up continuous test, bit 7 at PHY offset `0xa040`
read set in HE SU and cleared in HT. Setting it during HT
left the period at 64 samples on both bands. Clearing it in
HE SU left the 5 GHz waveform at 64 samples. On 2.4 GHz that
case did not yield a sustained comb. Clearing it together with
bit 11 of the vector at `0xa008` produced a sustained 128-sample
comb on 2.4 GHz and a 64-sample comb on 5 GHz. This provided
no alternate HE clock at a measurable center frequency.

Both Ravens resumed the protected 2447 MHz 5 MHz HT STBC link
after the runs. Each passed three 900-byte pings to the peer.
The host boot IDs and independent management paths were retained.

## RF band and logical PHY crossover

Moving 5 GHz to PHY 0 with both bands enabled failed on manet06
before transmit. The WM accepted the volatile EEPROM swap and
logged `SET_RX_PATH` for PHY 0 at 5180 MHz and 20 MHz. It then
asserted in `hal_cal_bb.c:1339` on the transmit CSD lookup.
The failure tuple was `band=1, pa_config=0, channel=2, wfid=0,
dbdc_en=1, dbdc_idx=1`. Using the packed fields in the lookup
at `0xe00633f4`, that tuple gives key 153. The log's `K[28]`
is the failed search index. Key 153 is absent from the 28-entry
table at `0xe0089954`. The corresponding single-band key 9 and
the normal 5 GHz dual-band keys 177 and 189 are present.
[MT7915 band selection in mt76](https://github.com/openwrt/mt76/blob/master/mt7915/eeprom.c)

With the swapped assignment and DBDC disabled before monitor
startup, the WM completed 5240 MHz, 20 MHz calibration on PHY 0.
Its trace reported `DbdcEn[0], DbdcIdx[0]`. The first captures,
using the driver's usual PHY 0 mask 1, contained no attributable
test pattern. A follow-up exercised the transmit antenna masks
explicitly. The PHY chain-control readbacks tracked each requested
mask.

| PHY 0 center and mode | Masks with a sustained HE SU comb | Forced selector 6 repeat |
| --- | --- | ---: |
| 2447 MHz, single band | `0x1`, `0x2`, `0x3`, `0xf` | 128 samples |
| 5240 MHz, single band | `0x4`, `0x8`, `0xc`, `0xf` | 64 samples |

The captures used 20 MS/s. The repeat periods correspond to
156.25 kHz and 312.5 kHz comb spacing, respectively. The normal
PHY 1, 5240 MHz control also gave a 64-sample narrow period.
At 2447 MHz on PHY 0 the same single-band setup gave 64 samples
in HT and 128 samples in both HE SU and the HE trigger-based
generator. The initial full-width mask-1 capture at 2447 MHz
did not classify, but masks 2, 3 and 15 gave the full-width
16-sample comb.

The same logical PHY can therefore generate the quarter-rate
HE test pattern at 5 GHz. The two-to-one difference remains
associated with the RF band and its emitting chain group,
whose effects are still coupled in these tests. Selecting the
5 GHz antenna masks during 2.4 GHz calibration did not yield
an attributable 2.4 GHz HE comb. The crossover did not resolve
the 2.4 GHz HE payload or mesh beamforming.

The 2447 and 5240 MHz single-band TX CSD rows address mostly
per-chain tables. Their six changed words in the shared PHY DFE
bank are at offsets `0xe738` through `0xe750` and identified
as legacy, HT and VHT power-control fields in
`bn0_phydfe_ctrl.h`.

The firmware also writes bit 16 at `0x830a3000`, bit 15 at the
PHY's offset `0x8238`, and bit 1 at PHY 1 offset `0x8550` during
channel setup. A follow-up changed these fields in the active
continuous HE SU generator, including exchanging the low
two-bit `0x8550` field between the PHYs' values. The requested
writes read back. Inverting the shared bit by itself and
inverting all three fields together left a 128-sample period
on 2.4 GHz and 64 on 5 GHz. The individual `0x8238` and
`0x8550` changes left 5 GHz at 64 samples. Their individual
2.4 GHz captures lacked sustained combs and do not establish
the output clock for those settings.

## Upper modem selectors and active RF register reads

The bench forced each of the upper eight values of PHY modem
bits [27:24] after starting the continuous HE SU generator.
Selector 6 served as the narrow reference. Selectors 8 through
14 all reproduced its 128-sample period at 2447 MHz and
64-sample period at 5240 MHz in the 20 MS/s B210 captures.
Selector 15 produced no attributable comb on either band.
The upper bit extends the set of readable selector values,
but these values yielded no additional narrow HE clock.

A packet test on the native 2447 MHz PHY used the stock WM's
5 MHz calibration with one receive path before each selector.
It decoded 20 of the 24 probes for selectors 8 through 15.
All 20 target headers had valid HE-SIG-A CRC at 2.5 MS/s.
These included HE SU and HE ER SU, all seven identifiable
upper selectors and one 900-byte HE SU probe per selector 8
through 14. Selector 15 yielded no attributable header.
Five of six bracketing selector-6 probes also decoded at
2.5 MS/s. None of the 30 probes decoded at 5 MS/s. All seven
long probes for selectors 8 through 14 ended between 4.680
and 4.696 ms, compared with 7.328 ms indicated by L-SIG.

To look for mode-dependent RFIC programming, the driver queried
13 RF offsets on the transmitting chain while requesting continuous
HT and HE SU at the ordinary and narrow modem settings. All queries
returned valid command results. On each individual band all 13
values were identical across the four test states. The two bands'
readbacks differed at `0x0160`, `0x01f0`, `0x0a1c` and
`0x0b04`. The measured words at `0x0a1c` were
`0x01010101` and `0xfffffefe`, respectively. These are MCU
RF access offsets. The register's operation on the Raven has
not been established.

The instrumented runs sometimes emitted a tone after the initial
comb. A delayed single-read run on 2.4 GHz recovered a 128-sample
comb followed by a tone. The matching control without the read
recovered the same comb and no sustained tone. The configurations
also differ in the timing of the stop command, so the source of
the later tone is unresolved. The RF readbacks do not establish
the register state of an untouched transmitter. The unqueried
selector and packet captures above supplied the clock measurements.

The only sampled mode-dependent baseband words apart from the
test vector were at PHY offsets `0xa00c`, `0xa014`, `0xa018`,
`0xa01c` and `0xa040`. In bounded continuous tests, swapping
the first four words together between the HT and HE SU values
left HT at 64 samples on both bands and HE SU at 128 on 2.4 GHz
and 64 on 5 GHz. The individual `0xa00c`, `0xa018` and
`0xa01c` changes also left the 2.4 GHz HE SU period at 128.
Changing `0xa014` alone on 2.4 GHz suppressed the identifiable
comb in the repeat. These are generator controls and the tested
writes provided no quarter-rate 2.4 GHz HE candidate.

Both Ravens resumed the authorized 2447 MHz 5 MHz HT STBC mesh.
Three reciprocal 900-byte pings passed in each direction, and
the independent management links remained up.

## RF register 0x0a1c and repeated channel setup

An RF test on manet06 varied only bits [1:0] of MCU RF access
offset `0x0a1c`. The driver queried and changed the register
with the transmitter idle, verified readbacks before and after
each capture, and restored the starting values. This kept the
RF access commands out of the captures.

At 2447 MHz, changing either chain alone to value 2 left the
continuous narrow HE SU comb at 128 samples in the 20 MS/s
capture. Chain 0 values 0 and 3 also gave 128 samples. Setting
both chains to 2 gave no sustained HE comb in two captures.
The same change left the ordinary HE and narrow HT periods
at 16 and 64 samples, respectively. At 5240 MHz, setting the
two transmit chains to value 1 kept the narrow HE SU and HT
periods at 64 samples and the ordinary HE period at 16 samples.

A normal packet test used the stock WM's 5 MHz channel setup
with one receive path at 2447 MHz and forced modem selector 6.
It sent 96-byte HE SU and HE ER SU probes and a 900-byte HE SU
probe per setting. With both RF fields at value 2, all three
headers decoded at 2.5 MS/s and the readbacks still held 2.
Across the full sweep and the channel-switch repeat, 30 of 30
target headers had valid HE-SIG-A CRC at 2.5 MS/s, with zero at
5 MS/s. The missing continuous comb did not carry over to
packet transmission.

The first 900-byte probe after module startup occupied about
4.68 ms of the 7.328 ms indicated by its L-SIG at 2.5 MS/s.
After deleting and recreating the monitor interface with the
same 5 MHz request, the long probe occupied about 1.93 ms.
The closing control with no RF writes showed the shorter
duration as well. In a separate run, explicitly setting 20 MHz
and then 5 MHz after recreating the interface recovered about
4.68 ms in both controls and with both RF fields set to 2.
The WM trace confirmed the final channel 8 switch with
`BW[5]` and `RxPath[1]`. In one capture, energy persisted
past the end of the HE burst about 7 MHz below the test
center. The reported duration follows the in-band burst.
The retune recovered the original cutoff and the eighth-rate
HE symbol clock persisted.

Both Ravens rejoined the protected 2447 MHz 5 MHz HT STBC
mesh. Three 900-byte pings passed in each direction and
independent management remained reachable.

## RF test bandwidth and generator start

The bench sent the firmware a proper 40 MHz continuous RF test
request on each calibrated HT40+ channel. At 2.4 GHz the primary
and center were channels 6 and 8. At 5 GHz they were channels
44 and 46. The WM log confirmed bandwidth code 1 and the test
vector held width code 1. The ordinary HE SU comb repeated
every 16 samples at 20 MS/s on both bands. With modem
selector 6 applied after the firmware start, both the HE SU
and HT test patterns repeated every 128 samples on both bands.
Clearing the active HE SU vector's width bits left 128 samples
on both bands. An ordinary HE SU test after the same width-bit
clear, with the modem left in its firmware-selected state,
still yielded a 16-sample period.

For comparison, the confirmed traces from the 20 MHz channel
setup gave a 128-sample narrow HE SU period at 2447 MHz and a
64-sample period at 5240 MHz. The 5 GHz setups use different
center frequencies. The 40 MHz result establishes the
continuous generator's dependence on its setup. The 128-sample
comb alone cannot determine the clock of an ordinary 40 MHz
packet or isolate which part of the setup caused it.

A follow-up waited for the requested vector and the generator
start bit before writing any registers. The test used active
readbacks at `0x830ac004`, `0x830ac058` and PHY offset
`0x8200`. During the 5 GHz 40 MHz RF test, clearing the first
two words and exchanging bit 31 of the third left the
128-sample period. These were tested individually and together.
Exchanging the three values together at 2.4 GHz with the 40 MHz
test also gave 128 samples. In the confirmed 20 MHz setup the
RF test already set the first two words to the expected
alternate values, so only the bit-31 write changed hardware
in that comparison. The narrow HE SU periods remained 128
and 64 samples at 2447 and 5240 MHz, respectively.

A further diagnostic cleared and reapplied the generator start
bit at PHY offset `0xa004` with the settings in place. The
usable captures had a narrow comb followed by a single tone.
They did not show a separated second comb with which to
measure the rearmed state. One 5 GHz 40 MHz combined test
timed out waiting for the initial start bit prior to the
register intervention. The gate test does not establish
whether these fields are latched at start.

Both Ravens returned to protected 2447 MHz 5 MHz HT STBC
peering and passed three 900-byte pings in each direction.
The independent management paths remained up.

## Packet timing after 20 MHz and 40 MHz channel setup

On the 5 GHz radio of manet06, the 20 MHz control used
5240 MHz. For the 40 MHz setup the primary channel was 5220 MHz
and the center was 5230 MHz. The driver forced modem selector 6
and sent fixed-20 MHz MCS 0 action probes with identical
transmit descriptor rate and width fields across the two setups.
Each case included 96-byte and 900-byte HE SU payloads and
one 96-byte HE ER SU payload. The six header decodes in the
20 MHz setup had valid HE-SIG-A CRC at 5 MS/s. With the 40 MHz
setup all six decoded at 2.5 MS/s after digitally correcting
the receiver's known 5 MHz tuning offset. The on-air headers in
both setups carried the same bandwidth, GI/LTF and L-SIG
fields for their corresponding probe.

The cyclic prefix of each 900-byte HE SU capture independently
confirmed the corresponding symbol interval. The burst length
was measured within the occupied channel. Both clocks were
crossed with a paired change of the low two bits of the
PHY PLL selector at `0x830a3000` and the MAC clock register
at `0x820b00a0`.

| Channel setup | PLL and MAC selectors | Waveform clock | Samples per HE data symbol at 20 MS/s | In-band burst | L-SIG airtime |
| --- | --- | --- | ---: | ---: | ---: |
| 5240 MHz, 20 MHz | 0 and 0 | 5 MS/s | 1,088 | 1.920 ms | 3.664 ms |
| 5240 MHz, 20 MHz | 2 and 2 | 5 MS/s | 1,088 | 3.656 ms | 3.664 ms |
| 5230 MHz, 40 MHz | 0 and 0 | 2.5 MS/s | 2,176 | 1.928 ms | 7.328 ms |
| 5230 MHz, 40 MHz | 2 and 2 | 2.5 MS/s | 2,176 | 4.672 ms | 7.328 ms |

The radio can reproduce the slower waveform and shortened long
frame seen at 2.4 GHz while still operating in the 5 GHz band.
The paired PLL and MAC setting changed the cutoff and left
the waveform clock in place. The measurements do not distinguish
which of the two selectors affects the cutoff. The 40 MHz setup
also changed the RF center within the band. The two setups
left different readbacks at the modem, PLL and PHY offset
`0x8200[31]` before the lab applied its clock controls.

Both Ravens' management addresses and the management hop
stopped answering during the 5 GHz sequence before the 2.4 GHz
repeat. A passive 700 ms B210 capture at 2447 MHz afterward
decoded seven distinct FCS-valid 5 MHz beacons from manet05.
It did not establish manet06's state or a protected link between
the two. The workstation retained its existing internet route.

## Payload recovery from the saved B210 captures

A BPSK/BCC decoder for the fixed-20 MHz, one-stream HE SU
probes used a portion of the known action payload for channel
estimation. It decoded the 5240 MHz, 5 MS/s control as a
928-byte MPDU with all 900 action payload bytes and a valid
received FCS. The on-air data therefore confirms the
quarter-rate transmit control independently of the HE header
and envelope measurements.
[HE data coding and interleaving reference](https://patents.google.com/patent/US20230388051A1/en)

With the 5230 MHz, 2.5 MS/s setup and PLL/MAC selectors 2/2,
the same decoder recovered the first 555 of 900 payload bytes.
Of those, 410 followed the symbols used to estimate the channel
and all 410 matched the test payload. Two prior 2447 MHz runs
at 2.5 MS/s with the native 5 MHz setup ended at the same
40-symbol point and yielded the same 555-byte prefix. Bits after
the end of the burst are unavailable, including the FCS. The
5240 MHz control retained 64 data symbols.

Using channel estimates from the matching longer probe, the
decoder also recovered a complete 96-byte HE SU action payload
at 5 MS/s from 5240 MHz and at 2.5 MS/s from 2447 MHz. Both
124-byte MPDUs included their original valid frame checksums.
The 2447 MHz frame used the stock WM's native 5 MHz channel
setup with one receive path and modem selector 6. This
establishes that the slower transmitter can finish a short
HE SU packet even though the 900-byte packet is cut off. The
receiver in this check was the B210 with offline decoding.

The matching 96-byte HE ER SU probes also decoded with their
original valid frame checksums, at 5 MS/s on 5240 MHz and at
2.5 MS/s on 2447 MHz. Those captures were classified as HE ER
SU by their repeated HE-SIG-A symbols and valid HE-SIG-A CRC
before payload recovery. Both HE formats can therefore carry
a complete short packet at the existing 2.4 GHz transmit clock.

## Independent PLL and MAC selector test

After manet06 restarted, it accepted the stock firmware's
native 5 MHz channel request at 2447 MHz with one receive
path. The driver held modem selector 6 and separately set the
low two bits of the PLL and MAC registers to 0 or 2. Each
setting followed a 20 MHz to 5 MHz retune. All 12 target
headers across the four settings decoded at 2.5 MS/s and none
decoded at 5 MS/s. The four long HE SU probes had 2,176
samples per HE data symbol at 20 MS/s.

| PHY PLL selector | MAC clock selector | 900-byte HE SU in-band burst |
| ---: | ---: | ---: |
| 0 | 0 | About 1.9 ms |
| 2 | 0 | About 1.9 ms |
| 0 | 2 | About 4.68 ms |
| 2 | 2 | About 4.68 ms |

The MAC setting changed the cutoff in this packet setup. The
PLL change left both the measured clock and cutoff in place.
All four long frames signaled 7.328 ms at 2.5 MS/s. In the
PLL 2 and MAC 2 capture, an overlapping signal extended raw
energy past 6 ms. The HE cyclic prefix stopped after the same
last complete symbol as in the MAC-only case. The closing
PLL 0 and MAC 0 capture yielded no attributable target header.
An initial run using a new SSH connection for each probe
also yielded no attributable target. The four classified cells
came from the repeat with a persistent SSH connection.

The test used manet06's onboard management interface, separate
from the MT7915. After the test the stock driver and boot
radio configuration returned, including the 2447 MHz 40 MHz
mesh and the 5180 MHz access point. Management was verified
over SSH after restoration. Manet05 was still unreachable,
so this test did not verify protected 5 MHz peering.

## RF bandwidth and digital coefficient crossover

The bench used the 5 GHz frequency pair at 5240 and 5230 MHz
as positive controls for 5 and 2.5 MS/s, respectively. It
read the stock RF bandwidth fields after freshly setting
20 MHz or 40 MHz. In 5 GHz chains 2 and 3, setting 40 MHz
changed the three monitored RF words as follows.

| MCU RF offset | Field mask | 20 MHz readback | 40 MHz readback |
| --- | --- | --- | --- |
| `0x0160` | `0xc0000000` | `0x20000000` | `0x60000000` |
| `0x0b00` | `0x3f000000` | `0x08402000` | `0x10402000` |
| `0x0b04` | `0x000000c0` | `0x1f0f0700` | `0x1f0f0740` |

With RF writes limited to those masks, moving the three fields
in either direction left the packet clock unchanged. In the
40 MHz setup, setting baseband bit `0x83098200[31]` to its
20 MHz value, by itself and with the three RF fields, also
left the 2.5 MS/s clock. Readbacks after the RF captures
confirmed the alternate values on both chains.

A separate snapshot read 49 addresses derived from WM memory
instructions that both read and wrote their target. Comparing
the calibrated 5 GHz states, that set differed at the modem
selector and the per-chain DFE coefficient. The live
coefficient at offsets `0x8302d0ac` and `0x8303d0ac`
doubled from `0x000fa200` to `0x001f5400`. Swapping its
bits [25:8] in either direction before packet transmission
left the symbol rate unchanged. Applying the 20 MHz values
of the listed RF fields, coefficient and baseband bit
together to the 40 MHz setup still produced 2.5 MS/s.

At 2447 MHz, the control was the stock WM's native 5 MHz
setup with one receive path. Applying the 40 MHz RF widths
alone, then jointly with the doubled DFE coefficient on
chains 0 and 1, also left 2.5 MS/s. Across the controlled
sequences, nine target HE headers validated at 5 MS/s in
the 5 GHz 20 MHz setup. Seventeen validated at 2.5 MS/s in
the 5 GHz 40 MHz setup and ten at 2.5 MS/s on 2.4 GHz.
Cyclic prefix correlations above 0.97 independently measured
1,088 or 2,176 samples per HE data symbol in every 900-byte
capture used in the comparison.

The first run revealed that deleting and recreating a
monitor interface with the same width could retain the
previous RF write. Later captures explicitly retuned to the
other width before calibrating the target width. One early
receive capture overflowed over USB. A later sequence was
interrupted by a restore timer left by an earlier run. The
completed 2.4 GHz comparison repeated those cases with a
timer bound to the specific run.

The normal boot radio configuration on manet06 and its
onboard management path were verified after restoration.
Manet05 remained unreachable, leaving the protected 5 MHz
link unverified.

## Firmware receive-path channel request

A bench-only driver control issued `SET_RX_PATH` (`0x4e`)
with alternate channel geometry while keeping the host
channel definition fixed. The stock WM dispatched the request
to `rlmPhyExtCmdChannelSwitch` and ran `halPhyCalSwChCal`.
The driver then reapplied modem selector 6 and MAC selector 2
before sending the same three probes in each configuration.

| Host channel setup | Firmware request | B210 RF centre | HE clock | 900-byte HE data symbol |
| --- | --- | ---: | ---: | ---: |
| 5 GHz, 20 MHz | Control | 5240 MHz | 5 MS/s | 1,088 samples |
| 5 GHz, 40 MHz | Control | 5230 MHz | 2.5 MS/s | 2,176 samples |
| 5 GHz, 40 MHz | 20 MHz | 5240 MHz | 5 MS/s | 1,088 samples |
| 5 GHz, 20 MHz | 40 MHz | 5230 MHz | 2.5 MS/s | 2,176 samples |

The clock came from CRC-valid HE-SIG-A in short HE SU, long
HE SU and short HE ER SU frames. Independently, the cyclic
prefix matched the HE data symbol periods at 20 MS/s with
correlation of 0.971 or higher. The shifted RF centres show
that the command also retunes transmit. In these 5 GHz cases
the clock followed the calibration request with both firmware
width and RF centre changed together.

At 2447 MHz, the host kept its native 5 MHz channel with one
receive path. Firmware accepted the 20 MHz request with
primary and centre channel 8, and the 40 MHz request with
primary channel 6 and centre channel 8. Both logged one
receive path and an RF centre of 2447 MHz. The initial pass
recovered only one target frame across the two treatments,
an HE ER SU header at 2.5 MS/s after the 20 MHz request.

The repeat captured nine probes per setting, including native
5 MHz controls before and after the requests. Of the 36
probes, 28 yielded a CRC-valid target header at 2.5 MS/s.
The 20 and 40 MHz requests each yielded seven of nine,
including both HE formats. No target header decoded at
5 MS/s. All 11 classified 900-byte probes had 2,176 samples
per data symbol at 20 MS/s, including the five after an
alternate request. Cyclic prefix correlation was at least
0.981. The results rule out these receive-path requests as
a way to get quarter-rate HE at 2447 MHz.

Manet06 returned to its boot radio configuration and stayed
reachable through its separate onboard management interface.
Manet05 reappeared as an authorized 40 MHz mesh peer and
briefly accepted SSH over the mesh. Its onboard management
link was unavailable during the captures. No protected
5 MHz peer or beamforming measurements were made in this
test.

## Transmit clock by RF centre

The first 5 GHz crossover changed width and centre together.
To separate them, the bench calibrated at 5230 MHz with the
normal 40 MHz geometry, then used `SET_RX_PATH` to request
20 MHz with both firmware channel fields set to channel 46.
The monitor interface retained its 40 MHz configuration.
The WM logged a successful calibration at 5230 MHz with
`BW[0]`, and the B210 saw the target transmission at that
same centre. Both firmware widths produced 2.5 MS/s.

On a fresh driver load, the bench also entered the 5230 MHz
20 MHz state from an ordinary 20 MHz calibration at 5240 MHz.
Both `SET_RX_PATH` and `CHANNEL_SWITCH` completed and logged
20 MHz calibration at 5230 MHz. Both produced HE SU at
2.5 MS/s. A previous 40 MHz calibration at that centre was
therefore unnecessary to reproduce the slower clock.

| 5 GHz RF centre | Firmware setup | HE clock |
| ---: | --- | ---: |
| 5180 MHz | 20 MHz | 2.5 MS/s |
| 5190 MHz | 40 MHz | 2.5 MS/s |
| 5200 MHz | 20 MHz | 2.5 MS/s |
| 5220 MHz | 20 MHz | 2.5 MS/s |
| 5230 MHz | 20 and 40 MHz | 2.5 MS/s |
| 5240 MHz | 20 MHz, one or two receive paths | 5 MS/s |

All cells in the table yielded a 900-byte HE SU header whose
cyclic prefix confirmed either 1,088 or 2,176 B210 samples
per HE data symbol at 20 MS/s. The 5180, 5200, 5220 and
5240 MHz controls used identical transmit descriptor words.
The calibration log placed all four in RF group 2. At
5240 MHz, switching from two receive paths to one preserved
the 5 MS/s clock for both HE SU and HE ER SU. The decoder also
recovered the complete 900-byte HE SU action payload and
verified the received FCS at 5240 MHz with each receive-path
count. A second run reopened at 5220 MHz and retuned to
5240 MHz. It reproduced 2.5 and 5 MS/s, respectively. These
results show that the firmware width and receive-path count
are insufficient to select the quarter-rate clock.

The bench also requested upper-band 5 GHz centres from 5745
to 5805 MHz. The receiver collected no attributable target
waveform on those runs or on the higher-gain repeats at 5745
and 5785 MHz. Those captures do not classify the clock.

At 2.4 GHz the WM accepted native 5 MHz calibration with one
receive path on all seven remaining 5 MHz centre frequencies
from 2417 through 2457 MHz. At 2417, 2422, 2427, 2432, 2442
and 2452 MHz, target headers decoded only at 2.5 MS/s. At
2457 MHz no target header passed the CRC checks. Three long
capture files at that centre showed a candidate data-symbol
period of 2,176 samples with cyclic prefix correlation of
0.997 or higher. Without a matching header that observation
does not establish frame identity. Neither 2447 MHz control
yielded a target header at 5 MS/s.

The test used manet06's independent onboard interface. The
original boot driver and radio configuration were verified
after the captures. This test measured transmitted waveforms
and did not verify protected 5 MHz peering or sounding.

## Register and waveform comparison at 5220 and 5240 MHz

The bench alternated 5220 and 5240 MHz twice with 20 MHz WM
calibration and identical transmit descriptors. Of 103
baseband and 16 RFIC register readbacks, only the active
per-chain DFE coefficients differed after applying the same
host clock selectors. At offsets `0x8302d0ac` and
`0x8303d0ac`, the values were `0x000fb200` at 5220 MHz
and `0x000fa200` at 5240 MHz. The raw PLL selector before
the host override also differed on the first 5220 MHz pass.
That change did not recur when returning to 5220 MHz.

Swapping the two DFE fields at bits [25:8] in either direction
left the two clocks unchanged. The B210 decoded all six
target headers after the swaps. The 900-byte HE SU probes
still had 2,176 samples per data symbol at 5220 MHz and 1,088
at 5240 MHz. At native 2447 MHz, applying the 5240 MHz
coefficient to both 2.4 GHz chains still gave nine CRC-valid
HE headers at 2.5 MS/s in the repeat. The coefficient writes
read back after transmission.

The firmware's continuous HE SU generator reproduced the same
split. With modem selector 6, the comb repeated every 128 B210
samples at 5220 MHz and every 64 at 5240 MHz. This held with
PLL selectors 0 and 2. The active TX vector matched, and 21
of 23 active register values matched. The two differing
values were the same DFE coefficients tested above. The
2447 MHz generator repeated every 128 samples at PLL selector
0. Its selector-2 capture did not yield an attributable comb.
The frequency dependence therefore persists outside the MAC
packet scheduler.

The WM lookup at `0xe006349c` returns the index of a CSD key.
The caller uses that index to read one 52-byte row at
`0xe008810c`. The row selects addresses and values through
compressed tables. In the April 2024 image, key 42, the
native 2.4 GHz 5 MHz state with one receive path, expands to
180 register writes. Key 105, the 5 GHz 20 MHz state with
two receive paths, expands to 124. Only four destination
addresses are shared. A key alias would still select the
original row's PHY and chain register addresses.

Reading the 123 CSD destinations outside the first snapshot
revealed one additional difference, `0x8309f104[17]`.
The register read `0x81f6b01f` at 5220 MHz and `0x81f4b01f`
at 5240 MHz. The source CSD row programs the same initial
word for both. The subsequent WM frequency calculation at
`0xe005ff00` writes this field and sets two fields in
`0x83096010`. The latter read `0x013a013a` at 5220 MHz and
`0x01390139` at 5240 MHz.

Exchanging `0x8309f104[17]` by itself, then exchanging it
together with the two 12-bit fields in `0x83096010`, left
2.5 MS/s at 5220 MHz and 5 MS/s at 5240 MHz. Ten target
headers passed CRC across these four treatments. The
readbacks after transmission matched the alternate settings.
At 2447 MHz, setting and clearing the corresponding bit in
`0x8308f104` yielded five CRC-valid target headers at
2.5 MS/s across both settings.

Finally, the bench exchanged the DFE coefficients and all
three frequency fields together. Each treated channel
matched the opposite channel's entire 242-register snapshot
before transmission. A separate readback confirmed the
paired fields in `0x83096010`. The B210 still recovered
three headers at 2.5 MS/s from 5220 MHz and three at 5 MS/s
from 5240 MHz, including both HE formats at each centre.
The long probes had 2,176 and 1,088 samples per HE data
symbol, respectively. At 5240 MHz the decoder recovered the
complete 900-byte payload and verified its received FCS.
At 2447 MHz, clearing the corresponding
bit and applying the 5240 MHz DFE coefficients together also
left 2.5 MS/s. The long probe there measured 2,176 samples
per symbol.

All register and waveform tests used the MT7915 on manet06
with separate onboard management. The stock driver, boot
mesh and access point returned after the last run. The
protected 5 MHz mesh link and sounding remain unverified.

## RF-chip access and live WM centre state

The WM calibration code calls RF read and write callbacks
through slots at `0x0001e0b0` and `0x0001e0b4`. Tracing
those calls identified 23 offsets read and written by the
firmware. The bench read those offsets and five previously
used offsets on all four RF paths. All 112 readbacks matched
between 5220 and 5240 MHz over two passes before and after
packet transmission. The B210 still measured 2.5 and 5 MS/s,
respectively. [mt76 RF register access](https://code.googlesource.com/linux/torvalds/linux/+/dab01c597f6bd40e0efe7da967b8374ca1971b79/drivers/net/wireless/mediatek/mt76/mt7915/mcu.c#4175)

RF offsets `0x0c18` and `0x0c1c` differed between the 2.4 GHz
and 5 GHz path setups. The masked writes in the WM code
select bits [17:14] and [13:10], respectively. At 2447 MHz,
copying either field independently from the corresponding
5240 MHz transmit path left every classified target header
at 2.5 MS/s. Four passed CRC with the first field changed and
three with the second. After changing both, no target header
passed CRC. The two long captures did contain candidates at
2,176 samples per data symbol with cyclic prefix correlation
of 0.997, which does not establish frame identity. Copying
both fields from 2447 to 5240 MHz preserved the 5 MS/s
headers in the reverse test. All masked writes read back
after transmission.

The host could read the WM's live channel-calibration state
through the driver's PCI register remap. Two words from the
known CSD table matched the stock image. The centre-frequency
word at `0xe00d310c` read 2437000 on the boot mesh, whose
configured centre is 2437 MHz. In two passes each at 5220
and 5240 MHz, it reported the actual centre in kHz and was
the only difference in 29 sampled words from the calibration
state. Both 5 GHz states logged RF group 2, synthesizer index
1, the same DPD mode and a 40 MHz crystal.

After calibration, the bench exchanged only the live WM
centre-frequency word, without issuing another channel
command. The writes stayed in place throughout capture. The
5220 MHz setup still transmitted at 5220 MHz and yielded
three target headers at 2.5 MS/s. The 5240 MHz setup still
transmitted at 5240 MHz and yielded two target headers at
5 MS/s. The 900-byte probes had 2,176 and 1,088 B210 samples
per data symbol, respectively. At 5240 MHz, the complete
900-byte payload matched and passed the received FCS check.
The measured signal centres
remained within 0.2 MHz of the original receiver tune.
The bench restored and verified the WM word after each run.
The retained centre word alone therefore does not select the
transmit clock after channel calibration.

The stock driver, boot radio configuration and separate
management path on manet06 were verified after the tests.
These results cover single-radio transmissions. Protected
5 MHz mesh delivery and sounding were still unverified.

## Retune callbacks and synthesizer programming

A read-only lab driver used the PCI layer-2 remap explicitly
for the WM's low SRAM addresses. Normal register access
treats those addresses as host BAR offsets. The RF read, RF
write and channel-calibration callbacks at `0x0001e0b0`,
`0x0001e0b4` and `0x0001e0d0` pointed to `0x00020f8e`,
`0x00020f9c` and `0x000210d6`, respectively, at 5220, 5240
and 2447 MHz. The ROM wrappers indirect through another
table. The resolved targets were `0x0000e2fc` for RF reads,
`0x0000e4c4` for RF writes and `0xe0010534` for calibration.

The calibration call from the WM passes operation 1 and
suboperation 10. Those dispatch to code that conditionally
invokes the synthesizer routine at `0xe001b3ee`. The live
instruction windows in this path matched bytes in the stock
ROM patch image. The 5220, 5225, 5230, 5235 and 5240 MHz
centres all select the same two coarse lookup entries in
this routine. It also computes frequency-dependent values
and writes them to RF register groups including `0x0c6c`,
`0x0c70` and `0x0c7c` or `0x0ca8`, `0x0cac` and `0x0cb8`,
depending on the selected path. These groups were outside
the previous 28-offset RF snapshot.

The stock WM accepted 20 MHz calibration centred at 5225
and 5235 MHz through `SET_RX_PATH`. The B210 decoded both
HE SU and HE ER SU at 2.5 MS/s at 5225 MHz, and HE SU at
2.5 MS/s at 5235 MHz. The long frames at both centres had
2,176 samples per symbol. Returning to 5240 MHz gave
1,088 samples per symbol and valid headers at 5 MS/s.

The bench also used the firmware's scan-bypass-DPD reason
on full channel-switch requests. The WM logged DPD mode 9
at both 5240 MHz under 20 MHz calibration and at native
2447 MHz under 5 MHz calibration with one receive path.
The B210 decoded three target headers on each channel.
Both HE formats remained at 5 MS/s at 5240 MHz and at
2.5 MS/s at 2447 MHz.

Manet06 stopped answering after two diagnostic processes
overlapped on the shared debugfs register selector. The
spare adapter still received fresh beacons from its mesh
radio, and the workstation retained its internet route.
The cause of the management outage was unverified. A lab
driver with a read-only synthesizer snapshot now compiles.
It sends explicit addresses to the RF query while holding
the radio lock, so it does not use the shared selector.
Its device test awaits management recovery.

### Synthesizer write predictions from the stock ROM patch

For the measured calibration contexts, the routine selects
RF selector 3 at 5220 and 5240 MHz and RF selector 0 at
2447 MHz. Both 5 GHz contexts start with bytes `02 04 01`
and follow the same routing and 50 MHz reference arithmetic.
The 2447 MHz context starts with `00 02 00`. Operation 1,
suboperation 10 passes zero as the second argument, so the
2.4 GHz path doubles the centre before its 60 MHz reference
calculation and uses entry zero in the auxiliary RF tables.

At these integer-MHz centres, the routine forms the first
word from bit 31, a 10-bit integer quotient at bit 20, and
a 20-bit rounded fraction. The second word is
`floor((240 * centre + 1.5 * reference) / reference)`, with
the doubled centre on the 2.4 GHz path.
The third word packs the two coarse table values at bits
12 and 4. This uses the quotient and remainder outputs of
the [Andes DIVR instruction](https://docs.alexrp.com/nds32/nds32.pdf#page=42).

| Centre (MHz) | RF selector | Word 1 | Word 2 | Word 3 | Measured HE sample rate |
| --- | --- | --- | --- | --- | --- |
| 5220 | 3 | `0x86866666` | `0x000061e1` | `0x0000d0d0` | 2.5 MS/s |
| 5225 | 3 | `0x86880000` | `0x000061f9` | `0x0000d0d0` | 2.5 MS/s |
| 5230 | 3 | `0x8689999a` | `0x00006211` | `0x0000d0d0` | 2.5 MS/s |
| 5235 | 3 | `0x868b3333` | `0x00006229` | `0x0000d0d0` | 2.5 MS/s |
| 5240 | 3 | `0x868ccccd` | `0x00006241` | `0x0000d0d0` | 5 MS/s |
| 2447 | 0 | `0x85191111` | `0x00004c79` | `0x0000a0a0` | 2.5 MS/s |

The firmware writes the three words at `0x0ca8/0x0cac/0x0cb8`
for selector 3 and `0x0c6c/0x0c70/0x0c7c` for selector 0.
The intermediate 5 GHz predictions assume the same RF
selector as the two controls with recorded contexts.
The 5220 through 5240 MHz rows use the same integer divider
and coarse values. The changing fraction and second
word follow the carrier frequency arithmetic. The predicted
words have yet to be compared with live readbacks.

On the 2447 MHz path, the routine also writes the following
values to RF selector 0 before programming the three words.

| RF offset | Predicted write |
| --- | --- |
| `0x0c60` | `0x1a401505` |
| `0x0c68` | `0x40000010` |
| `0x0c74` | `0x03481409` |
| `0x0d04` | `0x33445566` |
| `0x0d08` | `0x67773344` |
| `0x0d0c` | `0x55666777` |

The routine clears bit 2 of `0x0c44` on this path. It clears
bit 29 of `0x0160` on selector 0 and sets it on selector 3
for the respective 2.4 and 5 GHz contexts. It polls bit 21
of `0x0d7c` while toggling the calibration controls in
`0x0cc4` and `0x0d20`. The diagnostic can read their settled
state after retune and around each transmit capture.

The updated lab module compiles with the extra 2.4 GHz
readbacks. The local `compare-synth.py` helper was checked
against synthetic match, mismatch and missing-register
snapshots. When manet06 management returns, collect these
readbacks and a B210 capture at 5220, 5240, 5220 again and
native 2447 MHz. Use the predicted carrier writes to check
which values survived the retune and compare the remaining
register fields between the measured sample-rate states.

### Frequency-specific write in a second calibration callback

After the synthesizer call, suboperation 10 invokes
`0xe00124ba`. This helper selects banks by context byte 1
and initializes them with fixed values. It does not load
the centre field at context offset `0x0c`. The matched
5220 and 5240 MHz contexts therefore use the same bank
and fixed initialization in this helper.

The ROM patch also installs `0xe00199d0` in callback slot
`0xe00219bc`. This is calibration type 1, ID 18, in the
operation-0 dispatcher at `0xe000fd92`. Its call at
`0xe0019ad4` passes the calibration centre in kHz and
a per-chain offset. The callee `0xe00144b2` explicitly
matches `5240000` and programs `0x83007a50` plus the
chain offset. It clears bits 7:0 and ORs in a value
derived from five RF calibration measurements. The
5180 MHz case uses the same address and places its
result at bit 16 after clearing bits 23:16. The
function uses a sign-extended byte for the result.

Among the previously measured centres, 5220 and 5235 MHz
have no exact match in this function. The 2.4 GHz cases
are 2412 and 2442 MHz at `0x83007a40` and 2472 MHz at
`0x83007a44`, plus the chain offset. In the previous
native 5 MHz sweep, 2442 MHz still transmitted HE at
2.5 MS/s. The dispatcher can substitute a representative
calibration centre from the SRAM table at `0x00208810`,
so the channel centre alone does not establish which
case ran. The role of these fields in setting the HE
clock remains unverified.

The read-only lab snapshot now includes the callback
pointer, the frequency table and the applicable
per-chain registers. The lab module builds, and the host
comparator still detects RF matches and mismatches in
snapshots with the added records. Compare the
`0x83027a50` and `0x83037a50` values after matched 5220
and 5240 MHz retunes before attributing the rate
difference to this path. No device readbacks for these
registers have been captured yet.

### Temporary access through the mesh

The independent management addresses for both Ravens
remained unreachable. The workstation joined manet03
using the spare Wi-Fi adapter and kept its internet route
on the primary Wi-Fi adapter. Manet06's mesh address
answered two ICMP probes and offered the SSH host key
already recorded for both of its addresses. Subsequent
SSH sessions through manet03 and manet04 timed out.
SSH forwarding directly from manet03 also timed out
during the banner exchange.

On manet03, the B.A.T.M.A.N. originator table selected
manet05's `wlh0` as the next hop for both Ravens' MT7915
mesh interfaces. The recorded last-seen times for both
originators advanced past 80 seconds, refreshed to about
3 seconds, and then advanced past 41 seconds. Manet04
remained visible in each snapshot. Two B.A.T.M.A.N.
echo probes from manet03 to manet06 timed out. This path
also crosses the MT7915 on manet06, so a monitor-mode
retune or driver reload requires another management path.

The workstation's spare USB Ethernet adapter accumulated
receive errors without delivering packets. The alternate
NCM configuration failed with a USB protocol error. The
USB port was reset and the original ECM configuration
returned, but the adapter still delivered no packets.
During a brief SSH window, manet06 reported its onboard
`wlan0` disconnected, with no IPv4 address. Its onboard
management association and bench address were restored.
The firewall then rejected SSH while the device answered
ARP. A runtime rule scoped to TCP port 22 on the onboard
interface and the workstation's bench address restored
direct SSH. The internet route stayed on the primary
workstation Wi-Fi throughout. Manet05's independent
management address remained unreachable.

### Live readbacks after restoring manet06 management

The stock ROM patch's callback slot `0xe00219bc` contained
`0xe00199d0` in all four captures. The registers at
`0x83027a48`, `0x83027a50`, `0x83037a48` and `0x83037a50`
all read zero after retune and before and after transmission
at 5220 and 5240 MHz. The corresponding 2.4 GHz registers
at offsets `0x7a40` and `0x7a44` also read zero on both
chains at 2447 MHz. These readings show that the settled
state at those addresses is identical across the controls.
The live representative frequency table includes 2442 MHz,
5200 MHz and 5310 MHz. It contains neither 5220 nor 5240 MHz.

The synthesizer carrier words matched the ROM predictions
except for bit 31 of the first word, which was clear in
every settled read. The word read `0x06866666` at 5220 MHz,
`0x068ccccd` at 5240 MHz and `0x05191111` at native
2447 MHz. The second and third words and the six native
2.4 GHz table writes matched exactly. At 5 GHz the only
other observed change in these snapshots was in the low
bits of selector 3's RF `0x0d7c` status register. Those
bits also changed within each centre, and both controls
read `0x403b0001` immediately before one transmission.
Neither this status nor the newly sampled calibration
registers identified a clock setting that tracks the rate.

| RF centre and run | HE SU 900-byte probe header | B210 samples per HE data symbol |
| --- | --- | --- |
| 5220 MHz | 2.5 MS/s | 2,176 |
| 5240 MHz | 5 MS/s | 1,088 |
| 5220 MHz repeat | 2.5 MS/s | 2,176 |
| Native 2447 MHz, one RX path, repeat | 2.5 MS/s | 2,176 |

The B210 recovered CRC-valid HE SU and HE ER SU headers
at each centre, and cyclic-prefix correlation from the
900-byte HE SU probes independently confirmed the symbol
periods. The first 2447 MHz capture started too late to
classify all frames reliably. The repeat reused the
management SSH session, and all three target headers
decoded at 2.5 MS/s. No quarter-rate 2.4 GHz frame,
authenticated HE data exchange or sounding was verified
in these captures.

Both runs returned manet06 to its boot module and original
wireless configuration. Before and after the runs its mesh
interface reported a 40 MHz configuration centred at
2437 MHz with 2447 MHz primary. The native 5 MHz test was
performed on the temporary monitor interface. Direct
onboard management worked after both runs.

### Clock comparison just below and above 5240 MHz

On manet06, the monitor interface used 5240 MHz HT20.
A firmware receive-path request calibrated at 5235 MHz.
Full channel-switch requests calibrated at 5240 and
5245 MHz with DPD scan bypass, then returned to 5240 MHz.
The stock WM logged successful 20 MHz calibration at
each requested centre, including DPD mode 9 on both
5240 MHz runs and the 5245 MHz run. The B210 tuned to the
calibrated carrier for each capture.

| RF centre and run | B210 HE rate | Samples per HE data symbol |
| --- | --- | --- |
| 5235 MHz | 2.5 MS/s | 2,176 |
| 5240 MHz | 5 MS/s | 1,088 |
| 5245 MHz | 2.5 MS/s | 2,176 |
| 5240 MHz repeat | 5 MS/s | 1,088 |

CRC-valid HE SU headers and cyclic-prefix correlations
from 900-byte HE SU probes confirmed all four rates.
The 5245 MHz run also yielded a CRC-valid 96-byte HE
ER SU header at 2.5 MS/s. The 5240 MHz runs decoded both
HE formats at 5 MS/s.

At 5245 MHz, RF selector 3 read `0x068e6666` at
`0x0ca8` and `0x00006259` at `0x0cac`, consistent
with the stock carrier calculations. With matched
firmware bandwidth, path count and DPD mode at 5240
and 5245 MHz, the pre-transmit snapshot differed in those
two carrier words and in the low bits of RF calibration
status `0x0d7c`. The 5 MS/s result is bounded by slower
controls at the two neighboring 5 MHz centres.

### RF carrier crossover with channel calibration held

A lab-only monitor command exchanged selector 3's
`0x0ca8` and `0x0cac` between the measured 5220 and
5240 MHz values. It checked the original values and wrote
the two carrier words under the radio mutex. It did not
issue a second firmware channel calibration. The B210
captured at the new carrier and again at the original
carrier for each direction.

| Original WM calibration | Carrier after RF writes | B210 HE rate | Samples per HE data symbol |
| --- | --- | --- | --- |
| 5220 MHz | 5240 MHz | 2.5 MS/s | 2,176 |
| 5240 MHz | 5220 MHz | 5 MS/s | 1,088 |

The programmed carrier words read back before and
after transmission. Each moved carrier yielded the two
expected HE SU headers and the HE ER SU header. The
old-carrier captures yielded no decodable target headers.
The long HE SU probes independently confirmed the
sample rates by cyclic-prefix correlation. A stock
5240 MHz calibration afterward again yielded an HE ER
SU header at 5 MS/s.

The on-air carrier followed the two RF writes while the
waveform clock followed the earlier channel calibration.
The carrier fields therefore do not explain the HE clock
split. The experiment held the rest of the channel state
and did not identify the calibration field that selects
the rate.

### Split primary and centre requests

The bench tried splitting the primary and centre fields of the
20 MHz firmware request between 5220 and 5240 MHz in both directions.
In each case, stock WM normalized the request to a 40 MHz
calibration centred at 5230 MHz. Its logs reported internal
`BW[1]` and the settled RF carrier words matched 5230 MHz.
The first captures were tuned to the requested centres. The bench
repeated the tests with the B210 tuned to the actual 5230 MHz carrier.

| Requested primary | Requested centre | Effective calibration | HE sample rate |
| --- | --- | --- | --- |
| 5220 MHz | 5240 MHz | 5230 MHz, 40 MHz | 2.5 MS/s |
| 5240 MHz | 5220 MHz | 5230 MHz, 40 MHz | 2.5 MS/s |
| 5240 MHz | 5240 MHz | 5240 MHz, 20 MHz | 5 MS/s |

The three captures in each row yielded the expected CRC-valid
headers. Cyclic-prefix correlation confirmed 2,176 samples per
long HE data symbol in the first two rows and 1,088 in the last.
The firmware normalization couples the effective centre and
bandwidth, leaving the independent effect of the primary field
unresolved.

Manet06 returned to the boot driver after the tests and its
onboard management remained reachable. Manet05's independent
management address still did not answer. The workstation internet
route stayed on its primary Wi-Fi adapter.

### Additional PHY readbacks and native timing fields

A read-only pass added 18 aligned PHY addresses that the
stock WM or ROM patch uses for both reads and writes. The
new registers matched before and after transmission at
5220 MHz and 5240 MHz, and the B210 decoded HE SU at 2.5
and 5 MS/s respectively. Returning to 5220 MHz reproduced
2.5 MS/s. The new readbacks did not expose the clock selector.

The frequency-dependent firmware routine at `0xe005ff00`
writes two 12-bit fields at `0x83086010` on PHY 0. Earlier
2.4 GHz tests left those fields at their native value.
This run used native 2447 MHz, 5 MHz calibration with one
receive path and exchanged both fields together before
transmission. Readbacks after transmission confirmed each
requested value.

| Paired fields | Readback | B210 samples per HE data symbol |
| --- | --- | --- |
| Native 5 MHz | `0x00a700a7` | 2,176 |
| Computed 20 MHz fields for 2447 MHz | `0x029e029e` | 2,176 |
| Working 5 GHz control's fields | `0x01390139` | 2,176 |

The B210 confirmed 2.5 MS/s with cyclic-prefix correlation
on the long probe in all three cases. The first two cases
yielded the expected HE SU MCS 0 headers. The 5 GHz field
values yielded inconsistent HE-SIG-A modulation fields, so
only the measured symbol period is used for that case.
No 5 MS/s target frame was recovered. Manet06 returned to
its boot driver and retained independent management access.

### Width programming table and per-chain calibration registers

After programming the frequency-derived baseband fields, the
WM calibration path calls `0xe00601e8`. This routine reads
50 rows of three 32-bit words at `0x0024c214`. It writes one
selected word per row to each applicable per-chain register
at offset `0x00dc`, calling through slot `0x0001dc14` between
writes. Calibration width codes 0, 5 and 6 all select column 0.
These are the observed 20, 5 and 10 MHz calibration codes.
The routine's table selection does not take the centre
frequency as an argument.

A read-only dump from manet06's running stock firmware
matched all 600 bytes in the archived binary. The first row
is `0x800004e3`, `0x80000513` and `0x80000543`. The three
columns differ in all 50 rows. This table applies width
profiles, but its row selection cannot distinguish the two
20 MHz controls at 5220 and 5240 MHz or the column selected
by 5 MHz calibration at 2447 MHz.

The companion read-only bench pass added 21 previously
unsampled per-chain addresses, including the `0xc500`,
`0xc700` and `0xc764` offsets used by the calibration
routine at `0xe0061fd6`. Every additional address read
identically across the 5220 and 5240 MHz controls after
retune and before and after transmission. The B210
recovered expected HE SU and HE ER SU headers at
2.5 MS/s on 5220 MHz and 5 MS/s on 5240 MHz. Returning to 5220 MHz
reproduced 2.5 MS/s, and the native one-RX-path 2447 MHz
control again produced 2.5 MS/s HE SU.

Manet06 returned to its boot driver on the independent
management interface. Manet05's management address and
the targeted mesh ARP probes did not answer. The
workstation retained its primary Wi-Fi internet route.

### Firmware calibration context and execution samples

The expanded read-only WM snapshot covered 64 words from
`0xe00d3100` and 32 words from `0x00208800`. The only
difference between the 5220 and 5240 MHz controls was the
recorded centre at `0xe00d310c`. This held after calibration
and before and after transmission. Returning to 5220 MHz
reproduced the original values at each checkpoint. The B210
decoded the long HE SU probes at 2.5 and 5 MS/s respectively.
The 2447 MHz capture in this pass yielded no matching HE
header, so it does not add a new native-rate measurement.

The lab driver sampled the WM program counter during channel
switches using the hardware register already used by
`fw_util_wm`. Each trace contained 6,000 samples. The first
pass used `iw` on the monitor interface. WM logs revealed an
extra calibration at 5180 MHz before the requested centre
during those switches, and the traces varied substantially
between repeats at the same centre.

The second pass kept the host monitor channel at 5240 MHz
and used direct firmware channel-switch requests to isolate
one retune per sampling window. Each direction was repeated.
The WM confirmed 20 MHz calibration and DPD mode 9 at the
requested centre. In each pass the B210 decoded the expected
HE SU and HE ER SU headers at 2.5 MS/s after calibration at
5220 MHz and at 5 MS/s after calibration at 5240 MHz.

All four direct-switch traces sampled the mask-and-copy
routine beginning at `0xe0011824` during the early calibration
window. Both controls later spent most samples in the same
low-memory code around `0x00200300`. No 32-, 64- or 256-byte
program-counter bucket had at least four samples and at least
four times the other centre's count in both repeats. Sampling
can miss brief paths and does not identify the arguments used
by the shared mask-and-copy routine.

Manet06 returned to its boot driver with its onboard
management route reachable. Manet05's independent
management address still did not answer.

### Calibration register tables and readback

In the four isolated direct switches above, the WM context word
at `0xe00d310c` still held the preceding centre after the new
calibration and before and after TX. The 5220 MHz switches
left 5240000 in that word and emitted HE at 2.5 MS/s.
The 5240 MHz switches left 5220000 there and emitted HE
at 5 MS/s. The synthesizer word at RF selector 3, offset
`0x0ca8`, and the B210 headers both followed the new request.
The final value of the context word therefore does not predict
the rate across these switches. The snapshots do not show
whether the value changed temporarily during calibration.

Two callers of the sampled mask-and-copy routine take their
destination and mask pairs from live WM tables. The baseband
caller at `0xe0011956` uses the nine pairs at `0x00209a24`
or `0x00209a6c`. The RF caller at `0xe0011c36` uses the
18 pairs at `0x002097e4` or `0x00209874`. Both choose
a table using context byte 2, and both take coefficient
streams from offsets into a caller-supplied buffer. The
program-counter samples identify the shared routine and do
not establish which caller or coefficient buffer was active.

Reading both table variants returned RF offsets `0x0a00`,
`0x0a04`, `0x0a08`, `0x0a18`, `0x0a1c`, `0x0a20`
and their counterparts at offset +`0xa0`. The baseband
tables name `0x830076b0` through `0x830076b8` and
`0x83007db0` through `0x83007db8`, in four-byte steps,
before adjustment for the hardware path.

A read-only extension of the lab snapshot covered all 36
registers from these tables on the two paths for each band.
All 36 were identical after calibration and before and after
TX across the 5220, 5240 and repeat 5220 MHz controls.
The B210 decoded HE SU and HE ER SU headers at 2.5, 5 and
2.5 MS/s respectively. The native 2447 MHz run collected
all register snapshots and transmitter traces, but the B210
capture yielded no matching HE header at either rate.
These measurements exclude a persistent difference in the
sampled register values as an explanation for the 5 GHz
control split. Transient writes and the other callers of
the shared routine remain open.

Manet06 returned to its boot driver and its onboard Wi-Fi
management route answered. Manet05's independent address
still did not answer, so this pass could not test protected mesh
delivery or sounding on the peer.

### Baseband readback for the remaining calibration tables

All four isolated program-counter traces sampled
`0xe001188c`, which forms the per-path baseband MMIO
address just before reading the register. None sampled
the RF-specific read or write branches. This establishes
that the baseband path ran at both control centres, while
leaving open whether shorter RF paths also ran.

Five callers of the shared routine select baseband
destination tables. The live tables contain the following
counts of address and mask pairs. Repeated addresses
use different masks.

| Call instruction | Table bases | Pairs per table |
| --- | --- | --- |
| `0xe00119cc` | `0x00209a24`, `0x00209a6c` | 9 |
| `0xe0011a56` | `0x00209ab4`, `0x00209eb4` | 128 |
| `0xe0011ab4` | `0x0020a2b4` | 72 |
| `0xe0011b8c` | `0x0020961c`, `0x002096cc` | 22 |
| `0xe0011e7e` | `0x00208e9c`, `0x0020925c` | 120 |

Across the tables there are 416 distinct base addresses.
The lab driver read all 832 per-path values after calibration
and before and after the TX probes. Each address held the
same value across all nine 5 GHz snapshots covering 5220,
5240 and the return to 5220 MHz. The native 2447 MHz case
used separate hardware paths and all 832 values were also
stable across its three snapshots. These observations
cover settled destinations. They leave the coefficient
buffers and writes during calibration unmeasured.

The stock WM reported one RX path and a 5 MHz calibration
at 2447 MHz. The B210 recovered both short and long HE SU
headers at 2.5 MS/s, and a cyclic prefix scan confirmed
2,176 capture samples per data symbol in the long probe.
The ER SU probe yielded no matching header at this centre
in this pass. The 5 GHz long HE SU probe had 2,176 samples
per data symbol at 5220 MHz and after returning to 5220 MHz.
At 5240 MHz it had 1,088 samples, consistent with 5 MS/s.

Manet06 was reachable on its onboard Wi-Fi after the lab
module was removed. Manet05 did not answer on its
independent address, leaving peer decoding and feedback
unverified.

### Baseband register changes during direct calibration

The lab driver sampled the same 832 baseband registers
concurrently with each direct 5 GHz firmware retune,
recording the WM program counter at the start of each
sweep. It repeated both directions with the host monitor
channel held fixed. The WM logged DPD mode 9 for the
requested centre in each direction. Each run took 360
sweeps, with a median interval of 5.34 to 5.56 ms.
The second sweep started 5.79 to 6.20 ms after the first
and sampled the shared masked-update routine in all runs.

Exactly 69 values changed between the first and second
sweeps in each run and then held steady. All 69 belong to
the path 3 instance of the 72-address table at
`0x0020a2b4`, used at call instruction `0xe0011ab4`.
The addresses span `0x830376bc` through `0x830377d8`.
The first and second values for each address matched
across all four runs. For example, `0x830376bc` went from
zero to `0x00013fff` at both centres. This ties the
sampled write window to a common group of baseband
destinations. The sweep period cannot resolve instruction
order, shorter transitions, or changes to clock controls
outside the coefficient tables.

After the sampled switches the B210 again decoded the
long HE SU probes at 2.5 MS/s at 5220 MHz and 5 MS/s at
5240 MHz in both repeats. It also decoded HE ER SU at the
corresponding rates in three of four runs. The last
5240 MHz ER SU probe yielded no matching header. The
shared baseband transition therefore provides a timing
reference for narrower measurements of the clock controls.

Manet06 was reachable on its onboard management interface
after the lab driver was removed. Manet05's independent
management address remained unreachable.

### Timing of the clock and coefficient writes

A 32-register snapshot reduced the median sweep interval to
272 to 282 microseconds across the four direct 5 GHz
switches. The path 3 coefficient word at `0x830376bc`
cleared and returned to `0x00013fff` after 2.42 to
2.55 ms in all four runs. The adjacent window's final word
at `0x830377d8` also cleared and returned to its original
value. The trace confirms that the previous broad sweep
started while this table was already cleared.

Only five addresses changed in the narrower 5 GHz traces.
Besides the two coefficient markers, the two per-chain
DFE words at `0x8302d0ac` and `0x8303d0ac` and the timing
pair at `0x83096010` took their known centre-specific
values. These changes appeared in the same sweep as the
first marker clear or in the following sweep. The other
27 monitored values stayed constant, including the MAC
clock word at `0x820b00a0`, the PHY PLL word at `0x830a3000`
and the modem word at `0x83091000`. The sweep reads are
sequential and cannot establish the exact ordering or detect
changes between consecutive reads of a register.

The B210 recovered all expected HE SU and HE ER SU
headers after those switches at 2.5 MS/s for 5220 MHz
and 5 MS/s for 5240 MHz. Earlier swaps of the three
centre-specific words, together with the companion
frequency field, left that rate split in place.

The stock 2.4 GHz width transition used the monitor
interface to change from 20 to 5 MHz at 2447 MHz. The WM
also calibrated at 2412 MHz during the interface change.
The fast trace saw repeated PHY calibration pulses and
intermediate DFE and timing writes. In the first run,
`0x83086010` moved from `0x029e029e` through
`0x02a702a7` to `0x00a700a7`. The MAC clock selection
reached `0x0000000a` near the end of the transition. The
WM confirmed native 5 MHz calibration with one RX path,
and the B210 recovered both HE formats at 2.5 MS/s.
The second sampling window ended while the intermediate
state was still active, although the WM later recorded
the expected one-RX-path calibration. Its IQ capture did
not yield a target header. A direct native 5 MHz request
would isolate the target calibration from the intervening
20 MHz operations.

Manet06's onboard management and the workstation's
internet route answered after the trials. Manet05's
independent address remained unavailable.

### Isolated native 2447 MHz calibration

The lab sent a direct firmware channel switch while
the monitor interface remained configured for HT20
at 2447 MHz. Each trial began with a direct 20 MHz
request on channel 8 with one RX path. The trace then
covered one native 5 MHz request at the same centre and
with the same RX path count. Firmware logs confirmed
2447 MHz, `BW[5]` and `RxPath[1]` after all three
requests. The sampled requests contained no intermediate
2412 MHz calibration.

The first and third requests used normal calibration
(DPD mode 0). The second used scan bypass (DPD mode 9).
The two normal runs recorded 300 and 316 register
transitions in their 32-address traces. Bypass recorded
eight transitions. It retained the two coefficient clear
and reload sequences on paths 0 and 1, the timing and
baseband field updates, and the final modem and MAC
clock changes. The other sampled activity, including
the PHY PLL pulses at `0x830a3000`, was absent in the
bypass trace. Sampling intervals were about 272 to
273 microseconds.

With either calibration mode, the paired value
at `0x83086010` went from `0x029e029e` to
`0x00a700a7`, near the path 1 coefficient clear.
At the same time, `0x83088200[12]` went high.
That bit was already high throughout the isolated
5220 and 5240 MHz runs. After calibration and before
and after TX, the broad snapshots matched across all
three native trials except for the varying low bits of
RF status word `0x0d7c` on path 0.

With the same host narrow transmit settings applied,
the B210 decoded the HE SU and HE ER SU headers at
2.5 MS/s in all three trials. Cyclic-prefix correlation
of each long HE SU probe found 2,176 capture samples
per data symbol. The DPD bypass therefore reproduces
the slow waveform with a smaller set of observed
register changes. The interface reported HT20 because
the lab changed the firmware width directly.

Manet06's onboard management answered after removal
of the lab driver, and the workstation retained its
internet route. Manet05's independent address remained
unreachable, so peer delivery and sounding remain
unverified.

### Test of the baseband bit and timing pair

Following the isolated native calibration at 2447 MHz,
the bench cleared `0x83088200[12]` from its calibrated
value. A second treatment also restored the two 20 MHz
timing fields in `0x83086010`. All cases kept the same
HE SU transmit descriptor, modem selector 6 and host
PLL and MAC selectors 2. Readbacks after TX confirmed
the selected bit and timing values.

| Native 5 MHz treatment | `0x83088200` | `0x83086010` | Samples per data symbol |
| --- | --- | --- | ---: |
| Original calibration | `0x026d55d7` | `0x00a700a7` | 2,176 |
| Bit cleared | `0x026d45d7` | `0x00a700a7` | 2,176 |
| Bit cleared with the 20 MHz timing pair | `0x026d45d7` | `0x029e029e` | 2,176 |

The independent cyclic-prefix scan found this same
period in the three long-probe captures. The first
run recovered all three HE headers with the original
setting and none with either treatment. In a repeat,
the clear-bit case yielded both short and long HE SU
headers at 2.5 MS/s, while the restored original
setting yielded none. The repeat again measured 2,176
samples per long HE SU symbol for both settings.
Header recovery therefore varied across captures
without following the bit setting.

The same centre also received a direct 20 MHz firmware
calibration with one RX path. Keeping the host narrow
selectors still yielded a 2,176-sample candidate symbol
period in the long probe. The decoder found a matching
legacy preamble and repeated L-SIG but no valid HE-SIG-A
in that capture. A first attempt at a full-rate control
inherited modem selector 6 from the preceding test.
The repeat explicitly set modem, PLL and MAC selectors
to zero and verified their readbacks. It recovered short
and long HE SU headers at 20 MS/s and measured a
272-sample period in the long probe. Thus ordinary HE20
was observed on the bench while the narrow probe
remained at 2.5 MS/s.

Manet06 and the workstation retained their independent
routes. Manet05's management address remained
unreachable for the protected mesh tests.

### MAC clock bit crossover at 2447 MHz

A direct 5 MHz calibration with one RX path leaves
`0x820b00a0[3]` set. The direct 20 MHz calibration leaves
it clear. Earlier tests varied the two low selector bits
and retained bit 3. To isolate its effect, the bench
crossed bit 3 with the two calibration widths and kept
the same 2447 MHz centre, one calibration RX path,
modem selector 6, both low selectors at 2 and the
same injected HE SU descriptor. The clock word read
back as `0x0000000a` with bit 3 set or `0x00000002`
with the bit clear, including after transmission.

| Firmware calibration | MAC clock word | Measured symbol period | Estimated 900-byte burst |
| --- | --- | ---: | ---: |
| Native 5 MHz | `0x0000000a` | 2,176 samples | 4.680 ms |
| Native 5 MHz | `0x00000002` | 2,176 samples | 4.664 ms |
| 20 MHz | `0x00000002` | 2,176 samples | 4.696 ms |
| 20 MHz | `0x0000000a` | 2,176 samples | 4.680 ms |

The B210 recovered both short and long HE SU headers
at 2.5 MS/s in all four cases. It also recovered the
short ER SU header in the native 5 MHz case with bit 3
set. Cyclic-prefix correlation confirmed the same
period in all four long probes. The energy-based
airtime estimates use 16-microsecond bins. Every
long probe fell short of the 7.328 ms indicated by
L-SIG, and the observed spread was two bins. Bit 3
did not produce the quarter-rate waveform or the
expected full burst under either calibration width.

The lab module was removed and manet06's onboard
management remained reachable. Manet05 did not
answer on its independent management address.

### PHY clock registers during direct switches

The stock WM code around `0xe0062616` sets or clears
`0x830a3000[16]` according to calibration context bytes.
It also checks the context word at offset 8 against
2407000 and selects a corresponding set of baseband
and RF writes. None of the previous fast direct-switch
PC traces sampled this routine. The stock patch elsewhere
writes the adjacent PLL profile word and per-band PHY
clock override controls.

The vendor `wf_phyrx_ctrl.h` describes the PHY system
control, stream map, manual clock controls and three
down-sampling tables at corresponding offsets. The table
fields select half-rate or maximum speed per entry.
Using the addresses corresponding to those offsets in
the WM's `0x830a3000` register block, the bench added
read-only samples of the following words.

| Register | Value during 5220, 5240 and 2447 MHz switches |
| --- | --- |
| `0x830a3004` | `0x08cc5410` |
| `0x830a3008`, `0x830a300c` | zero |
| `0x830a3010`, `0x830a3014` | zero, `0x00000002` |
| `0x830a3050`, `0x830a3054` | zero |
| `0x830a5000`, `0x830a5004` | `0x00000080`, zero |
| `0x830a5010`, `0x830a5014` | zero |

Each row held the same value in all four direct 5 GHz
retunes and the native 2447 MHz DPD-bypass retune.
Samples were about 264 to 272 microseconds apart. The
baseband writes already identified in the fast trace
were visible. A late write to `0x820f3080` changed
`0xf0007300` to `0xf0007000` in both 5 GHz controls.
At 2447 MHz the corresponding `0x820e3080` word made
the same change in the sweep where MAC clock bit 3
came on. The readback shows the clock-table values
in use during these retunes. A forced table entry or
a different internal table index was outside this test.

The B210 recovered both HE formats after each retune
in both read-only runs. It measured 2.5 MS/s at 5220
and 2447 MHz and 5 MS/s at 5240 MHz. Manet06's onboard
management and the workstation's internet route remained
reachable after the lab driver was removed. Manet05's
independent address did not answer.

### Writable PHY clock table bits at 2447 MHz

The vendor header describes broad writable fields in
the PHY clock tables. Live readback at the WM block
showed a narrower implemented subset. Attempting to
set the low 16 bits of `0x830a3014` returned
`0x00000003`. Attempting to set all bits of
`0x830a3010` returned `0x00030000`. The first run
stopped on the readback mismatch. Subsequent tests
recorded the effective values and used only the
observed writable bits for the calibration-time test.

The bench requested native 5 MHz calibration at
2447 MHz with one RX path and kept the same modem,
PLL and MAC settings for all probes. It tested the
observed writable bits separately and together after
calibration, then tested both set before the direct
native calibration. The trace and post-TX readbacks
confirmed the latter settings remained in place.

| Clock table treatment | `0x830a3010` | `0x830a3014` | Long-probe cyclic prefix period |
| --- | --- | --- | ---: |
| Defaults | `0x00000000` | `0x00000002` | 2,176 samples |
| Second word set | `0x00000000` | `0x00000003` | 2,176 samples |
| First word set | `0x00030000` | `0x00000002` | 2,176 samples |
| Both set after calibration | `0x00030000` | `0x00000003` | 2,176 samples |
| Both set before calibration | `0x00030000` | `0x00000003` | 2,176 samples |

The B210 recovered both HE SU probe headers and
the ER SU header at 2.5 MS/s with both words set
before calibration. The defaults and second-word
treatment also yielded HE SU headers at 2.5 MS/s.
The first-word and both-after treatments had no
matching header and were classified by the candidate
symbol period in the long captures. The writable
table bits did not produce a 5 MS/s HE header.

Manet06's onboard management and the workstation
internet route remained reachable after removal of
the lab module. Manet05's management address remained
unreachable for protected mesh and sounding tests.

### PHY FIFO clock bit and long HE payloads

The vendor PHY control header describes bit 12 of the
PHY system control word as the RX asynchronous FIFO
clock selection, with nominal 160 and 320 MHz choices.
Firmware temporarily raises this bit at the corresponding
live word `0x830a3000` during normal native calibration.
The bench held each value through transmission after
direct DPD-bypass switches, leaving all other bits in
the word and the fixed HE descriptor the same. The
PLL words read back as `0x8001000a` and `0x8001100a`
after the probes.

The B210 decoded all 21 expected HE headers. Both
settings gave 2.5 MS/s at 5220 MHz and 5 MS/s at
5240 MHz. Native 2447 MHz calibration with one RX
path gave 2.5 MS/s for both settings and in the closing
repeat. The 2447 MHz long probes each measured 2,176
capture samples per HE data symbol.

The payload decoder recovered all 900 expected body
bytes and verified the received FCS at 5240 MHz for
both bit settings. At 2447 MHz the long burst lasted
about 4.696 ms in all three cases, against 7.328 ms
advertised in L-SIG. The decoder recovered 40 active
symbols and 555 consecutive expected body bytes at
2447 MHz under both tested bit settings, including
all 234 bytes after the equalizer's training section.
There was no received FCS in either recovered fragment.
This unchanged cutoff accompanies the unchanged symbol
rate in the 2.4 GHz controls.

Manet06's onboard management and the workstation's
internet route remained reachable. Manet05 still did
not answer on its management address.

### MAC–PHY watchdog causes the long-packet cutoff

A payload sweep from 96 to 1,100 bytes kept the
descriptor's HE SU format, MCS and GI/LTF fixed.
At 5240 MHz the 5 MS/s bursts followed the advertised
L-SIG airtime. At 2447 and 5220 MHz the 2.5 MS/s
bursts used the same cutoff rule with both low
selectors set to 2. The longer probes ended near their
5 MS/s L-SIG duration plus 1,024 microseconds. At
2447 MHz, setting both low selectors to zero reduced
the packet-dependent part of the limit by another
factor of four. For example, the 900-byte probe ended
after 1.944 ms with both selectors zero and 4.680 ms
with both at 2. The two examples are consistent
with deadlines of 0.916 ms plus 1.024 ms and
3.664 ms plus 1.024 ms respectively. The scope
of the rule is the controlled injection setup.

The vendor `bn0_wf_tmac_top.h` describes the TMAC
`TWCR0` watchdog as packet TX time plus an extra
timeout in 64-microsecond units. At `0x820e4194`,
its enable bit was set and the default extra field
was 16. The bench retained the enable bit and changed
only the low byte after direct native 5 MHz calibration
with one RX path at 2447 MHz. It kept the previous
narrow modem and low selectors of 2.

| Extra field | Margin | 900-byte burst | Payload recovered |
| ---: | ---: | ---: | --- |
| 16 | 1.024 ms | 4.696 ms | 555 matching bytes, FCS unavailable |
| 8 | 0.512 ms | 4.184 ms | Partial body, FCS unavailable |
| 64 | 4.096 ms | 7.320 ms | All 900 bytes and valid received FCS |

Reducing the margin by 512 microseconds shortened
the burst by 512 microseconds. Increasing the margin
let the 900-byte burst finish at its advertised
7.328 ms within the measurement resolution. The B210
decoded all three trial sets at 2.5 MS/s, including
HE SU and HE ER SU headers. The watchdog explains
the premature cutoff independently of the remaining
transmit clock problem. The extended-margin result
is a complete 2.5 MS/s HE SU action frame. Protected
peer delivery, ACKs, sounding and a complete 5 MS/s
frame on 2.4 GHz remain unverified.

The trial used the temporary lab driver and did not add
a watchdog change to the OpenMANET driver patch.
Manet06's onboard management and the workstation
internet route were reachable after the test. Manet05
remained unreachable on its management address.

### Manet06 decoded a 2.4 GHz HE SU replay at 5 MS/s

The bench used the complete 2.5 MS/s, 900-byte HE SU
capture from the extended watchdog test. It removed
the measured carrier offset and decimated the IQ by
two with an anti-aliasing filter, keeping the B210
playback rate at 20 MS/s. The offline decoder validated
the resulting 5 MS/s HE header, all 900 body bytes
and the original FCS after quantization. The original
20 MS/s HE SU capture also passed the payload and FCS
checks. A separately stretched 20 MS/s source yielded
a valid 5 MS/s header but failed the offline payload
FCS check, so the receiver comparison used the
verified decimated source.

The first over-the-air pass used two high gain settings
and yielded no tagged frames, including the ordinary
20 MHz positive control. A spare USB adapter captured
24 of 60 tagged legacy20 transmissions in a separate
B210 gain sweep. The Raven repeat used four gain
settings and delivered five legacy20 and three HE20
frames at the standard 20 MHz receiver setting.
All three HE20 captures contained the expected 900
body bytes without the FCS trailer.

| Manet06 receiver setup at 2447 MHz | Tagged legacy5 frames | Tagged 5 MS/s HE SU frames |
| --- | ---: | ---: |
| Native 5 MHz, modem selector 7 | 0 of 48 | 0 of 48 |
| Native 5 MHz, forced modem selector 6 | 0 of 48 | 0 of 48 |
| Branch quarter-rate receive path, modem selector 0 | 4 of 48 | 0 of 48 |
| Native 5 MHz, modem selector 0 and PLL/MAC low selectors 2 | 4 of 48 | 1 of 48 |

The last setup used one RX path and reported a 5 MHz
monitor channel. It held `0x83081000 = 0x80000000`,
`0x830a3000 = 0x8001000a`, and
`0x820b00a0 = 0x0000000a`. The quarter-rate receive
path held the same modem and PLL words and a MAC word
of `0x00000002`. It also used a different firmware
calibration width. The test therefore does not isolate
the effect of MAC bit 3 from the calibration difference.

The captured 5 MS/s frame had a HE radiotap record
with no bad-FCS flag. All 924 bytes of its MAC header
and action body matched the offline-verified waveform.
The receiving monitor capture did not include the four
FCS bytes. This demonstrates hardware decoding of one
tagged 5 MS/s HE SU frame at 2.4 GHz. Only the B210
emitted the quarter-rate waveform in this test. The
frame was a broadcast action probe, with no protected
mesh delivery, ACK or sounding exchange.

Manet06 and the workstation retained their management
and internet routes. The spare adapter returned to
managed mode. Manet05's independent address did not
answer.

### Repeatable 5 MS/s receive and MAC clock bit crossover

A repeated round recovered tagged 5 MS/s HE SU frames
using both the branch's existing quarter-rate receive path
and native 5 MHz calibration with modem selector 0. This
corrects the zero count for the branch's receive path in
the first round. The repeat also revealed that several
short captures ended before tcpdump wrote the packets
reported by its capture filter. A short interleaved
crossover using the same buffered capture likewise wrote
no tagged frames and could not distinguish the bit settings.

The corrected crossover enabled immediate capture mode.
It held native 5 MHz calibration with one RX path,
modem selector 0, PLL selector 2 and MAC selector 2 on
manet06. The only receiver change between arms was
`0x820b00a0[3]`. The word read back as `0x00000002`
with the bit clear or `0x0000000a` with it set. Transmit
gain and the order of the two bit settings and two
stimuli were interleaved across four repeats. Each cell
used 48 transmissions of the corresponding waveform.

| B210 gain setting | HE SU, bit clear | HE SU, bit set | Legacy, bit clear | Legacy, bit set |
| ---: | ---: | ---: | ---: | ---: |
| 50 | 0 | 0 | 0 | 0 |
| 70 | 5 | 6 | 31 | 32 |
| 86 | 17 | 21 | 38 | 42 |
| 89 | 15 | 22 | 43 | 42 |
| Total of 192 per column | 37 | 49 | 112 | 116 |

Every captured HE frame matched the complete 924-byte
MAC header and action body of the offline-verified
5 MS/s source, with the receive FCS stripped. All 64
capture sessions reported zero kernel drops. Neither
state of MAC bit 3 prevented quarter-rate HE SU reception.
The branch's existing receive path also had positive
HE captures in the separate repeat. These are B210
broadcast replays. The Ravens still need a transmitter
that emits HE at 5 MS/s, followed by protected mesh
delivery, ACK and sounding validation.

Manet06 was reachable on its onboard management route.
Manet05's last known management address did not answer
and manet06's existing mesh had no associated peer.
The short passive 2447 MHz capture identified traffic
from manet06 and yielded no frame attributable to
manet05. The result does not establish manet05's power
state.

### Complete 2447 MHz HE SU frames after a 5240 MHz retune

Two monitor interfaces let the MT7915 retain separate
channel states on its two PHYs. PHY 0 received a native
5 MHz firmware calibration with one RX path at 2447 MHz.
PHY 1 then alternated direct 20 MHz calibrations at 5240
and 5220 MHz using DPD bypass. The 2447 MHz channel
and transmit vector stayed fixed after the initial PHY 0
calibration. B210 captures on each RF centre verified
the waveform independently.

| Last PHY 1 calibration | PHY 0 HE SU and ER SU at 2447 MHz | PHY 0 long HE SU payload |
| --- | ---: | --- |
| Before the 5240 MHz switch | 2.5 MS/s | Truncated |
| 5240 MHz | 5 MS/s | 900 bytes and valid received FCS |
| 5220 MHz | 2.5 MS/s | First 555 bytes recovered |
| 5240 MHz repeat | 5 MS/s | 900 bytes and valid received FCS |

Both complete 2447 MHz captures had the expected MAC
header and all 900 body bytes. Their 10–90% spectral
power span was about 3.6 MHz, compared with roughly
1.7 MHz in the slow controls. The first and last
5240 MHz reference probes on PHY 1 also decoded at
5 MS/s. The last PHY 0 result was captured before the
last PHY 1 transmit probe, so the successful calibration
transfer did not require a 5 GHz transmission. The
PHY 0 modem, timing pair and PLL/MAC words matched
among the three retuned treatments.

A second run reproduced 5 MS/s at 2447 MHz after the
5240 MHz calibration. A new PHY 0 calibration sequence,
20 MHz followed by native 5 MHz at 2447 MHz, then
returned both PHYs to 2.5 MS/s, including PHY 1 still
tuned to 5240 MHz. An immediately repeated request to
calibrate PHY 1 at the same 5240 MHz centre returned
success without the earlier DPD calibration sequence
in the WM trace and left the rate at 2.5 MS/s. In the
first run an intervening retune to 5220 MHz forced the
next 5240 MHz calibration and recovered the fast rate.
This identifies a transmit-clock dependency shared by the
two PHYs. A production implementation still needs a way
to maintain that state alongside normal 5 GHz service.

These were broadcast HE action probes. The results
verify complete 5 MS/s transmission from one MT7915
at 2.4 GHz. They leave protected delivery, MAC ACKs,
sounding and beamformed data on the two-Raven mesh
unverified. Manet06 returned to the boot driver and
retained onboard management. Manet05 still did not
answer on its management address.

### Same-channel calibration restores the shared transmit clock

The companion PHY stayed on channel 48 at 5240 MHz
and 20 MHz for this test. The PHY 0 calibration sequence
at 2447 MHz returned the narrow HE waveform from 5 to
2.5 MS/s. The lab then tried three ways to make the WM run
the 5240 MHz calibration again, with a fresh PHY 0
calibration sequence before each attempt.

| Request on PHY 1 at 5240 MHz | RX paths | WM DPD mode | 2447 MHz result |
| --- | ---: | ---: | --- |
| `SET_RX_PATH` | 1 | 0 | 5 MS/s, 900 bytes and valid received FCS |
| Normal `CHANNEL_SWITCH` | 2 | 0 | 5 MS/s, 900 bytes and valid received FCS |
| Normal `CHANNEL_SWITCH` | 1 | 0 | 5 MS/s, 900 bytes and valid received FCS |

The WM logged 20 MHz calibration at 5240 MHz for each
request. Commands took about 0.36 to 0.42 seconds to
return. The first full-rate PHY 0 control and the last
PHY 1 control also decoded both HE formats at 5 MS/s.
The last PHY 1 long probe recovered all 900 payload
bytes with a valid FCS.

The two-RX-path normal switch re-established the fast
clock without moving the companion centre or changing
its configured RX path count. It avoids the intervening
5220 MHz hop used to force another DPD-bypass
calibration. The test did not measure the effect of the
normal calibration interval on active 5 GHz traffic or
show that the fast state persists on another 5 GHz
centre. It used monitor interfaces and adds no shipping
driver change.

Manet06's independent management and the workstation
internet route remained reachable. Manet05 did not
answer on its independent address.

### Quarter-rate HE alongside a 5 GHz companion

The lab held PHY 0 at 2447 MHz after native 5 MHz
calibration with one RX path. Normal Linux monitor-channel
switches on PHY 1 changed the rate of the PHY 0 HE SU
and HE ER SU probes.

| PHY 1 primary and width | PHY 1 RF centre | PHY 0 rate |
| --- | ---: | ---: |
| 5240 MHz, 20 MHz, initial warm control | 5240 MHz | 5 MS/s |
| 5180 MHz, 80 MHz, Raven boot configuration | 5210 MHz | 2.5 MS/s |
| 5240 MHz, 80 MHz | 5210 MHz | 2.5 MS/s |
| 5180 MHz, 20 MHz | 5180 MHz | 2.5 MS/s |
| 5240 MHz, 20 MHz, normal Linux retune | 5240 MHz | 5 MS/s |

The final Linux retune recovered the rate without
recalibrating PHY 0. The B210 recovered the expected
900-byte HE SU body and a valid received FCS. Both
80 MHz switches used the same centre, including the
one with primary channel 48. Those switches also ran
an intermediate 5180 MHz, 20 MHz calibration. This
test does not isolate which part of the 80 MHz
transition changed the shared state.

A second run kept the companion on 5240 MHz at
20 MHz. Clearing the PHY 1 modem selector in
`0x83091000` changed only the 5 GHz waveform in the
following capture sequence. PHY 0 stayed on modem
selector 6 and the shared PLL/MAC selectors stayed
at 2. Neither PHY was retuned between captures.

| Capture order | Probe configuration | B210 result |
| --- | --- | --- |
| 1 | 2447 MHz quarter-rate HE SU | 5 MS/s, 900 bytes and valid received FCS |
| 2 | 5240 MHz normal-rate HE SU | 20 MS/s, 900 bytes and valid received FCS |
| 3 | 2447 MHz quarter-rate HE SU | 5 MS/s, 900 bytes and valid received FCS |
| 4 | 5240 MHz with modem selector 6 again | 5 MS/s header, payload FCS unverified |
| 5 | 2447 MHz quarter-rate HE SU | 5 MS/s, 900 bytes and valid received FCS |

The short HE ER SU probes also decoded at the
corresponding rates through the PHY header. This
demonstrates coexistence of complete 20 MHz and 5 MHz
HE SU transmissions on the two PHYs at the tested
centres. These were sequential broadcast probes.
Protected traffic, concurrent service and the Raven's
usual 80 MHz configuration still require validation
before using the sequence in the production driver.

### Shared MAC selector controls the fast-frame transmit deadline

After the 5240 MHz calibration established the fast
clock, PHY 1 stayed on 5240 MHz, 20 MHz with its modem
selector cleared for ordinary HE20. PHY 0 stayed at
2447 MHz with native 5 MHz calibration and modem
selector 6. The lab changed only the low two bits of
the shared PLL and MAC selectors between probes.
Neither PHY was retuned. The 2.4 GHz TMAC watchdog
held its default value, `0x00000110`.

| PLL selector | MAC selector | 900-byte HE SU airtime | Offline payload check |
| ---: | ---: | ---: | --- |
| 2 | 2 | 3.656 ms | All 900 bytes, valid received FCS |
| 2 | 0 | 1.936 ms | 444 matching bytes out of 453 recovered |
| 0 | 2 | 3.648 ms | All 900 bytes, valid received FCS |
| 0 | 0 | 1.928 ms | 437 matching bytes out of 438 recovered |
| 2 | 2, repeat | 3.656 ms | All 900 bytes, valid received FCS |

Every long probe had a 5 MS/s PHY header and an
L-SIG-derived airtime of 3.664 ms. Clearing the PLL
selector did not change the outcome at either MAC
setting. With the MAC selector cleared, the roughly
1.94 ms cutoff fits the HE20 airtime of 0.916 ms plus
the default 1.024 ms watchdog margin. The shared MAC
selector controls the packet deadline in this test.
The companion calibration still determines whether
the quarter-rate waveform is available.

A second run held the PLL selector at zero and
changed just the watchdog margin with the MAC
selector at zero. The watchdog remained enabled.
The final control restored MAC selector 2 and the
default margin.

| MAC selector | Margin | 900-byte HE SU airtime | Offline payload check |
| ---: | ---: | ---: | --- |
| 0 | 1.024 ms | 1.920 ms | 438 matching bytes |
| 0 | 2.048 ms | 2.952 ms | 716 matching bytes |
| 0 | 3.072 ms | 3.648 ms | All 900 bytes, valid received FCS |
| 0 | 1.024 ms, repeat | 1.944 ms | 452 matching bytes out of 453 recovered |
| 2 | 1.024 ms | 3.656 ms | All 900 bytes, valid received FCS |

The longer watchdog margin restored the full 900-byte
frame with both shared selectors cleared. This confirms
that the MAC selector's effect on these probe payloads
is through the transmit deadline. Extending the bench
watchdog is a diagnostic. These broadcast probes do
not establish ACK handling, retries or protected mesh
delivery under either setting.

Manet06 returned to its boot radio configuration after
both runs and remained independently reachable.
Manet05 appeared in the boot mesh neighbor table but
could not be reached through its independent SSH
address. No driver change was installed on manet05.

### The direct 80 MHz calibration also clears the fast state

The earlier Linux transition to 80 MHz included an
intermediate 5180 MHz, 20 MHz calibration. To isolate
the final request, the lab held both Linux monitor
channel definitions fixed and issued one PHY 1 WM
`CHANNEL_SWITCH` request directly. It used primary
channel 48, centre channel 42 (5210 MHz), 80 MHz
bandwidth and two RX paths. The 2447 MHz PHY 0
calibration stayed in place. A direct normal PHY 1
switch to 5240 MHz at 20 MHz separated each 80 MHz
treatment and served as the recovery control.

| PHY 1 request | 2447 MHz probe rate | 900-byte HE SU probe |
| --- | ---: | --- |
| Initial 5240 MHz, 20 MHz calibration | 5 MS/s | Valid received FCS |
| Direct 5210 MHz, 80 MHz, DPD bypass | 2.5 MS/s | First 555 bytes matched |
| Direct 5240 MHz, 20 MHz, normal | 5 MS/s | Valid received FCS |
| Direct 5210 MHz, 80 MHz, normal | 2.5 MS/s | First 555 bytes matched |
| Direct 5240 MHz, 20 MHz, normal | 5 MS/s | Valid received FCS |
| Direct 5210 MHz, 80 MHz, DPD bypass, repeat | 2.5 MS/s | First 555 bytes matched |
| Direct 5240 MHz, 20 MHz, normal, repeat | 5 MS/s | Valid received FCS |

Both 80 MHz requests produced a 5210 MHz, bandwidth
code 2 calibration in the WM log. The bypass case used
DPD mode 9 and returned in about 30 ms. The normal
case used mode 0 and returned in about 475 ms. The
2.4 GHz modem and shared PLL and MAC words matched
after the 80 MHz treatments. The direct 80 MHz
calibration can therefore demote the clock on its own,
even when the Linux intermediate retune and the
firmware's normal DPD mode are omitted. This trial
changed centre and width together. It did not measure
5 GHz traffic with the direct request active.

Manet06 returned to its boot radios and preserved its
independent management route. Manet05 reappeared as a
mesh neighbor, while attempts at independent SSH and
SSH through that mesh failed.

### A 5210 MHz centre can clear the fast state at 20 MHz

To separate centre from width, the lab repeated the
direct two-RX-path normal companion switch at 5210 MHz
with both firmware channel fields set to 42 and with
20 MHz bandwidth. The companion was a monitor and sent
no traffic in this diagnostic, which uses 5210 MHz as a
20 MHz calibration centre. The WM confirmed the
requested centre and bandwidth. The trial compared it
with the original 5210 MHz, 80 MHz request and a normal
80 MHz request at 5775 MHz with primary channel 149.
The 2.4 GHz PHY was not retuned.

| Companion calibration | 2447 MHz probe rate | 900-byte HE SU probe |
| --- | ---: | --- |
| 5240 MHz, 20 MHz, initial reference | 5 MS/s | Valid received FCS |
| 5210 MHz, 20 MHz | 2.5 MS/s | First 555 bytes matched |
| 5210 MHz, 80 MHz | 2.5 MS/s | First 555 bytes matched |
| 5775 MHz, 80 MHz | 2.5 MS/s | First 555 bytes matched |
| 5210 MHz, 20 MHz, repeat | 2.5 MS/s | First 555 bytes matched |

Each return to 5240 MHz, 20 MHz restored a complete
900-byte frame with valid received FCS at 2447 MHz.
The result rules out 80 MHz bandwidth as a necessary
condition for the clock reset. Both 80 MHz calibrations
tested here cleared the fast state, including the
upper-band calibration in firmware RF group 8. These
measurements concern the 2.4 GHz transmitter. No
companion data was sent during the direct treatments.

The independent management route on manet06 survived
the run. Manet05 answered once through the mesh after
a recent boot, then SSH stopped responding before its
independent management could be brought up.

### The transmit-request gate supports both directions on one Raven

A monitor-only debug control activated the existing
quarter-rate transmit-request gate after native 5 MHz
calibration at 2447 MHz and the companion warm-up at
5240 MHz. This left the monitor's host channel
definition at 20 MHz and the firmware calibration
unchanged. The companion modem stayed at its normal
HE20 selector. The gate selected modem 0 while idle,
selected modem 6 at the transmit request, and returned
to modem 0 afterward.

The B210 decoded the complete 900-byte HE SU action
probe with valid received FCS at 5 MS/s with the gate
disabled, in both gated captures, and after it was
disabled again. During the gated interval it also
decoded a complete 900-byte HE SU probe with valid
received FCS at 20 MS/s on the companion at 5240 MHz.

A second run kept the gate enabled while the B210
replayed individually verified 5 MS/s HE SU and
legacy OFDM probes at 2447 MHz. The Raven captured
the following tagged frames on its receive monitor.

| B210 gain setting | HE SU received out of 20 | Legacy OFDM received out of 20 |
| ---: | ---: | ---: |
| 70 | 4 | 13 |
| 86 | 10 | 16 |
| 89 | 10 | 18 |
| Total out of 60 | 24 | 47 |

The 24 HE receive records had no bad-FCS indication.
All 924 bytes of the received MAC header and action
body matched the replay, with the FCS stripped by
the receive path. Capture reported zero kernel drops.
Before and after the receive run, the Raven sent a
900-byte probe at 5 MS/s that the B210 verified with
valid received FCS. This verifies both directions
with one calibration and the gate left active.

The run used broadcast probes and a B210 replay
peer. It did not exercise a MAC ACK, authenticated
802.11s data, or sounding. Manet06 returned to its
boot radios and retained separate management.
Manet05 appeared in the mesh neighbor table but its
independent SSH address did not respond.

### Hardware ACKs for unicast quarter-rate HE SU

Manet06 used a passive capture monitor and a separate
active monitor on the same 2447 MHz PHY. The active
monitor owned the unicast destination address. The B210
replayed 900-byte HE SU frames with a verified received
FCS at each stimulus rate, and opened short receive
windows spanning the expected hardware response.
The 5 MS/s tests used native 5 MHz calibration, the
5240 MHz companion warm-up and the existing
transmit-request gate.

| B210 stimulus | B210 RX port | Exact frames received by Raven out of 8 | FCS-valid hardware ACKs | ACK waveform |
| --- | --- | ---: | ---: | --- |
| HE20 unicast | RX2 | 3 | 3 | 20 MS/s legacy OFDM |
| HE20 unicast | TX/RX | 6 | 6 | 20 MS/s legacy OFDM |
| 5 MS/s HE SU unicast | RX2 | 4 | 4 | 5 MS/s legacy OFDM |
| 5 MS/s HE SU unicast | TX/RX | 6 | 6 | 5 MS/s legacy OFDM |
| 5 MS/s HE SU broadcast | RX2 | 4 | 0 | No ACK decoded |

The receiver captures matched all 924 bytes of the
transmitted MAC header and action body, with the
FCS stripped. Each decoded ACK passed its received
FCS, addressed the probe source and fell into a
distinct replay window. The ACK long-training field
landed about 64–109 microseconds after the nominal
end of the 5 MS/s probe and about 33 microseconds
after the nominal HE20 probe end. These offsets locate
the ACKs relative to the stimulus schedule. They are
not a measurement of SIFS at the antenna.

This demonstrates hardware receive-to-ACK turnaround
with 5 MHz HE SU on one Raven. It leaves acceptance
of the ACK by another MT7915 sender, protected mesh
delivery, sounding and beamformed data unverified.
Manet06 returned to the boot driver and remained
reachable over independent management. Manet05's
independent SSH address did not respond.

### Manet05 decoded 5 MS/s HE SU and HE ER SU from manet06

Management to manet05 ran through manet03's access
point and the HaLow mesh, independently of both
MT7915 test interfaces. Manet06's onboard Wi-Fi
carried its management session. The Raven test
modules matched each node's running kernel, 6.6.138
on manet06 and 6.6.144 on manet05.

Manet06 sent broadcast action probes at 2447 MHz
using native 5 MHz calibration with one RX path,
the 5240 MHz companion warm-up and a fixed transmit
modem selector of 6. Manet05 used a 5 MHz monitor
with its own one-path native calibration, receive
modem selector 0, PLL selector 2 and MAC word
`0x0000000a`. The B210 recorded matching 5 MS/s
headers for HE SU and HE ER SU, and decoded the
900-byte HE SU probe with valid received FCS.

Manet05 captured all 15 narrow probes, including
13 long and one short HE SU probe and one short
HE ER SU probe. No bad-FCS flags or capture drops
were reported. Each of the 13 long frames matched
all 924 MAC header and action body bytes from the
B210 decode, with the FCS stripped. The short
frames also had the expected 96-byte action bodies.
The 20 MHz control sent 15 legacy OFDM probes, and
manet05 captured all 15 with the expected bodies.

Both Ravens returned to their boot radio
configuration. This test verifies over-the-air
HE SU and HE ER SU reception between the Ravens.
The broadcast frames did not exercise MAC ACK
acceptance, protected peering or beamforming.

### Manet05 management interruptions and saved panic

Manet05 was reachable through manet03 over HaLow
during part of the test window. Its onboard Wi-Fi
was disconnected and Ethernet had no carrier.
Across an interruption, the kernel boot ID changed
and uptime reset. The saved `dmesg-ramoops-0`
records an ARM64 asynchronous SError and kernel
panic 122.22 seconds into a stock 6.6.144 boot. The
interrupted stack contains `mt76_set_irq_mask`
and `mt7915_dual_hif_set_irq_mask` while the
`napi/phy1-5` thread was running. The saved trace
predates the paired test module. It does not identify
the originating transaction or establish whether
the fault is in the driver, the endpoint or its
PCIe connection.

### Paired unicast with a fixed receive modem on manet05

Manet06 sent unicast probes to an active monitor on
manet05 and requested a MAC ACK. Manet05's separate
passive monitor captured each probe, and the B210
checked the waveform at 2447 MHz. The 20 MHz control
produced a CRC-valid 900-byte HE SU frame and two
FCS-valid 20 MS/s legacy OFDM ACKs addressed to
the probe sender.

In the native 5 MHz treatment, manet06 used the
transmit-request gate and the companion warm-up.
Manet05 used its one-path native 5 MHz calibration
with modem selector 0 held fixed. Manet05 captured
all three directed probes. The B210 verified the
900-byte HE SU body and received FCS at 5 MS/s
and found a 20 MS/s legacy OFDM ACK after that
frame. It found no 5 MS/s ACK in this treatment.
After removing manet05's active monitor, all three
probes still reached its capture monitor, and no
matching ACK was decoded at 5 MS/s.

The fixed receive setup lets manet05 demodulate
5 MS/s HE. Narrow acknowledgement also requires
the transmitter's modem setting for the response.
The gated test still needs to exercise that
turnaround on manet05. The fixed-modem
test does not establish ACK acceptance by the
transmitter.

### The gated peer sent a 5 MS/s ACK that the sender timed out on

The next paired run warmed each MT7915 independently
with the same 5240 MHz companion calibration and
enabled the transmit-request gate on both Ravens.
Each 2.4 GHz PHY used the native one-path 5 MHz
firmware calibration under a host HT20 monitor.

Manet05 decoded the 96-byte HE SU unicast probe and
the B210 detected its FCS-valid 5 MS/s legacy OFDM
ACK, addressed to manet06's probe sender. Manet06
reported `MT_TXS0_ACK_TIMEOUT` for the same short
probe. Manet05 did not capture the other two probes
in this treatment. The B210 verified the full
900-byte transmitted HE SU body and FCS
independently of the peer capture.

Removing manet05's active monitor yielded three
received probes with no matching ACK at either
20 or 5 MS/s. Manet06 reported an ACK timeout for
both HE SU probes in that control. The trace did
not report a transmit result for the short HE ER
SU probe in either treatment.

The host HT20 definition means the existing driver
patch that scales the OFDM CCA and PLCP response
timeouts for a 5 MHz chandef does not automatically
apply in this setup. The capture verifies an ACK on
air between the Ravens. It does not establish that
the sender can consume that ACK with the tested
timer configuration.

### Scaling the OFDM response timers did not clear the ACK timeout

In the two-gate monitor setup, the transmit side's
OFDM CCA and PLCP fields read 28 and 60 in
`0x820e4094`. The lab temporarily set them to 112
and 240, the existing driver's values for a 5 MHz
chandef with zero coverage class. The new word
`0x007000f0` read back before transmission.

The B210 again verified a FCS-valid 5 MS/s legacy
OFDM ACK addressed to manet06 after the short
HE SU unicast from manet06. Manet06 still reported
`MT_TXS0_ACK_TIMEOUT` for that transmission.
The no-active-monitor control again yielded no
matching on-air ACK and emitted the timeout
status. The long HE SU transmission passed its
independent B210 payload and FCS check in both
arms.

The standard quarter-rate response timeout values
therefore do not resolve ACK acceptance in the
monitor setup. The request trace showed manet06
returning its modem to selector 0 around the end
of the transmission. The trace alone does not
show when the receiver became ready to decode
the returning ACK.

A follow-up increased those sender fields to 600
and 1400 and compared receiver TMAC SIFS field
values 10 and 120. The written words read back as
`0x02580578` on manet06 and `0x09780854` for
the second SIFS setting on manet05. In both arms,
the B210 verified 5 MS/s legacy OFDM ACKs after
the short and long HE SU probes. Manet06 reported
an ACK timeout for both probes in both arms.

| Manet05 TMAC SIFS field | Short HE SU to ACK L-LTF separation | Long HE SU to ACK L-LTF separation |
| ---: | ---: | ---: |
| 10 | 730.2 µs | 3680.6 µs |
| 120 | 698.0 µs | 3691.0 µs |

The times are differences between the B210's
detected legacy long-training fields. Raising
this field did not produce a consistent on-air
ACK delay. The second arm therefore does not
establish whether a genuinely delayed response
would allow manet06 to decode and accept the ACK.
Both runs used temporary monitor settings.

### Manet06 decoded a replay of manet05's 5 MHz ACK while idle

The bench extracted the CRC-verified 5 MS/s ACK
from the earlier 900-byte HE SU unicast experiment.
The extracted waveform passed the offline OFDM
decode and received FCS check after quantization.
The B210 then replayed it while manet06 was idle
with the fast calibration and transmit-request gate
enabled. Manet06's monitor was configured to receive
control frames, and the RMAC control filter word
`0x42001800` had its drop-ACK bit clear.

| B210 gain setting | ACKs decoded out of 20 |
| ---: | ---: |
| 70 | 8 |
| 86 | 12 |
| 89 | 7 |
| Total out of 60 | 27 |

Every captured ACK had the expected receiver address
and no bad-FCS indication. This proves that manet06
can demodulate manet05's ACK waveform while in the
idle receive state. The replay did not exercise the
MAC response window for an outstanding transmit
descriptor.

### Manet06 accepted 5 MS/s ACKs with the probe MAC on an active interface

The paired test gave manet06's active transmit
monitor the exact MAC address used by its probe
headers. A separate passive monitor on the same
PHY captured incoming control frames. Both Ravens
used the fast calibration and transmit-request
gate. Manet06 retained the scaled OFDM response
timers.

Manet05 decoded all three directed probes and
manet06's passive monitor recorded three ACKs
addressed to its probe MAC, each without a bad-FCS
flag. The B210 independently verified 5 MS/s
legacy OFDM ACKs with valid received FCS after
both HE SU probes. It also verified the complete
900-byte HE SU transmission. The received long
frame on manet05 matched its 924-byte MAC header
and body. Manet06's TX status for the two HE SU
probes had zero ACK-error bits. The long probe's
status separately set the TXOP timeout bit.
The trace did not report a transmit status for
the HE ER SU probe.

Removing manet05's active monitor produced no
matching ACK in either the B210 or sender monitor
capture. Manet06 reported an ACK timeout for both
HE SU probes in that control. This verifies ACK
recognition by a second MT7915 for the tested
quarter-rate HE SU traffic. The test used monitor
injection with registered MAC addresses. Protected
802.11s data, sounding and beamforming still need
separate validation.

### Protected mesh startup with the 5240 MHz companion monitor

The two-Raven SAE trial used temporary supplicant
instances and isolated test addresses. It first
attempted a 2447 MHz, 5 MHz mesh with the 5240 MHz,
20 MHz companion monitor already running. Manet06's
join failed with `-EBUSY`. The driver's quarter-rate
channel configuration rejects a 5 MHz chandef when
the other PHY is running.

A temporary, opt-in driver exception admitted only
the 2447 MHz narrow channel with a 5240 MHz, 20 MHz
companion monitor. Both interfaces then reported a
2447 MHz, 5 MHz mesh channel. The B210 captured
six FCS-valid 5 MS/s beacons from manet06. It
identified no test beacon from manet05 in that short
capture. The test recorded no authorized peers and
did not proceed to forced HE unicast.

Manet05 rebooted during the peer check. Its new
`dmesg-ramoops-0` records another asynchronous
SError at 354.62 seconds into that boot. This
trace includes `mt7915_rmw` and `qr_poll`, with
the register mask and value corresponding to a
switch to transmit modem selector 6. This is
distinct from the stock-driver trace, which
interrupted the interrupt-mask path. Neither trace
identifies the originating PCIe transaction.

Manet06 returned to its boot radios and retained
its separate management route. The companion
exception was used only in the temporary lab
modules. Protection, peer authorization and data
delivery remain unverified for this two-PHY setup.

### SAE control at 20 MHz and baseline without the companion

A 2447 MHz, 20 MHz control used the same temporary
SAE supplicants, test addresses and radio modules.
Both Ravens reported `ESTAB`, authenticated and
authorized for the opposite peer. Manet06 received
all three replies to 900-byte pings from manet05
over the test mesh. The forced HE phase did not
start because manet05's management session stopped
responding. The control verifies protected peering
and bidirectional traffic at 20 MHz. It does not
classify the ping waveform as HE20.

A separate 5 MHz baseline omitted the companion
monitor on both Ravens. Both interfaces reported
2447 MHz and 5 MHz after the join command. The
B210's short capture produced 12 FCS-valid
5 MS/s beacons attributable to manet06 and
none attributable to manet05. No peer authorization
or data result was recorded before manet05's
management session dropped. The companion monitor
is therefore not required to reproduce the
incomplete 5 MHz setup under these conditions.
The test does not determine why manet05's
beacons were absent from the capture.

Manet06 returned to its boot radios and its
independent management path remained reachable.

### Both Ravens beacon at 5 MHz, but their boot mesh stacks lack the compatibility fix

An isolated manet05 trial set 7 dBm before starting
its 2447 MHz, 5 MHz SAE mesh. The B210 decoded six
FCS-valid beacons at 5 MS/s from manet05, and the
boot ID stayed fixed through the capture. An earlier
failed trial left another asynchronous SError at
44.65 seconds into boot, interrupted in the mt76
transmit completion path.

A paired retry set both radios to 7 dBm. The B210
decoded 14 beacons from manet05 and 12 from manet06,
all at 5 MS/s with the same mesh ID and valid FCS.
Both supplicants reported that their mesh groups
started. Neither reported a peer or reached the
authorized-data stage during the test. The isolation
and paired results establish that the radios can
both transmit the required mesh beacons. They do
not establish that transmit power caused the earlier
interruption.

The bench copied the installed `mac80211` modules
from kernels 6.6.138 and 6.6.144 and disassembled
`mesh_matches_local`. Both proceed directly from
deriving the peer channel definition to
`cfg80211_chandef_compatible`. The branch-built
module checks for a local 5 MHz chandef and treats
a legacy peer's inferred 20 MHz non-HT definition
as 5 MHz before the compatibility check. The
boot modules lack that branch, which is supplied
by `905-mac80211-mesh-match-5mhz-legacy-peer.patch`.

Kernel-matched patched modules were staged on both
Ravens. Replacing the shared `mac80211` module
would interrupt manet05's HaLow path, so the
patched-stack trial requires its onboard management
to be reachable independently.

### The patched mesh stack establishes protected 5 MHz peering

Manet05 was reachable over HaLow through manet06. Its onboard
`brcmfmac` Wi-Fi was down after reboot. Bringing it up with the
temporary management configuration restored direct SSH and allowed
both Ravens to unload HaLow while replacing their shared
`mac80211` modules. Both onboard Wi-Fi sessions stayed available
through the trial.

With the kernel-matched patched modules and temporary MT7915 lab
drivers, both Ravens joined 2447 MHz at 5 MHz and 7 dBm with a 5240
MHz HT20 companion monitor. Both reported `ESTAB`, authenticated
and authorized under SAE. With the HE override off, each Raven
received all three replies to 900-byte pings across the mesh.

After the companion warm-up and mesh calibration, the fixed-bandwidth
HE SU probe produced zero replies to five pings in each direction.
Both peers remained authenticated and authorized. Manet06 logged five
transmit ACK timeouts. Each local monitor captured its own five
failed transmit-status reports and no frames from the opposite peer.
The trial had no B210 waveform capture, so the monitor reports do not
show whether the protected HE SU packets went out at quarter rate.

Both Ravens returned to their boot kernel modules. Direct SSH on
both onboard interfaces and HaLow reachability from manet06 to
manet05 were verified afterward. The next measurement is an external
capture of a protected HE SU packet and the ACK window, using the
native one-path lab settings that succeeded with injected frames.

### Protected quarter-rate HE data works after the companion warm-up

The B210 captured one protected 900-byte ping in each direction
with forced HE SU MCS 0, and one from manet06 with forced HE ER SU
MCS 0. Both peers stayed authorized throughout. The lab compared
two 5240 MHz HT20 companion calibration sequences while retaining
the patched 2447 MHz, 5 MHz SAE mesh and native one-path 2.4 GHz
calibration.

| Companion calibration | Protected HE headers | Ping replies |
| --- | --- | --- |
| Normal 5240 MHz switch after the native calibration | 2.5 MS/s HE SU and ER SU | 0 of 3 |
| DPD-bypass switch at 5220 MHz before native calibration, then DPD-bypass switch at 5240 MHz | 5 MS/s HE SU and ER SU | 3 of 3 |

After the final companion switch, both arms set the shared PLL
and MAC selectors to 2. Legacy OFDM beacons decoded at 5 MS/s
in both arms. The slow arm also showed valid 5 MS/s Block Ack
Request and Block Ack exchanges following the failed HE bursts.
The two arms differ in the preliminary companion switch as well
as the final switch reason, so this comparison cannot isolate
which change is required.

The successful arm yielded HE SU data requests and replies at
5 MS/s. The receiver-side captures identified complete protected
HE SU MCS 0 frames in both directions and one complete protected
HE ER SU MCS 0 frame in each direction, without receive
bad-FCS indications. All three encrypted pings reached their
destination and returned a reply. The B210 independently verified
FCS-valid legacy OFDM ACKs at 5 MS/s addressed to each Raven
during both HE SU exchanges. The B210 recovered the HE headers
and ACKs independently. The peer captures and delivered ping
payloads verified the HE data.

The initial and final baseline pings also passed. The trial used
a lab-only forced data rate with the beamforming flag off.

A follow-up enabled the existing `mesh_su_txbf` flag on both
Ravens and repeated the successful calibration. The protected
HE SU and HE ER SU pings still passed. Both peer debugfs records
reported `HE not supported`. The captured beacons lacked HE
capability IEs, and all six protected HE RX records with a
known TxBF field showed it clear. Turning on the driver flag
alone did not produce sounding feedback or beamformed data.
The 5 MHz mac80211 HE advertisement in patch 907 currently
allows only 5 GHz. The next sounding trial needs opt-in HE
advertisement at 2.4 GHz on both Ravens.

### With HE advertised, both Ravens start quarter-rate sounding

Kernel-matched test modules permitted the MT7915 driver to advertise
HE on this 2.4 GHz, 5 MHz mesh while the beamforming flag was on.
Both Ravens advertised SU beamformer and beamformee in their
beacons and recorded the opposite peer's HE capability. Both
stayed authenticated and authorized. The captured HE SU and ER SU
900-byte pings still passed after the companion warm-up.

The B210 recorded 26 valid-FCS NDPA frames across the three
captures. Each announcement was followed by an HE SU PHY header
at 5 MS/s with L-SIG length 22 and a short burst consistent with
an NDP. The NDPA-to-NDP L-LTF separation was 138.4 to 153.4
microseconds. The received control frames identify both Ravens
as sounding initiators. The peer monitors captured 242 NDP
announcements in total and no management action frames carrying
beamforming feedback. All six received protected HE data records
with a known TxBF field showed it clear. A separate longer ping
burst was skipped because the installed ping rejected its
fractional interval.

The stock firmware therefore starts sounding on the experimental
mesh. Feedback transmission and use of a steering matrix remain
unverified. The experimental capability changes were loaded only
for this trial. Both Ravens returned to their boot drivers and
retained direct onboard SSH.

### Sounding feedback improves with quarter-rate MAC timing

A 2447 MHz HE20 control used the same two protected mesh interfaces
and the same experimental SU beamforming flag. Both MT7915s counted
completed feedback transmissions and received HE feedback. Manet05's
explicit beamforming PPDU counter increased by 11 during automatic rate
selection. Manet06's receive monitor showed TxBF on 11 protected HE
data frames from manet05. The 20 MHz control and the 5 MHz test used
identical HE NDPA STA Info bytes, including AID11 value 1, with the
receiver and transmitter addresses corresponding to the same mesh peers.

On the calibrated 5 MHz mesh, both receivers counted many feedback
triggers with the default SIFS field of 10 in the PHY 0 TMAC IFS
register, but completed comparatively few. An in-place A/B/A test
changed only that field on both Ravens. The PHY, peer relationship
and working protected data path remained active.

| SIFS field | Manet05 feedback complete / triggers | Manet06 feedback complete / triggers | HE feedback received by manet05 / manet06 |
| ---: | ---: | ---: | ---: |
| 10, opening control | 8 / 247 | 37 / 317 | 23 / 2 |
| 40 | 139 / 171 | 225 / 336 | 133 / 68 |
| 90 | 131 / 178 | 213 / 352 | 134 / 70 |
| 10, closing control | 14 / 155 | 15 / 356 | 8 / 6 |

The B210 still decoded the announcements and sounding NDP headers
at 5 MS/s with a similar announcement-to-NDP interval in every arm.
An additional roughly 220–240 microsecond energy burst was more
common after the NDP in the two higher-SIFS arms. The burst waveform
was not independently identified as a feedback MPDU. The rates in
the table are from the MT7915 hardware feedback counters and the
B210 provides independent evidence of a change in the RF exchange.

With the SIFS field at 40, a separate trial requested explicit
beamforming in the fixed HE SU transmit descriptor. All five
900-byte protected pings in each direction passed in the disabled,
enabled and closing disabled arms. Both Ravens counted received
HE feedback throughout, but the applied eBF counters stayed at zero
and all received protected HE frames with a known TxBF field showed
it clear. This descriptor test did not establish use of a steering
matrix on the 5 MHz channel.

### Firmware rate control applies explicit beamforming to protected 5 MHz HE data

The next lab driver let negotiated HE peers on the 2447 MHz
mesh use normal firmware rate control instead of the quarter-rate
legacy-rate override. The trial used the same one-path native
calibration, companion warm-up, HE capability advertisement and
SIFS field of 40. The HT STBC override was disabled in this trial.
Both peers remained authorized in the protected SAE mesh.

The B210 independently decoded a protected traffic exchange as
5 MS/s HE SU. It saw an MCS 11 header with TxBF clear and an MCS 9
header with TxBF set. The receiver capture on manet06 contained
11 complete protected HE data frames from manet05 with TxBF set
and no bad-FCS indication. Manet05's receiver captured 11 valid
protected HE data frames from manet06 with TxBF clear. Both
directions passed five 900-byte pings, and a separate ping passed
during the B210 capture. Hardware received-HE-feedback counters
increased by 24 on manet05 and 28 on manet06 in the automatic-rate
arm. Their applied eBF counters increased by 16 and 15,
respectively. The receiver-side evidence identifies manet05 as
a beamformer for the captured protected traffic. The manet06
counter does not identify which packets it beamformed.

A second arm restricted HE data rates to one spatial stream and
MCS 0–2. The B210 recovered a 5 MS/s MCS 1 HE SU header with
TxBF set. Manet06 recorded nine protected HE frames from
manet05 with TxBF set and no bad-FCS indication. Both directions
again passed all five pings. Forcing HE SU MCS 0 in the transmit
descriptor gave zero additional eBF counts and clear TxBF bits
in both receive captures, while the protected pings still passed.

This was an experimental driver and calibration sequence.
Manet05 rebooted with an asynchronous SError after the captures.
Its crash trace interrupted the MT76 interrupt-mask path. It
returned on HaLow, and the temporary onboard Wi-Fi management
session was restored and verified. Manet06 remained reachable
over its onboard Wi-Fi. Both devices were back on their boot
drivers after the test.

### Integrated opt-in driver path

The firmware patches add the MT7915 module option
`mesh_qr_he_2ghz=1`. Use it with `mesh_su_txbf=1` and
`mesh_qr_stbc=0` on both Ravens for explicit beamforming.
The mode requires a dedicated monitor on the companion PHY
at 5240 MHz and 20 MHz before the 2447 MHz, 5 MHz mesh starts.
The driver performs the 5220 MHz and native one-RX-path
2447 MHz calibrations, restores the configured receive mask
and finishes with the 5240 MHz companion calibration. It
then programs the quarter-rate timing and lets firmware
select rates for negotiated HE peers.
Use `mesh_qr_he_2ghz=0` and `mesh_qr_stbc=1` for the
existing 2.4 GHz, 5 MHz HT STBC configuration.

The 2.4 GHz HE capability has its own driver flag and is limited
to 2447 MHz at 5 MHz. Both the driver and mac80211 patches are
required. The option defaults off. A 5 GHz service needs a
separate PHY or a different configuration while the dedicated
companion monitor is in use.

The integrated driver built for Raven kernels 6.6.138 and 6.6.144.
On manet06, joining at 2447 MHz and 5 MHz without the companion
monitor returned `-EBUSY`. After bringing up the monitor, the
mesh joined with SIFS field 40 and the B210 decoded six valid
5 MS/s beacons advertising SU beamformer and beamformee.
Attempting to retune the companion while the mesh was active
returned `-EBUSY` and it stayed at 5240 MHz.

Manet05's independent SSH and HaLow SSH paths were intermittent
during this initial check. The two-Raven validation below used
the integrated driver after onboard SSH was restored.

Single-radio regression captures on manet06 covered three
existing configurations. At 2447 MHz and 20 MHz, OFDM basic
rates let the B210 decode seven 20 MS/s beacons with the
HE capability and the SU beamforming bits. The SIFS field
remained 10. The existing 5240 MHz, 5 MHz band-1 option sent
five valid 5 MS/s beacons with both SU beamforming bits.
At 2447 MHz and 5 MHz with the new option off, seven valid
5 MS/s beacons advertised HT receive STBC. These are beacon
and channel controls. They do not exercise the integrated
driver's two-peer data paths.

### Two-Raven validation of the integrated driver

Both Ravens joined the protected SAE mesh at 2447 MHz and 5 MHz
with the branch's integrated MT7915 and mac80211 changes.
Both peers reported `ESTAB`, authenticated and authorized. All
seven 900-byte pings succeeded in each direction, and both pings
sent during separate B210 captures also got replies.

The B210 independently decoded 5 MS/s HE SU headers with TxBF
set during the protected exchange. It also decoded FCS-valid
legacy ACK and Block Ack control frames at 5 MS/s, including
Block Acks addressed to both Ravens. Manet06's peer monitor
received six complete protected HE data frames from manet05
with TxBF set and no bad-FCS indication. Manet05's peer monitor
received 16 protected HE data frames from manet06 with TxBF
clear. The hardware applied-eBF counters advanced by 20 and 23
on manet05 and manet06. The received HE feedback counters
advanced by 40 and 54 respectively. The manet06 counter does
not identify which frames were beamformed. The observed
protected beamformed data direction is manet05 to manet06.

The paired controls used the same integrated modules.

| Configuration | 900-byte ping replies from each Raven | Receive capture |
| --- | --- | --- |
| 2447 MHz, 5 MHz, HE opt-in off and HT STBC opt-in on | 7 of 7 each way | Protected HT MCS 0 and the advertised receive-STBC capability |
| 2447 MHz, ordinary HE20 | 6 of 7 each way | Protected HE SU, including beamformed traffic from manet05 |
| 5240 MHz, 5 MHz, existing band-1 opt-in | 7 of 7 each way | Protected HE SU with TxBF set in both directions |

The HT monitor records identify MCS 0 and do not expose the
on-air STBC field. Both HE20 endpoints missed the first ping.
The six subsequent pings passed in each direction.

A follow-up repeated the HT STBC control and recovered four
CRC-valid HT-SIG headers at 5 MS/s with MCS 0 and STBC set.
The two B210-triggered 900-byte pings and the seven-ping runs
in both directions passed.

### Reverse-direction beamforming checks

An isolated traffic run counted each of four 900-byte protected
ping requests in each direction at the receiving IP firewall.
The temporary test rule suppressed only the echo reply to keep
the recorded data direction unambiguous. The B210 decoded nine
5 MS/s HE SU data headers across the four manet06 transmit
captures, all with TxBF clear. The peer monitor also recorded
manet06's protected HE data with TxBF clear.

A second trial advertised beamformer only on manet06 and
beamformee only on manet05 with test-only modules. Both Ravens
advertised exactly the intended roles. Manet06 counted 50
additional HE feedback reports and 11 additional applied-eBF
PPDUs during the 5 MHz trial. Its paired ping traffic passed.
The four data headers decoded by the B210 at 5 MS/s all had
TxBF clear, as did the five received protected HE data records
from manet06 with a known TxBF field. These results leave the
reverse protected data direction unverified despite the
hardware counters.

### Per-packet transmit status and the one-column sounding control

A diagnostic module requested hardware TX status for protected
unicast on the integrated 5 MHz mesh. The bench matched each
transmitter's completion to the receiver's capture by the
802.11 sequence number. The isolated pings used a receiver
firewall counter after decryption and suppressed the echo
reply to identify the sender's RF traffic.

With both SU beamforming flags on, each Raven reported raw
`MT_TXS2_BF_STATUS=1` and zero ACK error bits for isolated
HE SU MCS 0 sequences 14 through 16. The peer capture had a
valid received frame with the corresponding sequence number
and TxBF clear for each of the six packets. The B210 likewise
decoded the 5 MS/s HE SU data headers from manet06 with TxBF
clear. In the beamforming-off control, the two isolated sequence
14 completions had `MT_TXS2_BF_STATUS=0` and zero ACK error
bits, with no received sounding feedback or applied eBF counts.
This experiment shows that the hardware status field responds
to beamforming enablement. The status field alone does not
verify the over-the-air TxBF field.

In another diagnostic, both transmitters requested a two-row,
one-column firmware sounding profile to match the native
one-RX-path calibration. Both Ravens delivered the isolated
protected requests and counted received HE feedback and
applied eBF. The B210 decoded three 5 MS/s HE SU data headers
from manet06 with TxBF clear. Every protected receive record
with a known TxBF field also showed it clear. The one-column
restriction did not resolve the discrepancy and remains
outside the integrated patches.

The same per-packet diagnostic on the 2447 MHz HE20 control
showed a directional difference at ordinary bandwidth. Both
Ravens passed seven pings in each direction. Manet05 used one
space-time stream at MCS 0 or 1. Its 16 received data records
had TxBF set, its applied-eBF counter increased by 16, and its
isolated completions reported `MT_TXS2_BF_STATUS=1`. The
B210 recovered two TxBF-set data headers at 20 MS/s. Manet06
used two space-time streams at MCS 10 or 11. Its 16 received
data records and both isolated B210 data headers had TxBF
clear, both isolated completions reported `MT_TXS2_BF_STATUS=0`,
and its applied-eBF counter stayed at zero despite 74
additional received feedback reports.

The direction that lacked TxBF at 5 MHz also lacked TxBF in
this HE20 control. The additional discrepancy specific to the
5 MHz test is the nonzero hardware BF status on successfully
delivered frames whose on-air TxBF field was clear. A separate
lab module for manet05 to advertise one HE RX stream was built
to distinguish rate selection from the one-column sounding
profile. That trial could not start because manet05's onboard
SSH and both mesh SSH routes timed out.

After restoring manet05's onboard SSH, the one-stream advertisement
trial ran successfully. The peer captures verified that manet05
advertised MCS 0–11 for one receive stream, with a second receive
stream unsupported. Manet06 used one space-time stream on the
captured protected link. All seven 900-byte ping exchanges passed
in both directions, and manet05's IP input counter recorded all
three isolated requests. The B210 decoded six 5 MS/s HE SU data
headers from manet06 at MCS 10 or 11. All six had TxBF clear, as
did all 18 valid protected HE data frames from manet06 in the peer
capture. Limiting the advertised receive streams did not recover
reverse-direction TxBF.

The per-interface transmit power commands left the driver's
reported power at 7 dBm. Setting the PHY instead produced reported
settings of 7, 3 and 0 dBm in the one-stream configuration. At
each setting manet05's input counter recorded the isolated 900-byte
request. Manet06's three completions returned raw BF status 1
and zero ACK error bits. The B210 decoded five 5 MS/s HE SU
headers across the three settings, all with TxBF clear. The peer
records for the matching MAC sequences also showed TxBF clear.
This changed the configured power and the transmitter's reported
power fields. It did not establish a calibrated attenuation
sweep or recover reverse-direction TxBF.

### Over-the-air HE compressed feedback

A second pass over the saved B210 IQ captures decoded complete
HE Compressed Beamforming/CQI reports. The responses used legacy
OFDM at the tested sample rate and passed the MPDU FCS check.
Each report in the following counts matched an earlier HE NDPA
by the reversed transmitter and receiver addresses and the
six-bit sounding dialog token. A CRC-valid HE SU header with
L-SIG length 22 fell between each matched announcement and
report. The HE-SIG-A NSTS field was 1 in all decoded NDPs from
the integrated-pair, isolation, transmit-status and HE20 cases.
That value represents two space-time streams.

| B210 capture set | Reports to manet05 | Reports to manet06 |
| --- | ---: | ---: |
| 5 MHz, integrated pair | 1 | 2 |
| 5 MHz, isolated traffic | 5 | 3 |
| 5 MHz, per-packet TX status | 3 | 2 |
| 5 MHz, PHY transmit-power sweep | 1 | 2 |
| 5 MHz, beamforming disabled | 0 | 0 |
| HE20 per-packet TX status | 4 | 4 |

The corresponding 5 MHz NDPA-to-report preamble intervals were
384–404 microseconds. The HE20 control measured 120–121
microseconds. These are relative sample times scaled to the
capture rate. They include the announcement, the NDP and the
interframe gaps.

Reprocessing the earlier SIFS A/B/A captures recovered 4, 29,
24 and 5 matched reports across the two directions for the
opening SIFS 10, SIFS 40, SIFS 90 and closing SIFS 10 arms,
respectively. These counts are limited to the B210's capture
windows. They independently verify feedback on air as well as
the improvement observed in the MT7915 counters.

The report header described two rows in these runs. In the
integrated capture set, every report addressed to manet06
described one column. The first integrated run captured a
two-column report addressed to manet05 and separate TxBF-set
protected HE traffic from manet05. Both peers returned
two-column reports in the HE20 control. The earlier SIFS 40
and 90 captures contained 21 two-column reports addressed to
manet06. This shows the reverse sounding path can carry
two-column reports at quarter rate.

The compressed angle data also varied. Within the 5 MHz
per-packet TX-status captures, the most frequent angle pair
occupied 35–42 of the 64 carrier groups in each report to
manet05 and 57–61 groups in each report to manet06. In the
HE20 control, the reports to manet06 used their most frequent
pair in 21 groups. This is a property of the captured reports
and can depend on the channel. It does not identify whether
the transmitter accepted the matrix or used it for a data
PPDU. Valid reverse-direction feedback is confirmed. Reverse
5 MHz data still requires over-the-air TxBF verification.

Manet05 rebooted again while the B210 captures were being
reanalyzed offline. The new ramoops record shows the same
ARM64 asynchronous SError code and MT7915 stack offsets as an
earlier reboot, this time at 82.492 seconds of uptime. The
boot module's symbol layout matches the offsets in the trace.
Its recorded return address is immediately after the primary
interrupt tasklet's interrupt-source read. The asynchronous
exception prevents assigning the fault to an exact PCIe
transaction from that stack alone. The boot configuration
enumerated one MT7915 PCIe endpoint. The tested configuration
does not have a second host-interface endpoint. Management
through manet06 worked after the reboot and was used to
restore the temporary onboard Wi-Fi connection.

### Sounding timing and station-record diagnostics

Power-envelope measurements on the four quarter-rate exchanges
with separable edges put the gap after the announcement at
29.6–30.0 microseconds. The gap after the NDP was approximately
38 microseconds in three of those exchanges. The estimate in
the fourth varied from 20 to 38 microseconds when the edge
threshold changed. All four quarter-rate estimates were from
manet05 sounding, across the saved SIFS 10, SIFS 90, restored
SIFS 10 and integrated SIFS 40 runs. The eight usable HE20
exchanges had gaps of 17.2–17.6 and 15.6–16.0 microseconds,
respectively. These captures show quarter-rate interframe
gaps differ from full-rate gaps. They give no repeatable
difference in the transmitted gaps across those programmed
quarter-rate SIFS values and do not establish reverse-direction
timing.

The host sends the HE beamformer and beamformee configuration
in the peer's station-record update. A lab-only module now
logs the beamformer profile fields, the beamformee feedback
policy and the firmware update result with the peer MAC and
WCID. Both Raven versions built with the expected 6.6.138 and
6.6.144 module versions. The diagnostic logs the profile
requested by the host. The return code establishes whether the driver received a
matching MCU reply. The normal MT7915 response parser does
not expose the station-record command's firmware status or
which steering matrix firmware subsequently applied to a PPDU.

Manet05 briefly regained management through manet06 and its
onboard Wi-Fi but lost both paths again before the paired
diagnostic could start. The diagnostic modules were built
locally and were not loaded onto either Raven.

### Matching HE beamforming station records

The first live station-record diagnostic on the rebooted
manet05 used an older lab mac80211 module. It was staged
from the generic compressed backup. Peer captures showed
that only manet06 advertised HE. Manet06 had no HE peer in
its station record and sent HT data. Manet05 negotiated HE,
and all seven protected pings passed in both directions.
The disassembly of the module staged on manet05 lacked the
2.4 GHz quarter-rate HE capability test. This run measured
an asymmetric software setup.

Both lab modules were then replaced with the integrated
mac80211 builds and checked against their local SHA-256
hashes. Both peers negotiated HE. The driver received matching MCU
replies for both beamformer and beamformee station-record
updates. The requests matched at band 0, antenna mask 3, 20 MHz firmware
width class, two rows, two columns, zero total memory
request and one 20 MHz memory unit. Both beamformee
records had identity and ignore-feedback disabled. The host
sent a PFMU field of zero. The trace did not read back the
firmware's allocated matrix.

All seven protected 900-byte pings passed in each direction.
During those exchanges, manet05 and manet06 counted 23 and
31 received HE feedback reports and 15 and 17 applied-eBF
PPDUs, respectively. Both senders reported raw BF status 1
and zero ACK errors for isolated HE SU MCS 11 sequences
14–16. Both peer monitors recorded the corresponding six
data headers with TxBF clear. The B210 independently
decoded seven 5 MS/s MCS 11 data headers in the isolated
captures, with TxBF clear in each. The final manet05 B210
capture overflowed on USB 2. The two preceding requests
were verified at the receiving firewall, and all three
were present in the peer capture. The matching host
configuration and successful update are insufficient to
explain the missing on-air TxBF indication.

An offline check compared the complex HE-LTF to L-LTF
ratio over shared subcarriers after carrier-offset and
timing correction. Two TxBF-set 5 MHz packets matched each
other with normalized similarity 0.999. Four older
quarter-rate frames from the forced-HE experiment with
beamforming disabled and TxBF clear also matched those
positive packets at 0.984–0.990. The ratio distinguishes
some transmitted training patterns. These controls show
that it cannot independently identify explicit
beamforming on this bench.

### Firmware rate control with a one-stream MCS 0–7 peer

A lab-only manet05 build advertised one HE receive stream
with MCS 0–7 on the 2.4 GHz bench mesh. It retained its usual
transmit capabilities. Both Ravens used the verified integrated
mac80211 modules. The beacons independently confirmed the
restricted receive MCS map on manet05 and the unrestricted
two-stream receive map on manet06. Manet06 sent a two-row,
one-column HE beamformer station record to firmware and
continued using automatic rate control.

Both peers passed seven 900-byte protected pings. Manet05's
input firewall counted both isolated requests from manet06.
Manet05 captured 16 protected HE data frames with a known
TxBF field from manet06, all clear, across MCS 0, 1, 5, 6
and 7. The isolated completions at sequence 14 and 15 used
MCS 6 and 5, respectively, with raw BF status 1 and zero
ACK errors. Manet05 recorded the same sequences and MCS
values with TxBF clear. Manet06's received HE feedback and
applied-eBF counters increased by 85 and 38 during the
run. Lowering the rate ceiling preserved sounding, data
delivery and ACKs. It did not recover the reverse data
TxBF indication.

For this run the B210 captured at 10 MS/s over USB 2 and
the decoder decimated by two to analyze the 5 MHz waveform.
The decoder first recovered the expected CRC-valid TxBF
bits from two clear and two set control frames resampled
from the earlier captures. The live reverse captures
recovered three CRC-valid HE SU data headers at 5 MS/s,
all with TxBF clear. Both forward captures likewise
contained only TxBF-clear data headers. All four captures
completed without the earlier USB overflow.

### Explicit matrix memory request

A follow-up kept the one-stream MCS 0–7 cap and changed
only the host's matrix-memory request on manet06. The
two-row, one-column HE station record requested one
unit in both the total-memory and 20 MHz memory fields.
In the preceding run the 20 MHz field was also one and
the total-memory field was zero. The driver received a matching MCU reply for the updated
station record. The request and return code do not expose
the matrix firmware allocated.

Both directions passed all seven protected pings.
Manet05 counted both isolated requests from manet06.
Manet06's completions for sequences 14 and 15 reported
HE SU MCS 4, raw BF status 1 and zero ACK errors.
Manet05's receiver matched both sequences and their MCS
and recorded TxBF clear. All 16 protected HE data frames
with a known TxBF field from manet06 showed it clear,
as did the two isolated MCS 4 data headers decoded by
the B210 at 5 MS/s. Manet06's counters increased by
18 received HE feedback reports and 21 applied-eBF
PPDUs during the run. The explicit memory request did
not resolve the difference between hardware status and
the on-air data header. The diagnostic memory override
remains outside the integrated driver patches.

### Firmware command to apply explicit beamforming to a peer

The MT7915 WM image on both Ravens matched the archived
2024-04-29 image by SHA-256. Its extended command 0x1e
dispatches action 2 to the handler containing the
`BFApplyControlWrapper` diagnostic. The handler takes
the peer index from payload bytes 1 and 6 and the
explicit-beamforming request from byte 2. Action 3 takes
a peer index from different offsets and enters the PFMU
allocation path in this image. The lab applied action 2
to manet05's live peer entry on manet06 after the mesh
was authorized and returning sounding feedback.

The first run delivered two isolated protected requests
before and two after the command on the same association.
The matched manet06 completions returned raw BF status 1
and zero ACK errors. The six valid HE SU data headers
decoded by the B210 at 5 MS/s had TxBF clear, three before
and three after. The four corresponding data records in
the peer capture also had it clear.

The repeat collected the command's eight-byte firmware
reply, `1e00000000000000`, with a zero status field.
The isolated requests on either side of the command
arrived as single-stream HE SU MCS 2 with zero ACK
errors. Both the receiving Raven and the B210 showed
TxBF clear before and after. Both runs retained the
one-stream MCS 0–7 cap on manet05 and passed all seven
900-byte protected pings in each direction. This command
succeeds on the current firmware, and the test still
leaves reverse-direction beamforming on protected data
unverified.

### Beamforming profile readback after sounding

The same MT7915 WM image implements beamformer tag read as
action 5 and subcarrier data read as action 7 under extended
command 0x1e. The lab used both as read-only queries after
the protected 2447 MHz, 5 MHz mesh had exchanged traffic
and sounding feedback. Both Ravens responded on band 0.

In both trials, slot 0 had a populated tag with bit 28 of
its first word clear. Slots 1–3 all had that bit set.
Disassembly of the same firmware shows that the function
reporting `BFInvalidPfmuTag` sets bit 28 when invalidating
a tag. In the tag-only trial the first tag words for slot
0 were `0x40816400` on manet05 and `0x00816400` on
manet06. The bench had one protected peer per radio.

The second trial queried slot 0 at subcarrier indices 0,
4, 16, 32 and 64. Both Ravens returned successful MCU
replies with 140-byte data payloads and the requested
subcarrier index. All five returned entries had nonzero
data that varied by subcarrier and by Raven. This confirms
that a valid, populated transmit profile existed on
manet06 after quarter-rate sounding. The readback does
not identify which profile or matrix the transmitter used
for a particular protected PPDU.

Both directions passed seven protected 900-byte pings in
the coefficient-read trial. The manet05 receive capture
recorded 13 HE data headers from manet06 with TxBF known,
all clear. In each readback trial, the later isolated
request from manet06 used legacy OFDM and was delivered
with zero ACK errors. The B210 isolated captures therefore
provided no additional HE data header for testing TxBF.

### Explicit beamforming in an automatic-rate transmit descriptor

A lab-only build set `MT_TXD6_TX_EBF` on protected unicast
data sent by manet06 to the negotiated HE peer. The test
kept firmware rate control active and verified that
`MT_TXD2_FIX_RATE` remained clear. A runtime switch
allowed opening, flagged and closing tests on the same
protected 2.4 GHz, 5 MHz association.

In the one-packet run, all six isolated ICMP requests
were delivered. Both flagged packets completed at
legacy OFDM. The B210 decoded three MCS 0 HE attempts
in one flagged capture, all with TxBF clear.

The follow-up sent twelve 900-byte UDP datagrams per
phase, spaced 30 milliseconds apart. The receiving IP
firewall counted 12 of 12 in each phase. All 36
corresponding transmissions completed without hardware
ACK errors. The flagged phase queued twelve descriptors
with eBF enabled and fixed rate disabled. Five completed
in HE SU with raw BF status 1. Manet05 decoded those
five as MCS 2, 3 or 7, all with TxBF clear. The B210
decoded 22 HE SU data headers for the flagged burst at
5 MS/s, all with TxBF clear. That count includes
attempts that did not become the completed PPDU. The
opening and closing captures yielded 10 and 13 HE data
headers, respectively, also with TxBF clear.

The controlled descriptor request did not recover the
on-air TxBF indication even when firmware chose HE SU
and the peer acknowledged and delivered the data.

### Descriptor bandwidth selection and the matched HE20 control

On the protected 2.4 GHz, 5 MHz link, a lab build of
manet06 independently toggled `MT_TXD6_FIXED_BW` and
`MT_TXD6_TX_EBF`. The fixed-bandwidth setting requested
the 20 MHz descriptor width class while the PHY stayed
at its calibrated quarter rate. Every modified
descriptor left `MT_TXD2_FIX_RATE` clear. Manet05
advertised one receive stream at MCS 0–7 throughout.

| Transmit descriptor | Delivered datagrams | HE SU completions with zero ACK errors | B210 HE data headers with TxBF clear |
| --- | ---: | ---: | ---: |
| Opening control | 12/12 | 8 | 16 |
| Fixed bandwidth only | 12/12 | 3 | 9 |
| eBF request only | 12/12 | 12 | 28 |
| Fixed bandwidth and eBF request | 12/12 | 12 | 18 |
| Closing control | 12/12 | 10 | 17 |

All 45 HE SU completions had raw BF status 1. The peer
monitors recorded TxBF clear on their matching HE data.
The B210 decoded the listed headers at 5 MS/s, including
attempts that did not become the completed PPDU. All 60
protected datagrams completed with zero ACK errors.
Pinning the descriptor bandwidth left TxBF clear with
and without the explicit eBF request.

The 2447 MHz HE20 control retained the same one-stream
MCS 0–7 receive advertisement on manet05, verified in
the peer beacons, and used normal automatic transmit
descriptors. Seven 900-byte protected pings passed both
ways. All 24 isolated datagrams from manet06 completed
as one-stream HE SU MCS 7 with zero ACK errors and
raw BF status 0. The B210 independently decoded their 24
HE SU data headers at 20 MS/s with TxBF clear. Manet05
recorded 38 one-stream MCS 7 data frames from manet06
with TxBF clear across the warm-up and isolated traffic.
In the opposite direction, manet06 captured 14 protected
HE SU data frames from manet05 with TxBF set, at MCS 0
or 1. Manet06's received HE feedback count increased by
51 while its applied-eBF PPDU count remained zero.

The directional difference persists at 20 MHz with a
one-stream peer and available sounding feedback. The
quarter-rate data adds a separate discrepancy between
raw BF status 1 and a clear on-air TxBF indication.

### Swapping the mesh MAC addresses

The Ravens exchanged their temporary mesh MAC addresses at
2447 MHz while keeping their physical locations, antennas,
management addresses, and mesh IPs. Manet05 continued to
advertise a one-stream MCS 0–7 receive map. Both runs used
ordinary automatic transmit descriptors. In the table,
the directions refer to the physical Ravens.

| Channel width | Direction | Protected HE data received with TxBF known | TxBF set | Applied eBF counter increase |
| --- | --- | ---: | ---: | ---: |
| 20 MHz | manet05 to manet06 | 13 | 13 | 13 |
| 20 MHz | manet06 to manet05 | 26 | 0 | 0 |
| 5 MHz | manet05 to manet06 | 14 | 0 | 19 |
| 5 MHz | manet06 to manet05 | 18 | 0 | 33 |

Seven protected pings passed in each direction at both
widths. In the isolated manet06 to manet05 burst, all
12 datagrams were delivered with zero hardware ACK errors
at each width. At 20 MHz the twelve completed as HE SU
MCS 7, and the B210 resolved their twelve data headers
with TxBF clear at 20 MS/s. At 5 MHz four completed as
HE SU at MCS 3, 2, 1 and 0 with raw BF status 1. The
remaining eight completed as legacy OFDM. The B210
resolved ten HE SU data headers, including retry attempts,
at 5 MS/s, all with TxBF clear.

The HE20 directional split followed the physical radios and
their RF paths after the MAC swap. In the 5 MHz run the
applied-eBF counters increased on both transmitters while
every protected HE data header captured by the peer
monitors had TxBF clear. This run did not reproduce the
earlier 5 MHz data with TxBF set from manet05.

CRC-valid HE compressed beamforming action frames from the
HE20 B210 captures show a repeatable difference in the raw
signed Average SNR bytes. Each observed report described a
two-row, two-column matrix, even though manet05 advertised
a one-stream data receive map.

| Mapping | Reporting radio | First stream byte | Second stream byte |
| --- | --- | ---: | ---: |
| Original, burst 1 | manet05 | 77 | 38 |
| Original, burst 2 | manet05 | 81 | 42 |
| Swapped | manet05 | 80 | 42 |
| Original, burst 1 | manet06 | 82 | -42 |
| Original, burst 2 | manet06 | 96 | -30 |
| Swapped | manet06 | 81 | -44 |

These are raw bytes from the feedback reports. Their
directional difference provides a way to check whether a
controlled change to the RF path also changes the HE20
beamforming decision.

In the earlier 5 MHz SIFS sweep, the B210 captured 26
two-column reports matched by NDPA addresses, dialog
token and intervening NDP. Manet05 supplied 22 of those
reports. Its raw signed second-stream bytes ranged from
-66 to 31, with a median of -48.5 and 20 negative
values. Manet06 supplied four reports, all in the closing
arm. Its second-stream bytes ranged from -127 to -31.
The positive readings from manet05 in the HE20 captures
therefore do not carry over to most two-column reports
captured at 5 MHz. The earlier sweep used different
sounding timing and uneven numbers of reports from each
radio, which limits comparisons between directions.

### Receive-chain telemetry in the protected peer captures

A comparison of the original and swapped-MAC captures
checked the per-chain RCPI that the MT7915 supplies in its
receive vector. The driver decodes an 8-bit RCPI of
`0xff` as +17 dBm and exports it as a chain reading if the
host antenna mask still lists that chain. The repeated
+17 dBm values in these captures indicate an unavailable
chain measurement. The HE radiotap NSTS field was one
for all protected data in this comparison.

| Test | Receiver | TxBF | Frames | RX0 median (dBm) | RX1 median (dBm) | Unavailable RX1 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| HE20, original MACs | manet05 | 0 | 38 | -25 | -47 | 0 |
| HE20, original MACs | manet06 | 1 | 14 | -27 | -28 | 0 |
| HE20, swapped MACs | manet05 | 0 | 26 | -25 | -47 | 0 |
| HE20, swapped MACs | manet06 | 1 | 13 | -27 | -28 | 0 |
| 5 MHz, swapped MACs | manet05 | 0 | 18 | -30 | unavailable | 18 |
| 5 MHz, swapped MACs | manet06 | 0 | 14 | -42 | unavailable | 14 |
| 5 MHz, earlier integrated run | manet05 | 0 | 16 | -29 | unavailable | 16 |
| 5 MHz, earlier integrated run | manet06 | 0 | 4 | -32.5 | -33 on one frame | 3 |
| 5 MHz, earlier integrated run | manet06 | 1 | 6 | -29.5 | -30 | 0 |

In the earlier 5 MHz run, manet06 also recorded valid
second-chain levels on some beacons and NDP announcements.
That makes the variation visible outside protected HE data.
The receive vector records a measurement for an individual
frame and does not show whether firmware enabled the
second chain continuously. The association with TxBF
therefore gives a measurable condition for a follow-up
experiment, without establishing which condition caused
the other.

### Increasing transmit power at 5 MHz

Manet05 rebooted before staging an initial power test.
Its next boot was reachable through manet06 via IPv6
link-local SSH, which allowed the independent onboard
Wi-Fi management address to be restored. The saved
ramoops log recorded an asynchronous SError at 42.344
seconds in the preceding boot.

The two Ravens rejoined the protected 2447 MHz, 5 MHz
mesh with swapped MAC addresses and a one-stream
MCS 0–7 receive map on manet05. Seven protected pings
passed in both directions. Both radios reported 7 dBm
for the first arm and 13 dBm for the second arm after
setting power on the PHY.

| Manet06 transmit setting | Hardware ACK successes | HE SU completions | B210 headers with L-SIG length ≥100 | TxBF set in those headers |
| --- | ---: | ---: | ---: | ---: |
| 7 dBm | 12/12 | 12 | 16 | 0 |
| 13 dBm | 12/12 | 11 | 23 | 0 |

The remaining completion at 13 dBm used legacy OFDM.
All listed HE SU completions had raw BF status 1.
The median energy of the legacy long-training samples
in the selected B210 headers rose by 5.77 dB with
fixed B210 gain. This is a relative IQ measurement on
the B210. It confirms a change in the received energy
at that receiver. The B210 also captured manet05's
7 dBm burst. All 13 non-NDP HE SU headers had TxBF
clear. The receiving IP counters counted 12 datagrams
from each sender at 7 dBm.

Manet05 dropped off both management paths during the
13 dBm arm. The B210 capture and the manet06 transmit
status survived. The receiving IP count and receive
vectors for that burst, the raised-power manet05
burst, and the closing control were unavailable.
Manet06 returned to its boot driver over the
independent management path.

Offline decoding of the B210 IQ recovered FCS-valid
legacy OFDM frames at 5 MS/s. The Block Ack bitmaps
from manet05 covered sequence numbers 14–22 in the
7 dBm manet06 burst and 26–34 in its 13 dBm burst.
These numbers match the recorded transmit completions
and independently confirm reception over the air for
nine of the twelve datagrams in each burst.

The B210 also recovered three CRC-valid compressed
feedback reports from physical manet05 to manet06.
Each matched the reversed addresses and dialog token
of the preceding NDPA, with a CRC-valid HE NDP between
the announcement and the report. All three matrices
had two rows and one column.

| Capture window | NDPA to feedback | Raw signed Average SNR | Distinct angle pairs |
| --- | ---: | ---: | ---: |
| Manet05 burst, 7 dBm | 396 µs | -31 | 4 |
| Manet06 burst, 7 dBm | 400 µs | 51 | 3 |
| Manet06 burst, 13 dBm | 400 µs | -35 | 5 |

The reports in the last two rows arrived about 36 ms
and 302 ms before the first captured HE data header in
the corresponding burst. Thus the additional transmit
power reached the B210, and manet05 returned a valid
sounding report before manet06's burst at both power
settings. The capture contains one matched report per
window. It leaves the firmware's acceptance and use of
each steering matrix unverified.

### Isolating the manet05 transmit-power change

Manet05 recovered the IPv6 mesh management path, and
its temporary onboard Wi-Fi management address was
restored. A fresh protected 2447 MHz, 5 MHz run kept
manet06 at 7 dBm and exercised manet05 first at
13 dBm and then at 7 dBm. The bench retained the
swapped mesh MAC addresses and the one-stream
MCS 0–7 receive map on manet05.

| Manet05 setting | Sender | Delivered and hardware-acknowledged | Peer HE data with TxBF known | TxBF set | Valid RX1 on those HE frames |
| --- | --- | ---: | ---: | ---: | ---: |
| 13 dBm | manet05 | 12/12 | 11 | 0 | 0 |
| 13 dBm | manet06 | 12/12 | 12 | 0 | 12 |
| 7 dBm | manet05 | 12/12 | 11 | 0 | 0 |
| 7 dBm | manet06 | 12/12 | 12 | 0 | 12 |

Peer RX vectors were matched to the isolated hardware
transmit completions by sender and MAC sequence number.
For manet06's data, manet05 reported RX0 at a median of
-28 dBm in each arm. Its RX1 readings ranged from
-53 to -49 dBm. Manet06 still reported unavailable RX1
on all matched HE data from manet05. This establishes
that the reverse direction can have valid measurements
on both receive chains while its TxBF indication stays
clear.

All 46 matched HE completions had raw BF status 1.
In the driver this is the two-bit transmit-status
field `MT_TXS2_BF_STATUS`. The peer's HE radiotap
TxBF field is supplied independently by `MT_PRXV_TXBF`
in the receive vector. The B210 decoded 37 CRC-valid
non-NDP HE headers across three burst windows, all with
TxBF clear. It recovered only NDP headers in the
manet05 13 dBm window, so for that burst the peer
monitor is the evidence for the data's TxBF field.
Both independent onboard management connections
responded after the Ravens returned to their boot
drivers.

The B210 IQ from this run also contained seven FCS-valid
compressed feedback reports at 5 MS/s. Each matched an
NDPA by address and dialog token and had an intervening
HE NDP with a CRC-valid HE-SIG-A. Using physical radio
names, manet05 returned four two-row, two-column reports
to manet06. Manet06 returned three two-row, one-column
reports to manet05.

In the capture of manet06's burst with manet05 at 13 dBm,
manet05's two-column report preceded the first data
header by about 115 ms. The raw signed Average SNR bytes
were -31 and -73. All 11 captured HE data headers had
TxBF clear. The matching peer capture likewise showed
TxBF clear for all 12 HE completions, and B210 Block Ack
bitmaps independently covered nine of those sequence
numbers. The four two-column reports included second
stream bytes of 10 and 35 at the 7 dBm setting, and
-61 and -73 at 13 dBm. There were two reports per
setting across separate traffic windows, so this sample
does not establish an effect of power on the SNR bytes.

This run establishes that valid two-column feedback was
present shortly before an acknowledged reverse burst
with TxBF clear. It leaves open how firmware selected
and applied the steering matrix for those data PPDUs.

### Reading the beamforming profile associated with a peer

The MT7915 lower wireless table stores the per-peer
HE transmit beamforming flag and profile index in
word 3. The MediaTek MT7915 register definitions name
these fields `TBF_HE` (bit 31) and `PFMU_IDX`
(bits 15–8). The diagnostic reads the peer MAC from
words 0 and 1 to confirm the selected entry, then
reads words 2 and 3. It checks that the LMAC table
window is already on group 0 and restores the
driver's software debugfs register selector afterward.
It does not write to the hardware table or change
the hardware group selector.

The first live read used manet06's boot driver on its
2447 MHz, 40 MHz protected mesh. The authenticated
manet05 peer was in entry 3. Word 2 was `0x58040001`
with HE set. Word 3 was `0x0000ffc9`, with `TBF_HE=0`,
`PFMU_IDX=255`, and ignore-feedback clear. This is a
baseline without the bench's beamforming opt-in. It
verifies the address-to-entry lookup and exposes
whether the hardware table associates a profile with
a particular station, complementing the earlier
firmware reads of individual PFMU slots.

Manet05 answered on its private IPv6 address through
manet06 while its usual IPv4 and IPv6 link-local
addresses timed out. That route allowed the onboard
Wi-Fi management address to be restored. The next
paired setup stopped with `-ENOMEM` in manet05's
companion-monitor setup before it joined the test mesh.
Manet06 did establish its local 5 MHz interface.
Manet05 lost management again before the retry. No
beamforming-enabled 5 MHz table read was collected
during this attempt.

### Reading back the firmware apply command

The archived WM apply handler at `0xe00363b0` calls
`0xe006dc24` with the selected station index and the
explicit beamforming argument. For the earlier
explicit-only request, this routine calls the
operation pointer at `0x001e0060` with the station
index followed by the values 1, 1, 1 and 0. It maps a
zero return from the operation to success. This adds
a specific observation for the next live test. A
successful apply reply establishes that the operation
returned zero. A wireless-table read shows whether the
station's HE flag or profile index changed in hardware
before and after that command.

On MT7915, the applied-eBF PPDU statistic is accumulated
from the band's ETBF transmit-apply counter. It does not
identify a station or a sequence number. The debugfs
`NC` and `NR` values are likewise accumulated register
samples in the host driver. The dimensions of an
individual sounding report come from its on-air
compressed feedback header.

Manet06 could still reach manet05's 2.4 GHz mesh MAC at
layer 2 during parts of the management outage. Its
BATMAN translation table listed manet05's management
bridge MAC under both the 2.4 GHz mesh originator and
the older wlh0 originator. The selected record was for
wlh0 during the captured outage, and pings to the
bridge's private IPv6 address failed. Those observations
show that seeing the mesh peer is insufficient to
establish IP management reachability. They do not
establish the cause of the management outage.

A retry with tracing enabled around the companion
monitor commands stopped at the onboard SSH check.
Neither the longer paired traffic test nor the traced
companion setup ran in that retry.

### Peer table and sustained traffic after the manet05 reflash

The Dec 6 Raven image put manet05 on kernel 6.6.138.
The boot mac80211 and MT7915 modules had the same
SHA-256 hashes on both Ravens. After a subsequent
manet05 reboot, the mesh IPv6 path allowed recovery.
The boot configuration had removed the interface
named `lan` and used a different mesh IPv4 address.
A dedicated `labwired` interface reestablished wired
management at 192.0.2.254/30, and the mesh IPv4
address was restored to 10.41.57.4. Manet06 used
its onboard Wi-Fi for management during the test.

Both Ravens used the same test MT7915 module and the
same patched mac80211 binary. Neither peer used the
earlier one-stream receive-advertisement override.
Both companion monitors configured successfully and
both peers established the protected 2447 MHz, 5 MHz
mesh with the swapped test MAC addresses. Each sender
delivered all seven warm-up pings, then sent 120
900-byte UDP datagrams spaced 20 ms apart.

| Physical sender | Delivered datagrams | Unique sequences confirmed by B210 Block Acks | Peer HE frames with TxBF set | B210 non-NDP HE headers with TxBF set |
| --- | ---: | ---: | ---: | ---: |
| manet05 | 120/120 | 120/120 | 0/120 | 0/153 |
| manet06 | 120/120 | 120/120 | 0/120 | 0/146 |

The peer captures contained all 120 isolated sequences
in each direction as one-stream HE data. The B210
counts include retries. Manet06 reported HE mode,
raw BF status 1 and zero ACK errors on all 120
transmit completions. Manet05's per-packet transmit
trace was missing, and the receiving firewall and
over-the-air Block Ack bitmaps independently verified
its full burst. The B210 matched 19 compressed feedback
reports to NDP announcements and intervening HE NDPs,
ten addressed to physical manet06 and nine to manet05.

The authenticated peer occupied hardware entry 3 on
both transmitters. Before the isolated bursts, word 3
was `0xe0000009` on both sides. After each burst it was
`0xe00000c9` on both sides. All reads returned
`TBF_HE=1`, `PFMU_IDX=0` and ignore-feedback clear.
Thus both stations had an HE beamforming profile
assigned in the hardware peer table throughout this
test. The readback establishes the association and
the per-peer enable bit. The B210 and peer captures
showed no TxBF indication on the sustained HE data.

The runner returned a nonzero status during cleanup.
Independent SSH checks afterward verified both boot
drivers, no active bench markers and restored mesh
interfaces. The management path to manet05 remained
available over Ethernet and manet06 remained available
over onboard Wi-Fi.

### Toggling the HE beamforming flag on an associated peer

A lab-only module issued the firmware's explicit beamforming
apply command for manet06's associated peer, hardware
entry 3. The two Ravens stayed in the same protected
2447 MHz, 5 MHz association. Manet06 transmitted at a
fixed 7 dBm and sent 120 UDP datagrams in each phase.
The phases ran in order without rejoining the mesh.

Firmware returned success for all three requests. The
hardware table read immediately after apply and again
after the traffic showed word 3 at `0xe00000c9`,
`0x000000c9` and `0xe00000c9`, respectively. The
HE beamforming flag followed the request. The PFMU
index remained zero and ignore-feedback stayed clear.

| Apply request | Hardware HE BF flag | Datagrams received | HE SU completions | Peer HE data with TxBF set | B210 non-NDP HE headers with TxBF set | Band eBF counter increase |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Enable | 1 | 120/120 | 120 | 0/120 | 0/148 | 151 |
| Disable | 0 | 115/120 | 74 | 0/74 | 0/165 | 165 |
| Re-enable | 1 | 120/120 | 25 | 0/25 | 0/78 | 78 |

The B210 counts include retries. Transmit status
reported raw BF status 1 on every HE completion,
including all 74 with the peer flag clear. The
disabled phase had one hardware ACK error. The HE
feedback counter increased by five, six and six
during the respective burst windows. The band eBF
counter has no per-peer attribution and its increase
overlapping the disabled phase does not establish
steering on this peer's data. A future positive
result needs an on-air data observation alongside
the firmware and hardware readback.

The first phase used more HE data than the last phase
despite identical flag readback. The sequential run
does not isolate the effect of the toggle on rate
selection. Among the captured MCS 11 data in the
first two phases, median peer RSSI was -24 dBm in
both, and the B210 legacy training-field energy
differed by 0.04 dB. Neither measurement resolves
the per-antenna steering weights. Both Ravens
returned to their boot drivers and independent
management was available after the test.

### Replaying the pre-integration driver and matched mac80211

The archived firmware-rate-control lab driver was run
on both now-matching 6.6.138 kernels using the restored
wired management path for manet05. An initial replay
with the integrated mac80211 module joined the protected
5 MHz mesh in legacy mode. The older lab driver sets
wiphy flag bit 27 for 2.4 GHz, while the integrated
mac80211 module expects bit 30 for HE at 2447 MHz.
The legacy replay had no HE peer capability or HE
feedback. Both independent management paths survived.

The second replay loaded the archived mac80211 module
that accepts bit 27 and verified its binary hash on
both nodes. The lab driver used the original mesh
addresses, 7 dBm fixed power, a dedicated companion
monitor and SIFS field 40. As in the earlier experiment,
the manual firmware calibration was applied after
forming the SAE peering. Both peers reported HE
capability and received HE sounding feedback.

| Transmit rate control | Manet05 to manet06, TxBF set / peer HE frames | Manet06 to manet05, TxBF set / peer HE frames |
| --- | ---: | ---: |
| Automatic | 0/10 | 12/12 |
| One-stream MCS mask requested | 0/12 | 5/5 |
| Fixed HE SU MCS 0 | 0/12 | 0/12 |

Every phase delivered all five protected pings in
each direction, plus one more per direction during
B210 sampling. In the automatic phase, manet05
received the beamformed MCS 10 and 11 frames without
a bad-FCS indication. The corresponding Block Ack
bitmaps at manet06 covered eleven of the twelve
sequences, 1 through 11. The B210 independently decoded three
non-NDP MCS 10 headers with TxBF set directly at
5 MS/s during the automatic-phase ping windows.
The automatic phase increased the received HE
feedback counters by 32 on manet05 and 29 on manet06.
The masked phase included peer frames above the
requested MCS limit, so its results describe the
requested configuration and the observed rates.

The beamformed direction in this replay was physical
manet06 to manet05. The earlier lab run observed the
opposite direction. Together the captures demonstrate
that either radio can send beamformed protected HE
data at this width, with direction varying across
runs. The integrated driver still needs a repeatable
path. One concrete difference to isolate is calibration
timing. The lab ran the 5220 MHz bypass, native 2447 MHz
one-path bypass and 5240 MHz bypass after peering,
where the integrated driver runs that command
sequence during the channel change. Both Ravens
returned to their boot drivers after the replay.

### Repeating integrated calibration after mesh authorization

A lab-only build exposed the integrated calibration
routine through debugfs. Both Ravens used the same
module, original mesh addresses and fixed 7 dBm power.
The standard calibration ran before mesh peering.
The same command sequence was then repeated on both
Ravens after the first two traffic bursts. All three
firmware channel switches completed successfully on
both radios. Both peers reported authorized after
the replay. The hardware entry stayed at WCID 3,
with the HE beamforming bit set and PFMU index 0
before and after.

| Calibration phase | Transmitter | Protected datagrams delivered | Peer HE data with TxBF set | B210 non-NDP HE headers with TxBF set |
| --- | --- | ---: | ---: | ---: |
| Initial | manet06 | 119/120 | 0/102 | 0/155 |
| Initial | manet05 | 120/120 | 0/120 | 0/155 |
| Repeated | manet06 | 120/120 | 0/120 | 0/144 |
| Repeated | manet05 | 70/120 | 0/71 | 0/243 |

The peer counts are distinct received frame sequences
with a known HE TxBF indication. They include MPDUs
that did not become a delivered datagram. The B210
counts include retries. In the manet06 burst after
the replay, B210 Block Ack bitmaps covered all 120
peer sequences. The capture also contained 29 decoded
compressed sounding reports with matching announcements
and intervening HE NDPs. No captured data header in the
four bursts indicated transmit beamforming.

The run compared initial calibration to repeating
calibration on the same association. It did not
isolate the earlier lab's first calibration occurring
only after mesh peering. Packet delivery fell for
manet05 in the later burst, and retained transmit
status records for that burst included legacy retries
with ACK errors. The runner exited early during
final transmit-log collection. The captures and
counters were already saved, and separate checks
verified the boot drivers, management and ordinary
mesh interfaces immediately afterward.

### Bidirectional integrated HE beamforming with transmit status toggled

The first attempt rebooted manet06 while the loader
removed the boot wireless modules. The persistent
kernel log recorded a translation fault in
`batadv_meshif_is_valid` during a netdevice notifier,
with mac80211 the last unloaded module. Wired
management on manet05 allowed recovery over its
ordinary mesh to manet06. Manet06's onboard management
connection and scoped SSH firewall rule were restored.
The retry explicitly detached the BATMAN hard
interfaces before bringing down the wireless interfaces
and unloading the module stack. Both loaders completed.

Both Ravens ran the integrated HE driver at 2447 MHz,
5 MHz, with the same experimental module used for the
late-calibration test. In this trial no late calibration
command was issued. The setup used automatic rates,
enabled the existing HT STBC option and held each
transmitter at 7 dBm. It started with forced per-frame
TX status disabled, verified the module parameter on
both radios, enabled it for the middle bursts, and
disabled it again for the final bursts. All bursts
used the same authorized SAE association and hardware
entry 3. Both hardware tables had the HE beamforming
flag set and PFMU index 0 throughout.

| Forced TX status | Sender | Protected UDP datagrams delivered | Peer HE frames with TxBF set | B210 non-NDP HE headers with TxBF set |
| --- | --- | ---: | ---: | ---: |
| Off | manet06 | 120/120 | 119/119 | 169/169 |
| Off | manet05 | 120/120 | 120/120 | 155/155 |
| On | manet06 | 120/120 | 120/120 | 140/140 |
| On | manet05 | 120/120 | 120/120 | 147/147 |
| Off again | manet06 | 119/120 | 118/118 | 157/157 |
| Off again | manet05 | 120/120 | 120/120 | 137/137 |

Direct sampling at 5 MS/s recovered 905 data headers
with TxBF set across the six bursts, including retry
attempts. The peers independently reported TxBF set
on all 717 received data sequences with a known HE
TxBF indication. Three other received sequences had
no HE TxBF indication. For the first burst in each
direction, FCS-validated B210 Block Ack bitmaps covered
all 120 received sequences. The two corresponding
captures contained sounding exchanges addressed to
both beamformers. The decoded feedback matches with
both an announcement and an intervening HE NDP
totaled nine for manet05 and 161 for manet06.

The success persisted through the runtime TX status
toggle in this association. Startup conditions differed
from the earlier clear-TxBF runs. Manet06 had rebooted,
the loader detached the boot mesh interfaces first,
and the module started with forced status disabled.
The run does not isolate which startup condition
changed the result. Both Ravens returned to their boot
drivers and independently reachable management paths.

### HT advertisement comparison with the branch modules

The MT7915 series applied to the pinned mt76 source,
and the narrow-channel mac80211 and cfg80211 changes
built against the 6.6.138 Raven kernel. The bench
loaded the resulting mac80211 module on both Ravens.
It retained the boot cfg80211 module because manet06's
independent onboard management uses it. The tested
MT7915 module was rebuilt from the branch with one lab
compatibility change. It also set the older combined
5/10 MHz flag so the boot cfg80211 would permit
a 5 MHz channel. It contained no beamforming lab
controls or forced transmit-status instrumentation.

All three tests used automatic HE rates, the protected
2447 MHz, 5 MHz mesh and the integrated calibration
sequence. The module option varied across fresh
associations. The beacon captures confirmed that HT
Capabilities appeared in both endpoints' beacons with
STBC on, in neither endpoint's beacons with STBC off,
and only in manet06's beacons in the asymmetric run.

| HT STBC advertisement | Sender | UDP datagrams delivered | Peer HE frames with TxBF set | B210 non-NDP HE headers with TxBF set |
| --- | --- | ---: | ---: | ---: |
| Both Ravens | manet06 | 240/240 | 0/21 | 0/64 |
| Both Ravens | manet05 | 240/240 | 0/136 | 0/265 |
| Neither Raven | manet06 | 240/240 | 240/240 | 279/279 |
| Neither Raven | manet05 | 239/240 | 240/240 | 314/314 |
| Manet06 only | manet06 | 117/120 | 0/120 | 0/167 |
| Manet06 only | manet05 | 120/120 | 0/31 | 0/71 |

The peer HE column counts distinct protected sequences
with a known HE TxBF indication. Peer monitor receipt
can differ from IP delivery. B210 counts include
retry attempts. With STBC disabled, the FCS-validated
Block Ack bitmaps from the first burst in each
direction covered every one of the 120 beamformed
sequences at the peer. Both captures contained
sounding reports paired with their announcements
and with intervening HE NDPs.

A single HT advertiser coincided with a clear TxBF
bit in both directions. This comparison supports
separate HT STBC and HE beamforming configurations
on the current firmware. It does not identify the
firmware decision that suppresses beamforming with
an HT advertisement. The exact branch cfg80211
module was built, while these RF tests used the
shipped cfg80211 and the compatibility bit. Both
Ravens returned to their boot drivers and separate
management paths after the tests.

### Loading the full branch stack on both Ravens

Wired management stayed available on manet05.
Manet06 reconnected its onboard management after
each cfg80211 swap, before starting the 5 MHz test.
The loader quiesced the BATMAN hard interfaces and
wireless services before removing the wireless module
stack. The new cfg80211 module required the matching
kernel rfkill module. The boot cfg80211 did not use
that dependency. Both Ravens loaded hash-verified
branch cfg80211, mac80211 and MT7915 modules in the
first two runs. There was no compatibility change
in either exact run.

All four runs kept `mesh_qr_stbc=0`, opted in to
HE SU beamforming, and delivered all seven warm-up
pings each way before the UDP bursts. The first two
runs reversed the order in which the wireless stacks
were loaded. The final two used the same MT7915 build
with the combined 5/10 MHz flag added, first with the
branch cfg80211 and then with the boot cfg80211. All
four went through the same full wireless-stack reload.

| Configuration | Delivered from manet06 / manet05 | Peer HE frames with TxBF set | B210 data headers with TxBF set |
| --- | ---: | ---: | ---: |
| Exact branch, manet05 loaded first | 117/120 and 119/120 | 0/240 | 0/294 |
| Exact branch, manet06 loaded first | 120/120 and 120/120 | 0/240 | 0/323 |
| Branch cfg80211, combined-width bit | 120/120 and 120/120 | 0/240 | 0/295 |
| Boot cfg80211, combined-width bit | 120/120 and 118/120 | 0/235 | 0/303 |

The B210 captured 29 feedback reports paired with
announcements and HE NDPs in the first exact run.
Its FCS-validated Block Ack bitmaps covered 107
captured sequences from manet06 and 120 from manet05.
Both hardware station records still showed the HE
beamforming flag with PFMU index 0. The first run
therefore verifies protected HE delivery, feedback and
ACKs on the full stack, with TxBF clear during data.

The result persisted with both cfg80211 versions and
either setting of the combined-width bit. Earlier
successful runs kept the boot cfg80211 resident during
the radio-module swap. This narrows the difference to
another part of the reload or initialization sequence.
A controlled comparison can keep branch cfg80211
resident while loading MT7915 again.

The final restore brought back the boot drivers and
both independent management links. The BATMAN hard
interfaces also needed reactivation after the explicit
shutdown used for the module swap. The Ravens peered
again on their regular mesh and passed pings between
the management bridge addresses.

### Comparing full initialization and a radio-only reload

Both Ravens used the exact branch cfg80211, mac80211
and MT7915 binaries with HT STBC disabled. The second
arm removed the test interfaces and reloaded mac80211
and MT7915 while leaving cfg80211 resident. Its kernel
text address remained the same on each Raven.
Manet06's onboard management stayed connected through
the radio-only reload. Both arms established fresh
protected peering.

| Initialization | Sender | Delivered UDP datagrams | Peer HE data with TxBF set | B210 data headers with TxBF set |
| --- | --- | ---: | ---: | ---: |
| Full branch stack | manet06 | 120/120 | 114/114 | 167/167 |
| Full branch stack | manet05 | 120/120 | 0/120 | 0/146 |
| Radio-only reload | manet06 | 120/120 | 0/120 | 0/173 |
| Radio-only reload | manet05 | 120/120 | 0/116 | 0/156 |

During the full-stack arm, the B210 Block Ack
bitmaps covered all 114 beamformed sequences that
manet05 received. A further three received sequences
without an HE indication also appeared in those
bitmaps. In the radio-only arm the B210 recovered
Block Acks covering all 120 received sequences in
each direction. The hardware tables in both arms
reported the HE beamforming flag set and profile
index 0.

The B210 matched sounding announcements, CRC-valid
HE NDP headers and FCS-valid compressed feedback.
The NDP NSTS field was 1 in every matched exchange,
and the decoded NDPA Nc, feedback type and grouping,
and codebook fields were identical across this test.
In the positive arm, manet06 received 153 matched
two-row, two-column reports and manet05 received
eight two-row, one-column reports. After the radio-only
reload, manet06 received eleven and manet05 received
six matched reports, all with one column.

Manet05's monitor reported an RX1 measurement from
-62 to -47 dBm on every beamformed HE data sequence
from manet06 in the full-stack arm, with a median
of -49 dBm. Manet06's monitor reported unavailable
RX1 throughout that arm. Both monitors showed
unavailable RX1 on every captured HE data sequence
after the radio-only reload. These observations link
the state change to receive-chain availability and
the feedback matrix dimensions even though the NDP
stream field and the advertised sounding request
were the same. Earlier two-column captures with TxBF
clear show that matrix dimensions alone do not
establish whether the transmitter applied steering.

Both Ravens returned to their boot drivers. The
ordinary links re-peered after reactivating the
BATMAN hard interfaces and refreshing the two
bridge-IP neighbor entries. Pings passed in both
directions, and both independent management paths
remained reachable.

### Requesting both receive paths after native calibration

A branch build with a lab-only debugfs control kept the
one-path native calibration and its regular channel setup.
After the protected peers exchanged data, the control issued
the stock 20 MHz `SET_RX_PATH` command at 2447 MHz with
receive mask 3 on each Raven. It left the host mesh chandef
at 5 MHz. The following arm replayed the 5220 MHz and
5240 MHz bypass switches on each dedicated companion
monitor to refresh the shared transmit clock. It skipped
the native 2447 MHz calibration on that replay. All four
requests returned success and both peers still reported
authorized immediately after each operation.

| Phase | Sender | Delivered UDP datagrams | Peer HE data with TxBF set | Over-the-air HE data headers |
| --- | --- | ---: | ---: | --- |
| Initial calibration | manet06 | 117/120 | 0/115 | 0/182 with TxBF at 5 MS/s |
| Initial calibration | manet05 | 120/120 | 120/120 | 162/162 with TxBF at 5 MS/s |
| After `SET_RX_PATH` | manet06 | 0/120 | None decoded | None decoded at 5 or 2.5 MS/s |
| After `SET_RX_PATH` | manet05 | 0/120 | None decoded | 4/4 with TxBF at 2.5 MS/s |
| After companion refresh | manet06 | 30/120 | 0/30 | 0/168 with TxBF at 5 MS/s |
| After companion refresh | manet05 | 37/120 | 37/37 | 168/168 with TxBF at 5 MS/s |

B210 counts include retries. The baseline B210 Block Ack
bitmaps covered all 120 beamformed sequences that manet06
received from manet05. The same capture contained sounding
reports with matched announcements and intervening HE NDPs.
This provides the reverse-direction observation compared
with the earlier positive manet06-to-manet05 branch run.

Before the RX-path command, manet05 reported unavailable
RX1 for every captured HE data sequence from manet06.
Manet06 reported a measurable RX1 on the beamformed
data it received. After the companion refresh, both
Ravens reported measurable RX1 on every received HE data
sequence in the two bursts. The RX-path command therefore
recovered the second-chain indication after the companion
refresh, with substantial delivery loss and no TxBF from
manet06. The procedure is unsuitable for a production
change in its current form. A separate issue remains in
the receiver or station state after changing the path mask
and restoring the HE transmit clock.

Both Ravens returned to their boot drivers and separate
management connections. Their regular mesh passed pings
in both directions after restoration.

### Restoring the receive mask during initial channel setup

After the late RX-path change in the preceding test, a
second run tried removing and reopening the mesh peering
without changing the channel or interface indices. Packet
delivery initially recovered to 35/120 from manet06 and
44/120 from manet05 after the companion clock refresh.
Both Ravens then reported a peer disconnection. The
receivers decoded SAE Commit and Confirm frames and
mesh Peering Close frames. The originating monitors
recorded transmission attempts for Peering Open frames,
but the opposite monitors decoded no Peering Open.
Only one side reported authorized when the retry ended.
No protected UDP datagrams arrived in either direction
after peer removal.

The branch moves the RX-path request into initial
channel setup. The native 2447 MHz channel switch still
uses one receive path, matching the stock firmware's
5 MHz calibration table. The ensuing 20 MHz
`SET_RX_PATH` request sets the configured receive mask.
The driver then sends the final 5240 MHz companion
switch to restore the shared transmit clock and applies
the host quarter-rate settings before SAE begins.
The request is scoped to the opt-in 2447 MHz, 5 MHz
HE calibration routine.

The first test of this ordering delivered all 120 protected
datagrams in each direction. The B210 decoded 291 HE SU
data headers at 5 MS/s with TxBF set. Valid Block Ack
bitmaps covered all 120 beamformed sequences received
by each peer.

The production patch was rebuilt without the test logging.
Both Ravens used the matching branch modules, with STBC
off for the 2.4 GHz HE mesh. The first run loaded the full
wireless stack. The second formed a fresh protected mesh
after reloading the radio modules with cfg80211 resident.

| Initialization | Sender | UDP datagrams delivered | Peer beamformed HE data sequences covered by B210 Block Ack | B210 HE data headers with TxBF set |
| --- | --- | ---: | ---: | ---: |
| Full branch stack | manet06 | 117/120 | 116 | 166/166 |
| Full branch stack | manet05 | 118/120 | 120 | 150/150 |
| Radio-only reload | manet06 | 120/120 | 120 | 148/148 |
| Radio-only reload | manet05 | 120/120 | 120 | 160/160 |

The data headers were decoded at 5 MS/s and include retries.
All 476 peer-confirmed beamformed HE sequences were covered
by FCS-validated Block Ack bitmaps. The full-stack run
also had four peer sequences outside the set of confirmed
beamformed HE data. Receive monitors reported a valid
second-chain measurement in both directions. Across the
four capture windows the B210 matched 64 feedback reports
to announcements and intervening CRC-valid HE NDP headers.

The same production modules passed these protected-mesh
controls. The peer monitors provide the HE20 and 5 GHz
frame evidence. The B210 independently decoded 119 valid
HT-SIG headers at 5 MS/s with MCS 0 and STBC set in the
sampled 2.4 GHz HT control.

| Control | Delivered manet06 to manet05 | Delivered manet05 to manet06 | Peer data |
| --- | ---: | ---: | --- |
| 2447 MHz, 5 MHz HT STBC | 120/120 | 120/120 | HT MCS 0 |
| 2447 MHz, 20 MHz HE | 119/120 | 114/120 | Protected HE with both peers authorized |
| 5240 MHz, 5 MHz HE beamforming | 120/120 | 120/120 | Protected HE with TxBF set in both directions |

Both Ravens returned to their boot drivers. Direct
management was reachable over wired Ethernet on manet05
and onboard Wi-Fi on manet06. Their ordinary mesh passed
three pings in each direction after the test.
