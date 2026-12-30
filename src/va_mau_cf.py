# va_mau_cf.py <kit> : gan nx_lay_mau (lay mau CPU) vao luong game cua Cold Fear. Khong co /config/lay_mau/bat.txt thi khong lam gi.
import sys, re
K = sys.argv[1]; p = K + '/exemplos/coldfear/src/d3d/d3d8.cpp'; s = open(p, encoding='utf-8').read()
if 'nx_lay_mau_toi' not in s:
    i = s.index('LOGI("d3d: Swap %u: %.1f fps, longest'); j = [m for m in re.finditer(r'\n(?:static |inline )?[\w:<>&\* ]+\([^;{}]*\)\s*\{\n', s[:i])][-1]
    print('ham:', s[j.start():j.end()].strip()); s = s[:j.end()] + '    { extern "C" void nx_lay_mau_toi(void); nx_lay_mau_toi(); }\n' + s[j.end():]
    s = s.replace('    { extern "C" void nx_lay_mau_toi(void); nx_lay_mau_toi(); }\n', '    nx_lay_mau_toi();\n'); k = s.index('#include'); s = s[:k] + 'extern "C" void nx_lay_mau_toi(void);\n' + s[k:]
    open(p, 'w', encoding='utf-8').write(s)
p = K + '/host-switch/CMakeLists.txt'; s = open(p, encoding='utf-8').read(); a = '  target_sources(${PORT_NAME} PRIVATE /mnt/c/port/tools/mau_ma_switch/nx_sbrk_khoa.c)\n'
if 'nx_lay_mau.c' not in s:
    assert s.count(a) == 1; s = s.replace(a, a + '  target_sources(${PORT_NAME} PRIVATE /mnt/c/port/tools/mau_ma_switch/nx_lay_mau.c)\n'); open(p, 'w', encoding='utf-8').write(s)
print('xong')
