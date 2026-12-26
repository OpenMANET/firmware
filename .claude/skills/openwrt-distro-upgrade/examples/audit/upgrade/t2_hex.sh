# compares 1.9 "${clientid//:/}" with 1.10 hexdump_2hex for sample client ids (busybox ash)
. "$1"
for clientid in "01:dc:a6:32:01:02:03" "01dca632010203" "ff:00:11" "abc" "zz:11"; do
  old="${clientid//:/}"; new="$(hexdump_2hex "$clientid")"
  if [ -n "$new" ]; then n="-x 0x3d:$new"; else n="(invalid: ignored with a warning)"; fi; echo "clientid=$clientid  1.9: -x 0x3d:$old   1.10: $n"
done
