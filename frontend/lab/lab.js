"use strict";

const $ = (id) => document.getElementById(id);
const { questions, reports, hits, total } = JSON.parse($("records").textContent);
const names = ["Dense search", "Hybrid search", "Reranking", "Query rewrite"];
const methods = ["BGE-M3", "+ BM25 and RRF", "+ Cross-encoder", "+ Query rewriting"];
const categories = {
  multihop: "Multi-hop",
  crosslingual: "Cross-lingual",
  followup: "Follow-up",
  factual: "Single fact",
};
const zh = {
  "Retrieval lab": "检索实验室",
  "Compare answers": "对照回答",
  "This question": "本题检索过程",
  "Select a stage": "点选阶段查看回答",
  Stage: "阶段",
  "Label rank": "标注排名",
  Score: "评分",
  Time: "耗时",
  "View this stage": "打开这个阶段",
  "First stage": "第一组检索阶段",
  "Second stage": "第二组检索阶段",
  "Benchmark v2": "评测集 v2",
  Chat: "对话",
  Evaluation: "评测",
  "Previous question": "上一题",
  "Next question": "下一题",
  "See context": "查看上下文",
  "Retrieval stages": "检索阶段",
  "Recorded results": "评测记录",
  "Recorded answer": "模型回答",
  "Judge score": "正确性评分",
  "Retrieved passages": "检索到的段落",
  Expected: "标注来源",
  "Overall document retrieval": "整体文档命中率",
  "Document Hit@5": "文档命中率 Hit@5",
  "Dense → full pipeline": "向量检索 → 完整流程",
  "Evaluation method": "评测方法",
  Close: "关闭",
  "A hit means a labelled document appears in the first five passages. Compare dense search with the full pipeline.":
    "前五个段落中至少有一个来自标注文档即算命中。下方比较向量检索和完整流程。",
  "Question, document or ID": "搜索问题、文档或编号",
  "Dense search": "向量检索",
  "Hybrid search": "混合检索",
  Reranking: "重排序",
  "Query rewrite": "查询改写",
  "+ BM25 and RRF": "+ BM25 与 RRF 融合",
  "+ Cross-encoder": "+ 交叉编码器",
  "+ Query rewriting": "+ 问题改写",
  "Multi-hop": "多跳问题",
  "Cross-lingual": "跨语言",
  "Follow-up": "追问",
  "Single fact": "单一事实",
  All: "全部",
  Recovered: "找回",
  Lost: "丢失",
  Retained: "持续命中",
  Missed: "均未命中",
  "Browse the benchmark": "浏览评测问题",
  "No matching questions.": "没有符合条件的问题。",
  "Earlier question": "上一个问题",
  "Conversation history": "历史对话",
  User: "用户",
  Assistant: "助手",
  "The labelled source may be in another language.": "标注文档可能使用另一种语言。",
  "Switch to dark mode": "切换到深色模式",
  "Switch to light mode": "切换到浅色模式",
  "Label found": "命中标注",
  "Label missed": "未命中标注",
  Miss: "未命中",
  "No answer recorded.": "未记录回答。",
  "Reference answer": "参考答案",
  "Expected documents": "标注文档",
  "Labelled excerpts": "标注摘录",
  "This document is a labelled source.": "此文档在标注列表中。",
  "This document is outside the labelled set. It may still contain relevant information.":
    "此文档未列入标注，但仍可能包含相关信息。",
  "Ranks for this document": "该文档的排名",
  "Source details": "来源详情",
  "These records list paths and rank positions. The benchmark supplies the reference excerpts separately.":
    "检索记录只提供来源路径和排名。参考摘录来自评测集的单独标注。",
  "Open recorded results": "查看原始评测记录",
  "Original answer and sources": "模型回答与来源",
};
function preference(name, choices, fallback) {
  try {
    const saved = JSON.parse(localStorage.getItem("cortex." + name));
    if (choices.includes(saved)) return saved;
  } catch {}
  return fallback;
}
function save(name, value) {
  try {
    localStorage.setItem("cortex." + name, JSON.stringify(value));
  } catch {}
}
let language = preference("lang", ["en", "zh"], navigator.language.startsWith("zh") ? "zh" : "en");
let theme = preference(
  "theme",
  ["dark", "light"],
  matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light",
);
const t = (text) => (language === "zh" ? (zh[text] ?? text) : text);
const local = (en, cn) => (language === "zh" ? cn : en);
const elem = (tag, value, cls) => {
  const node = document.createElement(tag);
  if (value != null) node.textContent = value;
  if (cls) node.className = cls;
  return node;
};
const press = (button, active) => button.setAttribute("aria-pressed", String(active));
const filename = (path) => path.split("/").at(-1);
const clone = (id) => $(id).content.firstElementChild.cloneNode(true);
const group = (q) =>
  q.stages[0].rank
    ? q.stages.at(-1).rank
      ? "Retained"
      : "Lost"
    : q.stages.at(-1).rank
      ? "Recovered"
      : "Missed";
const counts = { All: questions.length, Recovered: 0, Lost: 0, Missed: 0, Retained: 0 };
for (const q of questions) counts[group(q)]++;

let current = 0;
let stage = names.length - 1;
let filter = "All";
const cards = names.map((_, i) => {
  const card = clone("stage-card"),
    rate = clone("rate-row");
  card.onclick = rate.onclick = () => {
    stage = i;
    renderStage();
  };
  card.querySelector("small").textContent = String(i + 1).padStart(2, "0");
  $("stages").append(card);
  $("rates").append(rate);
  return { card, rate };
});

function applyPreferences() {
  document.documentElement.lang = language === "zh" ? "zh-CN" : "en";
  document.documentElement.dataset.theme = theme;
  document.title = "Cortex · " + t("Retrieval lab");
  $("lang-btn").textContent = local("中文", "EN");
  $("lang-btn").setAttribute("aria-label", local("切换为中文", "Switch to English"));
  $("theme-btn").setAttribute(
    "aria-label",
    t(theme === "dark" ? "Switch to light mode" : "Switch to dark mode"),
  );
  document.querySelectorAll("[data-text]").forEach((el) => (el.textContent = t(el.dataset.text)));
  document
    .querySelectorAll("[data-label]")
    .forEach((el) => el.setAttribute("aria-label", t(el.dataset.label)));
  $("q-find").placeholder = t("Question, document or ID");
  const n = questions.length;
  $("q-browser").querySelector("span").textContent = local(`Browse ${n} questions`, `浏览 ${n} 道题`);
  $("size").textContent = local(`${n} answerable questions`, `${n} 道可回答问题`);
  $("scope").textContent = local(
    `${total} questions total · ${total - n} unanswerable excluded here`,
    `共 ${total} 道题 · 此处已排除 ${total - n} 道不可回答问题`,
  );
  $("c-win").querySelector("span").textContent = local(
    `${counts.Recovered} recovered`,
    `找回 ${counts.Recovered} 道`,
  );
  $("c-loss").querySelector("span").textContent = local(`${counts.Lost} lost`, `丢失 ${counts.Lost} 道`);
}
function modal(title, content) {
  $("modal-title").textContent = title;
  $("browser").hidden = Boolean(content);
  $("detail").hidden = !content;
  $("detail").replaceChildren(...(content || []));
  $("modal").showModal();
  $("modal-text").scrollTop = 0;
}
function reference(q) {
  const parts = [
    elem("h3", t("Reference answer")),
    elem("p", q.reference),
    elem("h3", t("Expected documents")),
    elem("pre", q.expected.join("\n")),
  ];
  if (q.evidence.length) parts.push(elem("h3", t("Labelled excerpts")));
  for (const item of q.evidence) {
    parts.push(
      elem("code", item.source + (item.section ? " · " + item.section : "")),
      elem("blockquote", item.quote),
    );
  }
  return parts;
}
function openSource(i) {
  const q = questions[current],
    paths = q.stages[stage].paths,
    path = paths[i];
  const ranks = paths.map((p, j) => (p === path ? j + 1 : null)).filter(Boolean);
  const link = elem("a", t("Open recorded results") + " ↗");
  link.href =
    "https://github.com/ALTERLK/cortex/blob/main/benchmarks/results/" + reports[stage] + ".json";
  link.target = "_blank";
  link.rel = "noopener noreferrer";
  modal(local(`Passage ${i + 1} of ${paths.length}`, `第 ${i + 1} 个段落，共 ${paths.length} 个`), [
    elem("pre", path),
    elem(
      "p",
      t(
        q.expected.includes(path)
          ? "This document is a labelled source."
          : "This document is outside the labelled set. It may still contain relevant information.",
      ),
    ),
    elem("p", t("Ranks for this document") + "　" + ranks.join(", ")),
    elem(
      "p",
      t(
        "These records list paths and rank positions. The benchmark supplies the reference excerpts separately.",
      ),
    ),
    ...reference(q),
    link,
  ]);
}

// Recorded model output is text. Create only code, emphasis and valid numeric
// citations. Leave out-of-range references and all HTML in the text stream.
function answerContent(row, onCite) {
  const text = row.answer || t("No answer recorded.");
  const parts = [];
  let start = 0;
  for (const match of text.matchAll(/\x60([^\x60\n]+)\x60|\*\*([^*]+)\*\*|\[(\d+)\]/g)) {
    parts.push(text.slice(start, match.index));
    if (match[1]) parts.push(elem("code", match[1]));
    else if (match[2]) parts.push(elem("b", match[2]));
    else if (Number(match[3]) >= 1 && Number(match[3]) <= row.paths.length) {
      const button = elem("button", match[3], "c-cite");
      button.setAttribute("aria-label", t("Source details") + " " + match[3]);
      const index = Number(match[3]) - 1;
      button.dataset.source = index;
      button.onclick = () => onCite(index);
      parts.push(button);
    } else parts.push(match[0]);
    start = match.index + match[0].length;
  }
  return [...parts, text.slice(start)];
}
function scoreText(row) {
  return row.score == null ? "—" : row.score + " / 5";
}
function labelRank(row) {
  return row.rank ? local("Rank " + row.rank, "第 " + row.rank + " 名") : t("Miss");
}
function elapsed(row) {
  return (row.ms / 1000).toFixed(2) + " s";
}
function renderAnswer(row) {
  $("answer").replaceChildren(...answerContent(row, openSource));
  $("active-model").textContent = t(names[stage]);
  $("duration").textContent = elapsed(row);
  $("score").textContent = scoreText(row);
  $("marks").replaceChildren(
    ...Array.from({ length: 5 }, (_, i) => {
      const mark = elem("i");
      mark.style.setProperty("--fill", Math.max(0, Math.min(1, (row.score ?? 0) - i)) * 100 + "%");
      return mark;
    }),
  );
}
// Each answer retains the citation ordering and score of its own run.
function compareAnswers() {
  const q = questions[current];
  const choices = [stage === 0 ? names.length - 1 : 0, stage];
  const wrap = elem("div", null, "compare-grid");
  const columns = choices.map((_, side) => {
    const col = elem("section");
    const picker = elem("select");
    picker.setAttribute("aria-label", t(side ? "Second stage" : "First stage"));
    names.forEach((name, i) => picker.add(new Option(t(name), i)));
    const body = elem("div", null, "comparison-body");
    col.append(picker, body);
    wrap.append(col);
    picker.onchange = () => {
      const other = 1 - side;
      const next = Number(picker.value);
      if (next === choices[other]) choices[other] = choices[side];
      choices[side] = next;
      draw();
    };
    return { picker, body };
  });
  function draw() {
    columns.forEach(({ picker, body }, i) => {
      const which = choices[i];
      picker.selectedIndex = which;
      const row = q.stages[which];
      const answer = elem("div", null, "c-text");
      const list = elem("ol", null, "compare-sources");
      for (const path of row.paths) {
        const item = elem("li", path);
        item.tabIndex = -1;
        if (q.expected.includes(path)) {
          item.className = "labelled";
          item.append(elem("span", " ✓"));
        }
        list.append(item);
      }
      answer.replaceChildren(
        ...answerContent(row, (index) => {
          list.children[index].focus({ preventScroll: true });
          list.children[index].scrollIntoView({ block: "nearest" });
        }),
      );
      const metrics = elem("div", null, "compare-metrics");
      for (const [label, value] of [
        ["Label rank", labelRank(row)],
        ["Score", scoreText(row)],
        ["Time", elapsed(row)],
      ]) {
        const part = elem("span", t(label));
        part.append(elem("strong", value));
        metrics.append(part);
      }
      const use = elem("button", t("View this stage") + " →");
      use.onclick = () => {
        stage = which;
        renderStage();
        $("modal").close();
        $("question").focus({ preventScroll: true });
        $("question").scrollIntoView({ block: "nearest" });
      };
      body.replaceChildren(metrics, answer, elem("h3", t("Retrieved passages")), list, use);
    });
  }
  draw();
  modal(t("Compare answers") + " · " + q.id, [elem("p", q.question, "compare-question"), wrap]);
}
function renderStage() {
  const q = questions[current],
    row = q.stages[stage],
    n = questions.length;
  cards.forEach(({ card, rate }, i) => {
    const result = q.stages[i];
    const name = t(names[i]);
    const rank = labelRank(result);
    card.title = [name, t(methods[i]), rank, scoreText(result), elapsed(result)].join(" · ");
    card.querySelector(".stage-score").textContent = result.score == null ? "—" : result.score + "/5";
    card.querySelector(".stage-time").textContent = elapsed(result);
    card.setAttribute(
      "aria-label",
      [
        name,
        t(methods[i]),
        t("Label rank") + " " + rank,
        t("Score") + " " + scoreText(result),
        t("Time") + " " + elapsed(result),
      ].join(", "),
    );
    press(card, stage === i);
    press(rate, stage === i);
    card.querySelector(".stage-name").textContent = name;
    card.querySelector("b").textContent = rank;
    card.querySelector(".c-model").textContent = t(methods[i]);
    card.querySelector(".c-marks").replaceChildren(
      ...result.paths.map((path) => {
        const mark = elem("i", null, q.expected.includes(path) ? "hit" : "");
        mark.title = path;
        return mark;
      }),
    );
    const pct = ((100 * hits[i]) / n).toFixed(1) + "%";
    rate.title = name + " · " + hits[i] + " / " + n;
    rate.setAttribute("aria-label", rate.title + " · " + pct);
    rate.querySelector("span").textContent = name;
    rate.querySelector("i").style.width = pct;
    rate.querySelector("b").textContent = pct;
  });
  renderAnswer(row);
  $("hit").textContent = t(row.rank ? "Label found" : "Label missed");
  $("hit").classList.toggle("missed", !row.rank);
  $("status").textContent = q.id + " · " + t(names[stage]) + " · " + $("hit").textContent;
  $("c-docs").replaceChildren(
    ...row.paths.map((path, i) => {
      const btn = clone("path-row");
      const labelled = q.expected.includes(path);
      btn.classList.toggle("labelled", labelled);
      btn.title = path;
      btn.dataset.source = i;
      btn.setAttribute(
        "aria-label",
        `${i + 1}. ${path} · ${t(labelled ? "Label found" : "Label missed")}`,
      );
      btn.querySelector("code").textContent = i + 1;
      btn.querySelector("span").textContent = filename(path);
      btn.querySelector("small").textContent = path.split("/").slice(0, 2).join("/");
      btn.onclick = () => openSource(i);
      return btn;
    }),
  );
  try {
    history.replaceState(null, "", "#" + new URLSearchParams({ q: q.id, stage: stage + 1 }));
  } catch {}
}
// Trace a citation to its specific passage, even when two filenames match.
function highlightCitation(target) {
  const key = target?.closest?.("[data-source]")?.dataset.source;
  for (const node of document.querySelectorAll(".c-grid [data-source]")) {
    node.classList.toggle("linked", key !== undefined && node.dataset.source === key);
  }
}
const reading = document.querySelector(".c-grid");
reading.addEventListener("focusin", (event) => highlightCitation(event.target));
reading.addEventListener("focusout", (event) => highlightCitation(event.relatedTarget));
reading.addEventListener("pointerover", (event) => {
  if (event.pointerType === "mouse") highlightCitation(event.target);
});
reading.addEventListener("pointerleave", () => highlightCitation(document.activeElement));
function renderQuestion() {
  const q = questions[current];
  $("category").textContent = t(categories[q.category]);
  $("qid").textContent = q.id;
  $("q-position").textContent = current + 1 + " / " + questions.length;
  $("question").textContent = q.question;
  $("context").hidden = $("context-icon").hidden = !q.history.length;
  const n = q.expected.length;
  $("description").textContent = q.history.length
    ? t("Earlier question") + "　" + q.history[0].content
    : q.category === "crosslingual"
      ? t("The labelled source may be in another language.")
      : local(
          `The reference set contains ${n} labelled document${n === 1 ? "" : "s"}.`,
          `本题有 ${n} 份标注文档。`,
        );
  $("expected").textContent = [...new Set(q.expected.map(filename))].join(" · ");
  $("reference").title = q.expected.join("\n");
  renderStage();
}
function listQuestions() {
  const needle = $("q-find").value.trim().toLowerCase();
  for (const btn of $("q-cats").children) press(btn, btn.value === filter);
  const rows = [];
  questions.forEach((q, i) => {
    if (filter !== "All" && filter !== group(q)) return;
    const category = categories[q.category];
    const fields = [
      q.id,
      q.question,
      category,
      zh[category],
      ...q.expected,
      ...q.stages.flatMap((r) => r.paths),
    ];
    if (!fields.join(" ").toLowerCase().includes(needle)) return;
    const button = elem("button");
    button.append(elem("span", q.id, "mono"), elem("span", q.question), elem("small", t(group(q))));
    button.onclick = () => {
      current = i;
      $("modal").close();
      renderQuestion();
      $("question").focus({ preventScroll: true });
      window.scrollTo(0, 0);
    };
    rows.push(button);
  });
  $("q-list").replaceChildren(...(rows.length ? rows : [elem("p", t("No matching questions."))]));
  $("q-list").scrollTop = 0;
}
function browse(initial) {
  filter = initial;
  $("q-find").value = "";
  $("q-cats").replaceChildren(
    ...Object.entries(counts).map(([key, count]) => {
      const button = elem("button", t(key) + " " + count);
      button.value = key;
      button.onclick = () => {
        filter = key;
        listQuestions();
      };
      return button;
    }),
  );
  listQuestions();
  modal(t("Browse the benchmark"));
  $("q-find").focus();
}
function restore() {
  const params = new URLSearchParams(location.hash.slice(1));
  const match = questions.findIndex((q) => q.id === params.get("q"));
  current =
    match < 0
      ? Math.max(
          0,
          questions.findIndex((q) => q.id === "u044"),
        )
      : match;
  const selected = Number(params.get("stage")) - 1;
  stage = Number.isInteger(selected) && names[selected] ? selected : names.length - 1;
  renderQuestion();
}
$("context").onclick = () =>
  modal(
    t("Conversation history"),
    questions[current].history.flatMap((turn) => [
      elem("h3", t(turn.role === "user" ? "User" : "Assistant")),
      elem("p", turn.content),
    ]),
  );
$("reference").onclick = () => modal(t("Source details"), reference(questions[current]));
$("compare").onclick = compareAnswers;
$("q-browser").onclick = () => browse("All");
$("c-win").onclick = () => browse("Recovered");
$("c-loss").onclick = () => browse("Lost");
$("q-find").oninput = listQuestions;
$("q-next").onclick = () => {
  current = (current + 1) % questions.length;
  renderQuestion();
};
$("q-prev").onclick = () => {
  current = (current - 1 + questions.length) % questions.length;
  renderQuestion();
};
$("lang-btn").onclick = () => {
  language = local("zh", "en");
  save("lang", language);
  applyPreferences();
  renderQuestion();
};
$("theme-btn").onclick = () => {
  theme = theme === "dark" ? "light" : "dark";
  save("theme", theme);
  applyPreferences();
};
$("close").onclick = () => $("modal").close();
$("modal").onclick = (e) => {
  if (e.target === $("modal")) $("modal").close();
};
document.addEventListener("keydown", (e) => {
  if ($("modal").open || e.altKey || e.ctrlKey || e.metaKey || e.shiftKey) return;
  if (e.key === "ArrowLeft" || e.key === "ArrowRight") {
    e.preventDefault();
    stage = (stage + (e.key === "ArrowRight" ? 1 : -1) + cards.length) % cards.length;
    renderStage();
    cards[stage].card.focus({ preventScroll: true });
  }
  if (e.key === "/") {
    e.preventDefault();
    browse("All");
  }
});
if (/^https?:$/.test(location.protocol) && location.pathname === "/static/lab.html") {
  document.querySelectorAll(".server").forEach((link) => (link.hidden = false));
}
window.addEventListener("hashchange", restore);
applyPreferences();
restore();
