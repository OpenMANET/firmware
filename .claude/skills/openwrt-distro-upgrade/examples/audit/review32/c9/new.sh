#!/bin/sh
# HaLow Link 2 board defaults: BCF and LEDs

. /lib/functions.sh

set_halowlink2_defaults() {
	local config="$1"
	local type

	config_get type "$config" type
	[ "morse" = "$type" ] || return 0

	# Keep the BCF of a Wi-Fi config a sysupgrade restored; set it if missing.
	if [ -f /tmp/openmanet-restored-wireless ] &&
		uci -q get wireless."${config}".bcf >/dev/null; then
		return 0
	fi
	uci -q set wireless."${config}".bcf='bcf_mm_hl2_ext.bin'
}

board=$(board_name)
[ "$board" = "morse,halowlink2" ] || exit 0

config_load wireless
config_foreach set_halowlink2_defaults wifi-device

# Set WiFi SSID and password for all radios, unless a sysupgrade restored
# the Wi-Fi config.
[ -f /tmp/openmanet-restored-wireless ] ||
for radio in radio0 radio1; do
	type="$(uci -q get wireless."$radio".type)" || continue
	# OpenWrt 25.12 puts disabled=1 on the default wifi-iface, not on the
	# wifi-device.
	uci -q set wireless."$radio".disabled='0'
	uci -q set wireless.default_"$radio".disabled='0'
	uci -q set wireless.default_"$radio".ssid='openmanet'
	uci -q set wireless.default_"$radio".key='openmanet'
	# Morse's 95-morse-wireless-defaults sets psk2 here, as on 1.9 (the
	# firmware's board patch 0021 makes it handle the 25.12 template). Set
	# it here too, so the result does not depend on that script. A HaLow
	# interface keeps its own (SAE) setting.
	[ "$type" = "mac80211" ] &&
		uci -q set wireless.default_"$radio".encryption='psk2'
done

uci commit wireless

# Configure RGB LED colors to match stock MorseMicro firmware
# led0 = WiFi (green), led1 = Status (green heartbeat), led2 = HaLow (light purple)
uci batch <<'EOF'
set system.led_wifi=led
set system.led_wifi.sysfs='rgb:led0'
set system.led_wifi.trigger='netdev'
set system.led_wifi.dev='phy1-ap0'
set system.led_wifi.mode='tx rx'
set system.led_wifi.color_red='0'
set system.led_wifi.color_green='255'
set system.led_wifi.color_blue='0'
set system.led_status=led
set system.led_status.sysfs='rgb:led1'
set system.led_status.trigger='default-on'
set system.led_status.default='1'
set system.led_status.color_red='0'
set system.led_status.color_green='255'
set system.led_status.color_blue='0'
set system.led_halow=led
set system.led_halow.sysfs='rgb:led2'
set system.led_halow.trigger='netdev'
set system.led_halow.dev='wlh0'
set system.led_halow.mode='link'
set system.led_halow.color_red='255'
set system.led_halow.color_green='0'
set system.led_halow.color_blue='127'
EOF
uci commit system
