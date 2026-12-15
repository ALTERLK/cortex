import {useLayoutEffect, useRef, useState} from "react";
import {createRoot} from "react-dom/client";
import {t, getLang} from "./i18n.js";
import {fmtCost, fmtInt, fmtMs} from "./ui.js";

type Tab = "sources" | "trace";
type Score = number | null | undefined;
interface Source {
  source: string;
  chunk_index: number;
  text: string;
  trace?: {
    dense_rank?: Score;
    sparse_rank?: Score;
    rrf_score?: Score;
    rerank_score?: Score;
  } | null;
}
interface Span {
  kind: string;
  name: string;
  ms: number;
  detail?: string;
  input_tokens?: number;
  output_tokens?: number;
}
interface Message {
  sources: Source[];
  spans: (Span | {kind: "marker"})[];
  rewrite?: {rewritten: string} | null;
  done?: {
    latency_ms: number;
    input_tokens: number;
    output_tokens: number;
    cost_usd_est: number;
    citations?: {cited: number[]};
  } | null;
}

function Rank({kind, rank}: {kind: "dense" | "sparse"; rank: Score}) {
  const label = t("insp." + kind);
  return <>
    <span className="name">{label}</span>
    <div className={"track " + kind} role="img" aria-label={label + ": " + (rank ?? "—")}>
      {Array.from({length: 20}, (_, i) => <i key={i} className={i + 1 === rank ? "on" : ""}/>)}
    </div>
    {rank ? <span className="val">#{rank}</span> : <span className="val none">{t("insp.notfound")}</span>}
  </>;
}

function Meter({score, best}: {score: number; best?: number}) {
  const fused = best !== undefined;
  const ratio = fused ? (best ? score / best : 0) : Math.max(0, Math.min(1, score));
  return <>
    <span className="name">{t(fused ? "insp.fused" : "insp.rerank")}</span>
    <div className={fused ? "meter fused" : "meter"}>
      <i style={{transform: "scaleX(" + ratio.toFixed(3) + ")"}}/>
    </div>
    <span className="val">{score.toFixed(fused ? 4 : 3)}</span>
  </>;
}

interface PassageProps {
  source: Source;
  n: number;
  unused: boolean;
  focused: boolean;
  best: number;
}

function Passage({source, n, unused, focused, best}: PassageProps) {
  const [expanded, setExpanded] = useState(false);
  const long = source.text.length > 420;
  const trace = source.trace;
  const classes = ["passage", unused && "unused", focused && "focus", (!long || expanded) && "open"];
  return <article className={classes.filter(Boolean).join(" ")} data-source={n}>
    <div className="passage-head">
      <span className="n">{n}</span>
      <span className="path">{source.source}</span>
      <span className="chunk">{unused ? t("insp.unused") : t("insp.chunk", {n: source.chunk_index})}</span>
    </div>
    <div className="signals">
      <Rank kind="dense" rank={trace?.dense_rank}/>
      <Rank kind="sparse" rank={trace?.sparse_rank}/>
      {trace?.rrf_score != null && <Meter score={trace.rrf_score} best={best}/>}
      {trace?.rerank_score != null && <Meter score={trace.rerank_score}/>}
    </div>
    <p className="passage-text">{source.text}</p>
    {long && <button type="button" className="passage-more" aria-expanded={expanded}
      onClick={() => setExpanded(!expanded)}>{t(expanded ? "insp.less" : "insp.more")}</button>}
  </article>;
}

function Sources({msg, cite}: {msg: Message; cite: number | null}) {
  if (!msg.sources.length) return <div className="inspector-empty">{t("insp.nosources")}</div>;
  const cited = new Set(msg.done?.citations?.cited);
  const reranked = msg.sources.some(s => s.trace?.rerank_score != null);
  // Fusion scores are relative to the highest score within this answer.
  const best = Math.max(0, ...msg.sources.map(s => s.trace?.rrf_score ?? 0));
  return <>
    <div className="legend">
      <span className="dense"><i/>{t("insp.dense")}</span>
      <span className="sparse"><i/>{t("insp.sparse")}</span>
      {reranked && <span className="rerank"><i/>{t("insp.rerank")}</span>}
    </div>
    {msg.sources.map((source, i) => <Passage key={i} source={source} n={i + 1}
      unused={!!msg.done && !cited.has(i + 1)} focused={cite === i + 1} best={best}/>)}
  </>;
}

function Trace({msg}: {msg: Message}) {
  const {spans, done, rewrite} = msg;
  if (!spans.length) return <div className="inspector-empty">{t("trace.empty")}</div>;
  const total = spans.reduce((sum, s) => sum + ("ms" in s ? s.ms : 0), 0) || 1;
  let offset = 0;
  const stats = done && {
    time: fmtMs(done.latency_ms),
    calls: spans.filter(s => s.kind === "llm").length,
    tokens: fmtInt(done.input_tokens + done.output_tokens),
    cost: fmtCost(done.cost_usd_est),
  };
  return <>
    {stats && <div className="trace-summary">
      {Object.entries(stats).map(([key, value]) =>
        <div key={key}><b>{value}</b><span>{t("trace." + key)}</span></div>)}
    </div>}
    {rewrite && <p className="trace-note">{t("trace.rewrite")} <b>{rewrite.rewritten}</b></p>}
    {spans.map((span, i) => {
      if (!("ms" in span)) return <div key={i} className="span-marker">{t("trace.escalated")}</div>;
      const left = (100 * offset / total).toFixed(2) + "%";
      const width = (100 * span.ms / total).toFixed(2) + "%";
      offset += span.ms;
      const tokens = span.input_tokens ? fmtInt(span.input_tokens) + " in · " + fmtInt(span.output_tokens ?? 0) + " out" : "";
      const detail = [span.detail, tokens].filter(Boolean).join("  ·  ");
      const key = "span." + span.name;
      const label = t(key);
      return <div key={i} className={"span " + span.kind}>
        <span className="name" title={span.name}>{label === key ? span.name : label}</span>
        <div className="lane"><div className="bar" style={{left, width}}/></div>
        <span className="dur">{fmtMs(span.ms)}</span>
        {detail && <div className="span-detail" title={detail}>{detail}</div>}
      </div>;
    })}
  </>;
}

interface Props {
  msg: Message | null;
  cite: number | null;
  tab: Tab;
  select: (tab: Tab) => void;
  close: () => void;
}

function Inspector({msg, cite, tab, select, close}: Props) {
  const body = useRef<HTMLDivElement>(null);
  useLayoutEffect(() => {
    if (tab === "sources" && cite != null)
      body.current?.querySelector(".focus")?.scrollIntoView({block: "nearest", behavior: "smooth"});
  });
  return <>
    <div className="inspector-head">
      <h2>{t("insp.title")}</h2>
      <button type="button" className="icon-btn" aria-label={getLang() === "zh" ? "关闭" : "Close"} onClick={close}>
        <svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor"
          strokeWidth="1.8" strokeLinecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6 6 18"/></svg>
      </button>
    </div>
    <div className="tabs" role="tablist">
      {(["sources", "trace"] as const).map(id =>
        <button key={id} type="button" className="tab" role="tab" aria-selected={tab === id} onClick={() => select(id)}>
          {t("insp." + id)}
          {id === "sources" && msg && <span className="count num">{msg.sources.length}</span>}
        </button>)}
    </div>
    <div className="inspector-body" ref={body}>
      {!msg ? <div className="inspector-empty">{t("insp.empty")}</div>
        : tab === "sources" ? <Sources msg={msg} cite={cite}/> : <Trace msg={msg}/>}
    </div>
  </>;
}

// chat.js mutates each streamed message in place. Refresh only the active answer.
export function mountInspector() {
  const app = document.querySelector(".app")!;
  const panel = document.getElementById("inspector")!;
  const root = createRoot(panel);
  let message: Message | null = null;
  let tab: Tab = "sources";
  let cite: number | null = null;
  let revision = 0;

  function render() {
    if (!panel.hidden) root.render(<Inspector key={revision} msg={message} tab={tab} cite={cite}
      select={next => { tab = next; render(); }} close={close}/>);
  }
  function show(msg: Message | null, options: {cite?: number | null; view?: Tab | null} = {}) {
    message = msg;
    cite = options.cite ?? null;
    tab = options.view ?? (cite != null ? "sources" : tab);
    revision++;
    panel.hidden = false;
    app.classList.add("has-inspector", "inspector-open");
    render();
  }
  function close() {
    panel.hidden = true;
    app.classList.remove("has-inspector", "inspector-open");
    document.querySelectorAll(".cite.on").forEach(chip => chip.classList.remove("on"));
  }
  document.addEventListener("langchange", render);
  document.addEventListener("scrimclick", close);
  return {show, close, refresh(msg: Message) { if (msg === message) render(); }};
}

