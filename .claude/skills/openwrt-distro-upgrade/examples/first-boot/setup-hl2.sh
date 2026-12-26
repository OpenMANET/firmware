#!/bin/bash
R="$1"; rm -rf "$R"; mkdir -p "$R/etc/config" "$R/etc/init.d"
cat > $R/etc/config/wireless <<'X'
config wifi-device 'radio0'
	option type 'mac80211'
	option path '1e140000.pcie/pci0000:00/0000:00:01.0/0000:02:00.0'
	option band '2g'
	option channel '11'
	option htmode 'HT20'
	option country 'DE'
	option disabled '1'

config wifi-iface 'default_radio0'
	option device 'radio0'
	option network 'lan'
	option mode 'ap'
	option ssid 'UserAP'
	option encryption 'psk2'
	option key 'usersecret'

config wifi-device 'radio1'
	option type 'morse'
	option path 'platform/1e130000.mmc/mmc_host/mmc0/mmc0:0001/mmc0:0001:1'
	option band 's1g'
	option hwmode '11ah'
	option reconf '0'
	option country 'EU'
	option channel '2'
	option bcf 'bcf_mm_hl2_ext.bin'
	option enable_twt '1'

config wifi-iface 'default_radio1'
	option device 'radio1'
	option network 'ahwlan'
	option mode 'mesh'
	option mesh_id 'usermesh'
	option ssid 'usermesh'
	option encryption 'sae'
	option key 'usermeshkey'
X
cat > $R/etc/config/system <<'X'
config system
	option hostname 'node7'
	option default_wifi_key 'abcd1234'
	option morse_wifi_version '2'
	option log_size '8192'

config led 'led_wifi'
	option sysfs 'rgb:led0'
	option trigger 'none'
X
cat > $R/etc/config/network <<'X'
config globals 'globals'
	option ula_prefix 'fd99:1:2::/48'

config interface 'lan'
	option proto 'static'
	option ipaddr '10.41.7.1'

config interface 'wan'
	option proto 'dhcp'
X
printf "config core 'main'\n\toption mediaurlbase '/luci-static/bootstrap'\n\toption advancedmodetoggle '0'\n\nconfig internal 'themes'\n\toption openmanetargon '/luci-static/openmanetargon'\n\nconfig wizard 'wizard'\n" > $R/etc/config/luci
printf "config uhttpd 'main'\n\toption redirect_https '0'\n" > $R/etc/config/uhttpd
printf "config mesh11sd 'mesh_params'\n\toption mesh_gate_announcements '0'\n" > $R/etc/config/mesh11sd
printf "config dropbear\n\toption enable '1'\n" > $R/etc/config/dropbear
for s in tailscale camera-onvif-server; do printf '#!/bin/sh\necho "INITD %s $*" >> %s/mock.log\n' $s $R > $R/etc/init.d/$s; chmod +x $R/etc/init.d/$s; done
cp -r $R/etc/config $R/config.before
touch $R/sysupgrade.tgz; mkdir -p $R/etc/opkg; echo "src/gz custom https://example.invalid/feed" > $R/etc/opkg/customfeeds.conf
