"""Re-render a 1080p cut of the 'Casa Empordà · Concepto' film (fictional concept house, realestate-3d flagship)
WITHOUT touching that project: its render.py is executed with the output dirs redirected into this repo.
  flock ~/Documents/ai-jobs/claude-team/gpu.lock nice -n 5 blender -b <flagship>/blender/house.blend \
     --python tools/blender/casa_video.py -- video --frames 288-491 --w 1920 --h 1080 --samples 48"""
import os, sys
FLAG = os.path.expanduser('~/Documents/ai-jobs/realestate-3d-20261126/flagship/blender')
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'media-src', 'casa')
src = open(os.path.join(FLAG, 'render.py')).read()
src = src.replace("HERE = os.path.dirname(os.path.abspath(__file__))", f"HERE = {FLAG!r}")
src = src.replace("R = os.path.join(ROOT, 'renders')", f"R = {OUT!r}")
src = src.replace("os.path.join(HERE, 'timings.log')", f"os.path.join({OUT!r}, 'timings.log')")
assert f"R = {OUT!r}" in src
# game guard: match real process names only (-x); `pgrep -f` also matched other shells whose command text mentions cs2
_g = "pgrep -f -i 'cs[2]|ShadowOfMordo[r]|steam_ap[p]' >/dev/null"
assert _g in src
src = src.replace(_g, "pgrep -x -i 'cs2|gamescope|dota2|ShadowOfMordor.*|reaper' >/dev/null")
# run 8: optional frames folder (env CASA_FRAMES) so a 1440p/128 spp re-render never mixes with the 1080p/48 spp frames
_fd = os.environ.get('CASA_FRAMES')
if _fd:
    _o = "os.path.join(R, 'video', 'test' if TEST else 'frames', f'{i:04d}.jpg')"
    assert _o in src
    src = src.replace(_o, f"os.path.join(R, 'video', 'test' if TEST else {_fd!r}, f'{{i:04d}}.jpg')")
exec(compile(src, os.path.join(FLAG, 'render.py'), 'exec'), {'__name__': '__main__', '__file__': os.path.join(FLAG, 'render.py')})
