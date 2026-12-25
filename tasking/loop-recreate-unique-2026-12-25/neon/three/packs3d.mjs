/**
 * three/packs3d.mjs — Swappable Adult 20-34 Minimal 3D Design-Object Character Packs (Three.js Shared CDN)
 *
 * Character Gate (Cherie Dec 25):
 * - Target audience: adults 18-44 (peak 25-34), global.
 * - Cool minimal industrial design-objects (vinyl-toy matte ceramic / anodized obsidian / brushed chrome)
 *   with crisp recessed glass visor + geometric LED optics.
 * - ZERO baby proportions, ZERO big baby eyes, ZERO rosy cheeks, ZERO nursery pastel, ZERO borrowed IP.
 * - Packs: `design_matte`, `chrome_studio`, `none`
 * - Characters: `cubie`, `bolt`, `nib`, `sprout_v2`
 */

import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';

export const PACK_THEMES = {
  design_matte: {
    bodyColor: 0x1e2430,
    accentColor: 0x1ee6c8,
    rimColor: 0xf5a623,
    roughness: 0.34,
    metalness: 0.14,
    clearcoat: 0.38,
    visorColor: 0x070a10,
    eyeColor: 0x4df7ff,
    eyeEmissiveIntensity: 3.2,
  },
  chrome_studio: {
    bodyColor: 0x262a34,
    accentColor: 0xffd166,
    rimColor: 0xdbe4ee,
    roughness: 0.14,
    metalness: 0.92,
    clearcoat: 0.85,
    visorColor: 0x05060a,
    eyeColor: 0xfff3c4,
    eyeEmissiveIntensity: 3.6,
  },
};

/**
 * Creates a swappable 3D character rig with live animation controls:
 *   rig.update({ lookX, lookY, blink, alert, pulse, bounceY })
 */
export function createDesignCharacter3D({ packId = 'design_matte', charId = 'sprout_v2', scale = 1.0 } = {}) {
  const root = new THREE.Group();
  root.scale.setScalar(scale);

  if (packId === 'none') {
    // Architectural glowing obsidian/crystal focal monolith (no character face)
    const monoGeo = new THREE.OctahedronGeometry(0.92, 0);
    const monoMat = new THREE.MeshPhysicalMaterial({
      color: 0x101824,
      emissive: 0x18d8c8,
      emissiveIntensity: 1.35,
      roughness: 0.15,
      metalness: 0.82,
      clearcoat: 0.9,
    });
    const mesh = new THREE.Mesh(monoGeo, monoMat);
    mesh.castShadow = true;
    mesh.receiveShadow = true;
    root.add(mesh);
    return {
      group: root,
      update({ pulse = 0, bounceY = 0 } = {}) {
        mesh.position.y = bounceY;
        mesh.rotation.y = pulse * Math.PI * 0.5;
        monoMat.emissiveIntensity = 1.1 + 1.4 * pulse;
      },
    };
  }

  const theme = PACK_THEMES[packId] || PACK_THEMES.design_matte;

  const bodyMat = new THREE.MeshPhysicalMaterial({
    color: charId === 'sprout_v2' && packId === 'design_matte' ? 0x109e90 : theme.bodyColor,
    roughness: theme.roughness,
    metalness: theme.metalness,
    clearcoat: theme.clearcoat,
    clearcoatRoughness: 0.20,
  });

  const accentMat = new THREE.MeshPhysicalMaterial({
    color: theme.accentColor,
    emissive: theme.accentColor,
    emissiveIntensity: 0.25,
    roughness: 0.26,
    metalness: 0.62,
  });

  const visorMat = new THREE.MeshPhysicalMaterial({
    color: 0x04060a,
    roughness: 0.06,
    metalness: 0.78,
    clearcoat: 1.0,
    clearcoatRoughness: 0.05,
  });

  const eyeMat = new THREE.MeshStandardMaterial({
    color: theme.eyeColor,
    emissive: theme.eyeColor,
    emissiveIntensity: 2.1,
    roughness: 0.12,
    metalness: 0.1,
  });

  const bodyPivot = new THREE.Group();
  root.add(bodyPivot);

  // Sculpted chassis by character archetype (all crisp adult industrial silhouettes!)
  let chassis;
  let visorZ = 0.62;
  let visorY = 0.12;
  if (charId === 'cubie') {
    chassis = new THREE.Mesh(new RoundedBoxGeometry(1.38, 1.38, 1.24, 5, 0.24), bodyMat);
    visorZ = 0.59;
    visorY = 0.08;
  } else if (charId === 'bolt') {
    chassis = new THREE.Mesh(new THREE.CylinderGeometry(0.76, 0.76, 1.48, 6), bodyMat);
    visorZ = 0.64;
    visorY = 0.12;
  } else if (charId === 'nib') {
    chassis = new THREE.Mesh(new THREE.CylinderGeometry(0.56, 0.82, 1.56, 24), bodyMat);
    visorZ = 0.60;
    visorY = 0.18;
  } else {
    // sprout_v2: sleek matte teal/chrome capsule chassis with minimal top dual-fin antenna
    chassis = new THREE.Mesh(new THREE.CapsuleGeometry(0.68, 0.62, 12, 28), bodyMat);
    visorZ = 0.60;
    visorY = 0.16;
    const finGeo = new RoundedBoxGeometry(0.14, 0.42, 0.14, 3, 0.05);
    const finL = new THREE.Mesh(finGeo, accentMat);
    finL.position.set(-0.22, 1.04, 0.0);
    finL.rotation.z = 0.24;
    finL.castShadow = true;
    const finR = new THREE.Mesh(finGeo, accentMat);
    finR.position.set(0.22, 1.04, 0.0);
    finR.rotation.z = -0.24;
    finR.castShadow = true;
    bodyPivot.add(finL, finR);
  }
  chassis.castShadow = true;
  chassis.receiveShadow = true;
  bodyPivot.add(chassis);

  // Subtle metallic collar / waist bevel band
  const collar = new THREE.Mesh(new THREE.TorusGeometry(0.68, 0.06, 12, 32), accentMat);
  collar.rotation.x = Math.PI * 0.5;
  collar.position.y = -0.34;
  bodyPivot.add(collar);

  // Recessed obsidian glass visor band
  const visor = new THREE.Mesh(new RoundedBoxGeometry(0.96, 0.42, 0.20, 4, 0.12), visorMat);
  visor.position.set(0, visorY, visorZ);
  visor.castShadow = true;
  bodyPivot.add(visor);

  // Geometric horizontal LED optic pair (sharp adult attitude — no baby circles!)
  const eyeGeo = new RoundedBoxGeometry(0.22, 0.13, 0.06, 2, 0.04);
  const eyeL = new THREE.Mesh(eyeGeo, eyeMat);
  const eyeR = new THREE.Mesh(eyeGeo, eyeMat);
  eyeL.position.set(-0.22, visorY, visorZ + 0.09);
  eyeR.position.set(0.22, visorY, visorZ + 0.09);
  bodyPivot.add(eyeL, eyeR);

  // Subtle rim aura halo light attached to hero so it illuminates nearby crowd/bricks without blowing out exposure!
  const auraLight = new THREE.PointLight(theme.eyeColor, 1.6, 8.5, 1.8);
  auraLight.position.set(0, 0.25, 1.35);
  bodyPivot.add(auraLight);

  return {
    group: root,
    auraLight,
    update({ lookX = 0, lookY = 0, blink = 0, alert = 0, pulse = 0, bounceY = 0, tiltZ = 0 } = {}) {
      bodyPivot.position.y = bounceY;
      bodyPivot.rotation.y = lookX * 0.48;
      bodyPivot.rotation.x = -lookY * 0.24;
      bodyPivot.rotation.z = tiltZ;

      const eyeScaleY = Math.max(0.08, 1.0 - blink * 0.92 + alert * 0.42);
      const eyeScaleX = 1.0 + alert * 0.18;
      eyeL.scale.set(eyeScaleX, eyeScaleY, 1.0);
      eyeR.scale.set(eyeScaleX, eyeScaleY, 1.0);
      eyeL.position.x = -0.22 + lookX * 0.07;
      eyeR.position.x = 0.22 + lookX * 0.07;
      eyeL.position.y = visorY + lookY * 0.05;
      eyeR.position.y = visorY + lookY * 0.05;

      eyeMat.emissiveIntensity = 1.85 + pulse * 1.45 + alert * 0.95;
      auraLight.intensity = 1.4 + pulse * 1.8 + alert * 1.1;
    },
  };
}
