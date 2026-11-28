import { AnimatePresence, motion } from 'framer-motion';
import {
  ArrowLeft,
  ArrowUp,
  BookOpen,
  Building2,
  CalendarCheck,
  ExternalLink,
  Home,
  MapPin,
  MessageCircle,
  Network,
  PhoneCall,
  Sparkles,
  Trophy,
  Users,
} from 'lucide-react';
import { FormEvent, useCallback, useEffect, useRef, useState } from 'react';
import { ThreeBackdrop } from './ThreeBackdrop';
import { type A2uiActionPayload, TsusA2uiRenderer } from './TsusA2uiRenderer';

interface ActiveView {
  id: string;
  userPrompt?: string;
  isTypedQuestion?: boolean;
  replyText: string;
  a2uiMessages: unknown[];
  isHome?: boolean;
}

const QUICK_CHIPS = [
  { label: 'Knowledge Graph', prompt: 'Show knowledge graph', icon: Network },
  { label: 'Org Chart', prompt: 'Show leadership org chart', icon: Users },
  { label: 'Academics', prompt: 'Show academics PK to Grade 12', icon: BookOpen },
  { label: 'Differentiators', prompt: 'Tell me about Shri Differentiators and Shri Sparsh', icon: Sparkles },
  { label: 'Campus', prompt: 'Show campus facilities and Thinking Arcade', icon: Building2 },
  { label: 'Awards & Rank #2', prompt: 'Show CFORE ranking and achievements', icon: Trophy },
  { label: 'Book a Tour', prompt: 'Book a school tour', icon: CalendarCheck },
];

const TSUS_CREST = '/images/branding/tsus_shri_crest.png';

function openWhatsApp(prefillText?: string): void {
  const isMobile = /Android|iPhone|iPad|iPod/i.test(navigator.userAgent);
  const base = isMobile
    ? 'https://wa.me/919014039119'
    : 'https://web.whatsapp.com/send?phone=919014039119';
  const url = prefillText
    ? `${base}${base.includes('?') ? '&' : '?'}text=${encodeURIComponent(prefillText)}`
    : base;
  window.open(url, '_blank', 'noopener,noreferrer');
}

function formatSimpleMarkdown(text: string) {
  const html = text
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
    .replace(/\*(.+?)\*/g, '<em>$1</em>')
    .replace(/`([^`]+)`/g, '<code>$1</code>')
    .replace(/\n/g, '<br/>');
  return { __html: html };
}

export default function App() {
  const [view, setView] = useState<ActiveView | null>(null);
  const [history, setHistory] = useState<ActiveView[]>([]);
  const [pendingPrompt, setPendingPrompt] = useState<string | null>(null);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);

  const scrollRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  const scrollToTop = useCallback(() => {
    requestAnimationFrame(() => {
      scrollRef.current?.scrollTo({ top: 0, behavior: 'smooth' });
    });
  }, []);

  const sendRequest = useCallback(
    async (
      payload: { message?: string; action?: A2uiActionPayload },
      userDisplay?: string,
      opts?: { resetHistory?: boolean; isTypedQuestion?: boolean },
    ) => {
      setPendingPrompt(userDisplay || null);
      setLoading(true);
      try {
        const res = await fetch('/api/chat', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(payload),
        });
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        const data = await res.json();
        const isHome = Boolean(
          opts?.resetHistory ||
            payload.message === 'welcome' ||
            payload.action?.name === 'show_home',
        );
        const nextView: ActiveView = {
          id: `v_${Date.now()}_${Math.random().toString(36).slice(2, 6)}`,
          userPrompt: userDisplay,
          isTypedQuestion: Boolean(opts?.isTypedQuestion),
          replyText: data.reply_text || '',
          a2uiMessages: data.a2ui_messages || [],
          isHome,
        };
        setView((prev) => {
          if (isHome) setHistory([]);
          else if (prev) setHistory((h) => [...h.slice(-12), prev]);
          return nextView;
        });
        scrollToTop();
      } catch {
        setView({
          id: `err_${Date.now()}`,
          userPrompt: userDisplay,
          isTypedQuestion: Boolean(opts?.isTypedQuestion),
          replyText:
            'Unable to reach the TSUS Hyderabad Knowledge Repository right now. Please try again or call/WhatsApp **+91 9014039119**.',
          a2uiMessages: [],
        });
      } finally {
        setPendingPrompt(null);
        setLoading(false);
        requestAnimationFrame(() => inputRef.current?.focus());
      }
    },
    [scrollToTop],
  );

  useEffect(() => {
    void sendRequest({ message: 'welcome' }, undefined, { resetHistory: true });
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const handleBack = useCallback(() => {
    if (loading || history.length === 0) return;
    const prevView = history[history.length - 1];
    setHistory((h) => h.slice(0, -1));
    setView(prevView);
    scrollToTop();
  }, [history, loading, scrollToTop]);

  const handleHome = useCallback(() => {
    if (loading) return;
    void sendRequest({ message: 'welcome' }, undefined, { resetHistory: true });
  }, [loading, sendRequest]);

  const handleSubmit = (e: FormEvent) => {
    e.preventDefault();
    const text = input.trim();
    if (!text || loading) return;
    setInput('');
    void sendRequest({ message: text }, text, { isTypedQuestion: true });
  };

  const handleA2uiAction = useCallback(
    (action: A2uiActionPayload) => {
      const ctx = (action.context || {}) as Record<string, unknown>;
      if (action.name === 'ask_leader') {
        const q = String(ctx.query || ctx.name || '').trim();
        if (q) void sendRequest({ message: q }, String(ctx.name || q));
        return;
      }

      const labels: Record<string, string | undefined> = {
        show_home: undefined,
        show_about: 'About TSUS & 1-4-20',
        show_academics: 'Academics · PK to Gr XII',
        select_stage: `${String(ctx.stage || 'Stage').replace('_', ' ')}`,
        show_senior_secondary: 'Senior Secondary Streams',
        show_differentiators: 'Shri Differentiators',
        show_campus: 'Campus & Facilities',
        show_events: 'Signature Events & Sports',
        show_achievements: 'Rankings & Awards',
        show_graph: 'Knowledge Graph',
        show_leadership: 'Leadership Org Chart',
        show_career_cell: 'Career Counselling & Offers',
        show_videos: 'Campus Films & Voices',
        show_transport_safety: 'Safety, Medical & AC Buses',
        show_careers: 'Careers (#LookUp)',
        show_faqs: ctx.topic ? `FAQs · ${ctx.topic}` : 'Official FAQs',
        show_contacts: 'Contacts & Checklist',
        start_enquiry: 'Book a School Tour',
        confirm_enquiry: 'School Tour Registered',
      };

      const resetHistory = action.name === 'show_home' || action.name === 'show_overview';
      void sendRequest({ action }, labels[action.name], { resetHistory });
    },
    [sendRequest],
  );

  return (
    <div className="app-stage">
      <ThreeBackdrop />

      <motion.div
        className="concierge-shell"
        initial={{ opacity: 0, y: 18, scale: 0.985 }}
        animate={{ opacity: 1, y: 0, scale: 1 }}
        transition={{ duration: 0.55, ease: [0.22, 1, 0.36, 1] }}
      >
        {/* Ultra-Clean Frosted Header */}
        <header className="concierge-header">
          <button type="button" className="brand-btn" onClick={handleHome} title="Return Home">
            <span className="brand-crest-ring">
              <img src={TSUS_CREST} alt="TSUS Hyderabad" />
            </span>
            <span className="brand-copy">
              <span className="brand-name">The Shri Ram Universal School</span>
              <span className="brand-sub">
                <span className="live-pulse" />
                <span>Hyderabad · #HappySchool · CFORE #2</span>
              </span>
            </span>
          </button>

          <div className="header-actions">
            <motion.button
              type="button"
              whileTap={{ scale: 0.94 }}
              className="hdr-pill hdr-graph"
              disabled={loading}
              onClick={() =>
                void sendRequest(
                  { action: { name: 'show_graph', context: { focus: 'all' } } },
                  'Knowledge Graph',
                )
              }
              title="Open Department & Org Knowledge Graph"
            >
              <Network size={13} />
              <span className="hide-md">Graph</span>
            </motion.button>

            <motion.button
              type="button"
              whileTap={{ scale: 0.94 }}
              className="hdr-pill hdr-whatsapp"
              onClick={() =>
                openWhatsApp('Hello TSUS Hyderabad Admissions Team, I would like to know more about admissions.')
              }
              title="WhatsApp Admissions: +91 9014039119"
            >
              <MessageCircle size={13} />
              <span className="hide-md">WhatsApp</span>
            </motion.button>

            <a className="hdr-pill hdr-call" href="tel:+919014039119" title="Call Admissions: +91 9014039119">
              <PhoneCall size={13} />
              <span className="hide-lg">+91 9014039119</span>
            </a>

            <div className="hdr-nav-group">
              <motion.button
                type="button"
                whileTap={{ scale: 0.94 }}
                className="hdr-icon-btn"
                disabled={loading || history.length === 0}
                onClick={handleBack}
                aria-label="Go Back"
                title="Back"
              >
                <ArrowLeft size={14} />
                <span className="hide-sm">Back</span>
              </motion.button>

              <motion.button
                type="button"
                whileTap={{ scale: 0.94 }}
                className="hdr-icon-btn hdr-home"
                disabled={loading}
                onClick={handleHome}
                aria-label="Home"
                title="Home"
              >
                <Home size={14} />
                <span className="hide-sm">Home</span>
              </motion.button>
            </div>
          </div>
        </header>

        {/* Fluid Motion Canvas */}
        <main className="concierge-canvas" ref={scrollRef}>
          <AnimatePresence mode="wait">
            {loading ? (
              <motion.div
                key="loading"
                className="thinking-state"
                initial={{ opacity: 0, scale: 0.96 }}
                animate={{ opacity: 1, scale: 1 }}
                exit={{ opacity: 0, scale: 0.96 }}
                transition={{ duration: 0.24 }}
              >
                <div className="ai-orb-wrap" aria-hidden="true">
                  <div className="ai-orb-ring" />
                  <div className="ai-orb-core" />
                </div>
                <div className="thinking-copy">
                  <div className="thinking-title">
                    {pendingPrompt ? pendingPrompt : 'Opening TSUS Hyderabad Concierge'}
                  </div>
                  <div className="thinking-bars" aria-hidden="true">
                    <span />
                    <span />
                    <span />
                    <span />
                  </div>
                </div>
              </motion.div>
            ) : (
              view && (
                <motion.div
                  key={view.id}
                  className="view-stage"
                  initial={{ opacity: 0, y: 14, filter: 'blur(4px)' }}
                  animate={{ opacity: 1, y: 0, filter: 'blur(0px)' }}
                  exit={{ opacity: 0, y: -10, filter: 'blur(3px)' }}
                  transition={{ duration: 0.34, ease: [0.22, 1, 0.36, 1] }}
                >
                  {/* Conversational User Bubble when user types a question */}
                  {view.userPrompt && view.isTypedQuestion && (
                    <div className="user-turn-row">
                      <span className="user-chat-bubble">{view.userPrompt}</span>
                    </div>
                  )}

                  {/* Minimal Uncluttered Intro Strip */}
                  <div className="intro-strip">
                    {view.isHome && (
                      <h2 className="hero-editorial-heading">
                        Nurturing Bright Minds, <span>Inspiring Happy Spirits</span>
                      </h2>
                    )}
                    <div className="intro-meta-row">
                      {view.replyText && (
                        <p
                          className="intro-copy"
                          dangerouslySetInnerHTML={formatSimpleMarkdown(view.replyText)}
                        />
                      )}
                      {view.userPrompt && !view.isTypedQuestion && (
                        <span className="active-topic-chip">{view.userPrompt}</span>
                      )}
                    </div>
                  </div>

                  {view.a2uiMessages.length > 0 && (
                    <TsusA2uiRenderer
                      messages={view.a2uiMessages}
                      onAction={handleA2uiAction}
                    />
                  )}
                </motion.div>
              )
            )}
          </AnimatePresence>
        </main>

        {/* Minimal Floating Dock Composer */}
        <footer className="concierge-dock">
          <div className="chips-rail" role="navigation" aria-label="Quick topics">
            {QUICK_CHIPS.map((chip) => {
              const Icon = chip.icon;
              return (
                <motion.button
                  key={chip.label}
                  type="button"
                  whileHover={{ y: -1.5 }}
                  whileTap={{ scale: 0.96 }}
                  className="rail-chip"
                  disabled={loading}
                  onClick={() => void sendRequest({ message: chip.prompt }, chip.label)}
                >
                  <Icon size={13} />
                  <span>{chip.label}</span>
                </motion.button>
              );
            })}
          </div>

          <form className="floating-input-bar" onSubmit={handleSubmit}>
            <input
              ref={inputRef}
              id="tsus-chat-input"
              name="message"
              type="text"
              className="dock-input"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder="Ask anything (Timings, Age Criteria, WhatsApp, Org Chart, Streams, Buses)…"
              autoComplete="off"
              aria-label="Ask TSUS Hyderabad AI Concierge"
            />
            <motion.button
              type="submit"
              whileHover={{ scale: 1.04 }}
              whileTap={{ scale: 0.94 }}
              className="dock-send-btn"
              disabled={loading || !input.trim()}
              aria-label="Send message"
            >
              <ArrowUp size={16} strokeWidth={2.4} />
            </motion.button>
          </form>

          <div className="dock-footnote">
            <span className="dock-contact-strip">
              Call:{' '}
              <a href="tel:+919014039119">+91 9014039119</a>
              {' · '}
              <button
                type="button"
                className="dock-wa-link"
                onClick={() => openWhatsApp('Hello TSUS Hyderabad Admissions Team!')}
              >
                WhatsApp
              </button>
            </span>
            <div className="dock-links">
              <a
                href="https://www.google.com/maps/search/?api=1&query=The+Shri+Ram+Universal+School+Financial+District+Nanakramguda+Hyderabad"
                target="_blank"
                rel="noreferrer"
              >
                <MapPin size={11} /> Directions
              </a>
              <a href="https://tsushyderabad.com/" target="_blank" rel="noreferrer">
                tsushyderabad.com <ExternalLink size={11} />
              </a>
            </div>
          </div>
        </footer>
      </motion.div>
    </div>
  );
}
