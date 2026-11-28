/**
 * Interactive Department-Wise & Org Structure Knowledge Graph for TSUS Hyderabad.
 * - Desktop (> 768px): Defaults to Force-Directed Visual Network with left filter panel & 1-click switch to Department Map.
 * - Mobile (<= 768px): Defaults to thumb-friendly Department Explorer Map with horizontal department pills & clickable linked topics,
 *   plus 1-tap switch to auto-fitted Visual Network canvas!
 */

import { AnimatePresence, motion } from 'framer-motion';
import {
  ArrowUpRight,
  ChevronRight,
  Crosshair,
  Eye,
  LayoutGrid,
  Link2,
  Maximize2,
  Minimize2,
  Network,
  Search,
  SlidersHorizontal,
  X,
  ZoomIn,
  ZoomOut,
} from 'lucide-react';
import { memo, useCallback, useEffect, useMemo, useRef, useState } from 'react';

export interface GraphGroup {
  id: string;
  label: string;
  color: string;
  folder: string;
}

export interface GraphEdgeType {
  id: string;
  label: string;
  color: string;
}

export interface GraphNodeData {
  id: string;
  label: string;
  group: string;
  tier: string;
  size: number;
  summary: string;
  query: string;
}

export interface GraphEdgeData {
  source: string;
  target: string;
  type: string;
}

export interface KnowledgeGraphPayload {
  title: string;
  focus?: string;
  groups: GraphGroup[];
  edgeTypes: GraphEdgeType[];
  nodes: GraphNodeData[];
  edges: GraphEdgeData[];
}

interface SimNode extends GraphNodeData {
  x: number;
  y: number;
  vx: number;
  vy: number;
  degree: number;
  radius: number;
}

interface SchoolGraphProps {
  rawJson: string;
  onAskNode: (node: GraphNodeData) => void;
}

export const SchoolKnowledgeGraph = memo(function SchoolKnowledgeGraph({
  rawJson,
  onAskNode,
}: SchoolGraphProps) {
  const payload = useMemo<KnowledgeGraphPayload | null>(() => {
    try {
      return JSON.parse(rawJson) as KnowledgeGraphPayload;
    } catch {
      return null;
    }
  }, [rawJson]);

  const isMobileViewport = () => (typeof window !== 'undefined' ? window.innerWidth <= 768 : false);

  const containerRef = useRef<HTMLDivElement>(null);
  const canvasRef = useRef<HTMLCanvasElement>(null);

  // Mobile defaults to thumb-friendly Department Map; Desktop defaults to Interactive Network Canvas
  const [viewMode, setViewMode] = useState<'network' | 'explorer'>(() =>
    isMobileViewport() ? 'explorer' : 'network',
  );
  const [mobileDeptFilter, setMobileDeptFilter] = useState<string>('all');
  const [expandedNodeId, setExpandedNodeId] = useState<string | null>('tsus_hub');

  const [searchQuery, setSearchQuery] = useState('');
  const [sidebarOpen, setSidebarOpen] = useState(() => !isMobileViewport());
  const [isFullscreen, setIsFullscreen] = useState(false);
  const [showAuras, setShowAuras] = useState(true);
  const [showArrows, setShowArrows] = useState(true);
  const [showLabels, setShowLabels] = useState(true);
  const [selectedNodeId, setSelectedNodeId] = useState<string | null>(null);
  const [hoveredNodeId, setHoveredNodeId] = useState<string | null>(null);

  const [enabledGroups, setEnabledGroups] = useState<Record<string, boolean>>(() => {
    const map: Record<string, boolean> = {};
    if (payload) {
      for (const g of payload.groups) map[g.id] = true;
    }
    return map;
  });

  const [enabledEdges, setEnabledEdges] = useState<Record<string, boolean>>(() => {
    const map: Record<string, boolean> = {};
    if (payload) {
      for (const e of payload.edgeTypes) map[e.id] = true;
    }
    return map;
  });

  useEffect(() => {
    if (!payload) return;
    if (payload.focus && payload.focus !== 'all') {
      const next: Record<string, boolean> = {};
      for (const g of payload.groups) {
        next[g.id] = g.id === payload.focus || g.id === 'core';
      }
      setEnabledGroups(next);
      setMobileDeptFilter(payload.focus);
    }
  }, [payload]);

  const groupMap = useMemo(() => {
    const m = new Map<string, GraphGroup>();
    payload?.groups.forEach((g) => m.set(g.id, g));
    return m;
  }, [payload]);

  const edgeTypeMap = useMemo(() => {
    const m = new Map<string, GraphEdgeType>();
    payload?.edgeTypes.forEach((et) => m.set(et.id, et));
    return m;
  }, [payload]);

  const nodeMap = useMemo(() => {
    const m = new Map<string, GraphNodeData>();
    payload?.nodes.forEach((n) => m.set(n.id, n));
    return m;
  }, [payload]);

  const getInitialScale = () => (isMobileViewport() ? 0.46 : 0.9);
  const simNodesRef = useRef<SimNode[]>([]);
  const nodeLookupRef = useRef<Map<string, SimNode>>(new Map());
  const cameraRef = useRef({
    x: 0,
    y: 0,
    scale: getInitialScale(),
    tx: 0,
    ty: 0,
    tScale: getInitialScale(),
  });
  const dragRef = useRef<{
    mode: 'none' | 'pan' | 'node';
    node: SimNode | null;
    startX: number;
    startY: number;
    camStartX: number;
    camStartY: number;
    moved: boolean;
  }>({ mode: 'none', node: null, startX: 0, startY: 0, camStartX: 0, camStartY: 0, moved: false });

  // Pre-settle balanced constellation layout
  useEffect(() => {
    if (!payload) return;
    const deg = new Map<string, number>();
    for (const e of payload.edges) {
      deg.set(e.source, (deg.get(e.source) || 0) + 1);
      deg.set(e.target, (deg.get(e.target) || 0) + 1);
    }

    const groupAngles = new Map<string, number>();
    const nonCore = payload.groups.filter((g) => g.id !== 'core');
    nonCore.forEach((g, idx) => {
      groupAngles.set(g.id, (idx / Math.max(1, nonCore.length)) * Math.PI * 2 - Math.PI / 2);
    });

    const groupCounters = new Map<string, number>();
    const simNodes: SimNode[] = payload.nodes.map((n) => {
      const idxInGroup = groupCounters.get(n.group) || 0;
      groupCounters.set(n.group, idxInGroup + 1);
      const d = deg.get(n.id) || 1;
      const radius = Math.max(5.5, Math.min(18, n.size * 0.72 + Math.sqrt(d) * 1.15));

      let x = 0;
      let y = 0;
      if (n.id === 'tsus_hub') {
        x = 0;
        y = 0;
      } else if (n.group === 'core') {
        const a = idxInGroup * 2.1;
        x = Math.cos(a) * 90;
        y = Math.sin(a) * 90;
      } else {
        const baseA = groupAngles.get(n.group) || 0;
        const spread = (idxInGroup - 3) * 0.19;
        const dist = idxInGroup === 0 ? 180 : 250 + (idxInGroup % 3) * 58;
        x = Math.cos(baseA + spread) * dist;
        y = Math.sin(baseA + spread) * dist;
      }
      return { ...n, x, y, vx: 0, vy: 0, degree: d, radius };
    });

    const lookup = new Map<string, SimNode>();
    simNodes.forEach((sn) => lookup.set(sn.id, sn));

    for (let step = 0; step < 110; step++) {
      for (let i = 0; i < simNodes.length; i++) {
        const a = simNodes[i];
        a.vx += -a.x * 0.0022;
        a.vy += -a.y * 0.0022;
        for (let j = i + 1; j < simNodes.length; j++) {
          const b = simNodes[j];
          const dx = b.x - a.x;
          const dy = b.y - a.y;
          const distSq = dx * dx + dy * dy + 16;
          const dist = Math.sqrt(distSq);
          const f = (a.group === b.group ? 1350 : 2500) / distSq;
          const fx = (dx / dist) * f;
          const fy = (dy / dist) * f;
          a.vx -= fx;
          a.vy -= fy;
          b.vx += fx;
          b.vy += fy;
        }
      }
      for (const e of payload.edges) {
        const s = lookup.get(e.source);
        const t = lookup.get(e.target);
        if (!s || !t) continue;
        const dx = t.x - s.x;
        const dy = t.y - s.y;
        const dist = Math.sqrt(dx * dx + dy * dy) || 1;
        const ideal = s.id === 'tsus_hub' || t.id === 'tsus_hub' ? 175 : s.group === t.group ? 86 : 155;
        const pull = (dist - ideal) * 0.022;
        const fx = (dx / dist) * pull;
        const fy = (dy / dist) * pull;
        s.vx += fx;
        s.vy += fy;
        t.vx -= fx;
        t.vy -= fy;
      }
      for (const n of simNodes) {
        if (n.id === 'tsus_hub') {
          n.x *= 0.85;
          n.y *= 0.85;
          n.vx = 0;
          n.vy = 0;
        } else {
          n.vx *= 0.82;
          n.vy *= 0.82;
          n.x += n.vx;
          n.y += n.vy;
        }
      }
    }

    simNodesRef.current = simNodes;
    nodeLookupRef.current = lookup;
  }, [payload]);

  const screenToWorld = useCallback((sx: number, sy: number, w: number, h: number) => {
    const cam = cameraRef.current;
    return {
      x: (sx - w / 2) / cam.scale + cam.x,
      y: (sy - h / 2) / cam.scale + cam.y,
    };
  }, []);

  const focusCameraOnNode = useCallback((nodeId: string) => {
    const node = nodeLookupRef.current.get(nodeId);
    if (!node) return;
    setSelectedNodeId(nodeId);
    cameraRef.current.tx = node.x;
    cameraRef.current.ty = node.y;
    cameraRef.current.tScale = Math.max(cameraRef.current.tScale, isMobileViewport() ? 0.95 : 1.25);
  }, []);

  const resetCamera = useCallback(() => {
    setSelectedNodeId(null);
    setSearchQuery('');
    cameraRef.current.tx = 0;
    cameraRef.current.ty = 0;
    cameraRef.current.tScale = getInitialScale();
  }, []);

  const zoomBy = useCallback((factor: number) => {
    cameraRef.current.tScale = Math.max(0.32, Math.min(2.6, cameraRef.current.tScale * factor));
  }, []);

  const visibleState = useMemo(() => {
    if (!payload) {
      return { visibleNodeIds: new Set<string>(), visibleEdges: [] as GraphEdgeData[], matchingSearch: new Set<string>() };
    }
    const q = searchQuery.trim().toLowerCase();
    const visibleNodeIds = new Set<string>();
    const matchingSearch = new Set<string>();

    for (const n of payload.nodes) {
      if (enabledGroups[n.group]) {
        visibleNodeIds.add(n.id);
        if (
          q &&
          (n.label.toLowerCase().includes(q) ||
            n.tier.toLowerCase().includes(q) ||
            n.summary.toLowerCase().includes(q))
        ) {
          matchingSearch.add(n.id);
        }
      }
    }

    const visibleEdges = payload.edges.filter(
      (e) => enabledEdges[e.type] && visibleNodeIds.has(e.source) && visibleNodeIds.has(e.target),
    );
    return { visibleNodeIds, visibleEdges, matchingSearch };
  }, [payload, enabledGroups, enabledEdges, searchQuery]);

  const focusNeighbors = useMemo(() => {
    const activeId = hoveredNodeId || selectedNodeId;
    if (!activeId) return null;
    const neighbors = new Set<string>([activeId]);
    for (const e of visibleState.visibleEdges) {
      if (e.source === activeId) neighbors.add(e.target);
      if (e.target === activeId) neighbors.add(e.source);
    }
    return { activeId, neighbors };
  }, [hoveredNodeId, selectedNodeId, visibleState.visibleEdges]);

  // Precompute links per node for Explorer Map & Inspector
  const linksByNode = useMemo(() => {
    const map = new Map<
      string,
      Array<{ node: GraphNodeData; edgeLabel: string; color: string; direction: 'out' | 'in' }>
    >();
    if (!payload) return map;
    for (const n of payload.nodes) map.set(n.id, []);
    for (const e of payload.edges) {
      const et = edgeTypeMap.get(e.type);
      const sNode = nodeMap.get(e.source);
      const tNode = nodeMap.get(e.target);
      if (sNode && tNode) {
        map.get(e.source)?.push({
          node: tNode,
          edgeLabel: et?.label || e.type,
          color: et?.color || '#38bdf8',
          direction: 'out',
        });
        map.get(e.target)?.push({
          node: sNode,
          edgeLabel: et?.label || e.type,
          color: et?.color || '#38bdf8',
          direction: 'in',
        });
      }
    }
    return map;
  }, [payload, edgeTypeMap, nodeMap]);

  // Filtered nodes for Mobile / Explorer Map mode
  const explorerNodes = useMemo(() => {
    if (!payload) return [];
    const q = searchQuery.trim().toLowerCase();
    return payload.nodes.filter((n) => {
      if (mobileDeptFilter !== 'all' && n.group !== mobileDeptFilter) return false;
      if (q) {
        return (
          n.label.toLowerCase().includes(q) ||
          n.tier.toLowerCase().includes(q) ||
          n.summary.toLowerCase().includes(q)
        );
      }
      return true;
    });
  }, [payload, mobileDeptFilter, searchQuery]);

  // Canvas Render Loop (only active when viewMode === 'network')
  useEffect(() => {
    if (viewMode !== 'network') return;
    const canvas = canvasRef.current;
    if (!canvas || !payload) return;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    let rafId = 0;
    const dpr = Math.min(window.devicePixelRatio || 1, 2);

    const resize = () => {
      const parent = canvas.parentElement;
      if (!parent) return;
      const w = parent.clientWidth;
      const h = parent.clientHeight;
      canvas.width = Math.max(1, Math.floor(w * dpr));
      canvas.height = Math.max(1, Math.floor(h * dpr));
      canvas.style.width = `${w}px`;
      canvas.style.height = `${h}px`;
    };
    resize();
    const ro = new ResizeObserver(resize);
    if (canvas.parentElement) ro.observe(canvas.parentElement);

    const render = () => {
      rafId = requestAnimationFrame(render);
      const w = canvas.width / dpr;
      const h = canvas.height / dpr;
      if (w < 10 || h < 10) return;

      const cam = cameraRef.current;
      cam.x += (cam.tx - cam.x) * 0.14;
      cam.y += (cam.ty - cam.y) * 0.14;
      cam.scale += (cam.tScale - cam.scale) * 0.14;

      const nodes = simNodesRef.current;
      const lookup = nodeLookupRef.current;

      if (dragRef.current.mode === 'node' && dragRef.current.node) {
        for (const e of visibleState.visibleEdges) {
          const s = lookup.get(e.source);
          const t = lookup.get(e.target);
          if (!s || !t) continue;
          const dx = t.x - s.x;
          const dy = t.y - s.y;
          const dist = Math.sqrt(dx * dx + dy * dy) || 1;
          const ideal = s.group === t.group ? 92 : 155;
          const pull = (dist - ideal) * 0.012;
          const fx = (dx / dist) * pull;
          const fy = (dy / dist) * pull;
          if (s !== dragRef.current.node) { s.vx += fx; s.vy += fy; }
          if (t !== dragRef.current.node) { t.vx -= fx; t.vy -= fy; }
        }
        for (const n of nodes) {
          if (n === dragRef.current.node) continue;
          n.vx *= 0.84;
          n.vy *= 0.84;
          n.x += n.vx;
          n.y += n.vy;
        }
      }

      ctx.save();
      ctx.scale(dpr, dpr);

      const bg = ctx.createRadialGradient(w * 0.52, h * 0.48, 20, w * 0.5, h * 0.5, Math.max(w, h) * 0.72);
      bg.addColorStop(0, '#181c24');
      bg.addColorStop(1, '#0e1015');
      ctx.fillStyle = bg;
      ctx.fillRect(0, 0, w, h);

      ctx.fillStyle = 'rgba(255,255,255,0.035)';
      const step = 36 * cam.scale;
      if (step > 14) {
        const offX = ((w / 2 - cam.x * cam.scale) % step + step) % step;
        const offY = ((h / 2 - cam.y * cam.scale) % step + step) % step;
        for (let gx = offX; gx < w; gx += step) {
          for (let gy = offY; gy < h; gy += step) {
            ctx.fillRect(gx, gy, 1.2, 1.2);
          }
        }
      }

      ctx.translate(w / 2, h / 2);
      ctx.scale(cam.scale, cam.scale);
      ctx.translate(-cam.x, -cam.y);

      if (showAuras) {
        const byGroup = new Map<string, SimNode[]>();
        for (const n of nodes) {
          if (!visibleState.visibleNodeIds.has(n.id)) continue;
          const arr = byGroup.get(n.group) || [];
          arr.push(n);
          byGroup.set(n.group, arr);
        }
        for (const [gid, gNodes] of byGroup.entries()) {
          if (gNodes.length < 2) continue;
          let cx = 0;
          let cy = 0;
          for (const n of gNodes) { cx += n.x; cy += n.y; }
          cx /= gNodes.length;
          cy /= gNodes.length;
          let maxR = 60;
          for (const n of gNodes) {
            const d = Math.hypot(n.x - cx, n.y - cy) + 46;
            if (d > maxR) maxR = d;
          }
          const grpColor = groupMap.get(gid)?.color || '#38bdf8';
          const grad = ctx.createRadialGradient(cx, cy, 8, cx, cy, Math.min(maxR, 240));
          grad.addColorStop(0, `${grpColor}1e`);
          grad.addColorStop(0.65, `${grpColor}0a`);
          grad.addColorStop(1, `${grpColor}00`);
          ctx.fillStyle = grad;
          ctx.beginPath();
          ctx.arc(cx, cy, Math.min(maxR, 240), 0, Math.PI * 2);
          ctx.fill();
        }
      }

      const hasSearch = searchQuery.trim().length > 0;

      for (const e of visibleState.visibleEdges) {
        const s = lookup.get(e.source);
        const t = lookup.get(e.target);
        if (!s || !t) continue;
        const eColor = edgeTypeMap.get(e.type)?.color || '#64748b';
        const isHighlighted =
          focusNeighbors
            ? e.source === focusNeighbors.activeId || e.target === focusNeighbors.activeId
            : hasSearch
              ? visibleState.matchingSearch.has(e.source) || visibleState.matchingSearch.has(e.target)
              : false;
        const dimmed = (focusNeighbors && !isHighlighted) || (hasSearch && !isHighlighted);

        const mx = (s.x + t.x) / 2;
        const my = (s.y + t.y) / 2;
        const dx = t.x - s.x;
        const dy = t.y - s.y;
        const dist = Math.hypot(dx, dy) || 1;
        const curveOffset = Math.min(22, dist * 0.09);
        const cx = mx - (dy / dist) * curveOffset;
        const cy = my + (dx / dist) * curveOffset;

        ctx.beginPath();
        ctx.moveTo(s.x, s.y);
        ctx.quadraticCurveTo(cx, cy, t.x, t.y);
        ctx.strokeStyle = eColor;
        ctx.globalAlpha = dimmed ? 0.1 : isHighlighted ? 0.92 : 0.44;
        ctx.lineWidth = isHighlighted ? 2.1 / cam.scale : 1.15 / cam.scale;
        ctx.stroke();

        if (showArrows && !dimmed) {
          const angle = Math.atan2(t.y - cy, t.x - cx);
          const tipDist = t.radius + 3.5;
          const ax = t.x - Math.cos(angle) * tipDist;
          const ay = t.y - Math.sin(angle) * tipDist;
          const aLen = isHighlighted ? 7.5 : 5.5;
          ctx.beginPath();
          ctx.moveTo(ax, ay);
          ctx.lineTo(ax - aLen * Math.cos(angle - 0.45), ay - aLen * Math.sin(angle - 0.45));
          ctx.lineTo(ax - aLen * Math.cos(angle + 0.45), ay - aLen * Math.sin(angle + 0.45));
          ctx.closePath();
          ctx.fillStyle = eColor;
          ctx.globalAlpha = isHighlighted ? 0.95 : 0.65;
          ctx.fill();
        }
      }

      ctx.globalAlpha = 1;

      for (const n of nodes) {
        if (!visibleState.visibleNodeIds.has(n.id)) continue;
        const gColor = groupMap.get(n.group)?.color || '#38bdf8';
        const isActive = n.id === selectedNodeId || n.id === hoveredNodeId;
        const isNeighbor = focusNeighbors ? focusNeighbors.neighbors.has(n.id) : true;
        const isSearchMatch = hasSearch ? visibleState.matchingSearch.has(n.id) : true;
        const dimmed = (focusNeighbors && !isNeighbor) || (hasSearch && !isSearchMatch);

        if ((isActive || n.size >= 15 || (hasSearch && isSearchMatch)) && !dimmed) {
          ctx.beginPath();
          ctx.arc(n.x, n.y, n.radius + (isActive ? 9 : 5), 0, Math.PI * 2);
          ctx.fillStyle = `${gColor}${isActive ? '44' : '22'}`;
          ctx.fill();
        }

        ctx.beginPath();
        ctx.arc(n.x, n.y, n.radius, 0, Math.PI * 2);
        ctx.fillStyle = gColor;
        ctx.globalAlpha = dimmed ? 0.16 : 1;
        ctx.fill();

        if (isActive) {
          ctx.lineWidth = 2.4 / cam.scale;
          ctx.strokeStyle = '#ffffff';
          ctx.stroke();
        }

        const shouldDrawLabel =
          showLabels &&
          !dimmed &&
          (isActive ||
            (focusNeighbors && isNeighbor) ||
            (hasSearch && isSearchMatch) ||
            n.size >= 14 ||
            cam.scale >= 0.8);

        if (shouldDrawLabel) {
          const fontSize = Math.max(9.5, Math.min(13.5, (n.size >= 15 ? 12.2 : 10.2) / Math.pow(cam.scale, 0.25)));
          ctx.font = `${isActive || n.size >= 15 ? 700 : 500} ${fontSize}px Inter, system-ui, sans-serif`;
          ctx.textAlign = 'center';
          ctx.textBaseline = 'top';
          const textY = n.y + n.radius + 4;

          ctx.lineWidth = 3.2 / cam.scale;
          ctx.strokeStyle = 'rgba(14, 16, 21, 0.88)';
          ctx.strokeText(n.label, n.x, textY);

          ctx.fillStyle = isActive ? '#ffffff' : 'rgba(236, 242, 248, 0.94)';
          ctx.fillText(n.label, n.x, textY);
        }
        ctx.globalAlpha = 1;
      }

      ctx.restore();
    };

    rafId = requestAnimationFrame(render);
    return () => {
      cancelAnimationFrame(rafId);
      ro.disconnect();
    };
  }, [viewMode, payload, visibleState, focusNeighbors, hoveredNodeId, selectedNodeId, showAuras, showArrows, showLabels, searchQuery, groupMap, edgeTypeMap]);

  const findNodeAt = useCallback(
    (clientX: number, clientY: number): SimNode | null => {
      const canvas = canvasRef.current;
      if (!canvas) return null;
      const rect = canvas.getBoundingClientRect();
      const world = screenToWorld(clientX - rect.left, clientY - rect.top, rect.width, rect.height);
      let closest: SimNode | null = null;
      let minDist = Infinity;
      for (const n of simNodesRef.current) {
        if (!visibleState.visibleNodeIds.has(n.id)) continue;
        const d = Math.hypot(n.x - world.x, n.y - world.y);
        const hitR = n.radius + (isMobileViewport() ? 16 : 10) / cameraRef.current.scale;
        if (d <= hitR && d < minDist) {
          minDist = d;
          closest = n;
        }
      }
      return closest;
    },
    [screenToWorld, visibleState.visibleNodeIds],
  );

  const onPointerDown = (e: React.PointerEvent<HTMLCanvasElement>) => {
    e.currentTarget.setPointerCapture(e.pointerId);
    const hit = findNodeAt(e.clientX, e.clientY);
    dragRef.current = {
      mode: hit ? 'node' : 'pan',
      node: hit,
      startX: e.clientX,
      startY: e.clientY,
      camStartX: cameraRef.current.tx,
      camStartY: cameraRef.current.ty,
      moved: false,
    };
  };

  const onPointerMove = (e: React.PointerEvent<HTMLCanvasElement>) => {
    const d = dragRef.current;
    if (d.mode === 'none') {
      const hit = findNodeAt(e.clientX, e.clientY);
      setHoveredNodeId(hit ? hit.id : null);
      if (canvasRef.current) canvasRef.current.style.cursor = hit ? 'pointer' : 'grab';
      return;
    }

    const dx = e.clientX - d.startX;
    const dy = e.clientY - d.startY;
    if (Math.hypot(dx, dy) > 4) d.moved = true;

    if (d.mode === 'pan') {
      cameraRef.current.tx = d.camStartX - dx / cameraRef.current.scale;
      cameraRef.current.ty = d.camStartY - dy / cameraRef.current.scale;
      cameraRef.current.x = cameraRef.current.tx;
      cameraRef.current.y = cameraRef.current.ty;
    } else if (d.mode === 'node' && d.node && canvasRef.current) {
      const rect = canvasRef.current.getBoundingClientRect();
      const world = screenToWorld(e.clientX - rect.left, e.clientY - rect.top, rect.width, rect.height);
      d.node.x = world.x;
      d.node.y = world.y;
      d.node.vx = 0;
      d.node.vy = 0;
    }
  };

  const onPointerUp = (e: React.PointerEvent<HTMLCanvasElement>) => {
    const d = dragRef.current;
    if (!d.moved) {
      setSelectedNodeId(d.node ? d.node.id : null);
    }
    dragRef.current.mode = 'none';
    dragRef.current.node = null;
    if (e.currentTarget.hasPointerCapture(e.pointerId)) {
      e.currentTarget.releasePointerCapture(e.pointerId);
    }
  };

  const onWheel = (e: React.WheelEvent<HTMLCanvasElement>) => {
    e.preventDefault();
    const factor = e.deltaY < 0 ? 1.12 : 0.89;
    cameraRef.current.tScale = Math.max(0.32, Math.min(2.8, cameraRef.current.tScale * factor));
  };

  if (!payload) return null;

  const selectedNode = selectedNodeId ? nodeMap.get(selectedNodeId) || null : null;
  const selectedLinks = selectedNode ? linksByNode.get(selectedNode.id) || [] : [];

  const toggleGroup = (id: string) => {
    setEnabledGroups((prev) => ({ ...prev, [id]: !prev[id] }));
  };

  const soloGroup = (id: string) => {
    const alreadySolo = payload.groups.every((g) => {
      const expected = g.id === id || g.id === 'core';
      return Boolean(enabledGroups[g.id]) === expected;
    });
    const next: Record<string, boolean> = {};
    for (const g of payload.groups) {
      next[g.id] = alreadySolo ? true : g.id === id || g.id === 'core';
    }
    setEnabledGroups(next);
  };

  const selectMobileDept = (gid: string) => {
    setMobileDeptFilter(gid);
    if (gid === 'all') {
      const allOn: Record<string, boolean> = {};
      payload.groups.forEach((g) => (allOn[g.id] = true));
      setEnabledGroups(allOn);
    } else {
      const next: Record<string, boolean> = {};
      payload.groups.forEach((g) => (next[g.id] = g.id === gid || g.id === 'core'));
      setEnabledGroups(next);
    }
  };

  const toggleEdgeType = (id: string) => {
    setEnabledEdges((prev) => ({ ...prev, [id]: !prev[id] }));
  };

  const jumpToExplorerNode = (targetId: string) => {
    const target = nodeMap.get(targetId);
    if (!target) return;
    setMobileDeptFilter(target.group);
    setExpandedNodeId(target.id);
    setSearchQuery('');
  };

  return (
    <div ref={containerRef} className={`kg-shell ${isFullscreen ? 'is-fullscreen' : ''}`}>
      {/* Clean Top Toolbar */}
      <div className="kg-topbar">
        <div className="kg-topbar-left">
          {viewMode === 'network' && (
            <button
              type="button"
              className={`kg-tool-btn ${sidebarOpen ? 'active' : ''}`}
              onClick={() => setSidebarOpen((v) => !v)}
              title="Toggle Filters"
            >
              <SlidersHorizontal size={13} />
              <span className="kg-hide-xs">Filters</span>
            </button>
          )}

          {/* Dual-Mode Switcher: Department Map (Mobile-First) <-> Visual Network */}
          <div className="kg-mode-switch" role="tablist" aria-label="Knowledge Graph View Mode">
            <button
              type="button"
              role="tab"
              aria-selected={viewMode === 'explorer'}
              className={`kg-mode-btn ${viewMode === 'explorer' ? 'active' : ''}`}
              onClick={() => setViewMode('explorer')}
            >
              <LayoutGrid size={12} />
              <span>Department Map</span>
            </button>
            <button
              type="button"
              role="tab"
              aria-selected={viewMode === 'network'}
              className={`kg-mode-btn ${viewMode === 'network' ? 'active' : ''}`}
              onClick={() => setViewMode('network')}
            >
              <Network size={12} />
              <span>Network Graph</span>
            </button>
          </div>
        </div>

        <div className="kg-topbar-right">
          {viewMode === 'network' && (
            <>
              <button type="button" className="kg-icon-btn" onClick={() => zoomBy(1.22)} title="Zoom In">
                <ZoomIn size={14} />
              </button>
              <button type="button" className="kg-icon-btn" onClick={() => zoomBy(0.82)} title="Zoom Out">
                <ZoomOut size={14} />
              </button>
              <button type="button" className="kg-icon-btn" onClick={resetCamera} title="Reset View">
                <Crosshair size={14} />
              </button>
            </>
          )}
          <button
            type="button"
            className="kg-icon-btn"
            onClick={() => setIsFullscreen((f) => !f)}
            title={isFullscreen ? 'Exit Fullscreen' : 'Fullscreen'}
          >
            {isFullscreen ? <Minimize2 size={14} /> : <Maximize2 size={14} />}
          </button>
        </div>
      </div>

      {/* Mode A: Mobile-First Interactive Department Map Explorer */}
      {viewMode === 'explorer' ? (
        <div className="kg-explorer-wrap">
          <div className="kg-explorer-controls">
            <div className="kg-search-box">
              <Search size={13} className="kg-search-ico" />
              <input
                id="kg-explorer-search"
                name="explorerSearch"
                type="text"
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                placeholder="Search departments, leaders, streams, facilities..."
                aria-label="Search Knowledge Graph"
              />
              {searchQuery && (
                <button type="button" className="kg-clear-btn" onClick={() => setSearchQuery('')}>
                  <X size={13} />
                </button>
              )}
            </div>

            <div className="kg-dept-pills" role="tablist" aria-label="Filter by Department">
              <button
                type="button"
                className={`kg-dept-pill ${mobileDeptFilter === 'all' ? 'active' : ''}`}
                onClick={() => selectMobileDept('all')}
              >
                All ({payload.nodes.length})
              </button>
              {payload.groups.map((grp) => {
                const isAct = mobileDeptFilter === grp.id;
                return (
                  <button
                    key={grp.id}
                    type="button"
                    className={`kg-dept-pill ${isAct ? 'active' : ''}`}
                    style={isAct ? { borderColor: grp.color, color: grp.color } : undefined}
                    onClick={() => selectMobileDept(grp.id)}
                  >
                    <span className="kg-pill-dot" style={{ background: grp.color }} />
                    <span>{grp.label}</span>
                  </button>
                );
              })}
            </div>
          </div>

          <div className="kg-explorer-list">
            {explorerNodes.map((node) => {
              const grp = groupMap.get(node.group);
              const nodeLinks = linksByNode.get(node.id) || [];
              const isOpen = expandedNodeId === node.id;
              return (
                <div
                  key={node.id}
                  className={`kg-node-card ${isOpen ? 'is-open' : ''}`}
                  style={{ borderLeftColor: grp?.color || '#2dd4bf' }}
                >
                  <button
                    type="button"
                    className="kg-node-card-head"
                    onClick={() => setExpandedNodeId(isOpen ? null : node.id)}
                  >
                    <div className="kg-node-head-left">
                      <span className="kg-node-dot" style={{ background: grp?.color || '#2dd4bf' }} />
                      <div className="kg-node-titles">
                        <span className="kg-node-title">{node.label}</span>
                        <span className="kg-node-meta">
                          {grp?.label} · {node.tier} · {nodeLinks.length} links
                        </span>
                      </div>
                    </div>
                    <ChevronRight size={15} className={`kg-chev ${isOpen ? 'rot' : ''}`} />
                  </button>

                  <AnimatePresence initial={false}>
                    {isOpen && (
                      <motion.div
                        initial={{ height: 0, opacity: 0 }}
                        animate={{ height: 'auto', opacity: 1 }}
                        exit={{ height: 0, opacity: 0 }}
                        transition={{ duration: 0.22 }}
                        className="kg-node-body"
                      >
                        <p className="kg-node-summary">{node.summary}</p>

                        {nodeLinks.length > 0 && (
                          <div className="kg-node-links">
                            <div className="kg-links-caption">
                              <Link2 size={11} /> Connected Topics ({nodeLinks.length})
                            </div>
                            <div className="kg-link-chips">
                              {nodeLinks.slice(0, 8).map((lk, idx) => (
                                <button
                                  key={`${lk.node.id}_${idx}`}
                                  type="button"
                                  className="kg-link-chip"
                                  onClick={() => jumpToExplorerNode(lk.node.id)}
                                >
                                  <span className="kg-wl-dot" style={{ background: lk.color }} />
                                  <span className="kg-edge-tag">{lk.edgeLabel.split(' ')[0]}</span>
                                  <span>{lk.node.label}</span>
                                </button>
                              ))}
                            </div>
                          </div>
                        )}

                        <button
                          type="button"
                          className="kg-open-concierge-btn"
                          onClick={() => onAskNode(node)}
                        >
                          <span>Explore Details in Concierge</span>
                          <ArrowUpRight size={14} />
                        </button>
                      </motion.div>
                    )}
                  </AnimatePresence>
                </div>
              );
            })}

            {explorerNodes.length === 0 && (
              <div className="kg-empty-msg">No matching departments or nodes found.</div>
            )}
          </div>
        </div>
      ) : (
        /* Mode B: Interactive Force-Directed Network Graph */
        <>
          {/* Quick Department Filter Strip on Mobile Network View */}
          <div className="kg-mobile-net-strip">
            <button
              type="button"
              className={`kg-dept-pill ${mobileDeptFilter === 'all' ? 'active' : ''}`}
              onClick={() => selectMobileDept('all')}
            >
              All
            </button>
            {payload.groups.map((grp) => (
              <button
                key={grp.id}
                type="button"
                className={`kg-dept-pill ${mobileDeptFilter === grp.id ? 'active' : ''}`}
                onClick={() => selectMobileDept(grp.id)}
              >
                <span className="kg-pill-dot" style={{ background: grp.color }} />
                <span>{grp.label.split(' ')[0]}</span>
              </button>
            ))}
          </div>

          <div className="kg-stage">
            <AnimatePresence initial={false}>
              {sidebarOpen && (
                <motion.aside
                  initial={{ x: -240, opacity: 0 }}
                  animate={{ x: 0, opacity: 1 }}
                  exit={{ x: -240, opacity: 0 }}
                  transition={{ duration: 0.24, ease: [0.22, 1, 0.36, 1] }}
                  className="kg-sidebar"
                >
                  <div className="kg-search-box">
                    <Search size={13} className="kg-search-ico" />
                    <input
                      id="kg-graph-search"
                      name="graphSearch"
                      type="text"
                      value={searchQuery}
                      onChange={(e) => setSearchQuery(e.target.value)}
                      onKeyDown={(e) => {
                        if (e.key === 'Enter' && visibleState.matchingSearch.size > 0) {
                          focusCameraOnNode(Array.from(visibleState.matchingSearch)[0]);
                        }
                      }}
                      placeholder="Filter by name..."
                      aria-label="Filter graph nodes"
                    />
                    {searchQuery && (
                      <button type="button" className="kg-clear-btn" onClick={() => setSearchQuery('')}>
                        <X size={12} />
                      </button>
                    )}
                  </div>

                  {searchQuery.trim() && visibleState.matchingSearch.size > 0 && (
                    <div className="kg-search-results">
                      {Array.from(visibleState.matchingSearch)
                        .slice(0, 5)
                        .map((nid) => {
                          const n = nodeMap.get(nid);
                          if (!n) return null;
                          return (
                            <button
                              key={nid}
                              type="button"
                              className="kg-search-hit"
                              onClick={() => focusCameraOnNode(nid)}
                            >
                              <span
                                className="kg-wl-dot"
                                style={{ background: groupMap.get(n.group)?.color || '#2dd4bf' }}
                              />
                              <span>{n.label}</span>
                            </button>
                          );
                        })}
                    </div>
                  )}

                  <div className="kg-section">
                    <div className="kg-section-title">RELATIONSHIP TYPES</div>
                    <div className="kg-list">
                      {payload.edgeTypes.map((et) => {
                        const active = enabledEdges[et.id];
                        return (
                          <button
                            key={et.id}
                            type="button"
                            className={`kg-filter-row ${active ? '' : 'is-off'}`}
                            onClick={() => toggleEdgeType(et.id)}
                          >
                            <span className="kg-edge-line" style={{ background: et.color }} />
                            <span className="kg-row-label">{et.label}</span>
                            <span
                              className="kg-dot-ind"
                              style={{ background: active ? et.color : 'transparent', borderColor: et.color }}
                            />
                          </button>
                        );
                      })}
                    </div>
                  </div>

                  <div className="kg-section">
                    <div className="kg-section-title">DEPARTMENTS &amp; ORG</div>
                    <div className="kg-list">
                      {payload.groups.map((grp) => {
                        const active = enabledGroups[grp.id];
                        return (
                          <div key={grp.id} className={`kg-filter-row ${active ? '' : 'is-off'}`}>
                            <button
                              type="button"
                              className="kg-group-toggle"
                              onClick={() => toggleGroup(grp.id)}
                            >
                              <span
                                className="kg-group-dot"
                                style={{ background: active ? grp.color : 'transparent', borderColor: grp.color }}
                              />
                              <span className="kg-row-label">{grp.label}</span>
                            </button>
                            <button
                              type="button"
                              className="kg-solo-btn"
                              onClick={() => soloGroup(grp.id)}
                              title={`Focus / Unfocus ${grp.label}`}
                            >
                              <Eye size={11} />
                            </button>
                          </div>
                        );
                      })}
                    </div>
                  </div>

                  <div className="kg-section">
                    <div className="kg-section-title">DISPLAY</div>
                    <div className="kg-display-pills">
                      <button
                        type="button"
                        className={`kg-disp-pill ${showAuras ? 'active' : ''}`}
                        onClick={() => setShowAuras((v) => !v)}
                      >
                        Zone Auras
                      </button>
                      <button
                        type="button"
                        className={`kg-disp-pill ${showArrows ? 'active' : ''}`}
                        onClick={() => setShowArrows((v) => !v)}
                      >
                        Arrows
                      </button>
                      <button
                        type="button"
                        className={`kg-disp-pill ${showLabels ? 'active' : ''}`}
                        onClick={() => setShowLabels((v) => !v)}
                      >
                        Labels
                      </button>
                    </div>
                  </div>
                </motion.aside>
              )}
            </AnimatePresence>

            <div className="kg-canvas-wrap">
              <canvas
                ref={canvasRef}
                className="kg-canvas"
                onPointerDown={onPointerDown}
                onPointerMove={onPointerMove}
                onPointerUp={onPointerUp}
                onPointerLeave={() => {
                  if (dragRef.current.mode === 'none') setHoveredNodeId(null);
                }}
                onWheel={onWheel}
              />

              <AnimatePresence>
                {selectedNode && (
                  <motion.div
                    key={selectedNode.id}
                    initial={{ opacity: 0, y: 14, scale: 0.96 }}
                    animate={{ opacity: 1, y: 0, scale: 1 }}
                    exit={{ opacity: 0, y: 10, scale: 0.96 }}
                    transition={{ duration: 0.22, ease: [0.22, 1, 0.36, 1] }}
                    className="kg-inspector"
                  >
                    <div className="kg-inspector-head">
                      <span
                        className="kg-inspector-badge"
                        style={{
                          color: groupMap.get(selectedNode.group)?.color || '#2dd4bf',
                          borderColor: `${groupMap.get(selectedNode.group)?.color || '#2dd4bf'}55`,
                        }}
                      >
                        {groupMap.get(selectedNode.group)?.label} · {selectedNode.tier}
                      </span>
                      <button
                        type="button"
                        className="kg-clear-btn"
                        onClick={() => setSelectedNodeId(null)}
                        aria-label="Close inspector"
                      >
                        <X size={14} />
                      </button>
                    </div>

                    <h4 className="kg-inspector-title">{selectedNode.label}</h4>
                    <p className="kg-inspector-desc">{selectedNode.summary}</p>

                    {selectedLinks.length > 0 && (
                      <div className="kg-inspector-links">
                        <div className="kg-links-heading">
                          Connected Links ({selectedLinks.length})
                        </div>
                        <div className="kg-wikilinks-wrap">
                          {selectedLinks.slice(0, 7).map((lk, idx) => (
                            <button
                              key={`${lk.node.id}_${idx}`}
                              type="button"
                              className="kg-wikilink-chip"
                              onClick={() => focusCameraOnNode(lk.node.id)}
                            >
                              <span className="kg-wl-dot" style={{ background: lk.color }} />
                              <span>{lk.node.label}</span>
                            </button>
                          ))}
                        </div>
                      </div>
                    )}

                    <button
                      type="button"
                      className="kg-open-concierge-btn"
                      onClick={() => onAskNode(selectedNode)}
                    >
                      <span>Explore in AI Concierge</span>
                      <ArrowUpRight size={14} />
                    </button>
                  </motion.div>
                )}
              </AnimatePresence>

              <div className="kg-telemetry">
                <span>{visibleState.visibleNodeIds.size} nodes</span>
                <span>·</span>
                <span>{visibleState.visibleEdges.length} links</span>
                <span>·</span>
                <span>8 departments</span>
              </div>
            </div>
          </div>
        </>
      )}
    </div>
  );
});
