mkdir -p ~/cf_lsfg/tp; cd ~/cf_lsfg
[ -d kit ] || cp -a ~/hoc/COLD-FEAR-NX-PORT/kit kit
[ -d zydis ] || timeout 200 git clone -q --depth 1 --branch v4.1.1 --recurse-submodules --shallow-submodules https://github.com/zyantific/zydis.git
SDKT=~/sh3_lsfg/src/sdk/thirdparty
mkdir -p kit/third_party; for t in glslang tomlplusplus imgui; do [ -d kit/third_party/$t ] || cp -a $SDKT/$t kit/third_party/$t; done
ls kit/third_party/*/ | head -60; grep -n "define IMGUI_VERSION " kit/third_party/imgui/imgui.h; grep -n "PipelineRenderingCreateInfo\|MinImageCount\|RenderPass;" kit/third_party/imgui/backends/imgui_impl_vulkan.h; ls kit/third_party/glslang/glslang/HLSL | head -3
mkdir -p kit/exemplos/coldfear/assets; cp /mnt/c/port/du_an/sh3_coldfear_lsfg/coldfear/default.xbe kit/exemplos/coldfear/assets/
cat > recomp.cmake.txt <<'E'
cmake_minimum_required(VERSION 3.22)
project(xbe_recomp_tool C CXX)
set(CMAKE_CXX_STANDARD 20)
set(SDK $ENV{HOME}/cf_lsfg/kit/sdk/XboxXBE-Recomp)
set(ZYDIS_BUILD_TOOLS OFF CACHE BOOL "" FORCE)
set(ZYDIS_BUILD_EXAMPLES OFF CACHE BOOL "" FORCE)
set(ZYDIS_BUILD_DOXYGEN OFF CACHE BOOL "" FORCE)
add_subdirectory($ENV{HOME}/cf_lsfg/zydis zydis)
add_subdirectory($ENV{HOME}/cf_lsfg/kit/third_party/tomlplusplus toml)
file(GLOB R ${SDK}/tools/recomp/*.cpp)
add_executable(xbe_recomp ${R})
target_include_directories(xbe_recomp PRIVATE ${SDK}/runtime ${SDK}/tools/recomp)
target_link_libraries(xbe_recomp PRIVATE Zydis tomlplusplus::tomlplusplus)
E
mkdir -p recomp; cp recomp.cmake.txt recomp/CMakeLists.txt
CC=clang-20 CXX=clang++-20 cmake -S recomp -B recomp/build -G Ninja -DCMAKE_BUILD_TYPE=Release > recomp.log 2>&1 && cmake --build recomp/build --target xbe_recomp -j3 >> recomp.log 2>&1 && echo RECOMP_OK || { grep -n "error" recomp.log | head -20; tail -5 recomp.log; }
cd kit/exemplos/coldfear && time $HOME/cf_lsfg/recomp/build/xbe_recomp config/game.toml --xdk $HOME/cf_lsfg/kit/sdk/XboxXBE-Recomp/xdk 2>&1 | tail -15; ls generated/game | wc -l; du -sh generated
echo == LSW; cat /mnt/c/port/tools/lsfg/lsfg_switch/src/vk_backend.cpp; grep -n "Usage\|USAGE\|barrier\|AcquireNext\|features\|Features\|required" -i /mnt/c/port/tools/lsfg/lsfg_switch/third_party/bridge/lsfg_bridge.cpp | head -80