# Créditos y licencias · Cuadrano Estudio

Registro de **todos** los recursos gráficos, 3D, tipográficos y de software que sirve esta web (`site/`). Versión para visitantes: `creditos.html`. Revisado el 2026-12-03; no queda ningún recurso de licencia dudosa.

## Logotipo, favicons e imagen para redes

| Archivo | Origen | Licencia |
|---|---|---|
| `assets/brand/*` (logo SVG/PNG, favicons, iconos de la app), `favicon.ico` | Logotipo de Cuadrano (cuadrícula 2×2 crema y cobre, `LOGO-gravatar.jpg`). SVG y PNG pequeños: recreación vectorial con `tools/logo.py`; `apple-touch-icon.png` y `logo-1024.png`: reescalados del original | Propiedad del titular |
| `assets/products/*.webp` | Capturas reales de nuestros productos (AgroIA, ElectricistIA, IA local, Facturas IA local, Cuadrano) con datos de ejemplo o ficticios; algunos campos difuminados | Obra propia |
| `assets/og.jpg` | Composición propia (`tools/og/`), con el logo y las tipografías de abajo | Obra propia |
| `assets/hero-poster*.webp`, `assets/media/hero*.mp4` | Fotograma y fragmento del vídeo de la «Casa Empordà (concepto)» (ver abajo), renderizados en Blender Cycles | Obra propia (recursos CC0 listados abajo) |

## Recorridos 3D (`assets/walk/`): conceptos genéricos

Las escenas `masia.glb` y `villa.glb` (visor 3D) y sus renders y vídeos de Blender Cycles (`*-hero.webp`, `*-2/3.webp`, `*.mp4`, `*.webm`) las modela Cuadrano Estudio con `tools/blender/scenes.py` + `kit.py` (código propio): arquitectura, vegetación, paisaje, camas, sofá, lámparas, mesas, barandillas, etc. son geometría procedural propia. No reproducen ningún edificio, plano, foto, nombre ni marca reales. Recursos de terceros incluidos (texturas reducidas a ≤1024 px WebP; modelos simplificados):

| Recurso | Fuente | Autor | Licencia | Escenas |
|---|---|---|---|---|
| Old Stone Wall (textura) | https://polyhaven.com/a/old_stone_wall | Poly Haven | CC0 1.0 | masía, villa |
| Clay Roof Tiles 02 (textura) | https://polyhaven.com/a/clay_roof_tiles_02 | Poly Haven | CC0 1.0 | masía |
| Terracotta Floor Tiles (textura) | https://polyhaven.com/a/terracotta_floor_tiles | Poly Haven | CC0 1.0 | masía |
| White Plaster 02 (textura) | https://polyhaven.com/a/white_plaster_02 | Poly Haven | CC0 1.0 | masía, villa |
| Weathered Brown Planks (textura) | https://polyhaven.com/a/weathered_brown_planks | Poly Haven | CC0 1.0 | masía, villa |
| Leafy Grass (textura) | https://polyhaven.com/a/leafy_grass | Poly Haven | CC0 1.0 | masía, villa |
| Gravelly Sand (textura) | https://polyhaven.com/a/gravelly_sand | Poly Haven | CC0 1.0 | masía, villa |
| Rough Linen (textura, solo relieve) | https://polyhaven.com/a/rough_linen | Poly Haven | CC0 1.0 | masía, villa |
| Oak Veneer 01 (textura) | https://polyhaven.com/a/oak_veneer_01 | Poly Haven | CC0 1.0 | villa |
| Concrete Pavers 02 (textura) | https://polyhaven.com/a/concrete_pavers_02 | Poly Haven | CC0 1.0 | villa |
| Dining Chair 02 (modelo) | https://polyhaven.com/a/dining_chair_02 | Poly Haven | CC0 1.0 | masía, villa |
| Potted Plant 02 (modelo) | https://polyhaven.com/a/potted_plant_02 | Poly Haven | CC0 1.0 | masía, villa |
| Coffee Table Round 01 (modelo) | https://polyhaven.com/a/coffee_table_round_01 | Poly Haven | CC0 1.0 | villa |
| Ceramic Vase 01 (modelo) | https://polyhaven.com/a/ceramic_vase_01 | Poly Haven | CC0 1.0 | villa |
| Modern Arm Chair 01 (modelo) | https://polyhaven.com/a/modern_arm_chair_01 | Poly Haven | CC0 1.0 | villa |
| Outdoor Table Chair Set 01 (modelo) | https://polyhaven.com/a/outdoor_table_chair_set_01 | Poly Haven | CC0 1.0 | villa |

Procedencia: copias locales descargadas de la API de Poly Haven (api.polyhaven.com) en noviembre de 2026 para otro proyecto propio; solo se han copiado los archivos genéricos (texturas y muebles), nada de ese proyecto.


## Casa Empordà (concepto) (`assets/casa/`)

Casa de obra nueva **ficticia** modelada por Cuadrano Estudio con código propio en Blender (proyecto interno `realestate-3d-20261126/flagship`: `blender/build_house.py`, `plan.py`). No es el proyecto de ningún promotor ni reproduce ningún plano, edificio, foto o marca reales; se presenta siempre como «concepto». Renders, panorámicas 360° (`assets/casa/pano/`) y vídeo (`assets/casa/casa.mp4`, `assets/media/hero*.mp4`) calculados en Blender Cycles (GPU) por Cuadrano Estudio. Recursos de terceros visibles en esas imágenes, todos **CC0 1.0** (dominio público):

| Recurso | Tipo | Autor(es) | URL | Licencia |
|---|---|---|---|---|
| Aerial Grass Rock (`aerial_grass_rock`) | PBR texture | Rob Tuytel | https://polyhaven.com/a/aerial_grass_rock | CC0 |
| Aerial Ground Rock (`aerial_ground_rock`) | PBR texture | Rob Tuytel | https://polyhaven.com/a/aerial_ground_rock | CC0 |
| Anthurium Botany 01 (`anthurium_botany_01`) | 3D model | Rob Tuytel, Rico Cilliers | https://polyhaven.com/a/anthurium_botany_01 | CC0 |
| Antique Ceramic Vase 01 (`antique_ceramic_vase_01`) | 3D model | James Ray Cock | https://polyhaven.com/a/antique_ceramic_vase_01 | CC0 |
| Bar Chair Round 01 (`bar_chair_round_01`) | 3D model | Dairon Sanchez | https://polyhaven.com/a/bar_chair_round_01 | CC0 |
| Beige Wall 001 (`beige_wall_001`) | PBR texture | Dimitrios Savva, Rico Cilliers | https://polyhaven.com/a/beige_wall_001 | CC0 |
| Book Encyclopedia Set 01 (`book_encyclopedia_set_01`) | 3D model | John Malcolm | https://polyhaven.com/a/book_encyclopedia_set_01 | CC0 |
| Brass Candleholders (`brass_candleholders`) | 3D model | Tina | https://polyhaven.com/a/brass_candleholders | CC0 |
| Brass Vase 01 (`brass_vase_01`) | 3D model | Rico Cilliers | https://polyhaven.com/a/brass_vase_01 | CC0 |
| Brass Vase 02 (`brass_vase_02`) | 3D model | Rico Cilliers | https://polyhaven.com/a/brass_vase_02 | CC0 |
| Brown Mud Dry (`brown_mud_dry`) | PBR texture | Rob Tuytel | https://polyhaven.com/a/brown_mud_dry | CC0 |
| Calathea Orbifolia 01 (`calathea_orbifolia_01`) | 3D model | Rob Tuytel, Rico Cilliers | https://polyhaven.com/a/calathea_orbifolia_01 | CC0 |
| Carved Wooden Plate (`carved_wooden_plate`) | 3D model | Jan Martens | https://polyhaven.com/a/carved_wooden_plate | CC0 |
| Ceramic Pot (`ceramic_pot`) | 3D model | Aron Łyczek | https://polyhaven.com/a/ceramic_pot | CC0 |
| Ceramic Vase 01 (`ceramic_vase_01`) | 3D model | James Ray Cock | https://polyhaven.com/a/ceramic_vase_01 | CC0 |
| Ceramic Vase 02 (`ceramic_vase_02`) | 3D model | James Ray Cock | https://polyhaven.com/a/ceramic_vase_02 | CC0 |
| Ceramic Vase 03 (`ceramic_vase_03`) | 3D model | James Ray Cock | https://polyhaven.com/a/ceramic_vase_03 | CC0 |
| Ceramic Vase 04 (`ceramic_vase_04`) | 3D model | James Ray Cock | https://polyhaven.com/a/ceramic_vase_04 | CC0 |
| Clay Roof Tiles (`clay_roof_tiles`) | PBR texture | Amal Kumar | https://polyhaven.com/a/clay_roof_tiles | CC0 |
| Concrete Floor 01 (`concrete_floor_01`) | PBR texture | Rob Tuytel | https://polyhaven.com/a/concrete_floor_01 | CC0 |
| Decorative Book Set 01 (`decorative_book_set_01`) | 3D model | James Ray Cock | https://polyhaven.com/a/decorative_book_set_01 | CC0 |
| Desk Lamp Arm 01 (`desk_lamp_arm_01`) | 3D model | Yann Kervran, Kuutti Siitonen | https://polyhaven.com/a/desk_lamp_arm_01 | CC0 |
| Dining Chair 02 (`dining_chair_02`) | 3D model | James Ray Cock | https://polyhaven.com/a/dining_chair_02 | CC0 |
| Dirt Aerial 02 (`dirt_aerial_02`) | PBR texture | Rob Tuytel | https://polyhaven.com/a/dirt_aerial_02 | CC0 |
| Dry Ground 01 (`dry_ground_01`) | PBR texture | Rob Tuytel | https://polyhaven.com/a/dry_ground_01 | CC0 |
| Grass Bermuda 01 (`grass_bermuda_01`) | 3D model | Rico Cilliers | https://polyhaven.com/a/grass_bermuda_01 | CC0 |
| Grass Medium 01 (`grass_medium_01`) | 3D model | Rob Tuytel, Rico Cilliers | https://polyhaven.com/a/grass_medium_01 | CC0 |
| Grass Medium 02 (`grass_medium_02`) | 3D model | Rico Cilliers | https://polyhaven.com/a/grass_medium_02 | CC0 |
| Gravel Floor 02 (`gravel_floor_02`) | PBR texture | Jenelle van Heerden, Dimitrios Savva | https://polyhaven.com/a/gravel_floor_02 | CC0 |
| Gravel Road (`gravel_road`) | PBR texture | Amal Kumar | https://polyhaven.com/a/gravel_road | CC0 |
| Hanging Picture Frame 01 (`hanging_picture_frame_01`) | 3D model | James Ray Cock | https://polyhaven.com/a/hanging_picture_frame_01 | CC0 |
| Hanging Picture Frame 02 (`hanging_picture_frame_02`) | 3D model | James Ray Cock | https://polyhaven.com/a/hanging_picture_frame_02 | CC0 |
| Hanging Picture Frame 03 (`hanging_picture_frame_03`) | 3D model | James Ray Cock | https://polyhaven.com/a/hanging_picture_frame_03 | CC0 |
| Island Tree 01 (`island_tree_01`) | 3D model | Rob Tuytel, Rico Cilliers | https://polyhaven.com/a/island_tree_01 | CC0 |
| Island Tree 02 (`island_tree_02`) | 3D model | Rob Tuytel, Rico Cilliers | https://polyhaven.com/a/island_tree_02 | CC0 |
| Island Tree 03 (`island_tree_03`) | 3D model | Rob Tuytel, Rico Cilliers | https://polyhaven.com/a/island_tree_03 | CC0 |
| Jacaranda Tree (`jacaranda_tree`) | 3D model | Rob Tuytel, Rico Cilliers | https://polyhaven.com/a/jacaranda_tree | CC0 |
| Jug 01 (`jug_01`) | 3D model | Kuutti Siitonen | https://polyhaven.com/a/jug_01 | CC0 |
| Laminate Floor 02 (`laminate_floor_02`) | PBR texture | Dario Barresi, Charlotte Baglioni | https://polyhaven.com/a/laminate_floor_02 | CC0 |
| Lantern 01 (`Lantern_01`) | 3D model | Rajil Jose Macatangay | https://polyhaven.com/a/Lantern_01 | CC0 |
| Leafy Grass (`leafy_grass`) | PBR texture | Charlotte Baglioni | https://polyhaven.com/a/leafy_grass | CC0 |
| Marble 01 (`marble_01`) | PBR texture | Rob Tuytel | https://polyhaven.com/a/marble_01 | CC0 |
| Mid Century Lounge Chair (`mid_century_lounge_chair`) | 3D model | Kuutti Siitonen | https://polyhaven.com/a/mid_century_lounge_chair | CC0 |
| Modern Arm Chair 01 (`modern_arm_chair_01`) | 3D model | Vibrant Nordic | https://polyhaven.com/a/modern_arm_chair_01 | CC0 |
| Modern Ceiling Lamp 01 (`modern_ceiling_lamp_01`) | 3D model | James Ray Cock | https://polyhaven.com/a/modern_ceiling_lamp_01 | CC0 |
| Modern Coffee Table 01 (`modern_coffee_table_01`) | 3D model | Amin | https://polyhaven.com/a/modern_coffee_table_01 | CC0 |
| Modern Coffee Table 02 (`modern_coffee_table_02`) | 3D model | Amin | https://polyhaven.com/a/modern_coffee_table_02 | CC0 |
| Modern Wooden Cabinet (`modern_wooden_cabinet`) | 3D model | Patrik Pangerl | https://polyhaven.com/a/modern_wooden_cabinet | CC0 |
| Oak Veneer 01 (`oak_veneer_01`) | PBR texture | Jenelle van Heerden | https://polyhaven.com/a/oak_veneer_01 | CC0 |
| Ottoman 01 (`Ottoman_01`) | 3D model | Caspian Fortune | https://polyhaven.com/a/Ottoman_01 | CC0 |
| Outdoor Table Chair Set 01 (`outdoor_table_chair_set_01`) | 3D model | James Ray Cock | https://polyhaven.com/a/outdoor_table_chair_set_01 | CC0 |
| Pachira Aquatica 01 (`pachira_aquatica_01`) | 3D model | Rob Tuytel, Rico Cilliers | https://polyhaven.com/a/pachira_aquatica_01 | CC0 |
| Pine Tree 01 (`pine_tree_01`) | 3D model | Rob Tuytel, Rico Cilliers | https://polyhaven.com/a/pine_tree_01 | CC0 |
| Planter Box 01 (`planter_box_01`) | 3D model | James Ray Cock | https://polyhaven.com/a/planter_box_01 | CC0 |
| Planter Pot Clay (`planter_pot_clay`) | 3D model | Amal Kumar | https://polyhaven.com/a/planter_pot_clay | CC0 |
| Potted Plant 01 (`potted_plant_01`) | 3D model | Rico Cilliers | https://polyhaven.com/a/potted_plant_01 | CC0 |
| Potted Plant 02 (`potted_plant_02`) | 3D model | Rico Cilliers | https://polyhaven.com/a/potted_plant_02 | CC0 |
| Potted Plant 04 (`potted_plant_04`) | 3D model | James Ray Cock | https://polyhaven.com/a/potted_plant_04 | CC0 |
| Qwantani Dusk 2 (`qwantani_dusk_2`) | HDRI | Greg Zaal, Jarod Guest | https://polyhaven.com/a/qwantani_dusk_2 | CC0 |
| Qwantani Mid Morning (`qwantani_mid_morning`) | HDRI | Greg Zaal, Jarod Guest | https://polyhaven.com/a/qwantani_mid_morning | CC0 |
| Rectangular Facade Tiles 02 (`rectangular_facade_tiles_02`) | PBR texture | Charlotte Baglioni | https://polyhaven.com/a/rectangular_facade_tiles_02 | CC0 |
| Rough Linen (`rough_linen`) | PBR texture | colormass, Rico Cilliers | https://polyhaven.com/a/rough_linen | CC0 |
| Rustic Stone Wall (`rustic_stone_wall`) | PBR texture | Dimitrios Savva | https://polyhaven.com/a/rustic_stone_wall | CC0 |
| Sandstone Blocks 08 (`sandstone_blocks_08`) | PBR texture | Rob Tuytel | https://polyhaven.com/a/sandstone_blocks_08 | CC0 |
| Searsia Burchellii (`searsia_burchellii`) | 3D model | James Ray Cock, Jenelle van Heerden | https://polyhaven.com/a/searsia_burchellii | CC0 |
| Searsia Lucida (`searsia_lucida`) | 3D model | James Ray Cock, Jenelle van Heerden | https://polyhaven.com/a/searsia_lucida | CC0 |
| Shrub 02 (`shrub_02`) | 3D model | Rico Cilliers | https://polyhaven.com/a/shrub_02 | CC0 |
| Shrub 04 (`shrub_04`) | 3D model | Rico Cilliers | https://polyhaven.com/a/shrub_04 | CC0 |
| Side Table 01 (`side_table_01`) | 3D model | James Ray Cock | https://polyhaven.com/a/side_table_01 | CC0 |
| Side Table Tall 01 (`side_table_tall_01`) | 3D model | James Ray Cock | https://polyhaven.com/a/side_table_tall_01 | CC0 |
| Smooth Concrete Floor (`smooth_concrete_floor`) | PBR texture | Dimitrios Savva | https://polyhaven.com/a/smooth_concrete_floor | CC0 |
| Sparse Grass (`sparse_grass`) | PBR texture | Amal Kumar | https://polyhaven.com/a/sparse_grass | CC0 |
| Stacked Stone Wall (`stacked_stone_wall`) | PBR texture | Dimitrios Savva | https://polyhaven.com/a/stacked_stone_wall | CC0 |
| Standing Picture Frame 01 (`standing_picture_frame_01`) | 3D model | James Ray Cock | https://polyhaven.com/a/standing_picture_frame_01 | CC0 |
| Standing Picture Frame 02 (`standing_picture_frame_02`) | 3D model | James Ray Cock | https://polyhaven.com/a/standing_picture_frame_02 | CC0 |
| Tea Set 01 (`tea_set_01`) | 3D model | James Ray Cock, Rico Cilliers, Jurita Burger | https://polyhaven.com/a/tea_set_01 | CC0 |
| Terracotta Floor Tiles (`terracotta_floor_tiles`) | PBR texture | Dimitrios Savva | https://polyhaven.com/a/terracotta_floor_tiles | CC0 |
| Throw Pillows 01 (`throw_pillows_01`) | 3D model | Serhii Khromov | https://polyhaven.com/a/throw_pillows_01 | CC0 |
| Travertine005 (ambientCG) | PBR texture | ambientCG (Lennart Demes) | https://ambientcg.com/view?id=Travertine005 | CC0 |
| Travertine009 (ambientCG) | PBR texture | ambientCG (Lennart Demes) | https://ambientcg.com/view?id=Travertine009 | CC0 |
| Tree Small 02 (`tree_small_02`) | 3D model | Rico Cilliers | https://polyhaven.com/a/tree_small_02 | CC0 |
| Washed Grey Oak Veneer (`washed_grey_oak_veneer`) | PBR texture | Jenelle van Heerden | https://polyhaven.com/a/washed_grey_oak_veneer | CC0 |
| White Oak Veneer (`white_oak_veneer`) | PBR texture | Jenelle van Heerden | https://polyhaven.com/a/white_oak_veneer | CC0 |
| White Plaster 02 (`white_plaster_02`) | PBR texture | Rob Tuytel | https://polyhaven.com/a/white_plaster_02 | CC0 |
| White Stucco 02 (`white_stucco_02`) | PBR texture | Dimitrios Savva | https://polyhaven.com/a/white_stucco_02 | CC0 |
| Wicker Basket 01 (`wicker_basket_01`) | 3D model | Kuutti Siitonen | https://polyhaven.com/a/wicker_basket_01 | CC0 |
| Wild Rooibos Bush (`wild_rooibos_bush`) | 3D model | James Ray Cock, Jenelle van Heerden | https://polyhaven.com/a/wild_rooibos_bush | CC0 |
| Withered Grass (`withered_grass`) | PBR texture | Charlotte Baglioni | https://polyhaven.com/a/withered_grass | CC0 |
| Wood Floor (`wood_floor`) | PBR texture | Dimitrios Savva | https://polyhaven.com/a/wood_floor | CC0 |
| Wooden Bowl 01 (`wooden_bowl_01`) | 3D model | Oliver Harries | https://polyhaven.com/a/wooden_bowl_01 | CC0 |
| Wool Boucle (`wool_boucle`) | PBR texture | colormass, Rico Cilliers | https://polyhaven.com/a/wool_boucle | CC0 |

Lista original con autores y URL: `CREDITS.md` de ese proyecto (copiada arriba tal cual).

## Pase de render «cine» de la villa y la masía (`assets/walk/*-hero.webp`, `*-2/3.webp`, `*.mp4`)

Renders y vídeos en Blender Cycles (GPU) hechos por Cuadrano Estudio con `tools/blender/cinema.py`: la misma escena de `scenes.py` con vegetación escaneada y cielo real. Recursos añadidos (todos CC0 1.0, Poly Haven):

| Recurso | Fuente | Autor | Licencia |
|---|---|---|---|
| Island Tree 01 / 02 (olivos) | https://polyhaven.com/a/island_tree_01 · https://polyhaven.com/a/island_tree_02 | Rob Tuytel, Rico Cilliers | CC0 1.0 |
| Pine Tree 01 | https://polyhaven.com/a/pine_tree_01 | Rob Tuytel, Rico Cilliers | CC0 1.0 |
| Shrub 02 | https://polyhaven.com/a/shrub_02 | Rico Cilliers | CC0 1.0 |
| Searsia Lucida | https://polyhaven.com/a/searsia_lucida | James Ray Cock, Jenelle van Heerden | CC0 1.0 |
| Wild Rooibos Bush | https://polyhaven.com/a/wild_rooibos_bush | James Ray Cock, Jenelle van Heerden | CC0 1.0 |
| Kloofendal 48d Partly Cloudy (Pure Sky) HDRI | https://polyhaven.com/a/kloofendal_48d_partly_cloudy_puresky | Greg Zaal, Jarod Guest | CC0 1.0 |
| Belfast Sunset (Pure Sky) HDRI | https://polyhaven.com/a/belfast_sunset_puresky | Greg Zaal, Jarod Guest | CC0 1.0 |

Hierba (pelo de partículas), cipreses, materiales de follaje, agua y vidrio: procedurales propios.

### Visor en tiempo real (`assets/walk/villa.glb`, `masia.glb`, `sky-day.jpg`)

- Árboles y arbustos como tarjetas («impostores») con imágenes renderizadas por nosotros de modelos CC0: olivo = Island Tree 02, pino = Jacaranda Tree (https://polyhaven.com/a/jacaranda_tree, Rob Tuytel, Rico Cilliers, CC0 1.0), arbustos = Wild Rooibos Bush; ciprés: modelo procedural propio (`tools/blender/imposters.py`).
- Cielo de día (`walk/sky-day.jpg`): Kloofendal 48d Partly Cloudy (Pure Sky), CC0 1.0, convertido a JPEG por nosotros (`tools/blender/sky_jpg.py`).

## Modelos 3D antiguos de la portada (`assets/models/`, ya no se muestran)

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
