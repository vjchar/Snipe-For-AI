#!/usr/bin/env bash
# Simulator map pipeline (MapConfig is the only source):
#   1. layout checks           tests/simulator/map_layout.spec
#   2. layout manifest + rbxm  assets/manifests/simulator/SimulatorMap_layout.json, assets/roblox/SimulatorMap_blockout.rbxm
#   3. Blender master map      assets/blender/simulator/SnipeForAI_MasterMap.blend, assets/exports/simulator/*.fbx
#                              (pass --render to also refresh assets/previews/simulator/*.png)
#   4. place file              rojo build + baked map -> assets/roblox/SnipeForAI_Simulator.rbxl
# Generated outputs are committed so they can be opened without the toolchain. Needs lune, rojo and bpy.
set -euo pipefail
cd "$(dirname "$0")/../.."
lune run tests/simulator/map_layout.spec
lune run tools/roblox/export_sim_map
python3 tools/blender/build_sim_map.py "$@" 2>&1 | grep -E "^(FBX round trip|Saved assets|rendered)" 
mkdir -p assets/roblox
rojo build simulator.project.json -o assets/roblox/SnipeForAI_Simulator.rbxl
lune run tools/roblox/export_sim_map -- --bake assets/roblox/SnipeForAI_Simulator.rbxl
