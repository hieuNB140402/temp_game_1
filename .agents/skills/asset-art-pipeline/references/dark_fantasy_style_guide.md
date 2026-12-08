# Blade Pulse — Dark Fantasy Visual Style Guide

## 1. Aesthetic Direction (Dark Fantasy Pixel Art)
- **Genre Tone:** Crisp Dark Fantasy **Pixel Art** inspired by *Blasphemous*, *Dead Cells*, and *Darkest Dungeon* translated into mobile-readable 2D key-pose sprites (`96x96` / `128x128` native pixel grid upscaled nearest-neighbor to `512x512`).
- **Rendering Style:** Hand-crafted crisp pixel silhouettes with 1px dark ink outlines, high-contrast metallic highlights, dramatic rim lighting, and zero blurry anti-aliasing (`TEXTURE_FILTER_NEAREST`).
- **State Silhouette Clarity:** `idle` (ready stance), `telegraph` (pulled-back wind-up + cue glint), `strike` (forward lunge + crescent pixel slash arc), `parry_dodge` (raised deflection guard + spark), `hurt` (staggered recoil), and `defeated` (collapsed horizontally on ground).

## 2. Color Palette & Signal Discipline
Keep backgrounds moody and desaturated so foreground combatants and combat telegraph signals pop immediately:
- **Environment / Shadow Base:** Obsidian (`#0E0D14`), Ash Slate (`#1F202C`), Crypt Stone (`#3A3947`), Foggy Moonlit Blue (`#6C7A96`).
- **Hero Accents:** Burnished Silver (`#D6DCE5`), Ember Gold (`#E8B04B`), Crimson Sash (`#A62639`), Spectral Cyan (`#4FD1E5`).
- **Enemy / Boss Accents:** Cursed Violet (`#6D3B9E`), Necrotic Jade (`#3E9E7A`), Tarnished Bronze (`#8C6239`), Dried Blood (`#7A1C24`).
- **STRICT Combat Readability Rule:**
  - Reserve bright **White-Gold (`#FFE98A`)** for Parryable cues & Perfect Parry VFX.
  - Reserve intense **Crimson-Red (`#FF2A3B`)** for Unblockable (`canParry == false`) telegraph outlines & danger cues.
  - Reserve **Ice Cyan (`#66F0FF`)** for Break Gauge shatter / Stun effects.

## 3. Facing & Framing Rules
- **Heroes (Ronin, Kunoichi, Vanguard):** Full-body 2D side-profile / 3/4 view **facing RIGHT**. Weapon silhouette clearly extended and readable.
- **Enemies & Bosses:** Full-body 2D side-profile / 3/4 view **facing LEFT**. Bosses occupy ~15–25% more visual mass than normal mobs.
- **Consistent Ground Plane:** Feet firmly planted near the bottom of the frame (except `defeated.png`, which kneels or collapses onto the same ground line).

## 4. Prompt Blueprints for `image-generator`

### A. Character Base (`idle.png`)
> Painterly dark fantasy 2D game character sprite, full body side-3/4 view facing RIGHT, [CHARACTER DESCRIPTION: e.g., battle-worn wandering Ronin in dark tattered haori and cracked iron pauldrons holding a glowing ember katana], sharp readable silhouette, dramatic moonlight rim lighting, moody dark fantasy anime-painterly style, crisp hand-painted details, centered full body with feet visible, isolated on a completely flat uniform bright chroma-green #00FF00 background, NO cast shadow on floor, NO smoke or fog on background, NO text, NO UI.

### B. Subsequent 5 Poses (pass `idle.png` as reference)
Keep the exact same character, armor, weapon, proportions, and flat `#00FF00` background. Change ONLY the pose:
- `telegraph.png`: Coiled wind-up combat stance preparing to strike, weapon drawn back, intense anticipation pose.
- `strike.png`: Dynamic forward lunging slash/thrust at full impact extension, weapon arcing forward.
- `parry_dodge.png`: Guarded blade-deflection or agile evasive lean-back stance, weapon angled defensively.
- `hurt.png`: Recoiling backward from an impact, staggered posture, grimacing/flinching silhouette.
- `defeated.png`: Dropped to one knee / collapsed low on the same ground line, weapon lowered, exhausted silhouette.

### C. Equipment & Item Icons (`256x256`)
- **Rarity Rim Accent (subtle, inside item silhouette):**
  - `COMMON`: Worn iron / muted steel.
  - `RARE`: Arcane sapphire sheen (`#3A8BFF`).
  - `EPIC`: Cursed amethyst & gold filigree (`#B25CFF` + `#F2B84B`).
- Prompt template:
  > Painterly dark fantasy RPG inventory icon of [ITEM DESCRIPTION: e.g., notched obsidian katana with bronze tsuba], centered diagonal composition, high-contrast rim light, crisp hand-painted fantasy game icon, isolated on a completely flat uniform bright chroma-green #00FF00 background, NO drop shadow, NO frame, NO text.

### D. Adaptive Portrait Battle & Home Backgrounds (`1080x1920` Reference, Portrait-Only)
> Vertical portrait mobile game background illustration (9:16 reference canvas, safe for taller 9:20 and wider 3:4 portrait aspect ratios via cover scaling), painterly dark fantasy [SCENE: e.g., ruined moonlit gothic cathedral bridge shrouded in mist, shattered stone pillars, distant eclipsed moon], atmospheric perspective. Top 55% shows a clear horizontal stone battle platform centered horizontally with low-contrast moody distant architecture; bottom 45% fades smoothly into deep dark obsidian shadow and subtle stone vignette for UI readability. NO characters, NO text, NO UI elements.
