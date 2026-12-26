# runsh.sh <script> <args...>: source the function layer, then the script with its arguments
. "$H/stubfuncs.sh"
_s=$1; shift
. "$_s"
