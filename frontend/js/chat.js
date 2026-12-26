export function mountChat(root,money,productLink) {
  root.innerHTML=`<section id="chat-panel" class="chat" hidden aria-label="SIA chat">
  <header class="chat-head"><div><strong>SIA</strong><small>StyleSense Intelligent Assistant</small></div><button id="chat-expand" aria-label="Maximise chat">⤢</button><button id="chat-min" aria-label="Minimise chat">−</button><button id="chat-close" aria-label="Close chat">×</button></header>
  <div class="chat-tools"><span id="chat-mode">Connecting…</span><button id="chat-clear">Clear chat</button></div>
  <div id="chat-log" class="chat-log" role="log" aria-label="Messages"></div>
  <div class="quick"><button>Men’s shirts under ₹1000</button><button>Return policy</button><button>जीन्स दिखाओ</button></div>
  <form id="chat-form"><input id="chat-input" aria-label="Message" placeholder="Ask about fit, products, or delivery" maxlength="500" autocomplete="off"><button id="chat-send" aria-label="Send message">↑</button></form>
  </section><button id="chat-launch" class="chat-launch" aria-controls="chat-panel" aria-expanded="false">✦ <span>Ask SIA</span></button>`;
  const el=id=>root.querySelector('#chat-'+id);
  const panel=el('panel'), log=el('log'), input=el('input'), launch=el('launch');
  let loaded=false, busy=false, configured=false;
  function scroll(){log.scrollTop=log.scrollHeight;}
  function bubble(text, role='sia', time=new Date()){
    const box=document.createElement('div');box.className='bubble '+role;
    const content=document.createElement('div');content.textContent=text;box.append(content);
    const timestamp=document.createElement('time');timestamp.dateTime=time.toISOString();
    timestamp.textContent=time.toLocaleTimeString([], {hour:'2-digit',minute:'2-digit'});box.append(timestamp);
    log.append(box);scroll();return box;
  }
  function welcome(){log.replaceChildren();bubble("Hey! I'm SIA, your personal StyleSense shopping assistant. How can I help you find your perfect style today?");}
  function display(answer,time){
    const heading=answer.mode==='live'?'Groq-assisted answer':answer.mode==='offline'?'Offline demo':'Store guide';
    el('mode').textContent=heading;
    const box=bubble(answer.text,'sia',time);
    if(answer.notice){const note=document.createElement('small');note.textContent=answer.notice;box.append(note);}
    for(const p of answer.products){
      const a=document.createElement('a');a.className='chat-card';a.href=productLink(p);
      const img=document.createElement('img');img.src=p.image;img.alt='';
      const label=document.createElement('span');label.textContent=p.name+' · '+money(p.price);
      a.append(img,label);box.append(a);
    }
    scroll();
  }
  async function request(method='GET',message){
    const response=await fetch('/api/chat',{method,headers:message===undefined?{}:{'Content-Type':'application/json'},body:message===undefined?undefined:JSON.stringify({message})});
    const data=await response.json();
    if(!response.ok) throw new Error(data.detail||'Chat could not connect.');
    return data;
  }
  function lock(value){busy=value;el('send').disabled=value;el('clear').disabled=value;}
  async function toggle(open){
    panel.hidden=!open;launch.setAttribute('aria-expanded',open);
    if(!open){launch.focus();return;}
    input.focus();
    if(loaded||busy)return;
    welcome();lock(true);
    try {
      const data=await request();loaded=true;configured=data.configured;
      el('mode').textContent=configured?'Groq configured':'Offline demo';
      for(const turn of data.turns){const time=new Date(turn.at);bubble(turn.question,'user',time);display(turn.response,time);}
    }catch{bubble('Chat history is unavailable. You can still try sending a message.','error');}
    finally{lock(false);}
  }
  launch.onclick=()=>toggle(panel.hidden);
  el('close').onclick=()=>toggle(false);
  el('min').onclick=()=>toggle(false);
  el('expand').onclick=()=>{const expanded=panel.classList.toggle('expanded');el('expand').setAttribute('aria-label',expanded?'Restore chat size':'Maximise chat');};
  el('clear').onclick=async()=>{if(busy)return;lock(true);try{await request('DELETE');welcome();el('mode').textContent=configured?'Groq configured':'Offline demo';}catch{bubble('Could not clear chat. Try again.','error');}finally{lock(false);}};
  async function send(value){
    if(busy)return;
    const message=value.trim();
    if(!message||message.length>500){bubble('Enter a message between 1 and 500 characters.','error');return;}
    input.value='';bubble(message,'user');lock(true);
    const typing=bubble('SIA is typing…','typing');
    try{const answer=await request('POST',message);typing.remove();display(answer);}
    catch(error){typing.remove();bubble(error instanceof TypeError?'Connection lost. Please try again.':error.message,'error');input.value=message;}
    finally{lock(false);}
  }
  el('form').onsubmit=e=>{e.preventDefault();send(input.value);};
  root.querySelectorAll('.quick button').forEach(button=>button.onclick=()=>send(button.textContent));
}
