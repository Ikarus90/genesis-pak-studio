#!/usr/bin/env python3
"""Generates the ORIGINAL bundled sounds (YM2612 + SN76489 VGM files) used as presets.
Everything here is composed for this project (MIT licence) - no Sega material.
Run:  python3 app/tools/makesound.py     (writes app/genesispak/data/sounds/*.vgm)
Music uses FM1-4 + PSG; sound effects use only FM5/FM6 (the menu player reserves those for effects)."""
import os, struct, math, re

OUT = os.path.join(os.path.dirname(__file__), '..', 'genesispak', 'data', 'sounds')
YM_CLK, PSG_CLK, SR = 7670453, 3579545, 44100
NOTE = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}


def midi(n):
    m = re.fullmatch(r'([A-G])([#b]?)(\d)', n); b = NOTE[m[1]] + (1 if m[2] == '#' else -1 if m[2] == 'b' else 0)
    return 12 * (int(m[3]) + 1) + b


def hz(m): return 440.0 * 2 ** ((m - 69) / 12)


# ---------------------------------------------------------------- patches  (op1..op4: mul, tl, ar, d1r, d2r, sl, rr)
PATCH = {
    'lead':  dict(alg=4, fb=4, ops=[(1, 34, 31, 10, 0, 3, 7), (1, 14, 31, 4, 0, 2, 7), (2, 56, 31, 8, 0, 3, 7), (1, 20, 31, 6, 0, 2, 7)]),
    'bass':  dict(alg=4, fb=5, ops=[(1, 30, 31, 12, 0, 5, 8), (1, 8, 31, 8, 0, 3, 8), (1, 127, 31, 0, 0, 0, 15), (1, 127, 31, 0, 0, 0, 15)]),
    'arp':   dict(alg=4, fb=3, ops=[(1, 44, 31, 16, 0, 4, 9), (1, 26, 31, 14, 0, 4, 9), (2, 70, 31, 12, 0, 4, 9), (1, 32, 31, 14, 0, 4, 9)]),
    'bell':  dict(alg=4, fb=2, ops=[(3, 38, 31, 9, 0, 5, 6), (1, 20, 31, 5, 0, 3, 6), (5, 70, 31, 9, 0, 4, 6), (1, 28, 31, 6, 0, 3, 6)]),
    'pluck': dict(alg=5, fb=5, ops=[(1, 24, 31, 18, 0, 6, 10), (1, 12, 31, 20, 0, 5, 10), (2, 22, 31, 20, 0, 5, 10), (1, 16, 31, 22, 0, 5, 10)]),
    'sweep': dict(alg=5, fb=6, ops=[(1, 20, 31, 3, 0, 2, 6), (1, 10, 31, 3, 0, 2, 6), (2, 16, 31, 3, 0, 2, 6), (1, 12, 31, 3, 0, 2, 6)]),
}
PATCH.update({
    # "metalizados": feedback alto, razões inarmônicas (mul 3/5/7) e ataque duro
    'mlead': dict(alg=4, fb=7, ops=[(1, 22, 31, 4, 0, 2, 7), (1, 8, 31, 3, 0, 1, 7), (3, 34, 31, 6, 0, 3, 7), (1, 14, 31, 3, 0, 1, 7)]),
    'mbass': dict(alg=0, fb=7, ops=[(1, 28, 31, 12, 0, 5, 9), (1, 24, 31, 10, 0, 4, 9), (2, 18, 31, 10, 0, 4, 9), (1, 6, 31, 8, 0, 3, 9)]),
    'marp':  dict(alg=5, fb=6, ops=[(1, 30, 31, 16, 0, 5, 9), (1, 22, 31, 15, 0, 5, 9), (3, 26, 31, 15, 0, 5, 9), (5, 30, 31, 15, 0, 5, 9)]),
    'mbell': dict(alg=4, fb=5, ops=[(7, 30, 31, 9, 0, 5, 6), (1, 16, 31, 6, 0, 3, 6), (5, 44, 31, 9, 0, 4, 6), (1, 22, 31, 6, 0, 3, 6)]),
    'clang': dict(alg=4, fb=7, ops=[(7, 18, 31, 14, 0, 8, 7), (1, 6, 31, 11, 0, 6, 7), (5, 24, 31, 15, 0, 9, 7), (3, 12, 31, 12, 0, 7, 7)]),
    'shing': dict(alg=5, fb=7, ops=[(1, 16, 31, 5, 0, 3, 6), (1, 8, 31, 5, 0, 3, 6), (3, 14, 31, 5, 0, 3, 6), (5, 18, 31, 5, 0, 3, 6)]),
})
OPOFF = [0, 8, 4, 12]


class Vgm:
    def __init__(self):
        self.ev = []            # (sample, order, bytes)
        self.n = 0

    def add(self, t, b):
        self.ev.append((int(round(t * SR)), self.n, bytes(b))); self.n += 1

    def ym(self, t, port, reg, val): self.add(t, [0x52 | port, reg, val])
    def psg(self, t, v): self.add(t, [0x50, v])

    # --- FM
    def fm_patch(self, t, ch, name):
        p = PATCH[name]; port, c = (0, ch) if ch < 3 else (1, ch - 3)
        for i, (mul, tl, ar, d1r, d2r, sl, rr) in enumerate(p['ops']):
            o = OPOFF[i] + c
            self.ym(t, port, 0x30 + o, mul); self.ym(t, port, 0x40 + o, tl); self.ym(t, port, 0x50 + o, ar)
            self.ym(t, port, 0x60 + o, d1r); self.ym(t, port, 0x70 + o, d2r); self.ym(t, port, 0x80 + o, (sl << 4) | rr)
            self.ym(t, port, 0x90 + o, 0)
        self.ym(t, port, 0xB0 + c, (p['fb'] << 3) | p['alg']); self.ym(t, port, 0xB4 + c, 0xC0)

    def fm_freq(self, t, ch, f):
        port, c = (0, ch) if ch < 3 else (1, ch - 3)
        for blk in range(8):
            fn = int(f * 144 * 2 ** (20 - blk) / YM_CLK * 2)      # = f*144*2^(21-blk)/clk
            if fn < 2048: break
        self.ym(t, port, 0xA4 + c, (blk << 3) | (fn >> 8)); self.ym(t, port, 0xA0 + c, fn & 255)

    def key(self, t, ch, on):
        self.ym(t, 0, 0x28, (0xF0 if on else 0) | (ch if ch < 3 else ch + 1))

    def fm_note(self, t, dur, ch, m, gate=0.9):
        self.fm_freq(t, ch, hz(m)); self.key(t, ch, True); self.key(t + dur * gate, ch, False)

    def fm_slide(self, t, dur, ch, f0, f1, tail=0.05):
        self.fm_freq(t, ch, f0); self.key(t, ch, True)
        n = max(1, int(dur * 60))
        for i in range(1, n + 1):
            self.fm_freq(t + i / 60, ch, f0 * (f1 / f0) ** (i / n))
        self.key(t + dur + tail, ch, False)

    # --- PSG
    def psg_tone(self, t, ch, f, att):
        n = max(1, min(1023, int(round(PSG_CLK / (32 * f)))))
        self.psg(t, 0x80 | (ch << 5) | (n & 15)); self.psg(t, n >> 4); self.psg(t, 0x90 | (ch << 5) | att)

    def psg_att(self, t, ch, att): self.psg(t, 0x90 | (ch << 5) | att)

    def psg_noise(self, t, att, dur, rate=2, fb=1):
        self.psg(t, 0xE0 | (fb << 2) | rate)
        steps = max(1, int(dur * 120))
        for i in range(steps):
            self.psg_att(t + i * dur / steps, 3, min(15, att + int(i * (15 - att) / steps)))
        self.psg_att(t + dur, 3, 15)

    def setup_fm(self, plan):
        self.ym(0, 0, 0x2B, 0)
        for ch, name in plan.items(): self.fm_patch(0, ch, name)
        for ch in (plan if len(plan) > 2 else range(4)): self.key(0, ch, False)
        for ch in range(4): self.psg_att(0, ch, 15)

    def render(self, total, loop_at=None):
        # spread the initial register burst over a few ticks (the menu player takes <= ~24 writes per tick)
        evs = sorted(self.ev, key=lambda e: (e[0], e[1]))
        out = bytearray(); t = 0; loop_off = None; setup = 0.0
        first_real = None
        for s, _, b in evs:
            pass
        cnt = 0; cur = 0
        for s, _, b in evs:
            if loop_at is not None and loop_off is None and s >= loop_at * SR:
                loop_off = len(out)
            if s < 0: continue
            if s > cur:
                d = s - cur
                while d > 0:
                    k = min(d, 65535); out += b'\x61' + struct.pack('<H', k); d -= k
                cur = s; cnt = 0
            elif s == 0:
                cnt += 1
                if cnt % 20 == 0:                  # setup burst: wait one tick every 20 writes
                    out += b'\x61' + struct.pack('<H', 735); cur += 735; s = cur
            out += b
        tot = int(total * SR)
        if tot > cur:
            d = tot - cur
            while d > 0:
                k = min(d, 65535); out += b'\x61' + struct.pack('<H', k); d -= k
        out += b'\x66'
        hdr = bytearray(0x40)
        hdr[0:4] = b'Vgm '; struct.pack_into('<I', hdr, 8, 0x150); struct.pack_into('<I', hdr, 0x0C, PSG_CLK)
        struct.pack_into('<I', hdr, 0x18, max(tot, cur)); struct.pack_into('<I', hdr, 0x24, 60)
        struct.pack_into('<H', hdr, 0x28, 9); hdr[0x2A] = 16; struct.pack_into('<I', hdr, 0x2C, YM_CLK)
        struct.pack_into('<I', hdr, 0x34, 0x0C)
        if loop_off is not None:
            struct.pack_into('<I', hdr, 0x1C, 0x40 + loop_off - 0x1C); struct.pack_into('<I', hdr, 0x20, max(tot, cur) - int(loop_at * SR))
        data = bytes(hdr) + bytes(out); struct.pack_into('<I', (b := bytearray(data)), 4, len(data) - 4)
        return bytes(b)


# ---------------------------------------------------------------- music
def chord(root, kind):
    r = midi(root); return [r, r + (4 if kind == 'M' else 3), r + 7]


def bar_notes(s):
    out = []
    for tok in s.split():
        n, l = tok.split(':'); out.append((None if n == '-' else midi(n), int(l)))
    return out


def compose(name, bpm, prog, melody, bass_style, drums, title, patches=None, power=False):
    v = Vgm(); step = 60.0 / bpm / 4
    pt = patches or dict(lead='lead', bass='bass', arp='arp', bell='bell')
    v.setup_fm({0: pt['lead'], 1: pt['bass'], 2: pt['arp'], 3: pt['bell']})
    start = 0.15                                           # setup finishes before the loop point
    bars = len(prog)
    for rep in range(2):
        for b in range(bars):
            t0 = start + (rep * bars + b) * 16 * step
            root, kind = prog[b]
            ch = chord(root, kind); r = ch[0]
            # lead (second pass: PSG doubles it one octave up, bell echoes)
            t = t0
            for m, l in bar_notes(melody[b]):
                if m is not None:
                    v.fm_note(t, l * step, 0, m)
                    if rep == 1:
                        v.psg_tone(t, 0, hz(m + 12), 7); v.psg_att(t + l * step * 0.85, 0, 15)
                    else:
                        v.fm_note(t + 2 * step, l * step * 0.9, 3, m + 12, 0.6) if l >= 4 else None
                t += l * step
            # bass
            bm = r - 24 if r - 24 >= 28 else r - 12
            if bass_style == 'eighth':
                for i in range(8):
                    v.fm_note(t0 + i * 2 * step, 2 * step, 1, bm + (12 if i % 4 == 3 else 0) + (7 if i % 4 == 2 else 0), 0.7)
            elif bass_style == 'half':
                for i, off in enumerate((0, 7, 0, 7)):
                    v.fm_note(t0 + i * 4 * step, 4 * step, 1, bm + off, 0.85)
            else:  # 'drive': root, root, octave pattern in 16ths
                pat = [0, 0, 12, 0, 0, 0, 12, 0, 0, 0, 12, 7, 0, 12, 7, 12]
                for i, off in enumerate(pat):
                    v.fm_note(t0 + i * step, step, 1, bm + off, 0.6)
                    if power and off == 0:           # "guitarra": quinta do acorde no PSG junto do baixo
                        v.psg_tone(t0 + i * step, 1, hz(bm + 19), 8); v.psg_att(t0 + i * step + step * 0.7, 1, 15)
            # arpeggio on FM3
            seq = ch + [ch[0] + 12]
            for i in range(16):
                v.fm_note(t0 + i * step, step, 2, seq[(i if i < 8 else 15 - i) % 4] + 12, 0.5)
            # drums on PSG noise
            for i in range(16):
                tt = t0 + i * step
                if drums == 'rock':
                    if i in (4, 12): v.psg_noise(tt, 3, 0.09, rate=1, fb=1)
                    elif i % 2 == 0: v.psg_noise(tt, 9, 0.03, rate=0, fb=1)
                elif drums == 'chill':
                    if i in (4, 12): v.psg_noise(tt, 6, 0.07, rate=2, fb=0)
                    elif i % 4 == 2: v.psg_noise(tt, 10, 0.03, rate=0, fb=1)
                elif drums == 'boss':
                    if i in (0, 6, 8): v.psg_noise(tt, 2, 0.08, rate=2, fb=0)
                    if i in (4, 12): v.psg_noise(tt, 3, 0.09, rate=1, fb=1)
                    if i % 2 == 1: v.psg_noise(tt, 10, 0.02, rate=0, fb=1)
    total = start + 2 * bars * 16 * step
    for ch in range(4): v.key(total - 0.01, ch, False)
    for ch in range(4): v.psg_att(total - 0.01, ch, 15)
    return v.render(total, loop_at=start)


TUNES = {
 'pista_neon': dict(bpm=132, bass='eighth', drums='rock',
   prog=[('C3', 'M'), ('G3', 'M'), ('A3', 'm'), ('F3', 'M'), ('C3', 'M'), ('G3', 'M'), ('F3', 'M'), ('G3', 'M')],
   mel=['E5:2 G5:2 C6:4 B5:2 G5:2 E5:4', 'D5:2 G5:2 B5:4 A5:2 G5:2 D5:4', 'C5:2 E5:2 A5:4 G5:2 E5:2 C5:4', 'A4:2 C5:2 F5:4 E5:2 D5:2 C5:4',
        'E5:4 G5:2 E5:2 C6:4 G5:4', 'B5:4 A5:2 G5:2 D5:8', 'A5:4 G5:2 F5:2 E5:2 D5:2 C5:4', 'D5:2 E5:2 F5:2 G5:2 B5:4 G5:4']),
 'fliperama': dict(bpm=150, bass='drive', drums='rock',
   prog=[('A3', 'm'), ('F3', 'M'), ('C3', 'M'), ('G3', 'M'), ('A3', 'm'), ('F3', 'M'), ('E3', 'M'), ('E3', 'M')],
   mel=['A5:3 A5:1 C6:2 B5:2 A5:4 E5:4', 'F5:3 F5:1 A5:2 G5:2 F5:4 C5:4', 'E5:3 E5:1 G5:2 F5:2 E5:4 C5:4', 'D5:3 D5:1 G5:2 F5:2 D5:4 B4:4',
        'A5:2 C6:2 E6:4 D6:2 C6:2 A5:4', 'A5:2 C6:2 F6:4 E6:2 C6:2 A5:4', 'G#5:4 B5:4 E6:4 B5:4', 'E6:2 D6:2 B5:2 G#5:2 E5:8']),
 'praia': dict(bpm=104, bass='half', drums='chill',
   prog=[('F3', 'M'), ('D3', 'm'), ('Bb2', 'M'), ('C3', 'M'), ('F3', 'M'), ('D3', 'm'), ('Bb2', 'M'), ('C3', 'M')],
   mel=['A5:4 C6:4 A5:4 F5:4', 'D5:4 F5:4 A5:6 F5:2', 'Bb5:4 A5:2 G5:2 F5:4 D5:4', 'E5:4 G5:4 C6:8',
        'C6:4 A5:2 C6:2 D6:4 C6:4', 'A5:4 D6:4 C6:2 A5:2 F5:4', 'G5:4 Bb5:4 A5:4 F5:4', 'G5:4 E5:4 D5:2 E5:2 C5:4']),
 'chefao': dict(bpm=144, bass='drive', drums='boss',
   prog=[('D3', 'm'), ('Bb2', 'M'), ('C3', 'M'), ('A2', 'M'), ('D3', 'm'), ('Bb2', 'M'), ('C3', 'M'), ('A2', 'M')],
   mel=['D5:2 D5:2 F5:2 A5:2 D6:4 A5:4', 'Bb4:2 Bb4:2 D5:2 F5:2 Bb5:4 F5:4', 'C5:2 C5:2 E5:2 G5:2 C6:4 G5:4', 'A4:2 A4:2 C#5:2 E5:2 A5:4 E5:4',
        'D6:6 C6:2 A5:4 F5:4', 'D6:6 C6:2 Bb5:4 F5:4', 'E6:6 D6:2 C6:4 G5:4', 'A5:4 C#6:4 E6:4 A5:4']),
}

METAL = dict(lead='mlead', bass='mbass', arp='marp', bell='mbell')
TUNES.update({
 'aco_forjado': dict(bpm=140, bass='drive', drums='rock', patches=METAL, power=True,
   prog=[('E3', 'm'), ('C3', 'M'), ('D3', 'M'), ('E3', 'm'), ('E3', 'm'), ('G3', 'M'), ('D3', 'M'), ('B2', 'M')],
   mel=['E5:3 E5:1 G5:2 B5:2 E6:4 B5:4', 'C5:3 C5:1 E5:2 G5:2 C6:4 G5:4', 'D5:3 D5:1 F#5:2 A5:2 D6:4 A5:4', 'B5:2 G5:2 E5:4 G5:2 B5:2 E6:4',
        'E6:6 D6:2 B5:4 G5:4', 'D6:6 B5:2 G5:4 D5:4', 'A5:2 F#5:2 D5:2 F#5:2 A5:4 D6:4', 'D#6:4 F#6:4 B5:4 F#5:4']),
 'engrenagens': dict(bpm=124, bass='eighth', drums='rock', patches=METAL, power=False,
   prog=[('A3', 'm'), ('A3', 'm'), ('F3', 'M'), ('E3', 'M'), ('A3', 'm'), ('D3', 'm'), ('F3', 'M'), ('E3', 'M')],
   mel=['A5:2 -:2 A5:2 C6:2 E6:4 -:4', 'A5:2 -:2 A5:2 C6:2 B5:4 G#5:4', 'F5:2 -:2 F5:2 A5:2 C6:4 A5:4', 'E5:2 -:2 G#5:2 B5:2 E6:4 B5:4',
        'C6:4 B5:2 A5:2 E6:8', 'D6:4 C6:2 A5:2 F5:8', 'A5:4 C6:4 F6:4 C6:4', 'B5:4 G#5:4 E5:8']),
 'cromo': dict(bpm=160, bass='drive', drums='boss', patches=METAL, power=True,
   prog=[('C#3', 'm'), ('A2', 'M'), ('E3', 'M'), ('B2', 'M'), ('C#3', 'm'), ('A2', 'M'), ('B2', 'M'), ('G#2', 'M')],
   mel=['C#6:3 C#6:1 E6:2 G#5:2 C#6:4 G#5:4', 'A5:3 A5:1 C#6:2 E6:2 A5:4 E5:4', 'G#5:3 G#5:1 B5:2 E6:2 G#6:4 E6:4', 'F#5:3 F#5:1 B5:2 D#6:2 F#6:4 D#6:4',
        'E6:4 C#6:4 G#5:4 C#6:4', 'C#6:4 A5:4 E6:4 C#6:4', 'D#6:4 F#6:4 B6:4 F#6:4', 'D#6:4 G#5:4 B5:4 D#6:4']),
})


# ---------------------------------------------------------------- effects (FM5/FM6 only)
METAL_SFX = ('clang', 'tink', 'laser', 'forja', 'lamina')


def sfx(kind):
    v = Vgm(); v.ym(0, 0, 0x2B, 0)
    p4, p5 = ('clang', 'shing') if kind in METAL_SFX else ('pluck', 'sweep')
    if kind == 'trovao': p5 = 'mbass'
    v.fm_patch(0, 4, p4); v.fm_patch(0, 5, p5); v.key(0, 4, False); v.key(0, 5, False)
    t = 0.03
    if kind == 'blip':      v.fm_note(t, 0.06, 4, midi('E6'), 0.8); v.fm_note(t + 0.06, 0.07, 4, midi('A6'), 0.8); end = 0.2
    elif kind == 'tick':    v.fm_note(t, 0.05, 4, midi('C7'), 0.6); end = 0.14
    elif kind == 'swoosh':  v.fm_slide(t, 0.16, 5, 500, 1900, 0.05); end = 0.32
    elif kind == 'start':
        for i, n in enumerate(('C5', 'E5', 'G5', 'C6')): v.fm_note(t + i * 0.065, 0.065, 4, midi(n), 0.9)
        v.fm_note(t + 0.26, 0.4, 4, midi('C6'), 1.0); v.fm_note(t + 0.26, 0.4, 5, midi('E6'), 1.0); end = 0.75
    elif kind == 'moeda':   v.fm_note(t, 0.08, 4, midi('B5'), 0.9); v.fm_note(t + 0.08, 0.4, 4, midi('E6'), 1.0); end = 0.6
    elif kind == 'clang':   v.fm_note(t, 0.16, 4, midi('D6'), 0.9); v.fm_note(t + 0.01, 0.12, 5, midi('G#6'), 0.9); end = 0.3
    elif kind == 'tink':    v.fm_note(t, 0.07, 4, midi('G7'), 0.8); end = 0.18
    elif kind == 'laser':   v.fm_slide(t, 0.16, 5, 2600, 420, 0.04); end = 0.28
    elif kind == 'forja':
        v.fm_note(t, 0.18, 4, midi('C4'), 0.9); v.fm_note(t + 0.01, 0.15, 5, midi('F#5'), 0.9)
        v.fm_note(t + 0.15, 0.5, 4, midi('G5'), 1.0); v.fm_note(t + 0.15, 0.5, 5, midi('C#6'), 1.0); end = 0.85
    elif kind == 'lamina':  v.fm_slide(t, 0.22, 5, 700, 3200, 0.03); v.fm_note(t + 0.24, 0.5, 4, midi('E6'), 1.0); end = 0.85
    elif kind == 'trovao':  v.fm_note(t, 0.5, 5, midi('C2'), 1.0); v.fm_note(t + 0.02, 0.2, 4, midi('G#4'), 0.9); v.fm_note(t + 0.22, 0.45, 4, midi('C6'), 1.0); end = 0.85
    elif kind == 'power':   v.fm_slide(t, 0.42, 5, hz(midi('C4')), hz(midi('C6')), 0.05); v.fm_note(t + 0.45, 0.3, 4, midi('G6'), 1.0); end = 0.9
    v.key(end - 0.01, 4, False); v.key(end - 0.01, 5, False)
    return v.render(end)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for k, d in TUNES.items():
        data = compose(k, d['bpm'], d['prog'], d['mel'], d['bass'], d['drums'], k, d.get('patches'), d.get('power', False))
        open(os.path.join(OUT, 'musica_%s.vgm' % k), 'wb').write(data); print('musica_%s.vgm' % k, len(data))
    for k in ('blip', 'tick', 'swoosh', 'start', 'moeda', 'power', 'clang', 'tink', 'laser', 'forja', 'lamina', 'trovao'):
        data = sfx(k); open(os.path.join(OUT, 'sfx_%s.vgm' % k), 'wb').write(data); print('sfx_%s.vgm' % k, len(data))
