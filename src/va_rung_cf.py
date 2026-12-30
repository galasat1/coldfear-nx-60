# Cold Fear: bu ham XInputGetCapabilities (0x300A63) ma XboxSwitchPortKit chua co.
# Game nhan muc 2 motor tu ham nay (0x19A0A6 -> +0x138/+0x13C); thieu thi muc = 0 va game khong bao gio goi rung.
# Dung: python3 va_rung_cf.py <kit>      (chay lai khong sao)
import sys, os, shutil
kit = sys.argv[1]
f = os.path.join(kit, 'exemplos/coldfear/src/game/coldfear.cpp')
s = open(f, encoding='utf-8').read()
if 'XInputGetCapabilities' in s:
    print('da va roi'); sys.exit()
shutil.copy(f, f + '.bak-20261224x')
s += '''
// --- rung: XInputGetCapabilities, not in the kit. The game scales its rumble by the motor levels reported here
#ifndef SYM_XInputGetCapabilities
#define SYM_XInputGetCapabilities 00300A63
#endif
#include "xdk/hle.h"
HLE_STDCALL(XInputGetCapabilities, 2) {
    // XINPUT_CAPABILITIES, packed: SubType (1), Reserved (2), In.Gamepad (18), Out.Rumble (2 + 2)
    uint8_t* c = static_cast<uint8_t*>(static_cast<void*>(::kernel::HostPtr(a[1])));
    for (int i = 0; i < 25; i++) c[i] = 0xFF;
    c[0] = 1;  // XINPUT_DEVSUBTYPE_GC_GAMEPAD
    c[1] = c[2] = 0;
    LOGI("input: XInputGetCapabilities, both motors at full level");
    return 0;
}
'''
open(f, 'w', encoding='utf-8').write(s)
print('va xong')
