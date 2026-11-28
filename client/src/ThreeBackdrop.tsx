import { useEffect, useRef } from 'react';
import * as THREE from 'three';

/**
 * Spatial Silk & Luminous Ambient 3D Backdrop powered by Three.js.
 * Tuned to The Shri Ram Universal School, Hyderabad's official palette:
 * - Shri Deep Teal (#30736d)
 * - Soft Sage Mist (#66aba3)
 * - Heritage Warm Gold (#d9a726)
 */
export function ThreeBackdrop() {
  const hostRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const container = hostRef.current;
    if (!container) return;

    const prefersReduced =
      typeof window !== 'undefined' &&
      window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    if (prefersReduced) return;

    let renderer: THREE.WebGLRenderer;
    try {
      renderer = new THREE.WebGLRenderer({
        antialias: true,
        alpha: true,
        powerPreference: 'high-performance',
      });
    } catch {
      return;
    }

    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    renderer.setSize(window.innerWidth, window.innerHeight);
    renderer.setClearColor(0x000000, 0);
    container.appendChild(renderer.domElement);

    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(46, window.innerWidth / window.innerHeight, 0.1, 100);
    camera.position.set(0, 0, 15);

    scene.add(new THREE.AmbientLight(0xffffff, 1.05));
    const keyLight = new THREE.DirectionalLight(0xf2fbfa, 1.15);
    keyLight.position.set(9, 11, 10);
    scene.add(keyLight);

    const warmLight = new THREE.DirectionalLight(0xfff9e6, 0.8);
    warmLight.position.set(-10, -6, 8);
    scene.add(warmLight);

    const root = new THREE.Group();
    scene.add(root);

    // 1. Flowing Silk Ribbons (Shri Teal, Soft Sage, Heritage Gold)
    const ribbons = [
      { color: 0x30736d, yOffset: 3.6, zOffset: -3.8, amp: 0.78, freq: 0.28, phase: 0.2, opacity: 0.18 },
      { color: 0x66aba3, yOffset: 0.2, zOffset: -4.8, amp: 0.92, freq: 0.24, phase: 1.9, opacity: 0.16 },
      { color: 0xd9a726, yOffset: -3.4, zOffset: -4.1, amp: 0.65, freq: 0.31, phase: 3.5, opacity: 0.17 },
    ];

    const ribbonMeshes: Array<{ mesh: THREE.Mesh; phase: number }> = [];
    for (const cfg of ribbons) {
      const pts: THREE.Vector3[] = [];
      for (let i = 0; i <= 32; i++) {
        const t = i / 32;
        const x = (t - 0.5) * 30;
        const y = cfg.yOffset + Math.sin(x * cfg.freq + cfg.phase) * cfg.amp;
        const z = cfg.zOffset + Math.cos(x * 0.2 + cfg.phase) * 0.85;
        pts.push(new THREE.Vector3(x, y, z));
      }
      const curve = new THREE.CatmullRomCurve3(pts);
      const geom = new THREE.TubeGeometry(curve, 84, 0.075, 12, false);
      const mat = new THREE.MeshStandardMaterial({
        color: cfg.color,
        roughness: 0.3,
        metalness: 0.18,
        transparent: true,
        opacity: cfg.opacity,
      });
      const mesh = new THREE.Mesh(geom, mat);
      root.add(mesh);
      ribbonMeshes.push({ mesh, phase: cfg.phase });
    }

    // 2. Sculptural Orbital Rings & Frosted Glass Orbs around edges
    const shapes = [
      { kind: 'torus', pos: [-9.8, 4.1, -3.0], scale: 1.15, color: 0x30736d, speed: 0.22, wire: false },
      { kind: 'ico', pos: [10.1, 3.6, -3.5], scale: 0.95, color: 0xd9a726, speed: 0.26, wire: true },
      { kind: 'torus', pos: [-10.2, -3.5, -2.8], scale: 0.85, color: 0x66aba3, speed: 0.28, wire: true },
      { kind: 'sphere', pos: [9.8, -3.9, -3.2], scale: 0.88, color: 0x30736d, speed: 0.2, wire: false },
    ];

    const floaters: Array<{ mesh: THREE.Mesh; baseY: number; speed: number; phase: number }> = [];
    shapes.forEach((s, idx) => {
      const geom =
        s.kind === 'torus'
          ? new THREE.TorusGeometry(0.85, 0.11, 18, 56)
          : s.kind === 'ico'
            ? new THREE.IcosahedronGeometry(0.82, 0)
            : new THREE.SphereGeometry(0.75, 28, 28);
      const mat = new THREE.MeshStandardMaterial({
        color: s.color,
        roughness: 0.22,
        metalness: 0.25,
        transparent: true,
        opacity: s.wire ? 0.2 : 0.15,
        wireframe: s.wire,
      });
      const mesh = new THREE.Mesh(geom, mat);
      mesh.position.set(s.pos[0], s.pos[1], s.pos[2]);
      mesh.scale.setScalar(s.scale);
      root.add(mesh);
      floaters.push({ mesh, baseY: s.pos[1], speed: s.speed, phase: idx * 1.4 });
    });

    // 3. Soft Luminous Dust Particles
    const count = 88;
    const posArr = new Float32Array(count * 3);
    const colArr = new Float32Array(count * 3);
    const palette = [new THREE.Color(0x30736d), new THREE.Color(0x66aba3), new THREE.Color(0xd9a726)];

    for (let i = 0; i < count; i++) {
      posArr[i * 3] = (Math.random() - 0.5) * 30;
      posArr[i * 3 + 1] = (Math.random() - 0.5) * 18;
      posArr[i * 3 + 2] = (Math.random() - 0.5) * 9 - 3;
      const c = palette[i % palette.length];
      colArr[i * 3] = c.r;
      colArr[i * 3 + 1] = c.g;
      colArr[i * 3 + 2] = c.b;
    }

    const pGeom = new THREE.BufferGeometry();
    pGeom.setAttribute('position', new THREE.BufferAttribute(posArr, 3));
    pGeom.setAttribute('color', new THREE.BufferAttribute(colArr, 3));

    const canvas = document.createElement('canvas');
    canvas.width = 32;
    canvas.height = 32;
    const ctx = canvas.getContext('2d');
    if (ctx) {
      const g = ctx.createRadialGradient(16, 16, 1, 16, 16, 15);
      g.addColorStop(0, 'rgba(255,255,255,0.95)');
      g.addColorStop(0.5, 'rgba(255,255,255,0.45)');
      g.addColorStop(1, 'rgba(255,255,255,0)');
      ctx.fillStyle = g;
      ctx.fillRect(0, 0, 32, 32);
    }
    const pTex = new THREE.CanvasTexture(canvas);
    const pMat = new THREE.PointsMaterial({
      size: 0.22,
      map: pTex,
      vertexColors: true,
      transparent: true,
      opacity: 0.45,
      depthWrite: false,
    });
    const particles = new THREE.Points(pGeom, pMat);
    root.add(particles);

    const mouse = { x: 0, y: 0, tx: 0, ty: 0 };
    const onPointerMove = (e: PointerEvent) => {
      mouse.tx = (e.clientX / window.innerWidth - 0.5) * 2;
      mouse.ty = (e.clientY / window.innerHeight - 0.5) * 2;
    };
    window.addEventListener('pointermove', onPointerMove, { passive: true });

    const onResize = () => {
      camera.aspect = window.innerWidth / window.innerHeight;
      camera.updateProjectionMatrix();
      renderer.setSize(window.innerWidth, window.innerHeight);
    };
    window.addEventListener('resize', onResize);

    const startMs = performance.now();
    let rafId = 0;

    const animate = () => {
      rafId = requestAnimationFrame(animate);
      const t = (performance.now() - startMs) * 0.001;

      mouse.x += (mouse.tx - mouse.x) * 0.04;
      mouse.y += (mouse.ty - mouse.y) * 0.04;

      root.rotation.y = mouse.x * 0.075 + Math.sin(t * 0.12) * 0.025;
      root.rotation.x = mouse.y * 0.05 + Math.cos(t * 0.1) * 0.02;

      for (const f of floaters) {
        f.mesh.rotation.x = t * f.speed * 0.65;
        f.mesh.rotation.y = t * f.speed;
        f.mesh.position.y = f.baseY + Math.sin(t * 0.7 + f.phase) * 0.42;
      }

      for (const r of ribbonMeshes) {
        r.mesh.position.y = Math.sin(t * 0.45 + r.phase) * 0.26;
        r.mesh.rotation.z = Math.sin(t * 0.22 + r.phase) * 0.03;
      }

      particles.rotation.y = t * 0.02;
      particles.position.y = Math.sin(t * 0.3) * 0.22;

      renderer.render(scene, camera);
    };
    animate();

    return () => {
      cancelAnimationFrame(rafId);
      window.removeEventListener('pointermove', onPointerMove);
      window.removeEventListener('resize', onResize);
      pGeom.dispose();
      pMat.dispose();
      pTex.dispose();
      for (const r of ribbonMeshes) {
        r.mesh.geometry.dispose();
        (r.mesh.material as THREE.Material).dispose();
      }
      for (const f of floaters) {
        f.mesh.geometry.dispose();
        (f.mesh.material as THREE.Material).dispose();
      }
      renderer.dispose();
      if (renderer.domElement.parentNode === container) {
        container.removeChild(renderer.domElement);
      }
    };
  }, []);

  return <div ref={hostRef} className="three-backdrop" aria-hidden="true" />;
}
