"""va_lsfg_cf.py <kit>: ghep lsfg_switch (Vulkan) + FPS cho Status Monitor vao Cold Fear NX 0.1.37. Lam lai tu ban goc ~/hoc."""
import sys, os, shutil
K = sys.argv[1]; G = os.path.expanduser('~/hoc/COLD-FEAR-NX-PORT/kit'); LSW = '/mnt/c/port/tools/lsfg/lsfg_switch'
SX = os.path.expanduser('~/sh3_lsfg/src/sdk')
def sua(path, pairs):
    t = open(f'{G}/{path}', encoding='utf-8').read()
    for old, new in pairs:
        assert t.count(old) == 1, f'{path}: {t.count(old)} lan: {old[:70]!r}'
        t = t.replace(old, new)
    open(f'{K}/{path}', 'w', encoding='utf-8').write(t); print('va', path)
HEAD = r'''
#if defined(CF_LSFG)
// LSFG (lsfg_switch, nhanh Vulkan): sinh khung giua 2 khung that ngay truoc khi present.
// Cau hinh: sdmc:/switch/coldfear/lsfg.ini, khong co thi sdmc:/config/lsfg/lsfg.ini.
#include <lsfg_switch.h>
extern "C" void cf_overlay_beat(uint32_t w, uint32_t h);
namespace {
LswVk* g_lsw = nullptr;
void LswLog(int level, const char* msg) {
    if (level == 0) LOGE("[lsfg] %s", msg);
    else LOGR("[lsfg] %s", msg);
}
bool LswEnabled() {
    static bool read = false;
    if (!read) {
        read = true;
        lsw_set_log(LswLog);
        lsw_set_port_folder("sdmc:/switch/coldfear");
        if (lsw_load_config("sdmc:/switch/coldfear/lsfg.ini") != 0) lsw_load_config(nullptr);
    }
    return lsw_config()->enabled;
}
void LswStats() {
    static auto last = std::chrono::steady_clock::now();
    static LswVkStats prev{};
    const auto now = std::chrono::steady_clock::now();
    const double sec = std::chrono::duration<double>(now - last).count();
    if (sec < 10.0) return;
    LswVkStats s{};
    lsw_vk_stats(&s);
    const uint64_t real = s.calls - prev.calls, gen = s.extra_shown - prev.extra_shown;
    LOGR("[lsfg-dem] %.1f s: khung that %llu (%.1f fps), LSFG hien %llu, bo qua %llu, loi %llu -> hien thi %.1f fps", sec,
         (unsigned long long)real, real / sec, (unsigned long long)gen, (unsigned long long)(s.passthrough - prev.passthrough),
         (unsigned long long)(s.fallback - prev.fallback), (real + gen) / sec);
    prev = s;
    last = now;
}
}  // namespace
#endif
'''
v = open(f'{G}/host-switch/vulkan.cpp', encoding='utf-8').read()
i = v.index('namespace gpu {')
anchor = v[i:i+len('namespace gpu {')]
assert v.count(anchor) == 1
sua('host-switch/vulkan.cpp', [
 (anchor, HEAD + '\n' + anchor),
 ('if ((f.format == VK_FORMAT_B8G8R8A8_UNORM || f.format == VK_FORMAT_R8G8B8A8_UNORM) &&',
  'if (f.format == VK_FORMAT_R8G8B8A8_UNORM &&  // LSFG can RGBA8'),
 ('    ci.minImageCount = std::max(caps.minImageCount, 3u);\n',
  '    ci.minImageCount = std::max(caps.minImageCount, 3u);\n#if defined(CF_LSFG)\n    if (LswEnabled()) ci.minImageCount++;  // khung sinh + khung that\n#endif\n'),
 ('    ci.imageUsage = VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT;\n',
  '    ci.imageUsage = VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT;\n#if defined(CF_LSFG)\n    ci.imageUsage |= caps.supportedUsageFlags & (VK_IMAGE_USAGE_TRANSFER_SRC_BIT | VK_IMAGE_USAGE_TRANSFER_DST_BIT);\n#endif\n'),
 ('    swap_stale_ = false;\n    LOGI("vulkan: swap chain', '''#if defined(CF_LSFG)
    if (LswEnabled() && swap_fmt_ == VK_FORMAT_R8G8B8A8_UNORM) {
        LswVkCreateInfo li{};
        li.instance = instance_;
        li.physical_device = pd_;
        li.device = dev_;
        li.queue = queue_;
        li.queue_family_index = qfam_;
        li.get_instance_proc_addr = vkGetInstanceProcAddr;
        li.swapchain = swap_;
        li.extent = swap_extent_;
        li.swapchain_images = swap_images_.data();
        li.swapchain_image_count = count;
        g_lsw = lsw_vk_create(&li);
    }
    LOGR("[lsfg] swapchain %ux%u, %u anh, format %d -> LSFG %s", swap_extent_.width, swap_extent_.height, count,
         int(swap_fmt_), g_lsw ? "BAT" : LswEnabled() ? "KHONG tao duoc (chay nhu cu)" : "tat trong ini");
#endif
    swap_stale_ = false;
    LOGI("vulkan: swap chain'''),
 ('    if (!swap_) return;\n    vkQueueWaitIdle(queue_);\n',
  '    if (!swap_) return;\n    vkQueueWaitIdle(queue_);\n#if defined(CF_LSFG)\n    if (g_lsw) {\n        lsw_vk_destroy(g_lsw);\n        g_lsw = nullptr;\n    }\n#endif\n'),
 ('        VkResult r = vkQueuePresentKHR(queue_, &pi);\n',
  '#if defined(CF_LSFG)\n        VkResult r = g_lsw ? lsw_vk_present(g_lsw, queue_, &pi, vkQueuePresentKHR) : vkQueuePresentKHR(queue_, &pi);\n        if (g_lsw) LswStats();\n        cf_overlay_beat(t ? t->w : swap_extent_.width, t ? t->h : swap_extent_.height);\n#else\n        VkResult r = vkQueuePresentKHR(queue_, &pi);\n#endif\n'),
 # ImGui 1.92.5: cac truong chuyen vao PipelineInfoMain
 ('    ii.MSAASamples = VK_SAMPLE_COUNT_1_BIT;\n', '    ii.PipelineInfoMain.MSAASamples = VK_SAMPLE_COUNT_1_BIT;\n'),
 ('    ii.PipelineRenderingCreateInfo = {VK_STRUCTURE_TYPE_PIPELINE_RENDERING_CREATE_INFO_KHR};\n', '    ii.PipelineInfoMain.PipelineRenderingCreateInfo = {VK_STRUCTURE_TYPE_PIPELINE_RENDERING_CREATE_INFO_KHR};\n'),
 ('    ii.PipelineRenderingCreateInfo.colorAttachmentCount = 1;\n', '    ii.PipelineInfoMain.PipelineRenderingCreateInfo.colorAttachmentCount = 1;\n'),
 ('    ii.PipelineRenderingCreateInfo.pColorAttachmentFormats = &swap_fmt_;\n', '    ii.PipelineInfoMain.PipelineRenderingCreateInfo.pColorAttachmentFormats = &swap_fmt_;\n'),
 ('    if (!dynamic_) ii.RenderPass = Pass(', '    if (!dynamic_) ii.PipelineInfoMain.RenderPass = Pass('),
])
sua('host-switch/CMakeLists.txt', [
 ('# NVK, linked statically;', f'''# LSFG (Me 21/12/2026)
option(CF_LSFG "LSFG frame generation (lsfg_switch, Vulkan)" ON)
if(CF_LSFG)
  set(LSFG_SWITCH_DEKO3D OFF CACHE BOOL "" FORCE)
  set(LSFG_SWITCH_GL OFF CACHE BOOL "" FORCE)
  set(LSFG_SWITCH_VK_INCLUDE "${{NVK_SDK}}/include" CACHE PATH "" FORCE)
  add_subdirectory("{LSW}" lsfg_switch)
  foreach(_t ${{PORT_NAME}} host_check)
    target_include_directories(${{_t}} PRIVATE "{LSW}/include")
    target_compile_definitions(${{_t}} PRIVATE CF_LSFG=1 LSFG_SWITCH_VULKAN=1 USE_VULKAN=1)
  endforeach()
  target_link_libraries(${{PORT_NAME}} PRIVATE lsfg_switch)
endif()

# NVK, linked statically;'''),
 ('    ${NVK_SDK}/lib/liballoc-af82aa609fb0f811.rlib\n    ${NVK_SDK}/lib/libcore-8c20f6407cb781b6.rlib\n    ${NVK_SDK}/lib/libcompiler_builtins-389209a593b9fef9.rlib\n    ${NVK_SDK}/lib/libpanic_abort-810dcfbec4f99ef7.rlib\n', ''),
 ('    zstd expat z nx stdc++ m pthread\n', '    drm_nouveau zstd expat z nx stdc++ m pthread\n'),
])
# Status Monitor: dung lai switch_saltynx.cpp cua SH3 (da co LSFG-1S)
H = f'{K}/host-switch'
os.makedirs(f'{H}/compat/rex/ui', exist_ok=True)
shutil.copy(f'{SX}/include/rex/ui/switch_saltynx.h', f'{H}/compat/rex/ui/')
open(f'{H}/compat/rex/platform.h', 'w').write('#pragma once\n#define REX_PLATFORM_SWITCH 1\n')
shutil.copy(f'{SX}/src/ui/switch_saltynx.cpp', f'{H}/switch_saltynx.cpp')
open(f'{H}/cf_overlay.cpp', 'w').write(r'''// Me 21/12/2026: FPS "that/hien thi" cho Status Monitor (khoi NX-FPS cua SaltyNX). Thread rieng cap nhat moi giay.
#include <switch.h>

#include <atomic>
#include <cstdint>

#include "rex/ui/switch_saltynx.h"

namespace {
std::atomic<uint64_t> g_frames{0};
std::atomic<uint32_t> g_res{0};
Thread g_thread;
bool g_started = false;

void Loop(void*) {
    uint64_t prev = 0, prev_tick = armGetSystemTick(), start_tick = prev_tick;
    for (;;) {
        svcSleepThread(1'000'000'000);
        const uint64_t n = g_frames.load(std::memory_order_relaxed), now = armGetSystemTick(), f = armGetSystemTickFreq();
        const double sec = double(now - prev_tick) / double(f), all = double(now - start_tick) / double(f);
        const uint32_t r = g_res.load(std::memory_order_relaxed);
        rex::ui::switch_saltynx::Update(double(n - prev) / sec, double(n) / all, r >> 16, r & 0xFFFF, n);
        prev = n;
        prev_tick = now;
    }
}
}  // namespace

extern "C" void cf_overlay_beat(uint32_t w, uint32_t h) {
    g_res.store((w << 16) | (h & 0xFFFF), std::memory_order_relaxed);
    g_frames.fetch_add(1, std::memory_order_relaxed);
    if (!g_started) {
        g_started = true;
        if (R_SUCCEEDED(threadCreate(&g_thread, Loop, nullptr, nullptr, 0x8000, 0x3B, -2))) threadStart(&g_thread);
    }
    rex::ui::switch_saltynx::Beat(w, h);
}
''')
print('XONG')