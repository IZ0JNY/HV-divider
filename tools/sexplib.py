"""Extract symbols from KiCad symbol libraries and compute pin positions."""
import re, os
SYMDIR = "/usr/share/kicad/symbols"

def _block(text, start):
    depth = 0; i = start
    while True:
        c = text[i]
        if c == '(': depth += 1
        elif c == ')':
            depth -= 1
            if depth == 0: return text[start:i+1]
        elif c == '"':
            i += 1
            while text[i] != '"':
                if text[i] == '\\': i += 1
                i += 1
        i += 1

_cache = {}
def get_symbol(lib, name):
    key = (lib, name)
    if key in _cache: return _cache[key]
    f = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "HV_Divider.kicad_sym") if lib == "HV_Divider" else os.path.join(SYMDIR, lib + ".kicad_sym")
    t = open(f).read()
    i = t.find('(symbol "%s"' % name)
    if i < 0: raise KeyError(key)
    s = _block(t, i)
    if '(extends' in s: raise ValueError("extended symbol not supported: %s" % name)
    # rename top-level only
    s = s.replace('(symbol "%s"' % name, '(symbol "%s:%s"' % (lib, name), 1)
    pins = {}
    for m in re.finditer(r'\(pin \w+ \w+ \(at ([-\d.]+) ([-\d.]+) ([-\d.]+)\)(?:.|\n)*?\(number "([^"]*)"', s):
        pins[m.group(4)] = (float(m.group(1)), float(m.group(2)))
    _cache[key] = (s, pins)
    return s, pins
