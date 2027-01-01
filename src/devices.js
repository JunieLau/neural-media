(function(){
  "use strict";
  var board=window.__NM_DATA__.devices, host=document.getElementById("devices");
  if(!board||!host)return;
  var esc=function(x){return String(x).replace(/[&<>"']/g,function(c){return {"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c];});};
  var bi=function(o,tag){tag=tag||"span";return "<"+tag+' class="t en" lang="en">'+esc(o.en)+"</"+tag+"><"+tag+' class="t zh" lang="zh-Hans">'+esc(o.zh)+"</"+tag+">";};
  var copy=function(e,z,t){return bi({en:e,zh:z},t);};
  var cat={all:{en:"All devices",zh:"全部装置"},physiology:{en:"Physiological sensing",zh:"生理监测"},neural:{en:"Brain signal & feedback",zh:"脑信号与反馈"},speech:{en:"Silent speech / AI",zh:"无声语音与 AI"},control:{en:"Gesture & control",zh:"动作与控制"},memory:{en:"AI memory",zh:"AI 记忆"}};
  var status={all:{en:"All stages",zh:"全部阶段"},commercial:{en:"Commercial product",zh:"商业产品"},preorder:{en:"Pre-order / announced",zh:"预订／已公布"},research:{en:"Research prototype",zh:"研究原型"}};
  function ext(url,content){return '<a href="'+esc(url)+'" target="_blank" rel="noopener noreferrer">'+content+' ↗</a>';}
  function field(e,z,val){return '<div class="dev-field"><dt>'+copy(e,z)+'</dt><dd>'+bi(val)+'</dd></div>';}
  function card(e){
    return '<article class="dev-card" id="dev-'+esc(e.id)+'" data-device="'+esc(e.id)+'"><a class="dev-cover" href="'+esc(e.image.source)+'" target="_blank" rel="noopener noreferrer"><img loading="lazy" decoding="async" src="'+esc(e.image.file)+'" alt="'+esc(e.name.en+' — source visual')+'"></a>'+
      '<div class="dev-img-credit"><span>'+copy("Source visual","原始资料图")+'</span>'+ext(e.image.source,esc(e.image.credit))+'</div><div class="dev-body"><div class="dev-meta"><span class="dev-status '+esc(e.status)+'">'+bi(status[e.status])+'</span><span class="dev-status">'+bi(cat[e.category])+'</span></div>'+
      '<h2>'+bi(e.name)+'</h2><div class="dev-org">'+esc(e.org)+'</div><div class="dev-date">'+bi(e.reference)+'</div>'+bi(e.summary,"p")+
      '<dl class="dev-detail">'+field("Signal","采集信号",e.signal)+field("Form factor","装置形态",e.wear)+'</dl>'+
      '<div class="dev-limits"><strong>'+copy("Evidence & limits","证据与边界")+'</strong>'+bi(e.limit,"p")+'</div>'+
      '<div class="dev-relevance"><strong>'+copy("Neural media / creative reference","神经媒体／创作参考")+'</strong>'+bi(e.relevance,"p")+'</div>'+
      '<div class="dev-links">'+ext(e.url,copy("Official site / project","官方产品／项目"))+e.links.map(function(l){return ext(l.url,bi(l.label));}).join("")+'</div></div></article>';
  }
  function chips(group,dict){return Object.keys(dict).map(function(k){return '<button type="button" class="chip" data-group="'+group+'" data-value="'+k+'" aria-pressed="'+(k==="all")+'">'+bi(dict[k])+(k==="all"?"":'<b>'+board.entries.filter(function(e){return e[group]===k;}).length+'</b>')+'</button>';}).join("");}
  host.innerHTML='<div class="dev-hero" id="devices-overview"><div class="kicker">'+copy("NEURAL MEDIA / OBJECT INDEX","神经媒体／装置档案")+'</div><h1>'+copy("Devices","神经媒体装置")+'</h1>'+
    copy("Interfaces that move computation closer to the body. An evolving atlas of neural sensing, silent speech, physiological feedback, gesture control and AI memory.","计算界面正在向身体靠近。以真实装置为索引，持续观察神经传感、无声语音、生理反馈、手势控制与 AI 记忆。","p")+
    '<div class="dev-stats"><div class="dev-stat"><strong>'+board.entries.length+'</strong>'+copy("Verified cases","已核实案例")+'</div><div class="dev-stat"><strong>05</strong>'+copy("Interface families","装置类别")+'</div><div class="dev-stat"><strong>'+esc(board.checked)+'</strong>'+copy("Last checked (UTC+8)","最近核查（北京时间）")+'</div></div></div>'+
    '<div class="dev-note">'+copy("The umbrella is neural media hardware, not a claim that every device is a BCI. The catalogue separates measured signals, commercial maturity and research evidence. Status does not guarantee stock, regional availability, clinical accuracy or individual benefit.","本页是神经媒体相关硬件索引，并非所有装置都属于脑机接口。按实际信号、商业成熟度及研究证据分列；状态不代表有货、能在当地购买、具备临床准确性或个体效果。")+'</div>'+
    '<div id="devices-catalog" class="sec-head"><h2>'+copy("The collection","装置目录")+'</h2></div><label for="dev-search">'+copy("Search by name, placement or technology","按名称、佩戴位置或技术搜索")+'</label><input id="dev-search" class="dev-search" type="search" placeholder="Temple / EEG / 口腔 / EMG" autocomplete="off">'+
    '<div class="dev-filters" role="group" aria-label="Filter by interface type">'+chips("category",cat)+'</div><div class="dev-filters" role="group" aria-label="Filter by maturity">'+chips("status",status)+'</div><div class="dev-count" role="status" aria-live="polite"></div>'+
    '<div class="dev-grid">'+board.entries.map(card).join("")+'</div><p class="dev-empty" hidden>'+copy("No matching devices. Try another filter.","没有匹配装置，请尝试其他筛选。")+'</p>'+
    '<div class="block" id="devices-signals"><div class="sec-head"><h2>'+copy("Read the signal, not the label","看信号，不只看产品名称")+'</h2></div><div class="dev-gloss">'+[
      ["EEG","脑电 EEG","Scalp electrodes record electrical activity associated with neural populations; they do not read particular thoughts.","头皮电极记录群体神经活动相关电信号，不直接读取具体思想。"],
      ["fNIRS","功能性近红外光谱 fNIRS","Optical changes in haemoglobin provide an indirect signal of haemodynamic response.","通过血红蛋白光学变化间接观测血流与氧合反应。"],
      ["PPG","光电容积脉搏波 PPG","Optical sensing of blood volume changes; placement and validation matter.","光学测量血容量变化；传感位置和验证方式很重要。"],
      ["EMG","肌电 EMG","Peripheral muscle electrical signals can turn tiny gestures into commands.","外周肌肉电信号能将微小动作转换为控制指令。"],
      ["Vibration sensing","机械振动传感","Tooth or bone-conducted articulatory vibration can carry intentional speech information.","牙齿或骨传导的构词振动可携带有意表达的信息。"],
      ["Audio / AI","声音与 AI","Microphone recordings support memory and assistants without interpreting neural signals.","麦克风记录可服务记忆和助手，但不解码脑信号。"]
    ].map(function(g){return '<article><h3>'+copy(g[0],g[1])+'</h3>'+copy(g[2],g[3],"p")+'</article>';}).join("")+'</div></div>';
  var filters={category:"all",status:"all"};
  function apply(){
    var query=host.querySelector("#dev-search").value.trim().toLocaleLowerCase(),shown=0;
    board.entries.forEach(function(e){var yes=(filters.category==="all"||e.category===filters.category)&&(filters.status==="all"||e.status===filters.status)&&(!query||JSON.stringify(e).toLocaleLowerCase().includes(query));document.getElementById("dev-"+e.id).hidden=!yes;if(yes)shown++;});
    host.querySelector(".dev-empty").hidden=shown!==0;
    host.querySelector(".dev-count").innerHTML=copy(shown+" of "+board.entries.length+" devices", "显示 "+shown+" / "+board.entries.length+" 种装置");
    host.querySelectorAll(".dev-filters button").forEach(function(b){b.setAttribute("aria-pressed",String(filters[b.dataset.group]===b.dataset.value));});
  }
  host.addEventListener("click",function(ev){var b=ev.target.closest(".dev-filters button");if(b){filters[b.dataset.group]=b.dataset.value;apply();}});
  host.querySelector("#dev-search").addEventListener("input",apply);
  apply();
})();
