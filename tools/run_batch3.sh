#!/bin/bash
# Run L1-P05, L1-P06 and L3-P06 (mesh and time-step studies). Usage (repository root):
#   bash tools/run_batch3.sh esi <tag>          # e.g. tag esi-v2606 (pimpleFoam / laplacianFoam on PATH)
#   bash tools/run_batch3.sh foundation <tag>   # e.g. tag foundation-v13 (foamRun on PATH)
# Each run keeps the written U (or T) fields as fields.tar.gz plus the solver log in cases/<id>/runs/<tag>/<run>/.
set -e
FORK=$1; TAG=$2; ROOT=$(cd "$(dirname "$0")/.." && pwd)
run() {  # id case field ny dt ddt name
  local id=$1 c=$2 f=$3 ny=$4 dt=$5 ddt=$6 name=$7
  local w; w=$(mktemp -d); cp -r "$ROOT/cases/$id/openfoam-$FORK/$c/." "$w"
  sed -i -E "s/\(1 [0-9]+ 1\)/(1 $ny 1)/" "$w/system/blockMeshDict"
  sed -i -E "s/^deltaT +[0-9.e-]+;/deltaT          $dt;/" "$w/system/controlDict"
  sed -i -E "s/default +(Euler|backward);/default         $ddt;/" "$w/system/fvSchemes"
  local t0=$(date +%s); (cd "$w" && ./Allrun > /dev/null); local t1=$(date +%s)
  local last; last=$(cd "$w" && ls -d [0-9]* | sort -g | tail -1)
  if [ "$last" = "0" ]; then echo "FAILED: $id $name (no time written; see $w/log.solver)" >&2; exit 1; fi
  local o="$ROOT/cases/$id/runs/$TAG/$name"; rm -rf "$o"; mkdir -p "$o"
  (cd "$w" && tar czf "$o/fields.tar.gz" $(ls -d [0-9]* | sort -g | sed "s|$|/$f|"))
  gzip -n -c "$w/log.solver" > "$o/log.solver.gz"
  echo "$id $name: ny=$ny dt=$dt $ddt, last time $(cd "$w" && ls -d [0-9]* | sort -g | tail -1), $((t1-t0)) s" | tee -a "$ROOT/cases/run_batch3_$TAG.log"
  rm -rf "$w"
}
for ny in 50 100 200; do run L1-P05 stokes1 U $ny 0.00625 backward ny${ny}_dt0.00625; done
for dt in 0.05 0.025 0.0125; do run L1-P05 stokes1 U 200 $dt backward ny200_dt$dt; done
run L1-P05 stokes1 U 200 0.0125 Euler ny200_dt0.0125_Euler
for ny in 100 200 400; do run L1-P06 stokes2 U $ny 0.003125 backward ny${ny}_dt0.003125; done
for dt in 0.025 0.0125 0.00625; do run L1-P06 stokes2 U 400 $dt backward ny400_dt$dt; done
run L1-P06 stokes2 U 400 0.00625 Euler ny400_dt0.00625_Euler
for ny in 20 40 80; do run L3-P06 slab T $ny 1.25 Euler ny${ny}_dt1.25_Euler; done
for dt in 10 5 2.5; do run L3-P06 slab T 80 $dt Euler ny80_dt${dt}_Euler; done
for dt in 10 5 2.5 1.25; do run L3-P06 slab T 80 $dt backward ny80_dt${dt}_backward; done
