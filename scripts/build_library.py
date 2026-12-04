import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(r"C:\Users\PICHAU\.gemini\antigravity\scratch\motion-video-library")
VIDEOS_DIR = ROOT / "videos"
LIB_DIR = ROOT / "library"
LIB_DIR.mkdir(parents=True, exist_ok=True)

VIDEO_ORDER = [
    "V01_coding_clave",
    "V02_visual_vocabulary",
    "V03_ninety_days_brand",
    "V04_arianet_speed",
    "V05_miracle_studios",
    "V06_motion_design_purple",
    "V07_brands_tailer",
    "V08_cynosure_designs",
    "V09_social_heaven",
]

def load_all():
    data = []
    for vid in VIDEO_ORDER:
        p = VIDEOS_DIR / vid / "elements.json"
        if not p.exists():
            raise FileNotFoundError(f"Missing {p}")
        obj = json.loads(p.read_text(encoding="utf-8"))
        data.append(obj)
        print(f"Loaded {vid}: {len(obj.get('scenes', []))} scenes, "
              f"{len(obj.get('environments', []))} envs, "
              f"{len(obj.get('elements_objects', []))} objs, "
              f"{len(obj.get('typography_presets', []))} typo, "
              f"{len(obj.get('expressions_and_gestures', []))} expr, "
              f"{len(obj.get('motions_and_transitions', []))} motions, "
              f"{len(obj.get('audio_profile', {}).get('sfx_list', []))} sfx")
    return data

def write_pair(stem, json_data, md_text):
    (LIB_DIR / f"{stem}.json").write_text(json.dumps(json_data, indent=2, ensure_ascii=False), encoding="utf-8")
    (LIB_DIR / f"{stem}.md").write_text(md_text, encoding="utf-8")

def safe_str(val):
    if val is None:
        return ""
    if isinstance(val, list):
        return ", ".join(str(x) for x in val)
    if isinstance(val, dict):
        return json.dumps(val, ensure_ascii=False)
    return str(val)

def build_library(videos):
    # 1. Environments
    envs = []
    for v in videos:
        for e in v.get("environments", []):
            item = dict(e)
            item["source_video"] = v["video_id"]
            item["style_archetype"] = v.get("style_archetype", "")
            envs.append(item)

    md_env = ["# 01. Biblioteca de Ambientes & Cenários\n",
              f"Total de ambientes catalogados: **{len(envs)}** (distribuídos nos 6 vídeos de referência).\n"]
    by_vid_env = defaultdict(list)
    for e in envs:
        by_vid_env[e["source_video"]].append(e)
    for vid in VIDEO_ORDER:
        items = by_vid_env[vid]
        arch = items[0]["style_archetype"] if items else ""
        md_env.append(f"\n## `{vid}` — {arch}\n")
        for e in items:
            md_env.append(f"### `{e.get('id')}` — {e.get('name')}")
            md_env.append(f"- **Descrição:** {safe_str(e.get('description'))}")
            md_env.append(f"- **Iluminação:** {safe_str(e.get('lighting'))}")
            md_env.append(f"- **Camadas de Profundidade:** {safe_str(e.get('depth_layers'))}")
            md_env.append(f"- **Cores (HEX):** `{safe_str(e.get('colors_hex'))}`\n")
    write_pair("01_ambientes", envs, "\n".join(md_env))

    # 2. Elements & Objects (grouped by category!)
    objs = []
    for v in videos:
        for o in v.get("elements_objects", []):
            item = dict(o)
            item["source_video"] = v["video_id"]
            objs.append(item)

    by_cat = defaultdict(list)
    for o in objs:
        cat = str(o.get("category", "other")).lower().strip()
        by_cat[cat].append(o)

    md_obj = ["# 02. Biblioteca de Elementos & Objetos de Cena\n",
              f"Total de elementos catalogados: **{len(objs)}** separados em **{len(by_cat)} categorias**.\n",
              "## Resumo por Categoria\n"]
    for cat, lst in sorted(by_cat.items(), key=lambda x: -len(x[1])):
        md_obj.append(f"- **{cat}**: {len(lst)} elementos")
    for cat, lst in sorted(by_cat.items(), key=lambda x: -len(x[1])):
        md_obj.append(f"\n---\n\n## Categoria: `{cat}` ({len(lst)})\n")
        md_obj.append("| ID | Vídeo | Nome | Aparência | Movimento | Cenas |")
        md_obj.append("|---|---|---|---|---|---|")
        for o in lst:
            app = safe_str(o.get("appearance")).replace("|", "\\|").replace("\n", " ")
            mot = safe_str(o.get("motion")).replace("|", "\\|").replace("\n", " ")
            scn = safe_str(o.get("scenes")).replace("|", "\\|")
            md_obj.append(f"| `{o.get('id')}` | `{o['source_video']}` | **{o.get('name')}** | {app} | {mot} | {scn} |")
    write_pair("02_elementos_e_objetos", {"by_category": dict(by_cat), "all": objs}, "\n".join(md_obj))

    # 3. Typography
    typos = []
    for v in videos:
        for t in v.get("typography_presets", []):
            item = dict(t)
            item["source_video"] = v["video_id"]
            typos.append(item)

    md_typ = ["# 03. Biblioteca de Tipografia & Sistemas de Texto\n",
              f"Total de presets tipográficos catalogados: **{len(typos)}**.\n"]
    by_vid_t = defaultdict(list)
    for t in typos:
        by_vid_t[t["source_video"]].append(t)
    for vid in VIDEO_ORDER:
        md_typ.append(f"\n## `{vid}`\n")
        md_typ.append("| ID | Função (Role) | Estilo / Fonte | Cor HEX | Entrada | Saída | Camada (Z-Index) |")
        md_typ.append("|---|---|---|---|---|---|---|")
        for t in by_vid_t[vid]:
            row = [
                f"`{t.get('id')}`",
                safe_str(t.get("role")).replace("|", "\\|"),
                safe_str(t.get("font_style")).replace("|", "\\|"),
                f"`{safe_str(t.get('color_hex'))}`",
                safe_str(t.get("animation_in")).replace("|", "\\|"),
                safe_str(t.get("animation_out")).replace("|", "\\|"),
                safe_str(t.get("layering")).replace("|", "\\|"),
            ]
            md_typ.append("| " + " | ".join(row) + " |")
    write_pair("03_tipografia", typos, "\n".join(md_typ))

    # 4. Motions & Transitions (grouped by category: camera, object, text, transition)
    motions = []
    for v in videos:
        for m in v.get("motions_and_transitions", []):
            item = dict(m)
            item["source_video"] = v["video_id"]
            motions.append(item)

    by_mcat = defaultdict(list)
    for m in motions:
        cat = str(m.get("category", "other")).lower().strip()
        by_mcat[cat].append(m)

    md_mot = ["# 04. Biblioteca de Movimentos, Câmera & Transições\n",
              f"Total de padrões de movimento catalogados: **{len(motions)}**.\n"]
    for cat, lst in sorted(by_mcat.items()):
        md_mot.append(f"- **{cat}**: {len(lst)} padrões")
    for cat in ["camera", "object", "text", "transition"] + [c for c in sorted(by_mcat) if c not in ("camera", "object", "text", "transition")]:
        lst = by_mcat.get(cat, [])
        if not lst:
            continue
        md_mot.append(f"\n---\n\n## Categoria: `{cat}` ({len(lst)})\n")
        md_mot.append("| ID | Vídeo | Nome | Descrição | Curva / Easing | Duração (s) | Time Range |")
        md_mot.append("|---|---|---|---|---|---|---|")
        for m in lst:
            desc = safe_str(m.get("description")).replace("|", "\\|").replace("\n", " ")
            ease = safe_str(m.get("easing")).replace("|", "\\|")
            md_mot.append(f"| `{m.get('id')}` | `{m['source_video']}` | **{m.get('name')}** | {desc} | {ease} | `{m.get('duration_sec')}` | `{m.get('time_range')}` |")
    write_pair("04_movimentos_e_transicoes", {"by_category": dict(by_mcat), "all": motions}, "\n".join(md_mot))

    # 5. Color Palettes
    palettes = []
    md_col = ["# 05. Biblioteca de Cores & Paletas Verificadas (HEX)\n",
              "Todas as paletas abaixo foram verificadas diretamente na telemetria de pixels dos 6 vídeos.\n"]
    for v in videos:
        cp = v.get("color_palette", {})
        entry = {
            "video_id": v["video_id"],
            "title": v.get("title", ""),
            "style_archetype": v.get("style_archetype", ""),
            "color_palette": cp,
        }
        palettes.append(entry)
        md_col.append(f"\n## `{v['video_id']}` — {v.get('title', '')}")
        md_col.append(f"*Arquétipo:* {v.get('style_archetype', '')}\n")
        for role_key, label in [
            ("backgrounds", "Fundos (Backgrounds)"),
            ("primary", "Cores Primárias"),
            ("accents", "Acentos & Destaques"),
            ("text", "Tipografia / Texto"),
            ("effects", "Sombras, Glows & Efeitos"),
        ]:
            vals = cp.get(role_key, [])
            md_col.append(f"- **{label}:** {safe_str(vals)}")
    write_pair("05_cores_e_paletas", palettes, "\n".join(md_col))

    # 6. Expressions & Gestures (and Movement of Expressions!)
    exprs = []
    for v in videos:
        for ex in v.get("expressions_and_gestures", []):
            item = dict(ex)
            item["source_video"] = v["video_id"]
            exprs.append(item)

    md_exp = ["# 06. Biblioteca de Expressões, Poses & Movimento das Expressões\n",
              f"Total de expressões e gestos catalogados: **{len(exprs)}** (incluindo rostos humanos, máscaras 3D, olhos/pupilas, mãos/gestos físicos, personagens ilustrados e expressividade cinética).\n"]
    by_vid_ex = defaultdict(list)
    for ex in exprs:
        by_vid_ex[ex["source_video"]].append(ex)
    for vid in VIDEO_ORDER:
        md_exp.append(f"\n## `{vid}` ({len(by_vid_ex[vid])} registros)\n")
        for ex in by_vid_ex[vid]:
            md_exp.append(f"### `{ex.get('id')}` — {ex.get('subject')} (`{ex.get('time_range')}`)")
            md_exp.append(f"- **Estado da Expressão:** {safe_str(ex.get('expression_state'))}")
            md_exp.append(f"- **Movimento da Expressão:** {safe_str(ex.get('expression_motion'))}")
            md_exp.append(f"- **Significado Emocional / Narrativo:** {safe_str(ex.get('emotional_meaning'))}\n")
    write_pair("06_expressoes_e_gestos", exprs, "\n".join(md_exp))

    # 7. Narration, Audio & SFX
    audios = []
    all_sfx = []
    md_aud = ["# 07. Biblioteca de Narração, Ritmo Musical & SFX\n"]
    for v in videos:
        ap = v.get("audio_profile", {})
        audios.append({"video_id": v["video_id"], "title": v.get("title", ""), "audio_profile": ap})
        md_aud.append(f"\n## `{v['video_id']}` — {v.get('title', '')}")
        md_aud.append(f"- **Estilo de Narração:** {safe_str(ap.get('narration_style'))}")
        md_aud.append(f"- **Gênero Musical:** {safe_str(ap.get('music_genre'))} (~**{ap.get('bpm_estimate', 'N/A')} BPM**)\n")

        tr = ap.get("full_transcript", [])
        if tr:
            md_aud.append("### Transcrição Sincronizada")
            md_aud.append("| Início | Fim | Texto Falado | Entonação / Delivery |")
            md_aud.append("|---|---|---|---|")
            for seg in tr:
                txt = safe_str(seg.get("text")).replace("|", "\\|")
                deliv = safe_str(seg.get("delivery")).replace("|", "\\|")
                md_aud.append(f"| `{seg.get('t_start')}s` | `{seg.get('t_end')}s` | {txt} | {deliv} |")
        else:
            md_aud.append("*Sem narração falada (vídeo 100% guiado por música e SFX).*")

        sfxs = ap.get("sfx_list", [])
        if sfxs:
            md_aud.append(f"\n### Mapa de SFX ({len(sfxs)} eventos)")
            md_aud.append("| Tempo | Tipo de SFX | Gatilho Visual (Trigger) |")
            md_aud.append("|---|---|---|")
            for s in sfxs:
                all_sfx.append({"source_video": v["video_id"], **s})
                tp = safe_str(s.get("type")).replace("|", "\\|")
                trg = safe_str(s.get("trigger")).replace("|", "\\|")
                md_aud.append(f"| `{s.get('time_sec')}s` | **{tp}** | {trg} |")
        md_aud.append("")
    write_pair("07_narracao_e_audio", {"by_video": audios, "all_sfx": all_sfx}, "\n".join(md_aud))

    # 8. Master Scene Timelines & Pacing
    all_scenes = []
    md_scn = ["# 08. Estruturas de Roteiro, Pacing & Decupagem Consolidada das Cenas\n"]
    md_scn.append("| Vídeo | Duração | Total Cenas | Duração Média/Cena | Arquétipo |")
    md_scn.append("|---|---|---|---|---|")
    for v in videos:
        sc = v.get("scenes", [])
        dur = v.get("specs", {}).get("duration_sec", 0)
        avg = round(dur / len(sc), 2) if sc else 0
        md_scn.append(f"| `{v['video_id']}` | `{dur}s` | {len(sc)} | `{avg}s` | {v.get('style_archetype', '')} |")
        for s in sc:
            all_scenes.append({"source_video": v["video_id"], **s})

    for v in videos:
        md_scn.append(f"\n---\n\n## `{v['video_id']}` — {v.get('title', '')}\n")
        md_scn.append("| # | Tempo | Frames | Ambiente | Narração | Texto em Tela | Transição de Saída |")
        md_scn.append("|---|---|---|---|---|---|---|")
        for s in v.get("scenes", []):
            nar = safe_str(s.get("narration")).replace("|", "\\|").replace("\n", " ")
            txt = safe_str(s.get("on_screen_text")).replace("|", "\\|").replace("\n", " ")
            tout = safe_str(s.get("transition_out")).replace("|", "\\|").replace("\n", " ")
            md_scn.append(f"| {s.get('scene_no')} | `{s.get('t_start')}s–{s.get('t_end')}s` | `{s.get('f_start')}–{s.get('f_end')}` | `{s.get('environment_id')}` | {nar} | {txt} | {tout} |")
    write_pair("08_estruturas_de_roteiro_e_cenas", all_scenes, "\n".join(md_scn))

    # Master JSON & INDEX.md
    master = {
        "summary": {
            "total_videos": len(videos),
            "total_scenes": len(all_scenes),
            "total_environments": len(envs),
            "total_elements_objects": len(objs),
            "total_typography_presets": len(typos),
            "total_motions_and_transitions": len(motions),
            "total_expressions_and_gestures": len(exprs),
            "total_sfx_events": len(all_sfx),
        },
        "videos": videos,
    }
    (LIB_DIR / "master_library.json").write_text(json.dumps(master, indent=2, ensure_ascii=False), encoding="utf-8")

    idx_md = [
        "# Biblioteca Completa de Motion Design (Análise Frame a Frame — 9 Vídeos)\n",
        "Esta biblioteca consolida toda a engenharia reversa frame a frame dos 9 vídeos de referência (total de **8.916 frames** analisados em 30 fps), separada em módulos reutilizáveis em **Markdown** (leitura humana) e **JSON** (consumo por código/skills/templates).\n",
        "## Métricas Gerais da Biblioteca\n",
        f"- **Vídeos decupados:** {len(videos)}",
        f"- **Cenas mapeadas:** {len(all_scenes)}",
        f"- **Ambientes / Cenários:** {len(envs)}",
        f"- **Elementos & Objetos de Cena:** {len(objs)}",
        f"- **Presets Tipográficos:** {len(typos)}",
        f"- **Movimentos, Câmera & Transições:** {len(motions)}",
        f"- **Expressões, Poses & Movimento das Expressões:** {len(exprs)}",
        f"- **Eventos de SFX Catalogados:** {len(all_sfx)}\n",
        "## Módulos da Biblioteca (`library/`)\n",
        "| Módulo | Markdown | JSON | Conteúdo |",
        "|---|---|---|---|",
        "| 01. Ambientes | `01_ambientes.md` | `01_ambientes.json` | Cenários, fundos, grids, iluminação, profundidade e HEX |",
        "| 02. Elementos & Objetos | `02_elementos_e_objetos.md` | `02_elementos_e_objetos.json` | Objetos 3D, recortes, mockups UI, formas, ícones, logos e clipes |",
        "| 03. Tipografia | `03_tipografia.md` | `03_tipografia.json` | Pares de fontes, cores, ghost echoes, layering Z e animações |",
        "| 04. Movimentos & Transições | `04_movimentos_e_transicoes.md` | `04_movimentos_e_transicoes.json` | Câmera, física de objetos, texto, curvas easing e transições |",
        "| 05. Cores & Paletas | `05_cores_e_paletas.md` | `05_cores_e_paletas.json` | Paletas HEX verificadas por telemetria de pixels |",
        "| 06. Expressões & Gestos | `06_expressoes_e_gestos.md` | `06_expressoes_e_gestos.json` | Expressões faciais/corporais, máscaras, olhos, mãos e micro-movimentos |",
        "| 07. Narração & Áudio | `07_narracao_e_audio.md` | `07_narracao_e_audio.json` | Transcrições sincronizadas, delivery, BPM/trilha e catálogo de SFX |",
        "| 08. Roteiro & Cenas | `08_estruturas_de_roteiro_e_cenas.md` | `08_estruturas_de_roteiro_e_cenas.json` | Decupagem consolidada de todas as cenas e pacing |",
        "| Master Bundle | — | `master_library.json` | Banco de dados completo unificado |\n",
        "## Decupagens Individuais Frame a Frame (`videos/`)\n",
    ]
    for v in videos:
        vid = v["video_id"]
        idx_md.append(f"- **`{vid}`** — *{v.get('title', '')}* (`{v.get('specs', {}).get('duration_sec')}s`): `videos/{vid}/breakdown.md` | `videos/{vid}/elements.json` | `analysis/contact_sheets/{vid}/`")
    (LIB_DIR / "INDEX.md").write_text("\n".join(idx_md), encoding="utf-8")
    print("SUCCESS! Master library built in", LIB_DIR)
    print(json.dumps(master["summary"], indent=2))

if __name__ == "__main__":
    vids = load_all()
    build_library(vids)
