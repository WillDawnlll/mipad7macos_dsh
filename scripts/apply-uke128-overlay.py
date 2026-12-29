#!/usr/bin/env python3
"""Apply the 128 GB uke overlay on top of TongHuaQWQ's latest main checkout."""
from pathlib import Path
import re

p = Path('board.toml'); s = p.read_text()
s = re.sub(r'(?m)^last_lba\s*=\s*0x[0-9a-fA-F]+.*$', 'last_lba = 0x1d497fa             # 128 GB unit: 30,709,755 x 4096 B = 105.85 GiB', s)
s = re.sub(r'(?m)^data_gib\s*=\s*\d+', 'data_gib = 80', s)
p.write_text(s)

p = Path('dts/uke.dts'); s = p.read_text()
for i in (3, 4, 5, 6):
    s = s.replace(f'&cpu{i} {{ unixnu,cluster-type = "M"; }};', f'&cpu{i} {{ unixnu,cluster-type = "P"; }};')
p.write_text(s)

p = Path('drivers/ShengUfs/NativeUfs.cpp'); s = p.read_text()
if 'unsigned waited = 0;' not in s:
    old = '''  const char *reason = "";
  int ok = 0;
  if (!storeMode ()) reason = "off";
  else if (!gStoreGeometry.valid || !gHost.ready) reason = "no root layout";
  else if (gStoreRegionBlocks) reason = "already open";
  else {'''
    new = '''  const char *reason = "";
  int ok = 0;
  unsigned waited = 0;
  if (!storeMode ()) reason = "off";
  else {
    if (storeMode () == 2) {
      while (waited < 500 && (!gStoreGeometry.valid || !gHost.ready)) { IOSleep (10); ++waited; }
    }
    if (!gStoreGeometry.valid || !gHost.ready) reason = "no root layout";
    else if (gStoreRegionBlocks) reason = "already open";
  else {'''
    assert old in s, 'ShengUfs store_open layout changed; update the 128GB overlay'
    s = s.replace(old, new, 1)
    old2 = '''  }
  if (why) *why = reason;
  return ok;
}'''
    new2 = '''  }
  }
  if (why) *why = reason;
  IOLog ("NativeUfs: store open blocks=%llu first=%llx waited=%ums why=%s ok=%d\\n",
      (unsigned long long)blocks, (unsigned long long)(ok && firstLba ? *firstLba : 0), waited * 10, reason, ok);
  return ok;
}'''
    assert old2 in s, 'ShengUfs close layout changed; update the 128GB overlay'
    s = s.replace(old2, new2, 1)
    p.write_text(s)

p = Path('package/LegacyDisplayProbe.cpp'); s = p.read_text()
if '    if (uke_video_probe) uke_video_probe();' in s:
    s = s.replace('    if (uke_video_probe) uke_video_probe();', '    /* uke-video probe disabled for CI builds without the vpu30_2v.mbn firmware. */', 1)
    p.write_text(s)
print('128GB overlay applied on top of upstream latest main')
