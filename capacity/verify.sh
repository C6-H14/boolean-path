#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
for name in loader pair_check logic_checks serial_test entropy_check graph_checks finite_example ratios_check prefix_check certificate reverse_check bounded_check sparse_graph one_edge bridge; do
 if test -f "$name.py"; then python3 "$name.py"; fi
done
if [[ ${1:-} == full ]]; then
 for x in replay direct_rle; do g++ -std=c++17 -O3 "$x.cpp" -o "$tmp/$x"; done
 g++ -std=c++17 -O3 reverse_sieve.cpp -o "$tmp/rs"
 "$tmp/rs" 1024 4096
 python3 lift.py 4 16 64 256
 "$tmp/replay" < /tmp/lift4.dat
 for x in four eight; do
  if [[ "$x" == four ]]; then n=4; k=21; else n=8; k=23; fi
  python3 compact.py "$n" "$k" 1 "$tmp/$x.dat"
  cmp "$tmp/$x.dat" "examples/$x.dat"
  python3 physical_rle.py "examples/$x.dat" "$tmp/$x.rle"
  cmp "$tmp/$x.rle" "examples/$x.rle"
  "$tmp/replay" <"examples/$x.dat"
  "$tmp/direct_rle" <"examples/$x.rle"
 done
fi
python3 dense_check.py
python3 wide_check.py
python3 odd_check.py
python3 physical_arm.py
python3 trade_check.py
python3 cover.py
python3 recursive_check.py "${1:-}"
python3 flex_check.py "${1:-}"
if [[ ${1:-} == full ]]; then
 g++ -O3 -std=c++17 words.cpp -o "$tmp/words"
 "$tmp/words" >"$tmp/count"
 cmp "$tmp/count" logs/words.txt
 python3 echo_check.py full
 python3 mark_check.py full
 python3 tower_check.py full
 python3 degree_check.py full
fi
echo 'All requested checks passed'
