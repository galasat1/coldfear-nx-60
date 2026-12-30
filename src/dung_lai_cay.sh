#!/bin/bash
# dung_lai_cay.sh: dung lai ~/cf_lsfg khong can ~/sh3_lsfg (24/12/2026)
set -e
mkdir -p ~/cf_lsfg ~/sh3_lsfg/src/sdk/include/rex/ui ~/sh3_lsfg/src/sdk/src/ui ~/sh3_lsfg/src/sdk/thirdparty
S=~/sh3_lsfg/src/sdk
# bo dem Status Monitor (da co LSFG-1S) lay tu SH Origins
cp ~/sho_nx/proj/nx/switch_saltynx.cpp $S/src/ui/; cp $(find ~/sho_nx/proj/nx/rex -name switch_saltynx.h | head -1) $S/include/rex/ui/
for t in glslang tomlplusplus imgui; do
  [ -d $S/thirdparty/$t ] && continue
  for g in ~/hoc/SILENT-HILL-HD-COLLECTION-NX/sdk/thirdparty/$t ~/hoc/SHH-NX-PORT/sdk/thirdparty/$t ~/shd_lsfg/masseffect-nx/sdk/thirdparty/$t ~/tools/rexglue-0.15.0/thirdparty/$t ~/hoc/rexglue-sdk-0.15/thirdparty/$t; do
    if [ -f $g/CMakeLists.txt ] || [ -f $g/imgui.cpp ]; then cp -a $g $S/thirdparty/$t; echo "$t <- $g"; break; fi
  done
  [ -d $S/thirdparty/$t ] || echo "THIEU $t"
done
mkdir -p /mnt/c/port/du_an/sh3_coldfear_lsfg/coldfear
[ -f /mnt/c/port/du_an/sh3_coldfear_lsfg/coldfear/default.xbe ] || cp /mnt/c/port/du_an/XboxSwitchPortKit/exemplos/coldfear/assets/default.xbe /mnt/c/port/du_an/sh3_coldfear_lsfg/coldfear/
bash /mnt/c/port/tools/lsfg/ports/coldfear/dung_cay.sh 2>&1 | grep -v 'lsw\|LSW' | head -120
cp -a ~/hoc/COLD-FEAR-NX-PORT/kit/host-switch/. ~/cf_lsfg/kit/host-switch/
python3 /mnt/c/port/tools/lsfg/ports/coldfear/va_lsfg_cf.py ~/cf_lsfg/kit
echo CF_CAY_XONG
