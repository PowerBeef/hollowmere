# SPDX-License-Identifier: MIT
"""Static cartridge checks. Run stackcheck separately for high-water levels."""
from pathlib import Path
import os,re,sys
sys.path.insert(0,os.path.abspath('engine/tools'))
import paths,harness

for name,rom,elf in [('retail',paths.RELEASE_ROM,paths.RELEASE_ELF),('dev',paths.ROM,paths.ELF)]:
    s = harness.symbols(elf)
    cart = Path(rom).stat().st_size
    room = s['__stack_top']-s['__bss_end']
    slow = 0x02037000-s['__sbss_end']
    print(f'{name}: ROM {cart} B; EWRAM reserve {slow} B; available main stack {room} B')
    assert cart<=32*1024*1024 and room>=1280 and slow>=0
    assert s['__ewram_start']>=0x02002000
    assert s['g_colormap']>=0x06000000+138*240
    assert s['g_colormap']+8192<=0x0600a000+10*240
    assert s['g_vf']>=0x0600a000+138*240
    assert s['g_voiceVol']+64<=0x06014000
    assert s['g_covF']+4*240<=0x06018000
    assert (name=='dev') == ('g_debugCmd' in s)
owners = {0:'fx.c',1:'audio.c',2:'audio.c',3:'fx.c'}
seen = set()
for f in Path('engine/src').glob('*.c'):
    for n in re.findall(r'REG_DMA([0-3])(?:CNT(?:_H)?|SAD|DAD)\s*=',f.read_text()):
        assert owners[int(n)]==f.name,(n,f)
        seen.add(int(n))
assert seen == set(owners)
print('Linked VRAM placement and C DMA assignments OK')
