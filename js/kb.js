/* Files referenced by the recorded answers. No indexing or uploads on this site. */
import { getJSON } from "./api.js";
import { t, getLang } from "./i18n.js";
import { fmtInt, h, icon } from "./ui.js";

export async function mountKnowledgeBase(container, statsPromise) {
  const statsEl=h("div",{class:"kb-stats"});
  const config=h("div",{class:"kb-config"});
  const filter=h("input",{class:"kb-filter",id:"kb-filter",type:"search",autocomplete:"off"});
  const list=h("div",{class:"kb-list"});
  const groupLabel=h("div",{class:"group-title"});
  container.append(h("div",{class:"kb"},
    h("div",{class:"kb-head"},groupLabel,statsEl,config),filter,list));
  const [stats,{documents}]=await Promise.all([statsPromise,getJSON("/documents")]);
  function render(){
    const zh=getLang()==="zh";
    groupLabel.textContent=t("kb.title");
    statsEl.replaceChildren(...["documents","chunks"].map(key=>h("div",{class:"kb-stat"},
      h("b",{class:"num",text:fmtInt(stats[key])}),h("span",{text:t("kb."+key)}))));
    config.replaceChildren(h("span",{class:"chip warn",text:t("kb.readonly")}),
      h("span",{class:"chip",text:zh?"回放来源":"Replay sources"}));
    filter.placeholder=zh?"筛选回放中的来源…":"Filter recorded sources…";
    filter.setAttribute("aria-label",filter.placeholder);
    const groups=new Map();
    for(const {source} of documents){
      if(!source.toLowerCase().includes(filter.value.trim().toLowerCase()))continue;
      const slug=source.split("/")[0];
      if(!groups.has(slug))groups.set(slug,[]);
      groups.get(slug).push(source);
    }
    list.replaceChildren(...Array.from(groups,([name,paths])=>
      h("details",{class:"kb-group",open:!!filter.value.trim()},
        h("summary",{},icon("caret","caret"),h("span",{text:name}),
          h("span",{class:"count num",text:fmtInt(paths.length)})),
        ...paths.map(path=>h("div",{class:"kb-doc",title:path},
          h("span",{class:"name",text:path.slice(name.length+1)}))))));
    if(!groups.size)list.append(h("div",{class:"kb-empty",text:t("kb.empty")}));
  }
  filter.addEventListener("input",render);
  document.addEventListener("langchange", render);
  render();
}
