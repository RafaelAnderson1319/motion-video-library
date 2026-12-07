# Biblioteca Completa de Motion Design (Análise Frame a Frame — 9 Vídeos)

Esta biblioteca consolida toda a engenharia reversa frame a frame dos 9 vídeos de referência (total de **8.916 frames** analisados em 30 fps), separada em módulos reutilizáveis em **Markdown** (leitura humana) e **JSON** (consumo por código/skills/templates).

## Métricas Gerais da Biblioteca

- **Vídeos decupados:** 9
- **Cenas mapeadas:** 125
- **Ambientes / Cenários:** 67
- **Elementos & Objetos de Cena:** 207
- **Presets Tipográficos:** 66
- **Movimentos, Câmera & Transições:** 128
- **Expressões, Poses & Movimento das Expressões:** 56
- **Eventos de SFX Catalogados:** 194

## Módulos da Biblioteca (`library/`)

| Módulo | Markdown | JSON | Conteúdo |
|---|---|---|---|
| 01. Ambientes | `01_ambientes.md` | `01_ambientes.json` | Cenários, fundos, grids, iluminação, profundidade e HEX |
| 02. Elementos & Objetos | `02_elementos_e_objetos.md` | `02_elementos_e_objetos.json` | Objetos 3D, recortes, mockups UI, formas, ícones, logos e clipes |
| 03. Tipografia | `03_tipografia.md` | `03_tipografia.json` | Pares de fontes, cores, ghost echoes, layering Z e animações |
| 04. Movimentos & Transições | `04_movimentos_e_transicoes.md` | `04_movimentos_e_transicoes.json` | Câmera, física de objetos, texto, curvas easing e transições |
| 05. Cores & Paletas | `05_cores_e_paletas.md` | `05_cores_e_paletas.json` | Paletas HEX verificadas por telemetria de pixels |
| 06. Expressões & Gestos | `06_expressoes_e_gestos.md` | `06_expressoes_e_gestos.json` | Expressões faciais/corporais, máscaras, olhos, mãos e micro-movimentos |
| 07. Narração & Áudio | `07_narracao_e_audio.md` | `07_narracao_e_audio.json` | Transcrições sincronizadas, delivery, BPM/trilha e catálogo de SFX |
| 08. Roteiro & Cenas | `08_estruturas_de_roteiro_e_cenas.md` | `08_estruturas_de_roteiro_e_cenas.json` | Decupagem consolidada de todas as cenas e pacing |
| Master Bundle | — | `master_library.json` | Banco de dados completo unificado |

## Decupagens Individuais Frame a Frame (`videos/`)

- **`V01_coding_clave`** — *Coding Clave Media — People Don't Buy From Strangers (Brand Promo)* (`17.9s`): `videos/V01_coding_clave/breakdown.md` | `videos/V01_coding_clave/elements.json` | `analysis/contact_sheets/V01_coding_clave/`
- **`V02_visual_vocabulary`** — *Visual Vocabulary — Design Doesn't Decorate Brands, It Sets Expectations (Web Rank Studio)* (`23.63s`): `videos/V02_visual_vocabulary/breakdown.md` | `videos/V02_visual_vocabulary/elements.json` | `analysis/contact_sheets/V02_visual_vocabulary/`
- **`V03_ninety_days_brand`** — *Build a Personal Brand in 90 Days (Ninety Days Brand)* (`58.43s`): `videos/V03_ninety_days_brand/breakdown.md` | `videos/V03_ninety_days_brand/elements.json` | `analysis/contact_sheets/V03_ninety_days_brand/`
- **`V04_arianet_speed`** — *Arianet — Speed Is Life. (Brand Identity & Telecom Product Showcase)* (`17.67s`): `videos/V04_arianet_speed/breakdown.md` | `videos/V04_arianet_speed/elements.json` | `analysis/contact_sheets/V04_arianet_speed/`
- **`V05_miracle_studios`** — *Miracle Studios — Getting Good at Editing (Editorial Brutalist Collage Reel)* (`15.1s`): `videos/V05_miracle_studios/breakdown.md` | `videos/V05_miracle_studios/elements.json` | `analysis/contact_sheets/V05_miracle_studios/`
- **`V06_motion_design_purple`** — *Web Rank Studio — The Power of Motion Design (Editorial Purple & White)* (`19.07s`): `videos/V06_motion_design_purple/breakdown.md` | `videos/V06_motion_design_purple/elements.json` | `analysis/contact_sheets/V06_motion_design_purple/`
- **`V07_brands_tailer`** — *BrandsTailer — Tired of Poor Marketing? (High-Pace Corporate 3D Motion Promo)* (`17.8s`): `videos/V07_brands_tailer/breakdown.md` | `videos/V07_brands_tailer/elements.json` | `analysis/contact_sheets/V07_brands_tailer/`
- **`V08_cynosure_designs`** — *Cynosure Designs — Every Brand Starts as a Blank Space (Fluid Crimson & Editorial White Brand Motion Reel)* (`50.02s`): `videos/V08_cynosure_designs/breakdown.md` | `videos/V08_cynosure_designs/elements.json` | `analysis/contact_sheets/V08_cynosure_designs/`
- **`V09_social_heaven`** — *Social Heaven — Why Your Instagram Ads Fail (5 Profile Fixes Before Running Ads)* (`77.63s`): `videos/V09_social_heaven/breakdown.md` | `videos/V09_social_heaven/elements.json` | `analysis/contact_sheets/V09_social_heaven/`

## Estudos Especiais de Personagens & Formatos (`videos/`)

- **`ricks_clips_2d_on_3d_study`** — *Análise 2D-em-3D estilo `@RicksClips3000` (3 YouTube Shorts: bonecos modulares minimalistas, troca seca de expressões, lip-sync por sílaba, membros palito e foley cômico)*: `videos/ricks_clips_2d_on_3d_study/ANALYSIS_RICKS_CLIPS.md`
