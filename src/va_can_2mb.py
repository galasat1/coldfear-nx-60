# Cold Fear: dat RAM khach dung bien 2 MB (y tuong MPayne2-nx 28/11/2026: -2,9 % thoi gian khung, do ABBA tren may that).
# Cold Fear dung cung bo khung kernel/memory.cpp nhung con ban cu (khoi can 4 KB) nen CPU phai dich dia chi tung trang 4 KB.
# Chi doi CHO DAT bo nho, khong doi tinh toan, khong doi hinh. CHUA chay tren may. Chua duoc Van duyet lap vao game.
# python3 va_can_2mb.py <memory.cpp> [-o file_ra]     (khong -o: chi kiem, khong ghi)
import sys
p = sys.argv[1]; t = open(p, encoding='utf-8').read()
def thay(cu, moi):
    global t
    if t.count(cu) != 1: sys.exit(f'khong khop ({t.count(cu)}): {cu[:70]}')
    t = t.replace(cu, moi)
if 'kNxHuge' in t: sys.exit('da va roi')
thay('static constexpr uint32_t kLowBacking = 64u << 20;\n', 'static constexpr uint32_t kLowBacking = 64u << 20;\nstatic constexpr uint64_t kNxHuge = 2u << 20;  // khoi 2 MB: bot truot bang dich dia chi cua CPU\n')
thay('        void* src = memalign(0x1000, len);\n', '''        const size_t align = (len >= kNxHuge && g % kNxHuge == 0) ? size_t(kNxHuge) : size_t(0x10000);
        void* src = memalign(align, len);
        if (!src) src = memalign(0x1000, len);  // thieu cho thi dat nhu cu
''')
thay('''    void* at = virtmemFindAslr(size, 0x10000);
    if (at) virtmemAddReservation(at, size);
''', '''    uintptr_t dau = uintptr_t(virtmemFindAslr(size + kNxHuge, 0x10000));
    if (dau) dau = (dau + kNxHuge - 1) & ~uintptr_t(kNxHuge - 1);
    void* at = reinterpret_cast<void*>(dau);
    if (at) virtmemAddReservation(at, size);
''')
if '-o' in sys.argv: open(sys.argv[sys.argv.index('-o') + 1], 'w', encoding='utf-8', newline='\n').write(t)
print('OK')
