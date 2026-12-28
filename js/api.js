/* Static deployment. All lookups on this page use the public v2 benchmark. */
const cn = () => document.documentElement.lang.startsWith("zh");
let rowsPromise;
export function recordings() {
  return rowsPromise ??= import("./recordings.js").then(({default: rows}) => rows);
}
export class ApiError extends Error {}
export async function getJSON(path) {
  if (path === "/stats") {
    return {documents:360, chunks:8342, retrieval_mode:"hybrid", query_rewrite:true,
      read_only:true, version:"1.1.0", llm_model:cn()?"评测回放":"Recorded runs"};
  }
  if (path === "/eval/results") {
    const r = await fetch(new URL("../data/evaluation.json", import.meta.url));
    if (!r.ok) throw new ApiError("Evaluation data unavailable");
    return r.json();
  }
  if (path === "/documents") {
    const paths = new Set();
    for (const row of await recordings()) {
      for (const answer of Object.values(row.answers)) {
        answer.retrieved_sources.forEach(source => paths.add(source));
      }
    }
    return {documents:[...paths].sort().map(source => ({source}))};
  }
  throw new ApiError("Unknown recording");
}
export async function ask({question, mode}, {signal, onEvent}) {
  const item = (await recordings()).find(x => x.question === question);
  const run = item?.answers[mode];
  if (!run) throw new ApiError(cn()?"请选择一道评测题。":"Please select a recorded question.");
  if (signal.aborted) throw new DOMException("Aborted","AbortError");
  const {answer, retrieved_sources:paths, ...stats} = run;
  const label = (cn()?"评测回放":"Recorded answer") + " · " + item.id + " · " +
    ({auto:"Auto",rag:"RAG",agent:"Agent"})[mode];
  const cited = [...new Set([...answer.matchAll(/\[(\d+)\]/g)].map(m=>Number(m[1])))];
  const invalid = cited.filter(i => i<1 || i>paths.length);
  // A few recorded replies are only a citation number, with no answer around it.
  const text = answer.replace(/\[\d+\]/g, "");
  onEvent("sources", paths.map(source => ({source, chunk_index:null, text:""})));
  onEvent("answer", {text:"*"+label+"*\n\n"+answer});
  onEvent("done", {...stats,citations:{
    cited: cited.filter(i => !invalid.includes(i)),
    invalid,
    grounded: cited.length>0 && !invalid.length && /[^\s\p{P}]/u.test(text)
  }});
}
