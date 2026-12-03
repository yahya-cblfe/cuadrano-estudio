"""Run 6: point the Recorridos 3D film of <scene> (villa|masia) at the new 1440p30 encode + 1080p phone cut + film poster."""
import re, sys
sc = sys.argv[1]; p = 'src/pages/recorridos-3d.html'; s = open(p).read()
ALT = dict(
    villa="[[Render de la villa con piscina (concepto): el camino de entrada entre olivos, al sol de la tarde‖Render de la vil·la amb piscina (concepte): el camí d'entrada entre oliveres, al sol de la tarda]]",
    masia="[[Render de la masía (concepto) desde lo alto al caer la tarde: patio de gravilla con pozo, guirnaldas y porche‖Render de la masia (concepte) des de dalt en caure la tarda: pati de grava amb pou, garlandes i porxo‖Render of the farmhouse (concept) from above at nightfall: gravel courtyard with a well, string lights and porch]]")
pat = re.compile(r'      <img src="\{\{root\}\}assets/walk/' + sc + r'-hero\.webp"[^\n]*\n      <video [^\n]*data-src="\{\{root\}\}assets/walk/' + sc + r'\.mp4"></video>')
new = (f'      <img src="{{{{root}}}}assets/walk/{sc}-film.webp" srcset="{{{{root}}}}assets/walk/{sc}-film-800.webp 800w, {{{{root}}}}assets/walk/{sc}-film.webp 1920w" sizes="100vw" alt="{ALT[sc]}" width="1920" height="1080" loading="lazy" decoding="async">\n'
       f'      <video muted loop playsinline preload="none" aria-hidden="true" data-src="{{{{root}}}}assets/walk/{sc}.mp4" data-src-m="{{{{root}}}}assets/walk/{sc}-m.mp4"></video>')
s, n = pat.subn(lambda m: new, s)
print(sc, 'film block replaced:', n)
s = s.replace("Paseos de cámara renderizados en Blender Cycles a 1080p.", "Paseos de cámara renderizados en Blender Cycles, hasta 1440p y 30 fps.")
s = s.replace("Passejos de càmera renderitzats a Blender Cycles a 1080p.", "Passejos de càmera renderitzats a Blender Cycles, fins a 1440p i 30 fps.")
s = s.replace("[[Vídeos de 1080p ligeros, que se cargan solo al llegar a ellos.‖Vídeos de 1080p lleugers, que es carreguen només en arribar-hi.]]",
              "[[Vídeos de hasta 1440p (más ligeros en el móvil) que se cargan solo al llegar a ellos.‖Vídeos de fins a 1440p (més lleugers al mòbil) que es carreguen només en arribar-hi.]]")
open(p, 'w').write(s)
