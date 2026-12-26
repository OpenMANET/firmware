#!/bin/bash
R="$1"; rm -rf "$R"; mkdir -p "$R/etc/config" "$R/etc/init.d" "$R/etc/modules.d" "$R/tmp" "$R/etc/bluetooth" "$R/etc/opkg"
cat > $R/etc/config/wireless <<'X'
config wifi-device 'radio0'
	option type 'mac80211'
	option path 'platform/soc/fe300000.mmcnr/mmc_host/mmc1/mmc1:0001/mmc1:0001:1'
	option band '2g'
	option channel '1'
	option htmode 'HT20'
	option country 'AU'

config wifi-iface 'default_radio0'
	option device 'radio0'
	option network 'lan'
	option mode 'ap'
	option ssid 'PiUser'
	option encryption 'psk2'
	option key 'piuserkey'

config wifi-device 'radio1'
	option type 'morse'
	option path 'platform/soc/fe204000.spi/spi_master/spi0/spi0.0'
	option band 's1g'
	option hwmode '11ah'
	option reconf '0'
	option country 'AU'
	option channel '30'
	option bcf 'bcf_fgh100mhaamd.bin'
	option enable_twt '1'

config wifi-iface 'default_radio1'
	option device 'radio1'
	option network 'ahwlan'
	option mode 'mesh'
	option mesh_id 'usermesh'
	option encryption 'sae'
	option key 'usermeshkey'
X
printf "config system\n\toption hostname 'pi1'\n\toption log_size '64'\n" > $R/etc/config/system
printf "config globals 'globals'\n\toption ula_prefix 'fd01:ed20:ecb4::/48'\n\nconfig interface 'lan'\n\toption proto 'static'\n\nconfig interface 'wan'\n\toption proto 'dhcp'\n\nconfig interface 'ahwlan'\n\toption proto 'static'\n" > $R/etc/config/network
printf "config dnsmasq\n\nconfig dhcp 'lan'\n\toption interface 'lan'\n" > $R/etc/config/dhcp
printf "config gpsd 'core'\n\toption board 'none'\n" > $R/etc/config/gpsd
printf "config camera-onvif-server 'rpicamera'\n\toption interface 'lan'\n\toption service_port '8080'\n" > $R/etc/config/camera-onvif-server
printf "config mesh11sd 'mesh_params'\n\toption mesh_gate_announcements '1'\n" > $R/etc/config/mesh11sd
printf "config core 'main'\n\nconfig wizard 'wizard'\n" > $R/etc/config/luci
printf "config uhttpd 'main'\n\toption redirect_https '0'\n" > $R/etc/config/uhttpd
printf "config ttyd\n\toption enable '1'\n\toption port '7681'\n" > $R/etc/config/ttyd
printf "[General]\nExperimental=false\n\n[Policy]\nAutoEnable=true\n" > $R/etc/bluetooth/main.conf
echo "morse bcf=x" > $R/etc/modules.d/mm6108
for s in tailscale camera-onvif-server mediamtx rpi-camera-services uhttpd; do printf '#!/bin/sh\necho "INITD %s $*" >> %s/mock.log\n' $s $R > $R/etc/init.d/$s; chmod +x $R/etc/init.d/$s; done
echo "src/gz x y" > $R/etc/opkg/customfeeds.conf
cp -r $R/etc/config $R/config.before; cp $R/etc/bluetooth/main.conf $R/main.conf.before
touch $R/sysupgrade.tgz $R/tmp/openmanet-restored-wireless
