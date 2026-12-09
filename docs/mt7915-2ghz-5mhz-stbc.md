# MT7915 HT STBC on 2.4 GHz 5 MHz mesh

The 2.4 GHz Raven can use HT mixed-format STBC at 5 MHz on a protected
802.11s link. This uses the quarter-rate HT clock and the existing 5 MHz
mesh setup. The experimental module option is off by default.

```text
options mt7915e mesh_qr_stbc=1
```

Enable it on both Raven peers. Keep the existing 2.4 GHz 5 MHz mesh channel,
mesh ID and SAE configuration. The opt-in advertises the HT receive
capability in the narrow mesh. The transmitter uses HT MCS 0 and two
space-time streams for pairwise-protected unicast to a peer that advertises
HT MCS 0 and receive STBC. The original rate path handles legacy peers,
management and group traffic. The option requires at least two transmit
chains. At the quarter-rate clock, HT MCS 0 has a nominal PHY rate of
1.625 Mb/s with the long guard interval. Some station counters report
the unscaled 6.5 Mb/s rate.

## Bench evidence

At 2447 MHz, the two Ravens reached authorized peering. Three 900-byte
legacy control pings in each direction passed. With the lab transmitter
alternating plain HT and HT STBC, all six 900-byte pings passed. The B210
decoded three quarter-rate HT-SIG headers with STBC clear and two with
STBC set, all at MCS 0 with valid HT-SIG CRCs. Five corresponding MAC ACKs
addressed to the sender appeared in the monitor capture with the bad-FCS
flag clear.

With only manet06 opted in, both peers stayed authorized and six 900-byte
pings passed without monitor interfaces. The monitor pass showed legacy
data in both directions. Only manet06 advertised HT receive STBC.

With both peers opted in, both captured peer transmitters used HT MCS 0.
Each peer captured six protected data frames from the other Raven and six
MAC ACKs addressed back to itself, with the bad-FCS flags clear. All six
900-byte pings also passed in a separate pass without monitor interfaces.
The independent B210 decoded quarter-rate HT-SIG with STBC set in all six
capture windows during that pass. The lab override was cleared throughout
both opt-in tests.

At 2447 MHz and 20 MHz, the same opted-in modules passed five 900-byte
pings in each direction. Both monitors recorded ordinary HE SU.

A separate 5240 MHz 5 MHz HE run reproduced explicit beamforming on
the older branch. After rejoining the mesh, five 900-byte pings in
each direction passed and one receiving monitor captured ten data frames
marked beamformed. An earlier run on the aged association captured
beamformed frames but lost the test pings. The 2.4 GHz HT test does
not depend on the separate 5 GHz feature.

The 2.4 GHz quarter-rate HE transmit clock remains unresolved. Explicit
HE beamforming at 2.4 GHz and 5 MHz remains unverified. HT STBC uses a
separate data format that has been verified at the intended clock.
