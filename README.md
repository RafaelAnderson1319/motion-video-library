# Documento Geral do Projeto — Motion Video Library & Ateliê Brincante (`01.01.2027`)

Este documento consolida tudo o que foi estudado, estruturado, desenvolvido e validado ao longo desta conversa, servindo como **mapa-mestre** do projeto local em `C:\Users\PICHAU\.gemini\antigravity\scratch\motion-video-library` e base pronta para versionamento no Git.

---

## 1. Objetivo Estratégico Construído
Criar um **estúdio / cérebro local de Motion Design vertical (`9:16`)** capaz de reproduzir fielmente a linguagem visual de vídeos de agências de alto padrão (elementos 3D sobre cenários 2D, tipografia cinética sincronizada palavra por palavra, alternância polar de cores, expressões/micro-movimentos e foley SFX) aplicado a **qualquer tema de educação** — **Atividades**, **Calendários** ou **Painéis** — começando pela identidade visual oficial da **Ateliê Brincante**.

---

## 2. Linha do Tempo do Que Foi Feito

```mermaid
flowchart LR
    A["1. Leitura da Skill\ncalendario-tematico"] --> B["2. Engenharia Reversa\nV01 a V06 (4.554 frames)"]
    B --> C["3. IDV Ateliê Brincante\nKit-4K + Brand Profile"]
    C --> D["4. Teaser V1 (40s)\n3D + Narração + SFX"]
    D --> E["5. Novos Refs V07–V09\nBiblioteca -> 9 Vídeos"]
    E --> F["6. Teaser V2 (32.9s)\nTimeline Única + Karaokê + 0ms Sync"]
```

1. **Referência de estrutura de Skill (`skillcodex`):** clonamos e lemos `calendario-tematico/SKILL.md` + as 5 referências visuais (`aquarela.jpg`, `arca.jpg`, `pascoa.jpg`, `submarinos.jpg`, `fazendinha-2027.pdf`) para alinhar o padrão de documentação/skills desejado.
2. **Análise Forense Frame a Frame dos 9 Vídeos de Referência (`V01` a `V09`):**
   - Extração de pranchas anotadas (*contact sheets* com timestamp + número de frame + `diff` de corte) e telemetria real de pixels (HEX dominantes e brilho médio) cobrindo **8.916 frames**.
   - Decupagem individual (`breakdown.md` + `elements.json` validado) de cada um dos 9 vídeos.
   - Compilação em **8 módulos reutilizáveis** (`Markdown` + `JSON`) + `master_library.json`.
3. **Extração e Mapeamento da IDV Ateliê Brincante (`Kit-4K.rar`):**
   - Todos os 24 assets oficiais em PNG, SVG e PDF extraídos em `brands/atelie-brincante/idv/Kit-4K/`.
   - Perfil estruturado salvo em `brands/atelie-brincante/brand_profile.json` com paleta oficial (**Vinho `#651424`**, **Laranja `#FF5825`**, **Branco `#FFFFFF`**, **Creme `#FFF4EC`**, **Pêssego `#FFC4A3`** na proporção `60% branco/creme · 25% vinho · 15% laranja`), tipografia e símbolo (pincel + lápis + estrela + tesoura).
4. **Produção do Teaser de Mistério `01.01.2027` — V1 → V2:**
   - **V1 (`40.0s`):** primeira prova de conceito com assets 3D gerados, logo oficial borrada/ilegível, narração PT-BR (`FranciscaNeural`), SFX e pacote de prompt pronto (`PROMPT_E_NARRACAO_TEASER_2027.md`).
   - **Diagnóstico do usuário sobre a V1:** alguns sons desincronizados, voz pouco animada, cenas lentas demais, card final da data parecendo metade transparente/metade sólido, e falta de legenda acompanhando a narração.
   - **V2 (`32.9s`, refeito do zero com base em `V07`, `V08` e `V09`):**
     - **Fonte única de verdade (`master_timeline.json`):** gerada direto dos eventos `WordBoundary` do `edge-tts` (`pt-BR-ThalitaMultilingualNeural` acelerada e confiante), travando animações, cortes, 80 palavras da legenda karaokê e 32 gatilhos de SFX no **mesmo milissegundo**.
     - **Ritmo de retenção:** 9 cenas rápidas (`2.2s–3.8s`) alternando **Laranja `#FF5825` → Vinho `#651424` → Creme `#FFF4EC` com grid**, com novos renders 3D flutuando sem borda (tesoura 3D + pílulas na lixeira, olho piscando/rastreando ícones, kit escolar 3D com setas pontilhadas curvas, painel 3D, cascata de calendários, wipe gigante + corte seco de silêncio + clique seco, sino escolar).
     - **Card final `01.01.2027` 100% sólido:** placa física opaca vinho `#2B0610` + cabeçalho sólido laranja `#FF5825` com argolas metálicas e neon nítido, sem vazamento de transparência.

---

## 3. Resumo Quantitativo da Biblioteca (`library/`)

| Módulo | Markdown | JSON | Quantidade Catalogada |
|---|---|---|---|
| **Índice Mestre** | `library/INDEX.md` | `library/master_library.json` | **9 vídeos · 8.916 frames** |
| **01. Ambientes & Cenários** | `library/01_ambientes.md` | `library/01_ambientes.json` | **67 ambientes** |
| **02. Elementos & Objetos** | `library/02_elementos_e_objetos.md` | `library/02_elementos_e_objetos.json` | **207 elementos** (3D, cutouts, UI, ícones, logos, clipes) |
| **03. Tipografia** | `library/03_tipografia.md` | `library/03_tipografia.json` | **66 presets tipográficos** |
| **04. Movimentos & Transições** | `library/04_movimentos_e_transicoes.md` | `library/04_movimentos_e_transicoes.json` | **128 padrões** (câmera, objeto, texto, transições + easing) |
| **05. Cores & Paletas (HEX)** | `library/05_cores_e_paletas.md` | `library/05_cores_e_paletas.json` | **9 sistemas HEX verificados por telemetria** |
| **06. Expressões & Gestos** | `library/06_expressoes_e_gestos.md` | `library/06_expressoes_e_gestos.json` | **56 expressões/gestos** e seus movimentos |
| **07. Narração, Música & SFX** | `library/07_narracao_e_audio.md` | `library/07_narracao_e_audio.json` | **9 perfis de áudio + 194 eventos SFX** |
| **08. Roteiro & Pacing** | `library/08_estruturas_de_roteiro_e_cenas.md` | `library/08_estruturas_de_roteiro_e_cenas.json` | **125 cenas decupadas** |

### Catálogo dos 9 Vídeos Analisados (`videos/`)
1. `V01_coding_clave` (`17.90s`) — Dark Editorial 3D + Máscaras + Trap CTA
2. `V02_visual_vocabulary` (`23.63s`) — High-Key Minimalista + Metalinguagem Tipográfica (`@alee.gfx_`)
3. `V03_ninety_days_brand` (`58.43s`) — Dark Tech 3D + Cyan Glassmorphism + Grid 45°
4. `V04_arianet_speed` (`17.67s`) — Swiss Telecom Showcase + HUD 4 Cantos (100% música/beat)
5. `V05_miracle_studios` (`15.10s`) — Colagem Brutalista Suíça em Mural Infinito (whip-pan contínuo)
6. `V06_motion_design_purple` (`19.07s`) — Roxo/Branco Alto Contraste + Foley Tátil (`@alee.gfx_`)
7. `V07_brands_tailer` (`17.80s`) — Laranja/Branco/Azul de Ritmo Ultrarrápido (`1.3s/cena`) + 3D Flutuante
8. `V08_cynosure_designs` (`50.02s`) — Gradiente Orgânico Crimson/Preto + Cursor/Lixeira/Olho Animado + Funk-Pop `116 BPM`
9. `V09_social_heaven` (`77.63s`) — Tipografia Cinética Sílaba-a-Sílaba + Setas Pontilhadas + Lista `#1–#5`

---

## 4. Arquitetura da Pasta Local (`motion-video-library/`)

```text
motion-video-library/
├── DOCUMENTO_GERAL_PROJETO.md        # Este documento geral
├── README.md                         # Visão rápida para o GitHub
├── .gitignore                        # Ignora temporários e WAVs pesados
├── library/                          # Biblioteca consolidada (01..08 em .md e .json + master_library.json)
├── videos/                           # Decupagens individuais V01..V09 (breakdown.md + elements.json)
├── analysis/
│   ├── contact_sheets/               # Pranchas frame a frame anotadas (V01..V09)
│   └── telemetry/                    # JSONs de cores HEX, brilho e cortes detectados
├── scripts/                          # Scripts reprodutíveis (extração, compilador da biblioteca, TTS/audio)
└── brands/
    └── atelie-brincante/
        ├── brand_profile.json        # Identidade visual estruturada
        ├── idv/Kit-4K/               # Logos e peças oficiais extraídas (PNG/SVG/PDF)
        ├── teaser_2027/              # Versão V1 (40s) + PROMPT_E_NARRACAO_TEASER_2027.md
        └── teaser_2027_v2/           # Versão V2 (32.9s) — Atelie_Brincante_Teaser_2027_V2.mp4 + motor HTML/Node
```

---

## 5. Pendências & Próximos Passos Mapeados
- **Subir a biblioteca para o Git/GitHub:** o projeto já está organizado e pronto para `git init` + commit + `git push` (basta definir o repositório de destino, nome/e-mail Git e escolher se incluímos os `.mp4` ou só a biblioteca + código).
- **Editor de Curvas (`claude.ai/artifact/H2ECMZMyxy2qruahwcCGYR`):** ficou pausado aguardando login no `claude.ai` (ou envio de prints/código) para analisar e profissionalizar as curvas originais.
- **Cérebro Local + Biblioteca Visual para IA:** próximo marco após sua avaliação do V2 — consolidar o *Atlas Visual Anotado* (gráficos de *Speed/Value Graph*, swatches HEX, pranchas com IDs visuais) e empacotar uma **Skill** de produção automática de vídeos para Atividades, Calendários e Painéis.
