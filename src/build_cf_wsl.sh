#!/bin/bash
# build_cf_wsl.sh [target] : build coldfear.nro co LSFG. Log ~/cf_lsfg/build.log
cd ~/cf_lsfg/kit; export DEVKITPRO=/opt/devkitpro PATH=/opt/devkitpro/tools/bin:/opt/devkitpro/devkitA64/bin:$PATH
B=~/cf_lsfg/build
cmake -S host-switch -B $B -G Ninja -DPORT_GAME_DIR=$PWD/exemplos/coldfear -DCMAKE_TOOLCHAIN_FILE=$DEVKITPRO/cmake/Switch.cmake \
  -DCMAKE_BUILD_TYPE=Release -DNVK_SDK=$HOME/shd_lsfg/nvk-sdk-shd -DPython3_EXECUTABLE=/usr/bin/python3 || { echo CONFIG_LOI; exit 1; }
ninja -C $B -j${JOBS:-6} -k 20 ${1:-all} && { ls -la $B/*.nro; echo BUILD_XONG; } || echo BUILD_LOI