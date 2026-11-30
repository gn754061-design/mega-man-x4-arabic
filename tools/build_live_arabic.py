# -*- coding: utf-8 -*-
"""
Build 16x16 live Arabic font atlas and encode Arabic dialogue for Mega Man X4 (PS1).
Features:
  1. 100% preservation of original English font (0x40..0x8D):
     - Prevents corruption of menus, Save screen, Options, and HUD.
  2. Crisp, bold pixel-clean Arabic font (Tahoma Bold 11 at step -10px):
     - Proportional horizontal width-clamping for wide glyphs (س ش ص ض ف ق ي ...) so
       adjacent letters never collide or overlap.
     - Fully visible dots above and below the baseline, open loops in (م, ف, ق, و, ه).
     - Capcom-style 4bpp 16-level shading + 1px dark drop-shadow matching original font.
  3. Seamless baseline Kashida connection strictly on rows 10..11:
     - Matches Tahoma Bold 11's native tatweel rows without obscuring lower dots on row 13.
  4. Hardware-accurate PS1 4bpp nibble order:
     - Even x in LOW nibble (bits 0..3), odd x in HIGH nibble (bits 4..7).
  5. Native RTL engine support with right-aligned text starting at X = 104 (X -= 10):
     - Gives 10px advance per glyph so English digits (8-9px wide) never overlap and
       20-character Arabic lines fit comfortably inside the 240px dialogue frame.
  6. Preserved boxLow (0x0800), line break (0x4000), page break (0x2000), end-of-msg (0x8000).
  7. Automatic digit reversal for proper LTR numbers in Arabic text.
"""
import argparse
import os
import re
import json
import struct
import unicodedata
from PIL import Image, ImageDraw, ImageFont
import arabic_reshaper

parser = argparse.ArgumentParser(description='Build Arabic font atlas, dialogue, and RTL SLUS_005.61 for Mega Man X4 (PS1).')
parser.add_argument('--work-dir', default=r'./_work_ar', help='Working directory containing arc/, disc/, out/')
parser.add_argument('--catalog', default=None, help='Path to ar_dialogue_catalog.json (defaults to <work-dir>/out/ar_catalog.json)')
args, _ = parser.parse_known_args()

BASE_DIR = args.work_dir
CAT_PATH = args.catalog or os.path.join(BASE_DIR, 'out', 'ar_catalog.json')
ORIG_ATLAS = os.path.join(BASE_DIR, 'arc', 'LOAD_U', '00010001_orig.bin')
OUT_ATLAS = os.path.join(BASE_DIR, 'arc', 'LOAD_U', '00010001.bin')
ORIG_PL00 = os.path.join(BASE_DIR, 'arc', 'PL00_U', '00000015_orig.bin')
OUT_PL00 = os.path.join(BASE_DIR, 'arc', 'PL00_U', '00000015.bin')
ORIG_PL01 = os.path.join(BASE_DIR, 'arc', 'PL01_U', '00000015_orig.bin')
OUT_PL01 = os.path.join(BASE_DIR, 'arc', 'PL01_U', '00000015.bin')
ORIG_SLUS = os.path.join(BASE_DIR, 'disc', 'extracted', 'SLUS_005.61')
OUT_SLUS = os.path.join(BASE_DIR, 'out', 'SLUS_005.61')

# 1. Load catalog & collect distinct shaped glyphs
cat = json.load(open(CAT_PATH, encoding='utf-8'))
reshaper = arabic_reshaper.ArabicReshaper(
    configuration={'delete_harakat': True, 'support_ligatures': True})

needed_chars = set()
for e in cat['entries']:
    t = e.get('translation', '')
    if t == '{glyph:38}' or not t.strip():
        continue
    for page in t.split('\f'):
        for line in page.split('\n'):
            line = line.strip()
            if not line:
                continue
            for ch in reshaper.reshape(line):
                if ord(ch) > 127 or ch in '،؟':
                    needed_chars.add(ch)

char_list = sorted(list(needed_chars))
print(f'Total distinct Arabic glyphs: {len(char_list)}')

# Safe tile codes outside English range (0x40..0x8D):
# Range 1: 0x8E..0xFE (113 tiles)
# Range 2: 0x39..0x3F (7 tiles)
safe_codes = list(range(0x8E, 0xFF)) + list(range(0x39, 0x40))
assert len(char_list) <= len(safe_codes), f'Too many glyphs: {len(char_list)} > {len(safe_codes)}'

char_to_code = {}
code_to_char = {}
for i, ch in enumerate(char_list):
    code = safe_codes[i]
    char_to_code[ch] = code
    code_to_char[code] = ch

# English digits and punctuation (using original game tiles)
char_to_code['0'] = 0x40
char_to_code['1'] = 0x41
char_to_code['2'] = 0x42
char_to_code['3'] = 0x43
char_to_code['4'] = 0x44
char_to_code['5'] = 0x45
char_to_code['6'] = 0x46
char_to_code['7'] = 0x47
char_to_code['8'] = 0x48
char_to_code['9'] = 0x49
char_to_code['!'] = 0x87
char_to_code['.'] = 0x86
char_to_code[':'] = 0x89
char_to_code['-'] = 0x84
char_to_code['('] = 0x81
char_to_code[')'] = 0x82
char_to_code[' '] = 0x1FF

# Verify no Arabic glyph touches the 0x40..0x8D English range
for ch in char_list:
    c = char_to_code[ch]
    assert not (0x40 <= c <= 0x8D), f'Conflict with English at {hex(c)} for {ch}'

print('Code mapping verified: 0x40..0x8D is 100% reserved for English!')

# 2. Render Font Atlas at 16x16 with crisp, bold, Capcom-style shaded strokes
# Start from fresh original atlas to guarantee untouched English and system art
atlas_bytes = bytearray(open(ORIG_ATLAS, 'rb').read())
font = ImageFont.truetype('C:/Windows/Fonts/tahomabd.ttf', 11)
step_val = 10
y_off = 1

for ch in char_list:
    code = char_to_code[ch]
    tx = code % 16
    ty = code // 16

    name = unicodedata.name(ch, '')
    is_initial = 'INITIAL' in name
    is_medial = 'MEDIAL' in name
    is_final = 'FINAL' in name

    connect_left = is_initial or is_medial
    connect_right = is_final or is_medial

    # Render onto a wide scratch canvas first so wide letters never clip before condensing
    tmp = Image.new('L', (24, 16), 0)
    d = ImageDraw.Draw(tmp)
    bb = d.textbbox((0, 0), ch, font=font)
    d.text((2 - bb[0], y_off), ch, fill=255, font=font)

    # Crop horizontally to active pixels
    xs = [x for x in range(24) if any(tmp.getpixel((x, y)) > 20 for y in range(16))]
    if xs:
        x0, x1 = min(xs), max(xs) + 1
        crop = tmp.crop((x0, 0, x1, 16))
        cw = x1 - x0
    else:
        crop = tmp.crop((0, 0, 1, 16))
        cw = 1

    # Condense only wide glyphs (> step_val) proportionally so they never collide with neighbors
    if cw > step_val:
        crop = crop.resize((step_val, 16), Image.Resampling.LANCZOS)
        cw = step_val

    im = Image.new('L', (16, 16), 0)
    is_alef_iso = ('ALEF' in name and 'ISOLATED' in name and 'LIGATURE' not in name)
    if is_alef_iso:
        # Place isolated Alef closer to left edge so 'ال' has natural spacing
        ox = 2
    else:
        ox = max(0, (step_val - cw) // 2)
    im.paste(crop, (ox, 0))

    # Seamless baseline Kashida on rows 10..11 (exact Tahoma Bold 11 tatweel rows)
    if connect_left or connect_right:
        glyph_x = [x for x in range(step_val) if im.getpixel((x, 10)) > 80 or im.getpixel((x, 11)) > 80]
        min_gx = min(glyph_x) if glyph_x else ox
        max_gx = max(glyph_x) if glyph_x else (ox + cw - 1)

        if connect_left:
            for x in range(0, min_gx + 1):
                im.putpixel((x, 10), 255)
                im.putpixel((x, 11), max(im.getpixel((x, 11)), 220))

        if connect_right:
            for x in range(max_gx, step_val):
                im.putpixel((x, 10), 255)
                im.putpixel((x, 11), max(im.getpixel((x, 11)), 220))

    # Quantize to 4bpp PS1 palette indices (0..15) + 1px dark drop-shadow (index 3)
    pal = [[0] * 16 for _ in range(16)]
    for y in range(16):
        for x in range(16):
            v = im.getpixel((x, y))
            if v >= 160:
                pal[y][x] = 14   # Solid bright white core (0x0E)
            elif v >= 100:
                pal[y][x] = 11   # Smooth highlight edge (0x0B)
            elif v >= 50:
                pal[y][x] = 8    # Soft anti-alias edge (0x08)
            elif v >= 20:
                pal[y][x] = 5    # Subtle outer edge (0x05)
            else:
                pal[y][x] = 0

    out_pal = [row[:] for row in pal]
    for y in range(15):
        for x in range(min(15, step_val)):
            if pal[y][x] >= 11 and out_pal[y + 1][x + 1] == 0:
                out_pal[y + 1][x + 1] = 3  # Capcom-style 1px dark drop-shadow

    # Write to PS1 4bpp atlas using HARDWARE-ACCURATE nibble order:
    # Low nibble  (bits 0..3) = even x (left pixel)
    # High nibble (bits 4..7) = odd x  (right pixel)
    for y in range(16):
        ay = ty * 16 + y
        row_offset = ay * 128
        for x in range(0, 16, 2):
            ax = tx * 16 + x
            n_lo = out_pal[y][x]      # even x
            n_hi = out_pal[y][x + 1]  # odd x
            atlas_bytes[row_offset + (ax // 2)] = ((n_hi & 0x0F) << 4) | (n_lo & 0x0F)

open(OUT_ATLAS, 'wb').write(bytes(atlas_bytes))

# Render full 256x256 atlas preview decoded with hardware-accurate PS1 4bpp nibble order
preview_grid = Image.new('L', (256, 256), 0)
for y in range(256):
    row_offset = y * 128
    for x in range(256):
        b = atlas_bytes[row_offset + (x // 2)]
        v = (b & 0x0F) if (x % 2 == 0) else ((b >> 4) & 0x0F)
        preview_grid.putpixel((x, y), int((v / 15.0) * 255))

preview_grid.save(os.path.join(BASE_DIR, 'out', 'live_atlas_preview.png'))
print('Saved updated LOAD_U/00010001.bin and live_atlas_preview.png (PS1 4bpp nibble order fixed, English font preserved!)')

# 3. Message Encoding Function (Native RTL Order)
def get_original_boxlow(orig_path):
    data = open(orig_path, 'rb').read()
    first_off = struct.unpack('<H', data[:2])[0]
    n_msgs = first_off // 2
    offs = [struct.unpack('<H', data[i*2:i*2+2])[0] for i in range(n_msgs)]
    box_lows = []
    for mi in range(n_msgs):
        start = offs[mi]
        end = offs[mi+1] if mi+1 < n_msgs else len(data)
        bl_list = []
        box_first = True
        for j in range(start, end, 2):
            if j+2 > len(data): break
            w = struct.unpack('<H', data[j:j+2])[0]
            if box_first:
                bl_list.append(bool(w & 0x0800))
                box_first = False
            if w & 0x2000:
                box_first = True
            if w & 0x8000:
                break
        box_lows.append(bl_list)
    return box_lows

x_boxlows = get_original_boxlow(ORIG_PL00)
z_boxlows = get_original_boxlow(ORIG_PL01)

def encode_message_rtl(text, box_low_flags):
    """
    Encode an Arabic message in native RTL order for the RTL-patched engine.
    - Preserves boxLow flag (0x0800).
    - Line break (0x4000) on the last character of each line.
    - Page break (0x2000) on the last character of each page/box.
    - End-of-message (0x8000) on the last character of the message.
    - Reverses embedded digits so they read LTR (e.g. 5567).
    """
    if not text.strip() or text == '{glyph:38}':
        return [0x8038] # preserve original {glyph:38} terminator
    
    pages = text.split('\f')
    codes = []
    
    for pi, page in enumerate(pages):
        is_low = box_low_flags[pi] if pi < len(box_low_flags) else (box_low_flags[0] if box_low_flags else False)
        base_flag = 0x1800 if is_low else 0x1000
        first_box_flag = 0x0800 if is_low else 0x0000
        
        lines = [l.strip() for l in page.split('\n') if l.strip()]
        if not lines:
            continue
        
        for li, line in enumerate(lines):
            # Reverse embedded digits so they read LTR when drawn RTL
            line_proc = re.sub(r'\d+', lambda m: m.group(0)[::-1], line)
            
            # Reshape Arabic characters in natural reading order
            shaped = reshaper.reshape(line_proc)
            
            is_last_line_in_box = (li == len(lines) - 1)
            is_last_box = (pi == len(pages) - 1)
            
            for ci, ch in enumerate(shaped):
                is_first_in_box = (li == 0 and ci == 0)
                is_last_in_line = (ci == len(shaped) - 1)
                
                if ch == ' ':
                    glyph_code = 0x1FF
                elif ch in char_to_code:
                    glyph_code = char_to_code[ch]
                else:
                    glyph_code = 0x1FF
                
                flags = base_flag
                if is_first_in_box and not (flags & 0x1000):
                    flags |= first_box_flag
                
                if is_last_in_line:
                    if is_last_line_in_box:
                        if is_last_box:
                            flags |= 0x8000  # End of message
                        else:
                            flags |= 0x2000  # Page / box break
                    else:
                        flags |= 0x4000      # Line break
                
                codes.append(flags | (glyph_code & 0x07FF))
                
    return codes

def build_member(entries, boxlow_list, orig_size, out_path):
    n = len(entries)
    msg_code_list = []
    for mi, e in enumerate(entries):
        bl = boxlow_list[mi] if mi < len(boxlow_list) else [False]
        codes = encode_message_rtl(e.get('translation', ''), bl)
        msg_code_list.append(codes)
    
    first_offset = n * 2
    cur_off = first_offset
    offsets = []
    for codes in msg_code_list:
        offsets.append(cur_off)
        cur_off += len(codes) * 2
    
    out_buf = bytearray()
    for off in offsets:
        out_buf.extend(struct.pack('<H', off))
    for codes in msg_code_list:
        for c in codes:
            out_buf.extend(struct.pack('<H', c))
    
    total_len = len(out_buf)
    print(f'{os.path.basename(out_path)}: payload {total_len} bytes, budget limit {orig_size}')
    if total_len > orig_size:
        raise ValueError(f'Overflow: {total_len} > {orig_size}')
    
    out_buf.extend(b'\x00' * (orig_size - total_len))
    open(out_path, 'wb').write(bytes(out_buf))
    print(f'Wrote {out_path} ({len(out_buf)} bytes, {orig_size - total_len} bytes slack remaining)')

# Build X (first 55 entries) and Zero (remaining 49 entries)
x_entries = cat['entries'][:55]
z_entries = cat['entries'][55:]

build_member(x_entries, x_boxlows, 22196, OUT_PL00)
build_member(z_entries, z_boxlows, 15004, OUT_PL01)

# Also copy to out/ for apply_patch.py
open(os.path.join(BASE_DIR, 'out', 'new_PL00_U_00000015.bin'), 'wb').write(open(OUT_PL00, 'rb').read())
open(os.path.join(BASE_DIR, 'out', 'new_PL01_U_00000015.bin'), 'wb').write(open(OUT_PL01, 'rb').read())

# 4. Patch SLUS_005.61 for Native RTL Rendering
slus_data = bytearray(open(ORIG_SLUS, 'rb').read())

# 1. 0x012D74: addiu v0, zero, 104 (0x0068)
slus_data[0x012D74:0x012D78] = bytes([0x68, 0x00, 0x02, 0x24])
# 2. 0x0137E8: addiu v0, zero, 104 (0x0068)
slus_data[0x0137E8:0x0137EC] = bytes([0x68, 0x00, 0x02, 0x24])
# 3. 0x013C64: addiu v0, zero, 104 (0x0068)
slus_data[0x013C64:0x013C68] = bytes([0x68, 0x00, 0x02, 0x24])
# 4. 0x013C80: addiu v0, v0, -10 (0xFFF6)
slus_data[0x013C80:0x013C84] = bytes([0xF6, 0xFF, 0x42, 0x24])

open(OUT_SLUS, 'wb').write(bytes(slus_data))
print(f'Wrote RTL-patched executable to {OUT_SLUS}')

print('\nLive Arabic font, RTL-patched executable, and dialogue members built successfully!')
