# va_goi_thang.py <kit> <coldfear.elf> : ma sinh goi thang __imp__sub_X thay vi qua ham dem yeu (weak, noinline) sub_X. Ham bi may chu ghi de (ky hieu manh 'T') thi giu nguyen.
#   -> generated/game/goi_thang.h, them #include vao cuoi x86_recomp_shared.h (bak .bak-20261225v)
import sys, subprocess, re, os, shutil
K, E = sys.argv[1:3]; G = K + '/exemplos/coldfear/generated/game/'; NM = '/opt/devkitpro/devkitA64/bin/aarch64-none-elf-nm'
o = subprocess.run([NM, E], capture_output=True, text=True, check=True).stdout
yeu, manh = set(), set()
for l in o.splitlines():
    q = l.split()
    if len(q) == 3 and re.fullmatch(r'sub_[0-9A-F]{8}', q[2]): (yeu if q[1] in 'Ww' else manh).add(q[2])
co = set(re.findall(r'X86_EXTERN_FUNC\((sub_[0-9A-F]{8})\);', open(G + 'x86_recomp_shared.h').read()))
print('ham', len(co), 'yeu', len(yeu), 'may chu ghi de', len(manh), sorted(manh)[:200])
assert len(manh) < 400 and len(yeu) > 10000
with open(G + 'goi_thang.h', 'w') as f:
    f.write('#pragma once\n// tu sinh boi va_goi_thang.py: %d ham goi thang, %d ham may chu ghi de giu nguyen\n' % (len(yeu & co), len(manh)))
    f.write('#undef X86_WEAK_FUNC\n#define X86_WEAK_FUNC(name, impl) extern "C" __attribute__((weak, noinline)) void (name)(X86Context& __restrict ctx, uint8_t* base) { impl(ctx, base); }\n')
    for x in sorted(yeu & co): f.write('X86_EXTERN_FUNC(__imp__%s);\n#define %s(c, b) __imp__%s(c, b)\n' % (x, x, x))
h = G + 'x86_recomp_shared.h'; b = h + '.bak-20261225v'
if not os.path.exists(b): shutil.copy(h, b)
s = open(b).read(); open(h, 'w').write(s + '\n#ifndef CF_KHONG_GOI_THANG\n#include "goi_thang.h"\n#endif\n'); print('xong')
