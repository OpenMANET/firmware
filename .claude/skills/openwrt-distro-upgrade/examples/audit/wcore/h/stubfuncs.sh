for _n in pidof ip killall logger rmmod modprobe insmod brctl udhcpc sleep ifconfig flock; do
  eval "$_n() { \"\$H/stubs/$_n\" \"\$@\"; }"
done
unset _n
