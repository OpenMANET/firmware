#!/bin/sh
# Which of the three public keys shipped in /etc/apk/keys verifies which index?
# One key at a time; repositories: (a) the 1.10 build's own openmanet feed (local copy), (b) upstream base index (local copy).
# Key files are copied inside the work folder only; their content is never printed.
W=$(cd "$(dirname "$0")/.." && pwd); . "$W/env.sh"; T=$W/apktest; PORT=$(cat "$T/port")
python3 -I -m http.server --bind 127.0.0.1 "$PORT" --directory "$T/www" >"$T/http.log" 2>&1 &
echo $! > "$T/http.pid"; trap 'kill "$(cat "$T/http.pid")" 2>/dev/null' EXIT; sleep 1
K=$I110/rpi4-mm6108-sdio/root/etc/apk/keys
{
for kf in openmanet-packages.pem public-key.pem openwrt-25.12.pem; do
  for repo in packages-repo/25.12/packages/aarch64_cortex-a72/openmanet/packages.adb releases/25.12.7/packages/aarch64_cortex-a72/base/packages.adb; do
    r=$T/root-k; rm -rf "${r:?}"; cp -a "$T/root-nk" "$r"; rm -rf "${r:?}/var/cache/apk" "${r:?}/etc/apk/repositories.d" "${r:?}/etc/apk/cache"
    mkdir -p "$r/etc/apk/repositories.d" "$r/var/cache/apk"; echo "http://127.0.0.1:$PORT/$repo" > "$r/etc/apk/repositories.d/customfeeds.list"
    kd=$T/onekey; rm -rf "${kd:?}"; mkdir -p "$kd"; cp "$K/$kf" "$kd/"
    out=$("$HB/apk" --root "$r" --keys-dir "$kd" --no-interactive --no-cache update 2>&1 | grep -v 'wget: exited' | sed "s|http://127.0.0.1:[0-9]*/||g" | tr '\n' ' ' | cut -c1-200)
    echo "key=$kf index=$repo -> $out"
  done
done
rm -rf "${T:?}/root-k" "${T:?}/onekey"
} > "$W/out/key-tests.txt" 2>&1
echo done
