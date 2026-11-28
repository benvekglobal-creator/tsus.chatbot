/**
 * Dribbble-inspired, motion-rich React renderer for the A2UI v1.0 wire protocol
 * crafted for The Shri Ram Universal School, Hyderabad (#30736d Shri Teal & Heritage Gold).
 */

import { AnimatePresence, motion } from 'framer-motion';
import gsap from 'gsap';
import {
  AlertCircle,
  ArrowRight,
  Award,
  BookOpen,
  Building2,
  Calendar,
  CalendarCheck,
  Check,
  CheckCircle2,
  ExternalLink,
  FileText,
  Film,
  GraduationCap,
  HelpCircle,
  Mail,
  MapPin,
  Maximize2,
  MessageCircle,
  Phone,
  Play,
  Sparkles,
  Trophy,
  User,
  Users,
  X,
} from 'lucide-react';
import React, { memo, useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { SchoolKnowledgeGraph } from './SchoolKnowledgeGraph';

export interface A2uiActionPayload {
  name: string;
  surfaceId?: string;
  sourceComponentId?: string;
  context?: Record<string, unknown>;
}

interface A2uiComponentDef {
  id: string;
  component: string;
  [key: string]: unknown;
}

interface A2uiSurfaceState {
  surfaceId: string;
  components: Map<string, A2uiComponentDef>;
  rootId: string;
  initialDataModel: Record<string, unknown>;
}

function openExternalUrl(rawUrl: string): void {
  if (rawUrl.startsWith('mailto:') || rawUrl.startsWith('tel:')) {
    window.location.href = rawUrl;
    return;
  }
  let targetUrl = rawUrl;
  if (rawUrl.includes('web.whatsapp.com/send')) {
    const isMobile = /Android|iPhone|iPad|iPod/i.test(navigator.userAgent);
    if (isMobile) {
      targetUrl = rawUrl
        .replace('https://web.whatsapp.com/send?phone=', 'https://wa.me/')
        .replace('&text=', '?text=');
    }
  }
  window.open(targetUrl, '_blank', 'noopener,noreferrer');
}

function getByPath(obj: Record<string, unknown>, path: string): unknown {
  const parts = path.replace(/^\/+/, '').split('/').filter(Boolean);
  let cur: unknown = obj;
  for (const part of parts) {
    if (cur && typeof cur === 'object' && part in (cur as Record<string, unknown>)) {
      cur = (cur as Record<string, unknown>)[part];
    } else {
      return undefined;
    }
  }
  return cur;
}

function setByPath(
  obj: Record<string, unknown>,
  path: string,
  value: unknown,
): Record<string, unknown> {
  const parts = path.replace(/^\/+/, '').split('/').filter(Boolean);
  if (parts.length === 0) return obj;
  const clone = structuredClone(obj);
  let cur: Record<string, unknown> = clone;
  for (let i = 0; i < parts.length - 1; i++) {
    const key = parts[i];
    if (!cur[key] || typeof cur[key] !== 'object') {
      cur[key] = {};
    }
    cur = cur[key] as Record<string, unknown>;
  }
  cur[parts[parts.length - 1]] = value;
  return clone;
}

function resolveDynamicValue(val: unknown, dataModel: Record<string, unknown>): unknown {
  if (val && typeof val === 'object' && !Array.isArray(val)) {
    const rec = val as Record<string, unknown>;
    if (typeof rec['@path'] === 'string') return getByPath(dataModel, rec['@path']);
    if (typeof rec.path === 'string') return getByPath(dataModel, rec.path);
  }
  return val;
}

function getBindingPath(val: unknown): string | null {
  if (val && typeof val === 'object' && !Array.isArray(val)) {
    const rec = val as Record<string, unknown>;
    if (typeof rec['@path'] === 'string') return rec['@path'];
    if (typeof rec.path === 'string') return rec.path;
  }
  return null;
}

function parseSurfaces(messages: unknown[]): A2uiSurfaceState[] {
  const map = new Map<string, A2uiSurfaceState>();
  for (const raw of messages) {
    if (!raw || typeof raw !== 'object') continue;
    const msg = raw as Record<string, unknown>;
    if (msg.createSurface && typeof msg.createSurface === 'object') {
      const cs = msg.createSurface as Record<string, unknown>;
      const surfaceId = String(cs.surfaceId || 'main');
      const comps = new Map<string, A2uiComponentDef>();
      const list = Array.isArray(cs.components) ? (cs.components as A2uiComponentDef[]) : [];
      for (const c of list) {
        if (c && c.id) comps.set(c.id, c);
      }
      const rootId = comps.has('root') ? 'root' : list[list.length - 1]?.id || 'root';
      map.set(surfaceId, {
        surfaceId,
        components: comps,
        rootId,
        initialDataModel:
          cs.dataModel && typeof cs.dataModel === 'object'
            ? (cs.dataModel as Record<string, unknown>)
            : {},
      });
    } else if (msg.updateComponents && typeof msg.updateComponents === 'object') {
      const uc = msg.updateComponents as Record<string, unknown>;
      const surfaceId = String(uc.surfaceId || 'main');
      const existing = map.get(surfaceId) || {
        surfaceId,
        components: new Map<string, A2uiComponentDef>(),
        rootId: 'root',
        initialDataModel: {},
      };
      const list = Array.isArray(uc.components) ? (uc.components as A2uiComponentDef[]) : [];
      for (const c of list) {
        if (c && c.id) existing.components.set(c.id, c);
      }
      if (existing.components.has('root')) existing.rootId = 'root';
      map.set(surfaceId, existing);
    }
  }
  return Array.from(map.values());
}

function renderInlineMarkdown(text: string): React.ReactNode {
  const lines = text.split('\n');
  return lines.map((line, li) => {
    const parts: React.ReactNode[] = [];
    const regex = /\*\*(.+?)\*\*|\*(.+?)\*|`([^`]+)`/g;
    let last = 0;
    let match: RegExpExecArray | null;
    let idx = 0;
    while ((match = regex.exec(line)) !== null) {
      if (match.index > last) parts.push(line.slice(last, match.index));
      if (match[1]) parts.push(<strong key={`b_${li}_${idx++}`}>{match[1]}</strong>);
      else if (match[2]) parts.push(<em key={`i_${li}_${idx++}`}>{match[2]}</em>);
      else if (match[3]) parts.push(<code key={`c_${li}_${idx++}`}>{match[3]}</code>);
      last = regex.lastIndex;
    }
    if (last < line.length) parts.push(line.slice(last));
    return (
      <React.Fragment key={`l_${li}`}>
        {parts}
        {li < lines.length - 1 && <br />}
      </React.Fragment>
    );
  });
}

function pickButtonIcon(label: string) {
  const l = label.toLowerCase();
  if (l.includes('whatsapp')) return <MessageCircle size={14} />;
  if (l.includes('email')) return <Mail size={14} />;
  if (l.includes('call') || l.includes('+91')) return <Phone size={14} />;
  if (l.includes('map')) return <MapPin size={14} />;
  if (l.includes('video') || l.includes('watch') || l.includes('film') || l.includes('youtube'))
    return <Film size={14} />;
  if (l.includes('confirm')) return <CheckCircle2 size={14} />;
  if (l.includes('tour') || l.includes('enquir') || l.includes('book') || l.includes('apply'))
    return <CalendarCheck size={14} />;
  if (l.includes('faq')) return <HelpCircle size={14} />;
  if (l.includes('award') || l.includes('rank') || l.includes('sport')) return <Trophy size={14} />;
  if (l.includes('academic') || l.includes('stage') || l.includes('stream') || l.includes('differentiator'))
    return <BookOpen size={14} />;
  if (l.includes('leader') || l.includes('org') || l.includes('career')) return <Users size={14} />;
  if (l.includes('doc') || l.includes('disclosure')) return <FileText size={14} />;
  if (l.includes('↗')) return <ExternalLink size={14} />;
  return null;
}

interface OverviewCardData {
  id: string;
  imageUrl: string;
  title: string;
  subtitle: string;
  badge: string;
  ctaLabel: string;
  action?: Record<string, unknown>;
  buttonId: string;
}

function extractOverviewCard(
  cardNode: A2uiComponentDef,
  comps: Map<string, A2uiComponentDef>,
  dataModel: Record<string, unknown>,
): OverviewCardData | null {
  if (cardNode.component !== 'Card' || typeof cardNode.child !== 'string') return null;
  const col = comps.get(cardNode.child);
  if (!col || col.component !== 'Column' || !Array.isArray(col.children)) return null;

  let imageUrl = '';
  let title = '';
  let subtitle = '';
  let badge = '';
  let ctaLabel = '';
  let action: Record<string, unknown> | undefined;
  let buttonId = '';

  for (const cid of col.children as string[]) {
    const child = comps.get(cid);
    if (!child) continue;
    if (child.component === 'Image' && child.variant === 'mediumFeature') {
      imageUrl = String(resolveDynamicValue(child.url, dataModel) || '');
    } else if (child.component === 'Text') {
      const txt = String(resolveDynamicValue(child.text, dataModel) || '');
      if (txt.startsWith('#### ')) title = txt.slice(5);
      else if (txt.startsWith('🟢 ')) badge = txt.slice(2).trim();
      else if (!subtitle) subtitle = txt;
    } else if (child.component === 'Button') {
      const act = child.action as Record<string, unknown> | undefined;
      const ev = act?.event as Record<string, unknown> | undefined;
      if (
        ev?.name &&
        [
          'show_about',
          'show_academics',
          'show_differentiators',
          'show_campus',
          'show_leadership',
          'start_enquiry',
        ].includes(String(ev.name))
      ) {
        action = act;
        buttonId = child.id;
        const btnTextNode = typeof child.child === 'string' ? comps.get(child.child) : undefined;
        ctaLabel = btnTextNode
          ? String(resolveDynamicValue(btnTextNode.text, dataModel) || 'Explore')
          : 'Explore';
      }
    }
  }

  if (imageUrl && title && action) {
    return { id: cardNode.id, imageUrl, title, subtitle, badge, ctaLabel, action, buttonId };
  }
  return null;
}

interface OrgChartMember {
  name: string;
  role: string;
  dept: string;
  photo: string;
  note: string;
  query: string;
}

interface OrgChartTier {
  id: string;
  level: number;
  category: string;
  title: string;
  subtitle: string;
  accent: string;
  members: OrgChartMember[];
}

const ORG_FILTERS = [
  { id: 'all', label: 'All Leaders' },
  { id: 'founders', label: 'Founders & Principal' },
  { id: 'academics', label: 'Academic Heads' },
  { id: 'admin', label: 'Operations & HR' },
];

const SchoolOrgChart = memo(function SchoolOrgChart({
  rawJson,
  onSelectMember,
}: {
  rawJson: string;
  onSelectMember: (member: OrgChartMember) => void;
}) {
  const parsed = useMemo(() => {
    try {
      const obj = JSON.parse(rawJson) as { focus?: string; tiers?: OrgChartTier[] };
      return { focus: obj.focus || 'all', tiers: Array.isArray(obj.tiers) ? obj.tiers : [] };
    } catch {
      return { focus: 'all', tiers: [] as OrgChartTier[] };
    }
  }, [rawJson]);

  const [activeFilter, setActiveFilter] = useState<string>(parsed.focus || 'all');
  const [brokenPhotos, setBrokenPhotos] = useState<Record<string, boolean>>({});

  const visibleTiers = useMemo(() => {
    if (activeFilter === 'all') return parsed.tiers;
    return parsed.tiers.filter((t) => t.category === activeFilter);
  }, [parsed.tiers, activeFilter]);

  if (parsed.tiers.length === 0) return null;

  return (
    <div className="tsus-org-wrap">
      <div className="tsus-org-filters" role="tablist" aria-label="Filter TSUS Leadership">
        {ORG_FILTERS.map((f) => {
          const isActive = activeFilter === f.id;
          return (
            <button
              key={f.id}
              type="button"
              role="tab"
              aria-selected={isActive}
              className={`tsus-org-tab ${isActive ? 'active' : ''}`}
              onClick={() => setActiveFilter(f.id)}
            >
              {isActive && (
                <motion.span
                  layoutId="orgFilterPill"
                  className="tsus-org-tab-bg"
                  transition={{ type: 'spring', stiffness: 420, damping: 32 }}
                />
              )}
              <span className="tsus-org-tab-label">{f.label}</span>
            </button>
          );
        })}
      </div>

      <motion.div layout className="tsus-org-tree">
        <AnimatePresence mode="popLayout">
          {visibleTiers.map((tier, tIdx) => (
            <motion.div
              key={tier.id}
              layout
              initial={{ opacity: 0, y: 12 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -8 }}
              transition={{ duration: 0.28, ease: [0.22, 1, 0.36, 1] }}
              className="tsus-org-tier"
            >
              {tIdx > 0 && (
                <div className="tsus-org-connector" aria-hidden="true">
                  <span className="tsus-org-stem" />
                  <span className="tsus-org-node-dot" />
                </div>
              )}

              <div className={`tsus-org-tier-head accent-${tier.accent}`}>
                <span className="tsus-tier-pill">Tier {tier.level}</span>
                <div>
                  <div className="tsus-tier-title">{tier.title}</div>
                  <div className="tsus-tier-sub">{tier.subtitle}</div>
                </div>
              </div>

              <div className={`tsus-org-grid ${tier.members.length === 2 ? 'grid-2' : ''}`}>
                {tier.members.map((m) => {
                  const key = `${tier.id}_${m.name}`;
                  return (
                    <motion.button
                      key={key}
                      type="button"
                      whileHover={{ y: -3 }}
                      whileTap={{ scale: 0.985 }}
                      className={`tsus-org-card accent-card-${tier.accent}`}
                      onClick={() => onSelectMember(m)}
                    >
                      <div className="tsus-org-card-top">
                        <div className="tsus-org-avatar">
                          {m.photo && !brokenPhotos[key] ? (
                            <img
                              src={m.photo}
                              alt={m.name}
                              loading="lazy"
                              onError={() => setBrokenPhotos((p) => ({ ...p, [key]: true }))}
                            />
                          ) : (
                            <User size={20} />
                          )}
                        </div>
                        <div className="tsus-org-meta">
                          <div className="tsus-org-name">{m.name}</div>
                          <div className="tsus-org-role">{m.role}</div>
                          <div className="tsus-org-dept">{m.dept}</div>
                        </div>
                      </div>
                      {m.note && <p className="tsus-org-note">{m.note}</p>}
                    </motion.button>
                  );
                })}
              </div>
            </motion.div>
          ))}
        </AnimatePresence>
      </motion.div>
    </div>
  );
});

const YouTubeCardEmbed = memo(function YouTubeCardEmbed({ videoId }: { videoId: string }) {
  const [playing, setPlaying] = useState(false);
  const thumbUrl = `https://img.youtube.com/vi/${videoId}/hqdefault.jpg`;

  if (playing) {
    return (
      <div className="tsus-video-box">
        <iframe
          src={`https://www.youtube.com/embed/${videoId}?autoplay=1&rel=0`}
          title="TSUS Hyderabad Campus Film"
          allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture"
          allowFullScreen
        />
      </div>
    );
  }

  return (
    <button
      type="button"
      className="tsus-video-box tsus-video-poster"
      onClick={() => setPlaying(true)}
      aria-label="Play TSUS Video"
    >
      <img src={thumbUrl} alt="TSUS Hyderabad Video" loading="lazy" />
      <span className="tsus-video-scrim" />
      <span className="tsus-play-orb">
        <Play size={18} fill="#ffffff" />
      </span>
    </button>
  );
});

interface SurfaceViewProps {
  surface: A2uiSurfaceState;
  onAction: (action: A2uiActionPayload) => void;
  onPreviewImage: (img: { url: string; caption: string }) => void;
}

const SurfaceView = memo(function SurfaceView({
  surface,
  onAction,
  onPreviewImage,
}: SurfaceViewProps) {
  const surfaceRef = useRef<HTMLDivElement>(null);
  const [dataModel, setDataModel] = useState<Record<string, unknown>>(() =>
    structuredClone(surface.initialDataModel),
  );
  const [brokenImages, setBrokenImages] = useState<Record<string, boolean>>({});
  const [formError, setFormError] = useState<string>('');

  // Subtle magnetic 3D parallax tilt + sheen strictly on fine-pointer (desktop) devices
  useEffect(() => {
    const el = surfaceRef.current;
    if (!el || typeof window === 'undefined') return;
    const isFinePointer = window.matchMedia('(pointer: fine)').matches;
    const prefersReduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    if (!isFinePointer || prefersReduced) return;

    const cards = Array.from(el.querySelectorAll<HTMLElement>('.tsus-hero-card'));
    const cleanups: Array<() => void> = [];

    for (const card of cards) {
      const img = card.querySelector<HTMLElement>('.tsus-hero-img-box img');
      const sheen = card.querySelector<HTMLElement>('.tsus-card-sheen');

      const onMove = (e: MouseEvent) => {
        const rect = card.getBoundingClientRect();
        const rx = (e.clientX - rect.left) / rect.width;
        const ry = (e.clientY - rect.top) / rect.height;
        gsap.to(card, {
          rotateY: (rx - 0.5) * 6.5,
          rotateX: -(ry - 0.5) * 5.5,
          y: -5,
          transformPerspective: 900,
          duration: 0.35,
          ease: 'power2.out',
          overwrite: 'auto',
        });
        if (img) {
          gsap.to(img, {
            scale: 1.06,
            x: (rx - 0.5) * -8,
            y: (ry - 0.5) * -6,
            duration: 0.4,
            ease: 'power2.out',
            overwrite: 'auto',
          });
        }
        if (sheen) {
          sheen.style.opacity = '1';
          sheen.style.background = `radial-gradient(240px circle at ${rx * 100}% ${ry * 100}%, rgba(255,255,255,0.28), transparent 65%)`;
        }
      };

      const onLeave = () => {
        gsap.to(card, {
          rotateY: 0,
          rotateX: 0,
          y: 0,
          duration: 0.55,
          ease: 'power3.out',
          overwrite: 'auto',
        });
        if (img) {
          gsap.to(img, { scale: 1, x: 0, y: 0, duration: 0.45, ease: 'power3.out', overwrite: 'auto' });
        }
        if (sheen) sheen.style.opacity = '0';
      };

      card.addEventListener('mousemove', onMove);
      card.addEventListener('mouseleave', onLeave);
      cleanups.push(() => {
        card.removeEventListener('mousemove', onMove);
        card.removeEventListener('mouseleave', onLeave);
      });
    }

    return () => cleanups.forEach((fn) => fn());
  }, [surface.surfaceId]);

  const updatePath = useCallback((path: string, value: unknown) => {
    setFormError('');
    setDataModel((prev) => setByPath(prev, path, value));
  }, []);

  const triggerAction = useCallback(
    (actionObj: Record<string, unknown> | undefined, sourceComponentId: string) => {
      if (!actionObj) return;
      const fnCall = (actionObj.functionCall || actionObj.function_call) as
        | Record<string, unknown>
        | undefined;
      if (fnCall) {
        const args = (fnCall.args || {}) as Record<string, unknown>;
        const url = String(args.url || fnCall.url || '');
        if (url) {
          openExternalUrl(url);
          return;
        }
      }
      const ev = actionObj.event as Record<string, unknown> | undefined;
      if (ev && typeof ev.name === 'string') {
        const rawCtx = (ev.context || {}) as Record<string, unknown>;
        const resolvedCtx: Record<string, unknown> = {};
        for (const [k, v] of Object.entries(rawCtx)) {
          resolvedCtx[k] = resolveDynamicValue(v, dataModel);
        }

        if (ev.name === 'confirm_enquiry') {
          const pname = String(resolvedCtx.parentName || '').trim();
          const sname = String(resolvedCtx.studentName || '').trim();
          const email = String(resolvedCtx.email || '').trim();
          const digits = String(resolvedCtx.mobile || '').replace(/\D/g, '');
          if (pname.length < 2) {
            setFormError('Please enter Parent Name.');
            return;
          }
          if (sname.length < 2) {
            setFormError("Please enter Child's Name.");
            return;
          }
          if (digits.length < 10) {
            setFormError('Please enter a valid 10-digit Mobile Number.');
            return;
          }
          if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) {
            setFormError('Please enter a valid Email Address.');
            return;
          }
          setFormError('');
        }

        onAction({
          name: ev.name,
          surfaceId: surface.surfaceId,
          sourceComponentId,
          context: resolvedCtx,
        });
      }
    },
    [dataModel, onAction, surface.surfaceId],
  );

  const renderNode = (id: string, index = 0): React.ReactNode => {
    const node = surface.components.get(id);
    if (!node) return null;

    switch (node.component) {
      case 'Column': {
        const children = Array.isArray(node.children) ? (node.children as string[]) : [];

        const overviewCards = children
          .map((cid) => {
            const child = surface.components.get(cid);
            return child ? extractOverviewCard(child, surface.components, dataModel) : null;
          })
          .filter((x): x is OverviewCardData => x !== null);

        if (overviewCards.length >= 2 && overviewCards.length === children.length) {
          return (
            <div key={id} className="tsus-hero-grid">
              {overviewCards.map((card, idx) => (
                <motion.button
                  key={card.id}
                  type="button"
                  initial={{ opacity: 0, y: 18, scale: 0.97 }}
                  animate={{ opacity: 1, y: 0, scale: 1 }}
                  transition={{
                    duration: 0.44,
                    delay: idx * 0.055,
                    ease: [0.22, 1, 0.36, 1],
                  }}
                  whileTap={{ scale: 0.985 }}
                  className="tsus-hero-card"
                  onClick={() => triggerAction(card.action, card.buttonId)}
                >
                  <span className="tsus-card-sheen" aria-hidden="true" />
                  <div className="tsus-hero-img-box">
                    {!brokenImages[card.id] ? (
                      <img
                        src={card.imageUrl}
                        alt={card.title}
                        loading={idx < 3 ? 'eager' : 'lazy'}
                        onError={() => setBrokenImages((p) => ({ ...p, [card.id]: true }))}
                      />
                    ) : (
                      <div className="tsus-img-fallback">
                        <GraduationCap size={26} />
                      </div>
                    )}
                    <div className="tsus-hero-scrim" />
                    {card.badge && (
                      <span className="tsus-hero-pill">
                        <Sparkles size={10} />
                        {card.badge}
                      </span>
                    )}
                  </div>
                  <div className="tsus-hero-body">
                    <div className="tsus-hero-text">
                      <h3 className="tsus-hero-title">{card.title}</h3>
                      <p className="tsus-hero-sub">{card.subtitle}</p>
                    </div>
                    <span className="tsus-hero-arrow" aria-hidden="true">
                      <ArrowRight size={14} />
                    </span>
                  </div>
                </motion.button>
              ))}
            </div>
          );
        }

        const cardChildren = children.filter(
          (cid) => surface.components.get(cid)?.component === 'Card',
        );
        const nonCardChildren = children.filter(
          (cid) => surface.components.get(cid)?.component !== 'Card',
        );

        if (cardChildren.length >= 2) {
          // Separate small gallery/grid cards vs full-width summary cards
          const gridCards: string[] = [];
          const fullCards: string[] = [];
          for (const cid of cardChildren) {
            const cNode = surface.components.get(cid);
            const inner = cNode && typeof cNode.child === 'string' ? surface.components.get(cNode.child) : undefined;
            const innerChildren = Array.isArray(inner?.children) ? (inner.children as string[]) : [];
            const hasH3 = innerChildren.some((ic) => {
              const t = surface.components.get(ic);
              return t?.component === 'Text' && String(resolveDynamicValue(t.text, dataModel) || '').startsWith('### ');
            });
            if (hasH3) fullCards.push(cid);
            else gridCards.push(cid);
          }

          const gridClass = gridCards.length === 2 || gridCards.length === 4 ? 'tsus-grid-2' : 'tsus-grid-3';
          return (
            <div key={id} className="tsus-stack">
              {nonCardChildren
                .filter((cid) => surface.components.get(cid)?.component === 'Row' && children.indexOf(cid) === 0)
                .map((cid, i) => renderNode(cid, i))}
              {gridCards.length > 0 && (
                <div className={gridClass}>
                  {gridCards.map((cid, i) => renderNode(cid, i))}
                </div>
              )}
              {fullCards.map((cid, i) => renderNode(cid, gridCards.length + i))}
              {nonCardChildren
                .filter((cid) => !(surface.components.get(cid)?.component === 'Row' && children.indexOf(cid) === 0))
                .map((cid, i) => renderNode(cid, i))}
            </div>
          );
        }

        // Pair consecutive form inputs cleanly into 2-column rows on desktop
        const rendered: React.ReactNode[] = [];
        let i = 0;
        while (i < children.length) {
          const cur = surface.components.get(children[i]);
          const next = i + 1 < children.length ? surface.components.get(children[i + 1]) : undefined;
          const isInput = (c?: A2uiComponentDef) =>
            c &&
            (c.component === 'TextField' ||
              (c.component === 'ChoicePicker' && String(c.displayStyle || c.display_style || '') === 'dropdown'));
          if (isInput(cur) && isInput(next)) {
            rendered.push(
              <div key={`pair_${children[i]}`} className="tsus-form-pair">
                {renderNode(children[i], i)}
                {renderNode(children[i + 1], i + 1)}
              </div>,
            );
            i += 2;
          } else {
            rendered.push(renderNode(children[i], i));
            i += 1;
          }
        }

        return (
          <div key={id} className="tsus-col">
            {rendered}
          </div>
        );
      }

      case 'Card': {
        const childId = typeof node.child === 'string' ? node.child : '';
        return (
          <motion.div
            key={id}
            initial={{ opacity: 0, y: 14 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.38, delay: Math.min(index, 6) * 0.045, ease: [0.22, 1, 0.36, 1] }}
            className="tsus-card"
          >
            {childId ? renderNode(childId) : null}
          </motion.div>
        );
      }

      case 'Row': {
        const children = Array.isArray(node.children) ? (node.children as string[]) : [];
        const align = String(node.align || 'center');
        return (
          <div key={id} className={`tsus-row align-${align}`}>
            {children.map((cid, i) => renderNode(cid, i))}
          </div>
        );
      }

      case 'Divider':
        return <hr key={id} className="tsus-divider" />;

      case 'Image': {
        const url = String(resolveDynamicValue(node.url, dataModel) || '');
        const desc = String(resolveDynamicValue(node.description, dataModel) || '');
        const variant = String(node.variant || 'mediumFeature');

        if (variant === 'avatar') {
          if (brokenImages[id] || !url) {
            return (
              <div key={id} className="tsus-avatar-fallback" aria-label={desc}>
                <Award size={20} />
              </div>
            );
          }
          return (
            <button
              key={id}
              type="button"
              className="tsus-avatar-btn"
              onClick={() => onPreviewImage({ url, caption: desc })}
              title="Tap to enlarge portrait"
            >
              <img
                src={url}
                alt={desc}
                onError={() => setBrokenImages((p) => ({ ...p, [id]: true }))}
              />
            </button>
          );
        }

        if (brokenImages[id] || !url) {
          return (
            <div key={id} className="tsus-feature-img-fallback">
              <Building2 size={24} />
            </div>
          );
        }

        return (
          <div
            key={id}
            className="tsus-feature-img-wrap"
            role="button"
            tabIndex={0}
            onClick={() => onPreviewImage({ url, caption: desc })}
            onKeyDown={(e) => {
              if (e.key === 'Enter' || e.key === ' ') onPreviewImage({ url, caption: desc });
            }}
            aria-label={`View photo: ${desc}`}
          >
            <img
              src={url}
              alt={desc}
              loading="lazy"
              onError={() => setBrokenImages((p) => ({ ...p, [id]: true }))}
            />
            <span className="tsus-img-zoom-hint" aria-hidden="true">
              <Maximize2 size={12} />
            </span>
          </div>
        );
      }

      case 'Text': {
        const rawText = String(resolveDynamicValue(node.text, dataModel) || '');
        const variant = String(node.variant || 'body');

        if (rawText.startsWith('VIDEO::')) {
          return <YouTubeCardEmbed key={id} videoId={rawText.slice(7).trim()} />;
        }

        if (rawText.startsWith('GRAPH::')) {
          return (
            <SchoolKnowledgeGraph
              key={id}
              rawJson={rawText.slice(7).trim()}
              onAskNode={(gNode) =>
                onAction({
                  name: 'ask_leader',
                  surfaceId: surface.surfaceId,
                  sourceComponentId: id,
                  context: { query: gNode.query, name: gNode.label },
                })
              }
            />
          );
        }

        if (rawText.startsWith('ORGCHART::')) {
          return (
            <SchoolOrgChart
              key={id}
              rawJson={rawText.slice(10).trim()}
              onSelectMember={(member) =>
                onAction({
                  name: 'ask_leader',
                  surfaceId: surface.surfaceId,
                  sourceComponentId: id,
                  context: { query: member.query, name: member.name },
                })
              }
            />
          );
        }

        if (rawText.startsWith('### ')) {
          const heading = rawText.slice(4);
          const isSuccess = heading.startsWith('✓') || heading.includes('Registered');
          return (
            <h3 key={id} className={`tsus-h3 ${isSuccess ? 'is-success' : ''}`}>
              {renderInlineMarkdown(heading.replace(/^✓\s*/, ''))}
            </h3>
          );
        }
        if (rawText.startsWith('#### ')) {
          return <h4 key={id} className="tsus-h4">{renderInlineMarkdown(rawText.slice(5))}</h4>;
        }
        if (rawText.startsWith('🟢 ')) {
          return (
            <div key={id} className="tsus-badge-row">
              <span className="tsus-status-badge">
                <span className="tsus-dot" />
                {rawText.slice(2).trim()}
              </span>
            </div>
          );
        }
        return (
          <p key={id} className={variant === 'caption' ? 'tsus-caption' : 'tsus-body'}>
            {renderInlineMarkdown(rawText)}
          </p>
        );
      }

      case 'Button': {
        const childId = typeof node.child === 'string' ? node.child : '';
        const childNode = childId ? surface.components.get(childId) : undefined;
        const label =
          childNode && childNode.component === 'Text'
            ? String(resolveDynamicValue(childNode.text, dataModel) || '')
            : '';
        const rawVariant = String(node.variant || 'default');
        const variant = label.toLowerCase().includes('whatsapp') ? 'whatsapp' : rawVariant;
        const icon = pickButtonIcon(label);
        const cleanLabel = label.replace(/\s*↗$/, '');

        return (
          <motion.button
            key={id}
            type="button"
            whileHover={{ y: -1 }}
            whileTap={{ scale: 0.97 }}
            className={`tsus-btn tsus-btn-${variant}`}
            onClick={() => triggerAction(node.action as Record<string, unknown>, id)}
          >
            {icon}
            <span>{cleanLabel}</span>
          </motion.button>
        );
      }

      case 'ChoicePicker': {
        const label = String(resolveDynamicValue(node.label, dataModel) || '');
        const options = Array.isArray(node.options)
          ? (node.options as Array<{ label: unknown; value: string }>)
          : [];
        const path = getBindingPath(node.value);
        const displayStyle = String(node.displayStyle || node.display_style || 'chips');
        const currentRaw = resolveDynamicValue(node.value, dataModel);
        const selectedValues: string[] = Array.isArray(currentRaw)
          ? currentRaw.map(String)
          : currentRaw
            ? [String(currentRaw)]
            : [];

        if (displayStyle === 'dropdown' || options.length > 5) {
          const fieldId = `${surface.surfaceId}_${id}`;
          return (
            <div key={id} className="tsus-field">
              {label && <label className="tsus-label" htmlFor={fieldId}>{label}</label>}
              <div className="tsus-input-wrap">
                <GraduationCap size={15} className="tsus-input-ico" />
                <select
                  id={fieldId}
                  className="tsus-input tsus-select"
                  value={selectedValues[0] || (options[0]?.value ?? '')}
                  onChange={(e) => path && updatePath(path, [e.target.value])}
                >
                  {options.map((opt) => (
                    <option key={opt.value} value={opt.value}>
                      {String(resolveDynamicValue(opt.label, dataModel) || opt.value)}
                    </option>
                  ))}
                </select>
              </div>
            </div>
          );
        }

        return (
          <div key={id} className="tsus-field">
            {label && <label className="tsus-label">{label}</label>}
            <div className="tsus-choice-row">
              {options.map((opt) => {
                const optLabel = String(resolveDynamicValue(opt.label, dataModel) || opt.value);
                const active = selectedValues.includes(opt.value);
                return (
                  <button
                    key={opt.value}
                    type="button"
                    className={`tsus-choice-chip ${active ? 'active' : ''}`}
                    onClick={() => path && updatePath(path, [opt.value])}
                  >
                    {active ? <Check size={13} /> : <Calendar size={13} />}
                    <span>{optLabel}</span>
                  </button>
                );
              })}
            </div>
          </div>
        );
      }

      case 'TextField': {
        const label = String(resolveDynamicValue(node.label, dataModel) || '');
        const placeholder = String(resolveDynamicValue(node.placeholder, dataModel) || '');
        const path = getBindingPath(node.value);
        const val = String(resolveDynamicValue(node.value, dataModel) || '');
        const ll = label.toLowerCase();
        const isPhone = ll.includes('mobile') || ll.includes('phone');
        const isEmail = ll.includes('email');
        const isChild = ll.includes('child') || ll.includes('student');
        const inputType = isPhone ? 'tel' : isEmail ? 'email' : 'text';
        const fieldId = `${surface.surfaceId}_${id}`;

        return (
          <div key={id} className="tsus-field">
            {label && <label className="tsus-label" htmlFor={fieldId}>{label}</label>}
            <div className="tsus-input-wrap">
              {isPhone ? (
                <Phone size={15} className="tsus-input-ico" />
              ) : isEmail ? (
                <Mail size={15} className="tsus-input-ico" />
              ) : isChild ? (
                <GraduationCap size={15} className="tsus-input-ico" />
              ) : (
                <User size={15} className="tsus-input-ico" />
              )}
              <input
                id={fieldId}
                type={inputType}
                className="tsus-input"
                value={val}
                placeholder={placeholder}
                onChange={(e) => path && updatePath(path, e.target.value)}
              />
            </div>
          </div>
        );
      }

      default:
        return null;
    }
  };

  return (
    <div ref={surfaceRef} className="tsus-surface">
      {renderNode(surface.rootId)}
      <AnimatePresence>
        {formError && (
          <motion.div
            initial={{ opacity: 0, y: 6 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0 }}
            className="tsus-form-error"
            role="alert"
          >
            <AlertCircle size={15} />
            <span>{formError}</span>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
});

export interface TsusRendererProps {
  messages: unknown[];
  onAction: (action: A2uiActionPayload) => void;
}

export const TsusA2uiRenderer = memo(function TsusA2uiRenderer({
  messages,
  onAction,
}: TsusRendererProps) {
  const surfaces = useMemo(() => parseSurfaces(messages), [messages]);
  const [lightbox, setLightbox] = useState<{ url: string; caption: string } | null>(null);

  if (surfaces.length === 0) return null;

  return (
    <>
      <div className="tsus-surface-stack">
        {surfaces.map((s) => (
          <SurfaceView
            key={s.surfaceId}
            surface={s}
            onAction={onAction}
            onPreviewImage={setLightbox}
          />
        ))}
      </div>

      <AnimatePresence>
        {lightbox && (
          <motion.div
            className="tsus-lightbox-backdrop"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            onClick={() => setLightbox(null)}
            role="dialog"
            aria-modal="true"
            aria-label="Image Preview"
          >
            <motion.div
              className="tsus-lightbox-card"
              initial={{ scale: 0.92, opacity: 0, y: 12 }}
              animate={{ scale: 1, opacity: 1, y: 0 }}
              exit={{ scale: 0.94, opacity: 0 }}
              transition={{ type: 'spring', stiffness: 360, damping: 28 }}
              onClick={(e) => e.stopPropagation()}
            >
              <button
                type="button"
                className="tsus-lightbox-close"
                onClick={() => setLightbox(null)}
                aria-label="Close image preview"
              >
                <X size={18} />
              </button>
              <img src={lightbox.url} alt={lightbox.caption} />
              {lightbox.caption && <div className="tsus-lightbox-caption">{lightbox.caption}</div>}
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>
    </>
  );
});
