# va_cpu_cf.py <kit> : bot CPU luong game Cold Fear, KHONG doi hinh, khong doi du lieu gui di (do 25/12: SendState 10 %, x86_icall 1,7 %). Bak .bak-20261225w
import sys, os, shutil
K = sys.argv[1] + '/'
def va(p, ds):
    b = K + p + '.bak-20261225w'
    if not os.path.exists(b): shutil.copy(K + p, b)
    s = open(b, encoding='utf-8').read()
    for a, c in ds: assert s.count(a) == 1, (p, s.count(a), a[:70]); s = s.replace(a, c)
    open(K + p, 'w', encoding='utf-8').write(s); print('OK', p)
va('exemplos/coldfear/src/d3d/render_thread.cpp', [
 ('using Clock = std::chrono::steady_clock;\n', '''#if defined(__aarch64__)
// Me 25/12/2026: ca khoi 256 byte giong nhau (phan lon trang thai khong doi giua 2 lenh ve) -> 1 lan chuyen NEON sang thanh ghi thay vi 4
inline bool SameBlock(const uint8_t* a, const uint8_t* b) {
    uint8x16_t d0 = vdupq_n_u8(0), d1 = d0, d2 = d0, d3 = d0;
    for (size_t i = 0; i < 256; i += 64) {
        d0 = vorrq_u8(d0, veorq_u8(vld1q_u8(a + i), vld1q_u8(b + i)));
        d1 = vorrq_u8(d1, veorq_u8(vld1q_u8(a + i + 16), vld1q_u8(b + i + 16)));
        d2 = vorrq_u8(d2, veorq_u8(vld1q_u8(a + i + 32), vld1q_u8(b + i + 32)));
        d3 = vorrq_u8(d3, veorq_u8(vld1q_u8(a + i + 48), vld1q_u8(b + i + 48)));
    }
    const uint64x2_t d = vreinterpretq_u64_u8(vorrq_u8(vorrq_u8(d0, d1), vorrq_u8(d2, d3)));
    return vgetq_lane_u64(vreinterpretq_u64_u32(vpmaxq_u32(vreinterpretq_u32_u64(d), vreinterpretq_u32_u64(d))), 0) == 0;
}
#endif

using Clock = std::chrono::steady_clock;
'''),
 ('        for (; off + kPiece <= end; off += kPiece) {\n', '''#if defined(__aarch64__)
        for (; off + 256 <= end; off += 256) {
            if (__builtin_expect(SameBlock(sent + off, now + off), 1)) continue;
            for (size_t q = off; q < off + 256; q += kPiece)
                if (!SamePiece(sent + q, now + q)) Delta(sent + q, now + q, kPiece);
        }
#endif
        for (; off + kPiece <= end; off += kPiece) {
''')])
va('sdk/XboxXBE-Recomp/runtime/cpu/dispatch.cpp', [
 ('std::vector<bool> g_continuation;\n', 'std::vector<bool> g_continuation;\nX86Func** g_nhanh = nullptr;  // Me 25/12/2026: nhu g_table nhung diem tiep tuc = null -> x86_icall chi con 1 lan tra\nuint32_t g_nhanh_n = 0;\n'),
 ('    LOGI("dispatch: %zu functions over %08X..%08X", n, g_lo, g_hi);\n', '''    g_nhanh = new X86Func*[g_hi - g_lo];
    for (uint32_t i = 0; i < g_hi - g_lo; i++) g_nhanh[i] = g_continuation[i] ? nullptr : g_table[i];
    g_nhanh_n = g_hi - g_lo;
    LOGI("dispatch: %zu functions over %08X..%08X", n, g_lo, g_hi);
'''),
 ('    ctx.last_icall = target;\n', '''    ctx.last_icall = target;
    if (const uint32_t i = target - g_lo; __builtin_expect(i < g_nhanh_n, 1)) {
        if (X86Func* f = g_nhanh[i]; __builtin_expect(f != nullptr, 1)) return f(ctx, base);
    }
''')])
