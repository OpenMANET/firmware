# Testing voice priority on BATMAN mesh floods

The experimental mac80211 switch `mesh_batman_up6` defaults to off.
It applies to **every 802.11s interface on the node**, including non-HaLow
radios. Use a dedicated test mesh. Morse presents HaLow channels to
mac80211 in the 5 GHz band, so a band check would be misleading.

## What changes

For classic BATMAN floods, batman-adv sets an explicit 802.1D priority at
the origin and reconstructs it on relay. For untagged IP with DSCP 48
(CS6), the priority is 256 + 6. Stock mac80211 clears this value for
stationless group traffic. The experiment lets the existing classifier
and admission checks handle an Ethernet broadcast on a mesh interface
only when it carries ETH_P_BATMAN, a complete BATADV_BCAST header of
the supported version, and explicit priority 262.

This selects AC_VO and puts TID 6 into the mesh QoS header under normal
mesh admission settings. The group no-ACK policy stays in place.
A bare received TID 6 does not qualify. UP 6 can also come from VLAN
PCP 6, other DSCP values in the same class, or explicit socket priority.
Any such flood, including marked CoT, can qualify. This is a class policy,
not an audio detector. Ordinary unmarked CoT and BATMAN control frames
remain unchanged. Confirm the sender's actual DSCP, since EF 46 maps
to UP 5 through this BATMAN path.

The single interface TXQ stays AC_BE. MM6108 and MM8108 can read TID 6
after dequeue and select the Morse voice queue. A separate Morse queue
ordering fix changes which mac80211 queues the driver services first.
Hold that driver version constant. A previous driver-only override gave
inconsistent delivery and the measured host queue delay was small, so
a dedicated group TXQ needs separate evidence.

## Local checks

After preparing the patched mac80211 6.12.61 backports tree, run

```sh
python3 scripts/tests/test_mesh_batman_up6.py /path/to/backports-6.12.61
```

The host test compiles the patched predicate, queue selection and QoS
header writer with stubs for kernel facilities, the explicit-priority
classifier and AC mapping. It requires a C compiler and Linux UAPI headers.
Also compile the kernel module with mesh enabled. Host checks cannot
establish firmware scheduling, encrypted peer interoperability or speech quality.

## Matched relay trial

1. Use three compatible test nodes with the same build. Keep force flood
   on and verify native mesh forwarding stays off on each BATMAN radio.
   Confirm a physical relay path and record both listeners. If a direct
   copy reaches the far node, report it separately. Check the BATMAN
   originator, relay MAC, TTL and sequence IDs for every accepted stream.
2. Record the current switch value on every transmitter, including relays.
   With a matching build, run as root on each transmitter for arm A or B.
   The change is runtime only. Restore the recorded values after testing.

   ```sh
   p=/sys/module/mac80211/parameters/mesh_batman_up6
   cat "$p"
   # Arm A
   echo 0 > "$p"
   # Arm B, only after completing arm A
   echo 1 > "$p"
   ```

3. Replay identical CS6 speech in alternating ABBA and BAAB order at idle
   and with 250 kbit/s TCP load. Keep automatic rates, transmit power,
   bandwidth, encryption, packetization, FEC, firmware and calibration
   fixed. Repeat with CS0 as a negative control. Add no application retries.
4. Verify TID 0 in A and TID 6 in B on the source and relay with packet
   captures or driver traces. Check group no-ACK, Morse queue counts,
   unchanged broadcast copy count and successful encrypted reception.
   Include unmarked CoT delivery and background throughput.
5. Compare unique packets, burst losses, longest arrival gap and active
   speech concealed after FEC at modeled 100 ms and 150 ms deadlines for
   each listener. Report measured playout separately. Keep the switch
   off unless repeated trials show a quality gain without regressions.
