# Créditos y licencias · Cuadrano Estudio

Registro de **todos** los recursos gráficos, 3D, tipográficos y de software que sirve esta web (`site/`). Versión para visitantes: `creditos.html`. Revisado el 2026-12-03; no queda ningún recurso de licencia dudosa.

## Logotipo, favicons e imagen para redes

| Archivo | Origen | Licencia |
|---|---|---|
| `assets/brand/*` (logo SVG/PNG, favicons, iconos de la app), `favicon.ico` | Logotipo de Cuadrano (cuadrícula 2×2 crema y cobre, `LOGO-gravatar.jpg`). SVG y PNG pequeños: recreación vectorial con `tools/logo.py`; `apple-touch-icon.png` y `logo-1024.png`: reescalados del original | Propiedad del titular |
| `assets/products/*.webp` | Capturas reales de nuestros productos (AgroIA, ElectricistIA, IA local, Facturas IA local, Cuadrano) con datos de ejemplo o ficticios; algunos campos difuminados | Obra propia |
| `assets/og.jpg` | Composición propia (`tools/og/`), con el logo y las tipografías de abajo | Obra propia |
| `assets/hero-poster*.webp` | Render propio de la escena 3D de la portada | Obra propia |

## Recorridos 3D (`assets/walk/`): conceptos genéricos

Las escenas `masia.glb`, `habitacion.glb` y `villa.glb` (y sus imágenes `*-1/2/3.webp`, capturadas del propio visor) las modela Cuadrano Estudio con `tools/blender/scenes.py` + `kit.py` (código propio): arquitectura, vegetación, paisaje, camas, sofá, lámparas, mesas, barandillas, etc. son geometría procedural propia. No reproducen ningún edificio, plano, foto, nombre ni marca reales. Recursos de terceros incluidos (texturas reducidas a ≤1024 px WebP; modelos simplificados):

| Recurso | Fuente | Autor | Licencia | Escenas |
|---|---|---|---|---|
| Old Stone Wall (textura) | https://polyhaven.com/a/old_stone_wall | Poly Haven | CC0 1.0 | masía, habitación, villa |
| Clay Roof Tiles 02 (textura) | https://polyhaven.com/a/clay_roof_tiles_02 | Poly Haven | CC0 1.0 | masía |
| Terracotta Floor Tiles (textura) | https://polyhaven.com/a/terracotta_floor_tiles | Poly Haven | CC0 1.0 | masía, habitación |
| White Plaster 02 (textura) | https://polyhaven.com/a/white_plaster_02 | Poly Haven | CC0 1.0 | masía, habitación, villa |
| Weathered Brown Planks (textura) | https://polyhaven.com/a/weathered_brown_planks | Poly Haven | CC0 1.0 | masía, villa |
| Leafy Grass (textura) | https://polyhaven.com/a/leafy_grass | Poly Haven | CC0 1.0 | masía, habitación, villa |
| Gravelly Sand (textura) | https://polyhaven.com/a/gravelly_sand | Poly Haven | CC0 1.0 | masía, villa |
| Rough Linen (textura, solo relieve) | https://polyhaven.com/a/rough_linen | Poly Haven | CC0 1.0 | masía, habitación, villa |
| Oak Veneer 01 (textura) | https://polyhaven.com/a/oak_veneer_01 | Poly Haven | CC0 1.0 | habitación, villa |
| Concrete Pavers 02 (textura) | https://polyhaven.com/a/concrete_pavers_02 | Poly Haven | CC0 1.0 | villa |
| Dining Chair 02 (modelo) | https://polyhaven.com/a/dining_chair_02 | Poly Haven | CC0 1.0 | masía, habitación, villa |
| Potted Plant 02 (modelo) | https://polyhaven.com/a/potted_plant_02 | Poly Haven | CC0 1.0 | masía, habitación, villa |
| Side Table 01 (modelo) | https://polyhaven.com/a/side_table_01 | Poly Haven | CC0 1.0 | habitación |
| Coffee Table Round 01 (modelo) | https://polyhaven.com/a/coffee_table_round_01 | Poly Haven | CC0 1.0 | habitación, villa |
| Ceramic Vase 01 (modelo) | https://polyhaven.com/a/ceramic_vase_01 | Poly Haven | CC0 1.0 | habitación, villa |
| Modern Arm Chair 01 (modelo) | https://polyhaven.com/a/modern_arm_chair_01 | Poly Haven | CC0 1.0 | habitación, villa |
| Outdoor Table Chair Set 01 (modelo) | https://polyhaven.com/a/outdoor_table_chair_set_01 | Poly Haven | CC0 1.0 | villa |

Procedencia: copias locales descargadas de la API de Poly Haven (api.polyhaven.com) en noviembre de 2026 para otro proyecto propio; solo se han copiado los archivos genéricos (texturas y muebles), nada de ese proyecto.

## Modelos 3D de la portada (`assets/models/`)

| Modelo | Fuente | Autor | Licencia |
|---|---|---|---|
| Molar (`tooth.glb`) | Modelado en Blender por Cuadrano Estudio (procedural) | Cuadrano Estudio | Obra propia |
| Copa de vino (`wine_glass.glb`) | Modelado en Blender por Cuadrano Estudio (procedural) | Cuadrano Estudio | Obra propia |
| Pelota (`pet_ball.glb`) | Modelado en Blender por Cuadrano Estudio (procedural) | Cuadrano Estudio | Obra propia |
| Lemon (`lemon.glb`) | https://polyhaven.com/a/lemon | Kuutti Siitonen | CC0 1.0 |

## Renders y animaciones de la galería (`assets/media/`)

Renders propios hechos en Blender por Cuadrano Estudio. Son ejemplos ilustrativos; no representan a ningún cliente. Recursos usados en cada uno (fuente — autor — licencia):

### `assets/media/restaurante.webp` + `restaurante.mp4`

- Brass Pan 01 (`brass_pan_01.glb`) — https://polyhaven.com/a/brass_pan_01 — Rico Cilliers — CC0 1.0
- Ceramic Pot (`ceramic_pot.glb`) — https://polyhaven.com/a/ceramic_pot — Aron Łyczek — CC0 1.0
- Jug 01 (`jug_01.glb`) — https://polyhaven.com/a/jug_01 — Kuutti Siitonen — CC0 1.0
- Lemon (`lemon.glb`) — https://polyhaven.com/a/lemon — Kuutti Siitonen — CC0 1.0
- Paella de marisco (`paella.glb`) — tools/v2/media/procedural.py (Blender, procedural) — this project — own work
- Wooden Cutting Board (`wooden_cutting_board.glb`) — https://polyhaven.com/a/wooden_cutting_board — Kuutti Siitonen — CC0 1.0
- Wooden Spoon (`wooden_spoon.glb`) — https://polyhaven.com/a/wooden_spoon — Ronnie Barter — CC0 1.0
- Yellow Onion (`yellow_onion.glb`) — https://polyhaven.com/a/yellow_onion — Kuutti Siitonen — CC0 1.0
- Artist Workshop HDRI (2k) — https://polyhaven.com/a/artist_workshop — Oliksiy Yakovlyev — CC0 1.0

### `assets/media/clinica-dental.webp` + `clinica-dental.mp4`

- Sillón dental (`dental_chair.glb`) — tools/v2/media/procedural.py (Blender, procedural) — this project — own work
- Espejo dental (`dental_mirror.glb`) — tools/v2/media/procedural.py (Blender, procedural) — this project — own work
- Molar (corona con cúspides y tres raíces) (`tooth.glb`) — tools/v2/media/procedural.py (Blender, procedural) — this project — own work
- Studio Small 08 HDRI (2k) — https://polyhaven.com/a/studio_small_08 — Sergej Majboroda — CC0 1.0

### `assets/media/bodega.webp` + `bodega.mp4`

- Brass Candleholders (`brass_candleholders.glb`) — https://polyhaven.com/a/brass_candleholders — Tina — CC0 1.0
- Wine Barrel 01 (`wine_barrel_01.glb`) — https://polyhaven.com/a/wine_barrel_01 — James Ray Cock — CC0 1.0
- Wine Bottles 01 (`wine_bottles_01.glb`) — https://polyhaven.com/a/wine_bottles_01 — Rico Cilliers, Jurita Burger — CC0 1.0
- Copa de vino tinto (`wine_glass.glb`) — tools/v2/media/procedural.py (Blender, procedural) — this project — own work
- Wooden Candlestick (`wooden_candlestick.glb`) — https://polyhaven.com/a/wooden_candlestick — Josh Dean — CC0 1.0
- Wooden Lounge HDRI (2k) — https://polyhaven.com/a/wooden_lounge — Greg Zaal — CC0 1.0

### `assets/media/veterinaria.webp` + `veterinaria.mp4`

- Hueso para perro (`bone.glb`) — tools/v2/media/procedural.py (Blender, procedural) — this project — own work
- Concrete Cat Statue (`concrete_cat_statue.glb`) — https://polyhaven.com/a/concrete_cat_statue — Rico Cilliers, Riley Queen — CC0 1.0
- Fox (`fox.glb`) — https://github.com/KhronosGroup/glTF-Sample-Assets/tree/main/Models/Fox — PixelMannen (model, CC0); tomkranis (rigging & animation, CC-BY 4.0); @AsoboStudio and @scurest (glTF conversion, CC-BY 4.0) — CC0 1.0 (model) + CC-BY 4.0 (rig/animation, conversion)
- Pelota de tenis (`pet_ball.glb`) — tools/v2/media/procedural.py (Blender, procedural) — this project — own work
- Rubber Duck Toy (`rubber_duck_toy.glb`) — https://polyhaven.com/a/rubber_duck_toy — Plat251 — CC0 1.0
- Wicker Basket 01 (`wicker_basket_01.glb`) — https://polyhaven.com/a/wicker_basket_01 — Kuutti Siitonen — CC0 1.0
- Photo Studio 01 HDRI (2k) — https://polyhaven.com/a/photo_studio_01 — Sergej Majboroda — CC0 1.0

### `assets/media/cocina-autor.webp` + `cocina-autor.mp4`

- Carved Wooden Plate (`carved_wooden_plate.glb`) — https://polyhaven.com/a/carved_wooden_plate — Jan Martens — CC0 1.0
- Fish Knife (`fish_knife.glb`) — https://polyhaven.com/a/fish_knife — Mateusz Sadek — CC0 1.0
- Plato de autor (pescado, salsa y brotes) (`plated_dish.glb`) — tools/v2/media/procedural.py (Blender, procedural) — this project — own work
- Strawberry Chocolate Cake (`strawberry_chocolate_cake.glb`) — https://polyhaven.com/a/strawberry_chocolate_cake — Kuutti Siitonen — CC0 1.0
- Tea Set 01 (`tea_set_01.glb`) — https://polyhaven.com/a/tea_set_01 — James Ray Cock, Rico Cilliers, Jurita Burger — CC0 1.0
- Christmas Photo Studio 07 HDRI (2k) — https://polyhaven.com/a/christmas_photo_studio_07 — Sergej Majboroda — CC0 1.0

### `assets/media/optica.webp` + `optica.mp4`

- Magnifying Glass 01 (`magnifying_glass_01.glb`) — https://polyhaven.com/a/magnifying_glass_01 — Nazar Borodavka — CC0 1.0
- Round Spectacles (`round_spectacles.glb`) — https://polyhaven.com/a/round_spectacles — Sean Buckley — CC0 1.0
- Sunglasses Khronos (`sunglasses.glb`) — https://github.com/KhronosGroup/glTF-Sample-Assets/tree/main/Models/SunglassesKhronos — Eric Chadwick, © 2024 Darmstadt Graphics Group GmbH — CC-BY 4.0 (Khronos/3D Commerce logo texture removed here, so no trademark use)
- Vintage Binoculars (`vintage_binocular.glb`) — https://polyhaven.com/a/vintage_binocular — Luke — CC0 1.0
- Studio Small 08 HDRI (2k) — https://polyhaven.com/a/studio_small_08 — Sergej Majboroda — CC0 1.0

### `assets/media/marisqueria.webp` + `marisqueria.mp4`

- Fishermans Hat (`fishermans_hat.glb`) — https://polyhaven.com/a/fishermans_hat — PierreB3D — CC0 1.0
- Lambis Shell (`lambis_shell.glb`) — https://polyhaven.com/a/lambis_shell — Kuutti Siitonen — CC0 1.0
- Lateral Sea Marker (`lateral_sea_marker.glb`) — https://polyhaven.com/a/lateral_sea_marker — James Ray Cock, Kuutti Siitonen — CC0 1.0
- Ocean Buoy (`ocean_buoy.glb`) — https://polyhaven.com/a/ocean_buoy — Mateusz Sadek — CC0 1.0
- Seadogs Compass (`seadogs_compass.glb`) — https://polyhaven.com/a/seadogs_compass — Benny Weimer — CC0 1.0
- Ship Pinnace (`ship_pinnace.glb`) — https://polyhaven.com/a/ship_pinnace — James Ray Cock, Rico Cilliers, Nicolò Zubbini, Yann Kervran — CC0 1.0
- Spiaggia di Mondello HDRI (2k) — https://polyhaven.com/a/spiaggia_di_mondello — Andreas Mischok — CC0 1.0

### `assets/media/estetica.webp` + `estetica.mp4`

- Brass Vase 01 (`brass_vase_01.glb`) — https://polyhaven.com/a/brass_vase_01 — Rico Cilliers — CC0 1.0
- Ceramic Vase 02 (`ceramic_vase_02.glb`) — https://polyhaven.com/a/ceramic_vase_02 — James Ray Cock — CC0 1.0
- Marble Bust 01 (`marble_bust_01.glb`) — https://polyhaven.com/a/marble_bust_01 — Rico Cilliers — CC0 1.0
- Frasco cuentagotas de sérum (`serum_bottle.glb`) — tools/v2/media/procedural.py (Blender, procedural) — this project — own work
- Studio Small 03 HDRI (2k) — https://polyhaven.com/a/studio_small_03 — Greg Zaal — CC0 1.0
Atribución CC BY 4.0: «Fox» — modelo de PixelMannen (CC0), rigging y animación de tomkranis (CC BY 4.0), conversión glTF de @AsoboStudio y @scurest (CC BY 4.0), de Khronos glTF Sample Assets. «Sunglasses Khronos» — Eric Chadwick, © 2024 Darmstadt Graphics Group GmbH, CC BY 4.0 (sin la textura con el logotipo de Khronos/3D Commerce). Licencia: https://creativecommons.org/licenses/by/4.0/

## Software y tipografías

- three.js r170 (`assets/vendor/three.module.min.js`, `GLTFLoader.js`, `RoomEnvironment.js`, `BufferGeometryUtils.js`): MIT License (`assets/vendor/three-LICENSE.txt`).
- meshoptimizer decoder (`assets/vendor/meshopt_decoder.module.js`, distribuido con three.js r170): MIT License, © Arseny Kapoulkine.
- Space Grotesk, Inter: SIL Open Font License 1.1 (`assets/fonts/*-LICENSE.txt`).
