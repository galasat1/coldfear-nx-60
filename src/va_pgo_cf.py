# va_pgo_cf.py <kit> : them CF_PGO=generate|use (profile o ~/cf_lsfg/pgo) cho ma sinh + may chu + SDK. Ban GEN tu ghi so dem ra /config/lay_mau/pgo (nx_pgo_ghi).
import sys, os
p = sys.argv[1] + '/host-switch/CMakeLists.txt'; s = open(p, encoding='utf-8').read()
a = 'set_source_files_properties(${HOST}/vk_shader.cpp PROPERTIES COMPILE_DEFINITIONS ENABLE_HLSL)\n'; assert s.count(a) == 1
if 'CF_PGO' not in s:
    s = s.replace(a, a + '''
# PGO (Me 25/12/2026)
set(CF_PGO "" CACHE STRING "generate / use")
set(CF_PGO_DIR "$ENV{HOME}/cf_lsfg/pgo")
if(CF_PGO STREQUAL generate)
  set(_P "-fprofile-generate=${CF_PGO_DIR};-fprofile-prefix-path=${CMAKE_CURRENT_BINARY_DIR};-fno-profile-values;-fprofile-update=single;-fprofile-info-section=gcov_info")
elseif(CF_PGO STREQUAL use)
  set(_P "-fprofile-use=${CF_PGO_DIR};-fprofile-prefix-path=${CMAKE_CURRENT_BINARY_DIR};-fprofile-correction;-fno-profile-values;-fprofile-partial-training;-Wno-missing-profile;-Wno-coverage-mismatch;--param=max-inline-insns-auto=64;--param=inline-unit-growth=12")
endif()
if(CF_PGO)
  set_property(SOURCE ${GEN_SOURCES} ${HOST_SOURCES} APPEND PROPERTY COMPILE_OPTIONS ${_P})
endif()
if(CF_PGO STREQUAL generate)
  target_sources(${PORT_NAME} PRIVATE /mnt/c/port/tools/mau_ma_switch/nx_pgo_ghi.c /mnt/c/port/tools/mau_ma_switch/nx_pgo_tu_bat.c)
  set_source_files_properties(/mnt/c/port/tools/mau_ma_switch/nx_pgo_ghi.c PROPERTIES COMPILE_DEFINITIONS NX_PGO_GIAY=40)
  target_link_libraries(${PORT_NAME} PRIVATE gcov)
endif()
'''); open(p, 'w', encoding='utf-8').write(s)
print('pgo cf ok')
