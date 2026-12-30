"""va_toi_uu_cf.py <kit>: sau va_lsfg_cf.py. Cold Fear - nen bang thong (cap phat rieng cho anh dich) + ZCULL (depth khong TRANSFER_DST),
bo tinh nhip, do GPU tung luot ve, xung cam tay chinh thuc 460. 24/12/2026. Khong doi hinh.
/switch/coldfear/toi_uu.txt (tuy chon, moi dong 1 khoa): nvk=no_zcull,no_compression | rieng=0 | xung=0 | do=1"""
import sys
K = sys.argv[1]
def va(p, cap, dau):
    p = f'{K}/{p}'; s = open(p, encoding='utf-8').read()
    if dau in s: print('da va', p); return
    for a, b in cap:
        assert s.count(a) == 1, (p, s.count(a), a[:80]); s = s.replace(a, b)
    open(p, 'w', encoding='utf-8').write(s); print('OK', p)
va('host-switch/vulkan.cpp', [
 ('// ---- device memory: 64 MB blocks per memory type', r'''// ---- cf_tu: khoa toi uu (Me 24/12/2026)
struct CfTu {
    bool rieng = true, xung = true, do_gpu = false;
    CfTu() {
        FILE* f = std::fopen("sdmc:/switch/coldfear/toi_uu.txt", "r");
        if (!f) return;
        char l[256];
        while (std::fgets(l, sizeof l, f)) {
            l[std::strcspn(l, "\r\n")] = 0;
            if (!std::strncmp(l, "nvk=", 4)) setenv("NVK_DEBUG", l + 4, 1);
            if (!std::strcmp(l, "rieng=0")) rieng = false;
            if (!std::strcmp(l, "xung=0")) xung = false;
            if (!std::strcmp(l, "do=1")) do_gpu = true;
        }
        std::fclose(f);
    }
};
const CfTu& Tu() { static CfTu t; return t; }

// ---- device memory: 64 MB blocks per memory type'''),
 ('    void Free(Alloc& a) {\n', '''    // anh dich (mau, depth): bo nho rieng la dieu kien de NVK bat nen bang thong cua Maxwell
    bool GetDedicated(const VkMemoryRequirements& r, VkImage image, Alloc& out) {
        int type = Type(r.memoryTypeBits, VK_MEMORY_PROPERTY_DEVICE_LOCAL_BIT);
        if (type < 0) return false;
        std::lock_guard lock(m_);
        out = {};
        VkMemoryDedicatedAllocateInfo di{VK_STRUCTURE_TYPE_MEMORY_DEDICATED_ALLOCATE_INFO};
        di.image = image;
        VkMemoryAllocateInfo ai{VK_STRUCTURE_TYPE_MEMORY_ALLOCATE_INFO, &di};
        ai.allocationSize = r.size;
        ai.memoryTypeIndex = uint32_t(type);
        if (vkAllocateMemory(dev_, &ai, nullptr, &out.mem) != VK_SUCCESS) { out = {}; return false; }
        out.size = r.size;
        return true;
    }

    void Free(Alloc& a) {
'''),
 ('    if (!alloc_.Get(r, VK_MEMORY_PROPERTY_DEVICE_LOCAL_BIT, 0, false, im.mem) ||\n', '''    const bool dich = Tu().rieng && (usage & (VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT | VK_IMAGE_USAGE_DEPTH_STENCIL_ATTACHMENT_BIT));
    if (!((dich && alloc_.GetDedicated(r, im.image, im.mem)) || alloc_.Get(r, VK_MEMORY_PROPERTY_DEVICE_LOCAL_BIT, 0, false, im.mem)) ||
'''),
 ('                              (depth ? VK_IMAGE_USAGE_DEPTH_STENCIL_ATTACHMENT_BIT : VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT);\n    if (!CreateImage(t.img,', '''                              (depth ? VK_IMAGE_USAGE_DEPTH_STENCIL_ATTACHMENT_BIT : VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT);
    if (depth) usage &= ~VkImageUsageFlags(VK_IMAGE_USAGE_TRANSFER_DST_BIT);  // dieu kien cua ZCULL trong NVK
    if (!CreateImage(t.img,'''),
 ('''    Transition(t.img, VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL);
    if (depth) {
        VkClearDepthStencilValue one{1, 0};
        VkImageSubresourceRange r{VkImageAspectFlags(VK_IMAGE_ASPECT_DEPTH_BIT | (t.img.stencil ? VK_IMAGE_ASPECT_STENCIL_BIT : 0)), 0, 1, 0, 1};
        vkCmdClearDepthStencilImage(Cb(), t.img.image, VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL, &one, 1, &r);
    } else {
''', '''    if (depth) {
        BeginRender(nullptr, &t.img);
        VkClearAttachment ca{};
        ca.aspectMask = VkImageAspectFlags(VK_IMAGE_ASPECT_DEPTH_BIT | (t.img.stencil ? VK_IMAGE_ASPECT_STENCIL_BIT : 0));
        ca.clearValue.depthStencil = {1, 0};
        VkClearRect cr{{{0, 0}, {t.w, t.h}}, 0, 1};
        vkCmdClearAttachments(Cb(), 1, &ca, 1, &cr);
        EndRender();  // t.img doi cho (move) ngay sau day
    } else {
        Transition(t.img, VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL);
'''),
 # do GPU
 ('        VkSemaphore acquire = VK_NULL_HANDLE;\n    };\n', '        VkSemaphore acquire = VK_NULL_HANDLE;\n        std::vector<uint64_t> moc;  // cf_tu: khoa cua tung doan GPU\n        bool co_moc = false;\n    };\n    VkQueryPool do_pool_ = VK_NULL_HANDLE;\n    float do_ky_ = 1;\n    void Moc(uint64_t khoa);\n    void DocMoc(Frame& f);\n'),
 ('void VulkanBackend::Begin() {\n', r'''constexpr uint32_t kMoc = 512;
// ket thuc doan truoc, bat dau doan "khoa"
void VulkanBackend::Moc(uint64_t khoa) {
    Frame& f = CurrentFrame();
    if (!do_pool_ || !f.co_moc || f.moc.size() >= kMoc) return;
    vkCmdWriteTimestamp(Cb(), VK_PIPELINE_STAGE_BOTTOM_OF_PIPE_BIT, do_pool_, uint32_t(&f - &frames_[0]) * kMoc + uint32_t(f.moc.size()));
    f.moc.push_back(khoa);
}
void VulkanBackend::DocMoc(Frame& f) {
    if (!do_pool_ || f.moc.size() < 2) { f.moc.clear(); f.co_moc = false; return; }
    static uint64_t ts[kMoc];
    static std::map<uint64_t, std::pair<double, uint32_t>> gom;
    static double tong; static uint32_t lan; static auto cu = std::chrono::steady_clock::now();
    const uint32_t n = uint32_t(f.moc.size());
    if (vkGetQueryPoolResults(dev_, do_pool_, uint32_t(&f - &frames_[0]) * kMoc, n, n * 8, ts, 8, VK_QUERY_RESULT_64_BIT) == VK_SUCCESS) {
        tong += double(ts[n - 1] - ts[0]) * do_ky_ * 1e-6; lan++;
        for (uint32_t i = 0; i + 1 < n; i++) { auto& g = gom[f.moc[i]]; g.first += double(ts[i + 1] - ts[i]) * do_ky_ * 1e-6; g.second++; }
    }
    f.moc.clear(); f.co_moc = false;
    const auto nay = std::chrono::steady_clock::now();
    if (std::chrono::duration<double>(nay - cu).count() < 10 || !lan) return;
    cu = nay;
    std::vector<std::pair<uint64_t, std::pair<double, uint32_t>>> o(gom.begin(), gom.end());
    std::sort(o.begin(), o.end(), [](auto& a, auto& b) { return a.second.first > b.second.first; });
    LOGR("[do-gpu] %u luot nop, GPU TB %.2f ms/luot", lan, tong / lan);
    for (size_t i = 0; i < o.size() && i < 14; i++)
        LOGR("[do-gpu]   %s %ux%u: %.2f ms, %.1f lan", (o[i].first >> 40) == 1 ? "mau" : (o[i].first >> 40) == 2 ? "depth" : (o[i].first >> 40) == 3 ? "mau+depth" : (o[i].first >> 40) == 4 ? "CHEP phan hoi" : (o[i].first >> 40) == 5 ? "CHEP" : "ngoai luot",
             uint32_t(o[i].first >> 20 & 0xFFFFF), uint32_t(o[i].first & 0xFFFFF), o[i].second.first / lan, double(o[i].second.second) / lan);
    gom.clear(); tong = 0; lan = 0;
}

void VulkanBackend::Begin() {
'''),
 ('    vkBeginCommandBuffer(Cb(), &bi);\n', '''    vkBeginCommandBuffer(Cb(), &bi);
    if (Tu().do_gpu && !do_pool_) {
        VkQueryPoolCreateInfo qi{VK_STRUCTURE_TYPE_QUERY_POOL_CREATE_INFO};
        qi.queryType = VK_QUERY_TYPE_TIMESTAMP;
        qi.queryCount = kMoc * uint32_t(std::size(frames_));
        if (vkCreateQueryPool(dev_, &qi, nullptr, &do_pool_) != VK_SUCCESS) do_pool_ = VK_NULL_HANDLE;
        VkPhysicalDeviceProperties pp;
        vkGetPhysicalDeviceProperties(pd_, &pp);
        do_ky_ = pp.limits.timestampPeriod;
    }
    if (do_pool_) {
        Frame& f = CurrentFrame();
        vkCmdResetQueryPool(Cb(), do_pool_, uint32_t(&f - &frames_[0]) * kMoc, kMoc);
        f.moc.clear(); f.co_moc = true;
        Moc(0);
    }
'''),
 ('    WaitValue(f.value);\n', '    WaitValue(f.value);\n    DocMoc(f);\n'),
 ('    Frame& f = CurrentFrame();\n    vkEndCommandBuffer(f.cb);\n', '    Frame& f = CurrentFrame();\n    Moc(0);\n    vkEndCommandBuffer(f.cb);\n'),
 ('    rendering_ = true;\n    rend_color_ = color;\n', '    rendering_ = true;\n    { Image* a = color ? color : depth; Moc(uint64_t((color ? 1 : 0) | (depth ? 2 : 0)) << 40 | uint64_t(a->w) << 20 | a->h); }\n    rend_color_ = color;\n'),
 ('        vkCmdEndRenderPass(Cb());\n    rendering_ = false;\n', '        vkCmdEndRenderPass(Cb());\n    Moc(0);\n    rendering_ = false;\n'),
 ('    VkImageAspectFlags aspect = t.depth ? VK_IMAGE_ASPECT_DEPTH_BIT : VK_IMAGE_ASPECT_COLOR_BIT;\n', '    Moc(4ull << 40 | uint64_t(t.w) << 20 | t.h);\n    VkImageAspectFlags aspect = t.depth ? VK_IMAGE_ASPECT_DEPTH_BIT : VK_IMAGE_ASPECT_COLOR_BIT;\n'),
 ('    Transition(t.fb, VK_IMAGE_LAYOUT_SHADER_READ_ONLY_OPTIMAL);\n    return &t.fb;\n', '    Transition(t.fb, VK_IMAGE_LAYOUT_SHADER_READ_ONLY_OPTIMAL);\n    Moc(0);\n    return &t.fb;\n'),
 # log nhip
 ('    prev = s;\n    last = now;\n}\n}  // namespace\n#endif\n', '''    { char b[400]; if (lsw_nhip_bao(b, sizeof b) || b[0]) LOGR("[lsfg-dem]   %s", b); }
    prev = s;
    last = now;
}
}  // namespace
#endif
'''),
 ('    VK_CHECK(vkCreateInstance(&ci, nullptr, &instance_));', '    (void)Tu();  // NVK_DEBUG phai dat truoc khi NVK khoi dong\n    VK_CHECK(vkCreateInstance(&ci, nullptr, &instance_));'),
], 'cf_tu')
va('host-switch/cf_overlay.cpp', [
 ('extern "C" void cf_overlay_beat(', '''// Me 24/12: moc nop anh cho bo tinh nhip; xung cam tay CHINH THUC CPU 1020 / GPU 460 (mac dinh homebrew chi 307), khong phai OC
#include "lsfg_switch.h"
#include <cstdio>
#include <cstring>
extern "C" Result __real_nwindowQueueBuffer(NWindow* nw, s32 slot, const NvMultiFence* fence);
extern "C" Result __wrap_nwindowQueueBuffer(NWindow* nw, s32 slot, const NvMultiFence* fence) {
    const Result r = __real_nwindowQueueBuffer(nw, slot, fence);
    if (R_SUCCEEDED(r)) lsw_nhip_nop(fence);
    return r;
}
static void DatXung() {
    if (FILE* f = std::fopen("sdmc:/switch/coldfear/toi_uu.txt", "r")) {
        char l[128]; bool tat = false;
        while (std::fgets(l, sizeof l, f)) if (!std::strncmp(l, "xung=0", 6)) tat = true;
        std::fclose(f);
        if (tat) return;
    }
    apmSetPerformanceConfiguration(ApmPerformanceMode_Normal, 0x92220008);
}

extern "C" void cf_overlay_beat('''),
 ('        g_started = true;\n', '        g_started = true;\n        DatXung();\n'),
], 'DatXung')
va('host-switch/CMakeLists.txt', [
 ('  target_link_libraries(${PORT_NAME} PRIVATE lsfg_switch)\n', '  target_link_libraries(${PORT_NAME} PRIVATE lsfg_switch)\n  target_link_options(${PORT_NAME} PRIVATE -Wl,--wrap=nwindowQueueBuffer)\n  target_sources(${PORT_NAME} PRIVATE /mnt/c/port/tools/mau_ma_switch/nx_sbrk_khoa.c)\n'),
], 'nwindowQueueBuffer')
