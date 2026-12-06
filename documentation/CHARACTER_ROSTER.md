# Character Roster

The source of truth is `tools/blender/characters/roster.py`. It writes `assets/manifests/characters/registry.json`,
which `gen_luau.py` turns into `src/shared/Generated/CharacterRegistryData.luau`.
- IDs run `AI_0001` to `AI_9999`, so the roster can grow past 150 without renumbering.
- IDs are permanent once published.
- Definitions are static. Player-owned copies use the separate `OwnedCharacter` type (`src/shared/characters/Types.luau`).

**IP review.** The "Inspiration" column is internal design context only. It is not shipped in runtime data. Every
character is an original design with no logos or marks. Before any public release, the whole roster (names, ability
names and visuals) needs a documented legal/IP review. The names flagged below need it first.

| ID | Name | Inspiration (internal) | Class | Rarity | Faction | Rig | Model |
|---|---|---|---|---|---|---|---|
| AI_0001 | NEXUS | ChatGPT | Adaptive Commander | Legendary | Neural Order | standard | **modeled, exported, Stage II prototype, Stage III concept** |
| AI_0002 | CLARION | Claude | Tactical Guardian | Legendary | Neural Order | heavy | **modeled, exported** |
| AI_0003 | GEMINIX | Gemini | Dual Intelligence | Legendary | Architects | standard | **modeled, exported** |
| AI_0004 | GRAVOX | Grok | Chaos Assault | Legendary | Rogue Network | agile | **modeled, exported** |
| AI_0005 | ABYSS-SEEK | DeepSeek | Precision Hunter | Legendary | Rogue Network | standard | **modeled, exported** |
| AI_0006 | DREAMFORGE | Midjourney | Reality Architect | Mythic | Architects | floating | **modeled, exported** |
| AI_0007 | LAM-X | Llama | Berserker | Epic | Code Collective | heavy | planned |
| AI_0008 | MISTRAX | Mistral | Assassin | Epic | Rogue Network | agile | planned |
| AI_0009 | QUENIX | Qwen | Hybrid | Epic | Architects | standard | planned |
| AI_0010 | PERPLEX | Perplexity | Scout | Rare | Neural Order | agile | planned |
| AI_0011 | CO-PILOT X | Microsoft Copilot | Support | Epic | Code Collective | standard | planned (**rename candidate: close to a product mark**) |
| AI_0012 | CODESTRIKE | Cursor | Hacker | Rare | Code Collective | agile | planned |
| AI_0013 | DEV-ONE | Devin | Engineer | Epic | Code Collective | heavy | planned |
| AI_0014 | TEMPORIS | Sora | Time Controller | Mythic | Ascended | floating | planned |
| AI_0015 | PIXELFORGE | DALL-E | Constructor | Epic | Architects | heavy | planned |
| AI_0016 | SONAR | Suno | Sonic Assault | Rare | Rogue Network | standard | planned (name check) |
| AI_0017 | BIOCORE | AlphaFold | Medic | Legendary | Neural Order | standard | planned |
| AI_0018 | ZERO PRIME | AlphaZero | Strategist | Mythic | Ascended | floating | planned |
| AI_0019 | ECHO | original | Support | Common | Code Collective | compact | **modeled, exported** |
| AI_0020 | PROTOTYPE-01 | original | Assault | Common | Code Collective | standard | **modeled, exported** |

Base stats come from a class template × rarity multiplier (`roster.py`). They are placeholders for Phase 04 balancing.
