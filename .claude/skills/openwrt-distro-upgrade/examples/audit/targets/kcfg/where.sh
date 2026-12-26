#!/bin/sh
# usage: where.sh SYMBOL...   prints the Kconfig definition sites in linux-6.6.138 (k66) and linux-6.12.122 (k612)
HERE=$(cd "$(dirname "$0")" && pwd); W=$(dirname "$HERE")
for s in "$@"; do
  a=$(grep -rn --include='Kconfig*' -E "^(menu)?config $s\$" "$W/k66" 2>/dev/null | sed "s#$W/##" | cut -d: -f1,2 | tr '\n' ' ')
  b=$(grep -rn --include='Kconfig*' -E "^(menu)?config $s\$" "$W/k612" 2>/dev/null | sed "s#$W/##" | cut -d: -f1,2 | tr '\n' ' ')
  echo "$s | 6.6: ${a:-NONE} | 6.12: ${b:-NONE}"
done
