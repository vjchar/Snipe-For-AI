# Character Bible

Phase 02 characters are original hard-surface robots. Each takes a *role* from a real AI product: what the product
does, turned into a class and a visual idea. None copies a product's logo, mark, colours-as-brand, mascot or name.
Product references live only in this documentation and in `CHARACTER_ROSTER.md` (for IP review). They never
appear in runtime data.

## Shared design language
- **Body.** A graphite inner mechanical body with visible actuators (knee and elbow hinges, ball joints, spine
  vertebrae, neck tendons). Thick armour shells sit over it, with panel splits on thighs and shins.
- **Signature pieces.** These carry the identity: helmet, reactor, pauldrons, back module, accessories. Silhouette
  first. Each character must be identifiable as a solid black silhouette (`*_silhouette.png`).
- **Superellipse exponent p.** Sets the shape vocabulary per faction:
  - Neural Order: ~2.6–3 (sculpted ceramic).
  - Rogue Network: < 2 (faceted).
  - Code Collective: ≥ 4 (industrial boxes).
  - Architects: crystal / octahedral.
- **Emissive roles** (energy / visor / holo) are always separate meshes, so Roblox can use Neon and Bloom.

## Factions
| Faction | Palette | Accents | Shape language |
|---|---|---|---|
| The Neural Order | pearl, ivory, silver, graphite | emerald, cyan, amber, violet | sculpted ceramic, layered plates, halos of modules |
| Rogue Network | dark metal, deep blue | crimson, white, cyan | faceted, asymmetric, spikes and shards |
| The Architects | crystal, iridescent violet, cobalt | magenta, cyan | floating geometry, rings, octahedra |
| Code Collective | steel, white | blue, orange, green | boxy, bolted, hardpoints, readable at small size |
| The Ascended | celestial white, gold | halo white | halos, wings (future roster) |

## Built characters (Phase 02)
| Character | Faction | Silhouette keys | Ultimate |
|---|---|---|---|
| NEXUS | Neural Order | twin swept crest fins; two-tier pauldrons; split pecs framing a diamond reactor (original shape, not a product logo); three floating neural modules; rear conduits; forearm holo display | ABSOLUTE INTELLIGENCE |
| CLARION | Neural Order | very wide three-tier flat pauldrons; tall helm with narrow amber slit and brow; single breastplate with concentric lens; bronze tabard; two kite shields orbiting the forearms | COGNITIVE SANCTUARY |
| GEMINIX | Architects | cobalt left / violet right; split helm with one lens per half; twin chest reactors; counter-rotating half-ring orbit modules; blade arm / emitter arm | TWIN REALITY |
| GRAVOX | Rogue Network | lean, long limbs, faceted black; asymmetric spike clusters (bigger on the right); diagonal slash visor; broken-ring unstable reactor; floating shards | CHAOS PROTOCOL |
| ABYSS-SEEK | Rogue Network | deep-sea hunter language: dorsal fin, multi-lens sensor cluster, gill slats, forearm fins, a sensor lure arcing over the head | DEEP NEURAL ANALYSIS |
| DREAMFORGE | Architects (Mythic) | no legs (hovering crystal spire), no arms (floating gauntlets), faceted head in a tilted ring, crystal crown, ten-shard aperture ring | INFINITE IMAGINATION |
| ECHO | Code Collective | compact; big round head; wide screen visor with eye lights; speaker ears with echo rings; antenna; backpack amplifier | ECHO FIELD |
| PROTOTYPE-01 | Code Collective | boxy steel; orange hazard-striped shoulder blocks; cage-grill helm; caged reactor; back rail with empty upgrade hardpoints | OVERCLOCK BURST |

Logo-avoidance rules applied:
- No hexagonal rosettes, starbursts, four-point stars, X shapes, whales or boats.
- No product colour pairs used as identity.

## Attachments (all characters)
Every built character carries these `ATT_<ID>_<Name>` sockets (bone + purpose stored on the empty, exported to the
manifest):
- `Head_Top`, `Chest_Reactor`, `Back`, `Ground`
- `LeftGrip` / `RightGrip`, `LeftFoot` / `RightFoot`
- `Ultimate_Field`
- Character-specific sockets: Float_*, Shield_*, Orbit_*, Shard_*, Lure, Aperture, Upgrade_* (empty hardpoints) and
  Holo_Projector.
