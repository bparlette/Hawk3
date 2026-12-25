/** character-packs/primitive_shapes/characters.js — HTML5 Canvas 2D Pack Entrypoint */
import { drawRigCharacterJS } from "../shared_rig.js";
import packMeta from "./pack.json" with { type: "json" };

export const PACK_META = packMeta;
export const CHARACTERS = packMeta.characters;

export function getCharacterForRole(role = "hero") {
  const cid = PACK_META.roles[role] || PACK_META.roles.hero;
  return CHARACTERS[cid];
}

export function drawCharacter(ctx, x, y, r, state = {}) {
  const spec = state.character_id ? (CHARACTERS[state.character_id] || getCharacterForRole(state.role)) : getCharacterForRole(state.role);
  drawRigCharacterJS(ctx, spec, x, y, r, state);
}
