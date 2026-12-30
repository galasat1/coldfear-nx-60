#!/bin/bash
# ban glslang trong SDK qua cu -> dung 15.1.0 (24/12/2026)
sleep 1; for p in $(pgrep -f 'ninja -C /home/user/cf_lsfg/build'); do kill $p; done; sleep 2
cd ~/cf_lsfg/kit/third_party; rm -rf glslang
git clone -q --depth 1 --branch 15.1.0 https://github.com/KhronosGroup/glslang.git && ls glslang/glslang/Public/ResourceLimits.h glslang/glslang/HLSL | head -3
rm -rf ~/cf_lsfg/build/glslang ~/cf_lsfg/build/CMakeCache.txt
JOBS=3 bash /mnt/c/port/tools/lsfg/ports/coldfear/build_cf_wsl.sh > ~/cf_lsfg/build.log 2>&1
grep -n 'error\|LOI' ~/cf_lsfg/build.log | cut -c1-250 | head; tail -2 ~/cf_lsfg/build.log | cut -c1-200; echo CF_HET
