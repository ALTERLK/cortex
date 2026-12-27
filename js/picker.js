import rows from "./recordings.js";
import {getLang} from "./i18n.js";
import {h} from "./ui.js";

const text = (en,zh) => getLang()==="zh" ? zh : en;
export const lookup = id => rows.find(row=>row.id===id);
export function appendContext(chat, question) {
  const row = rows.find(r => r.question===question);
  if (!row?.history?.length) return;
  const box = h("details",{class:"col prior"},
    h("summary",{text:text("Earlier turns in this example","这道题的对话背景")}));
  for (const turn of row.history) {
    box.append(h("p",{},h("b",{text:turn.role==="user"?text("Question · ","提问 · "):text("Answer · ","回答 · ")}),turn.content));
  }
  chat.append(box);
}
export function mountPicker(form,input,send) {
  const list = h("div",{id:"replay-options", role:"listbox", hidden:true});
  const note = h("div",{class:"pick-count",role:"status"});
  const panel = h("div",{class:"picker",hidden:true},note,list);
  const openBtn=h("button",{id:"browse-questions",type:"button", "aria-controls":"replay-options",
    "aria-expanded":"false", class:"browse-btn"});
  input.before(panel);
  input.after(openBtn);
  input.setAttribute("aria-haspopup","listbox");
  input.setAttribute("aria-controls",list.id);
  input.setAttribute("spellcheck","false");
  let visible=[],index=-1;
  function label() {
    openBtn.textContent=text("Browse","题库");
    openBtn.title=text("Browse all 251 questions","浏览全部 251 道题");
    input.setAttribute("aria-label",text("Search recorded questions","搜索已记录的问题"));
  }
  function close() {
    panel.hidden=list.hidden=true;
    index=-1;
    input.removeAttribute("aria-activedescendant");
    openBtn.setAttribute("aria-expanded","false");
  }
  function pick(row) {
    close();
    input.value="";
    input.style.height="";
    send(row.question);
  }
  function highlight(i) {
    if (!visible.length) return;
    if (index>=0) list.children[index]?.setAttribute("aria-selected","false");
    index=(i+visible.length)%visible.length;
    const item=list.children[index];
    item.setAttribute("aria-selected","true");
    input.setAttribute("aria-activedescendant",item.id);
    if(item.offsetTop<list.scrollTop)list.scrollTop=item.offsetTop;
    if(item.offsetTop+item.offsetHeight>list.scrollTop+list.clientHeight)
      list.scrollTop=item.offsetTop+item.offsetHeight-list.clientHeight;
  }
  function show() {
    const query=input.value.trim().toLowerCase();
    const words=query.split(/\s+/).filter(Boolean);
    const byId=rows.find(r=>r.id===query||r.question.toLowerCase()===query);
    visible=byId?[byId]:rows.filter(r=>{
      const s=[r.id,r.question,r.category,...(r.history||[]).map(x=>x.content)].join(" ").toLowerCase();
      return words.every(w=>s.includes(w));
    });
    note.textContent=visible.length
      ? text(visible.length+" matches · Choose a question to replay",visible.length+" 道题 · 选择一条查看已记录的回答")
      : text("No matching recording. Try a topic or question ID.","没有匹配的记录，换个关键词或题号试试。");
    list.replaceChildren(...visible.map(row=> {
      const option=h("div",{role:"option", id:"opt-"+row.id,"aria-selected":"false",
        onmousedown:e=>e.preventDefault(),onclick:()=>pick(row)},
        h("span",{class:"mono",text:row.id}),h("span",{text:row.question}));
      return option;
    }));
    panel.hidden=list.hidden=false;
    openBtn.setAttribute("aria-expanded","true");
    input.removeAttribute("aria-activedescendant");
    index=-1;
    list.scrollTop=0;
  }
  label();
  input.addEventListener("input",()=>input.value.trim()?show():close());
  input.addEventListener("keydown",e=>{
    if(e.isComposing)return;
    if(e.key==="Escape"){ close(); return; }
    if(e.key==="ArrowDown"||e.key==="ArrowUp") {
      e.preventDefault();
      if(panel.hidden)show();
      highlight(index<0?(e.key==="ArrowDown"?0:visible.length-1):index+(e.key==="ArrowDown"?1:-1));
    }
  });
  openBtn.addEventListener("click",()=>{if(panel.hidden){input.focus();show();}else close();});
  document.addEventListener("pointerdown",e=>{if(!form.contains(e.target))close();});
  form.addEventListener("focusout",e=>{if(e.relatedTarget&&!form.contains(e.relatedTarget))close();});
  document.addEventListener("langchange",()=>{label();if(!panel.hidden)show();});
  document.getElementById("new-chat")?.addEventListener("click",()=>{input.value="";input.style.height="";close();});
  return () => {
    if (panel.hidden)show();
    if (index>=0||visible.length===1)pick(visible[Math.max(0,index)]);
    else {input.focus();highlight(0);}
  };
}
