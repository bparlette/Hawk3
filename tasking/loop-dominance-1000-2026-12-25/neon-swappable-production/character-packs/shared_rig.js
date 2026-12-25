/**
 * character-packs/shared_rig.js — Standalone HTML5 Canvas 2D Swappable Character Rig
 *
 * Mirrors shared_rig.py for Web/Canvas/Playwright workflows:
 * - Shared face rig with velocity-tracking pupils (vx, vy), blink, cheeks, impact (> <) face
 * - Full squash/stretch (squash_x, squash_y), rotation (angle), anomaly wrong-color highlight
 * - Optional sprite-sheet blit mode when state.spriteImage & state.spriteFrame are provided
 */

export const INK = "#1A1822";

export function roundedRectPath(ctx, x, y, w, h, rad) {
  const r = Math.max(0, Math.min(rad, w * 0.5, h * 0.5));
  ctx.beginPath();
  ctx.moveTo(x + r, y);
  ctx.arcTo(x + w, y, x + w, y + h, r);
  ctx.arcTo(x + w, y + h, x, y + h, r);
  ctx.arcTo(x, y + h, x, y, r);
  ctx.arcTo(x, y, x + w, y, r);
  ctx.closePath();
}

export function traceBodySilhouette(ctx, style, r) {
  if (["cube", "nori", "dice_cube", "lifter_block", "crusty"].includes(style)) {
    const s = r * 1.78;
    roundedRectPath(ctx, -s * 0.5, -s * 0.5, s, s, r * 0.38);
  } else if (["droplet", "gloop", "mercury_drop"].includes(style)) {
    ctx.beginPath();
    ctx.moveTo(0.18 * r, -1.04 * r);
    ctx.bezierCurveTo(0.36 * r, -1.02 * r, 0.28 * r, -0.78 * r, 0.52 * r, -0.60 * r);
    ctx.bezierCurveTo(0.98 * r, -0.25 * r, 1.04 * r, 0.42 * r, 0.78 * r, 0.78 * r);
    ctx.bezierCurveTo(0.48 * r, 1.04 * r, -0.48 * r, 1.04 * r, -0.80 * r, 0.78 * r);
    ctx.bezierCurveTo(-1.05 * r, 0.42 * r, -0.96 * r, -0.32 * r, -0.44 * r, -0.74 * r);
    ctx.bezierCurveTo(-0.18 * r, -0.95 * r, 0.02 * r, -1.05 * r, 0.18 * r, -1.04 * r);
    ctx.closePath();
  } else if (style === "star") {
    ctx.beginPath();
    for (let i = 0; i < 10; i++) {
      const rr = i % 2 === 0 ? r * 1.06 : r * 0.58;
      const a = -Math.PI * 0.5 + (i * Math.PI) / 5;
      const px = Math.cos(a) * rr, py = Math.sin(a) * rr;
      if (i === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
    }
    ctx.closePath();
  } else if (["sprout_bot", "capsule_bot", "buzz"].includes(style)) {
    roundedRectPath(ctx, -0.86 * r, -0.94 * r, 1.72 * r, 1.88 * r, 0.74 * r);
  } else {
    ctx.beginPath();
    ctx.arc(0, 0, r * 0.96, 0, Math.PI * 2);
    ctx.closePath();
  }
}

export function drawRigCharacterJS(ctx, charSpec, x, y, r, state = {}) {
  if (state.spriteImage && state.spriteFrame) {
    const f = state.spriteFrame;
    const scale = (r * 2.1) / f.width;
    ctx.save();
    ctx.translate(x, y);
    ctx.rotate(state.angle || 0);
    ctx.scale((state.squash_x || 1) * scale, (state.squash_y || 1) * scale);
    ctx.drawImage(state.spriteImage, f.x, f.y, f.width, f.height, -f.width * 0.5, -f.height * 0.5, f.width, f.height);
    ctx.restore();
    return;
  }

  const sx = state.squash_x ?? 1.0;
  const sy = state.squash_y ?? 1.0;
  const ang = state.angle ?? 0.0;
  const fill = state.anomaly ? "#FD5776" : (charSpec.primary_color || "#7CF0BD");
  const lw = Math.max(2, r * 0.095);
  const style = charSpec.body_style || "circle";

  ctx.save();
  ctx.translate(x, y);
  ctx.rotate(ang);
  ctx.scale(sx, sy);

  traceBodySilhouette(ctx, style, r);
  ctx.fillStyle = fill;
  ctx.fill();
  ctx.lineWidth = lw;
  ctx.lineJoin = "round";
  ctx.strokeStyle = INK;
  ctx.stroke();

  // Top-left glossy specular pill
  ctx.save();
  ctx.translate(-0.34 * r, -0.46 * r);
  ctx.rotate(-0.52);
  ctx.scale(0.24 * r, 0.11 * r);
  ctx.beginPath();
  ctx.arc(0, 0, 1, 0, Math.PI * 2);
  ctx.restore();
  ctx.fillStyle = "rgba(255,255,255,0.62)";
  ctx.fill();

  // Shared Face Rig: velocity pupils, cheeks, blink, impact
  const vx = state.vx || 0, vy = state.vy || 0;
  const vmag = Math.hypot(vx, vy) || 1;
  const lx = (vx / vmag) * Math.min(1, vmag / 12) * 0.08 * r;
  const ly = (vy / vmag) * Math.min(1, vmag / 12) * 0.08 * r;
  const blink = state.blink || 0;
  const impact = (state.impact || 0) > 0.45 || state.expression === "impact";
  const eyeDx = 0.34 * r, eyeY = -0.06 * r, eyeR = 0.22 * r;

  for (const s of [-1, 1]) {
    ctx.beginPath();
    ctx.ellipse(s * (eyeDx + 0.08 * r), eyeY + 0.24 * r, 0.14 * r, 0.085 * r, 0, 0, Math.PI * 2);
    ctx.fillStyle = "rgba(255,117,133,0.75)";
    ctx.fill();

    const ex = s * eyeDx;
    if (impact) {
      ctx.beginPath();
      ctx.moveTo(ex - s * eyeR * 0.7, eyeY - eyeR * 0.65);
      ctx.lineTo(ex + s * eyeR * 0.55, eyeY);
      ctx.lineTo(ex - s * eyeR * 0.7, eyeY + eyeR * 0.65);
      ctx.strokeStyle = INK;
      ctx.lineWidth = lw * 1.15;
      ctx.stroke();
    } else if (blink > 0.65 || state.expression === "sleepy") {
      ctx.beginPath();
      ctx.arc(ex, eyeY, eyeR * 0.75, 0.15 * Math.PI, 0.85 * Math.PI);
      ctx.strokeStyle = INK;
      ctx.lineWidth = lw * 1.1;
      ctx.stroke();
    } else {
      ctx.beginPath();
      ctx.arc(ex, eyeY, eyeR, 0, Math.PI * 2);
      ctx.fillStyle = INK;
      ctx.fill();
      ctx.beginPath();
      ctx.arc(ex - eyeR * 0.28 + lx, eyeY - eyeR * 0.28 + ly, eyeR * 0.34, 0, Math.PI * 2);
      ctx.fillStyle = "#FFFFFF";
      ctx.fill();
    }
  }

  ctx.beginPath();
  ctx.arc(0, eyeY + 0.20 * r, 0.16 * r, 0.1 * Math.PI, 0.9 * Math.PI);
  ctx.strokeStyle = INK;
  ctx.lineWidth = lw * 0.85;
  ctx.stroke();
  ctx.restore();
}
