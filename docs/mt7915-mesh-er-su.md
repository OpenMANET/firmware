# Raven mesh HE Extended Range SU

On an MT7915 Raven, enable the experimental 2.4 GHz HE20 mesh mode by adding
the following to `/etc/modules.conf` on both peers and rebooting.

```text
options mt7915e mesh_er_su=1
```

Use a 2.4 GHz, 20 MHz HE mesh with SAE and keep the existing mesh parameters
consistent across peers. The default is off. Enabled radios advertise ER SU
reception in their mesh beacons. The transmitter selects ER SU only for
pairwise-protected unicast data to a peer whose HE Operation element enables ER
SU reception. It uses 242 tones, one spatial stream and MCS 0. This fixed rate
trades peak throughput for a more robust link. Other traffic uses the existing
rate path. The change applies to the primary MT7915 PHY at 2.4 GHz and 20 MHz.

In the two-Raven bench test at 2447 MHz, enabling only the sender left its
traffic in ordinary HE SU. With both peers enabled, four 900-byte pings passed
in each direction on an authorized and management-frame-protected mesh.
Receiver captures identified ER SU data in both directions. Transmitter-side
captures identified ER SU MAC ACKs addressed to the respective senders with
the bad-FCS flag clear. These short-range tests verified the packet format and
delivery. Measuring range improvement requires a controlled attenuation or
distance sweep.

Separate AP/STA lab tests confirmed the 242-tone, 242-tone DCM and 106-tone
formats, with valid HE-SIG-A decode and peer replies. When both the 106-tone
and DCM descriptor bits were requested, the observed packet used 242 tones
with DCM. The mesh option selects the verified 242-tone format without DCM.

With the option enabled on both radios, the existing 2.4 GHz legacy 5 MHz
mesh and 5 GHz HE 5 MHz mesh each passed four 900-byte pings in both
directions. The 5 GHz test also recorded applied beamforming in the driver
counters and HE SU captures.
