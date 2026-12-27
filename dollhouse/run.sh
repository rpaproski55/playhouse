cd "$(dirname "$0")"; for x in "$@";do timeout 170 node act.mjs $x >o_$x.txt 2>&1 & done;wait;for x in "$@";do echo "== $x";cut -c1-6000 o_$x.txt|tail -n 45;done
