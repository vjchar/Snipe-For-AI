#!/usr/bin/env bash
# Builds the simulator place: layout checks -> Rojo build -> bake the map blockout into Workspace.
# Output: assets/roblox/SnipeForAI_Simulator.rbxl (generated; commit it so it can be opened without the toolchain). Needs rojo and lune on PATH.
set -euo pipefail
cd "$(dirname "$0")/../.."
lune run tests/simulator/map_layout.spec
mkdir -p assets/roblox
rojo build simulator.project.json -o assets/roblox/SnipeForAI_Simulator.rbxl
lune run tools/roblox/export_sim_map -- --bake assets/roblox/SnipeForAI_Simulator.rbxl
