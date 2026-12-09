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

The evidence points to tracing the band-specific HE transmit path.
Collect a matched transmit-vector and PHY request trace for the same
HE packet at 2447 and 5240 MHz, then use that trace to identify where
the selected waveform clock and nominal transmit duration diverge.
