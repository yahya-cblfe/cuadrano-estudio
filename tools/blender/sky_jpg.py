"""Tone-map a CC0 Poly Haven pure-sky HDRI into a 2048x1024 sRGB JPEG for the web walkthroughs' background/environment.
  blender -b --factory-startup -P tools/blender/sky_jpg.py"""
import bpy, numpy as np, os
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
im = bpy.data.images.load(ROOT + '/media-src/hdri/kloofendal_48d_partly_cloudy_puresky.hdr')
w, h = im.size
px = np.array(im.pixels[:], dtype=np.float32).reshape(h, w, 4)[..., :3] * 0.85
x = px / (1.0 + px) * 1.25                      # soft Reinhard, keeps the sun disc from clipping everything
x = np.clip(x, 0, 1) ** (1 / 2.2)
out = bpy.data.images.new('sky', w, h, alpha=False)
out.pixels[:] = np.concatenate([x, np.ones((h, w, 1), np.float32)], axis=2).ravel()
out.scale(2048, 1024)
out.filepath_raw = ROOT + '/media-src/sky-day.png'; out.file_format = 'PNG'; out.save()
print('SKY', w, h)
