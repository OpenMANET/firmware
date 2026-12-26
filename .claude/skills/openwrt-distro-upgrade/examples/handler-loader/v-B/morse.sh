#!/bin/sh
echo 'Configuring morse device'
cat <<'J'
{"name":"morse","device":[["band",3],["channel",1]],"iface":[["ssid",3]]}
J
