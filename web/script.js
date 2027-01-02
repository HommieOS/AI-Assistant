const $=id=>document.getElementById(id), gl=$('c').getContext('webgl2');
const token=location.hash.slice(1), W=1024, H=1536, NX=64, NY=96;
let state='idle', word=0;
function shader(type,src){const s=gl.createShader(type);gl.shaderSource(s,'#version 300 es\nprecision highp float;\n'+src);gl.compileShader(s);
    if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))console.error(gl.getShaderInfoLog(s));return s}
const p=gl.createProgram();
gl.attachShader(p,shader(gl.VERTEX_SHADER,`in vec2 pos,uv;uniform vec3 cam;out vec2 t;
    void main(){t=uv;vec2 q=(pos-cam.xy)*cam.z/vec2(512,768);gl_Position=vec4(q.x,-q.y,0,1);}`));
gl.attachShader(p,shader(gl.FRAGMENT_SHADER,`in vec2 t; uniform sampler2D img;uniform float blink;uniform vec2 gaze;out vec4 o;
    void main(){vec2 size=vec2(1024,1536),px=t*size,s=px;float lash=0.;
    for(int i=0;i<2;i++){vec2 c=i==0?vec2(483,120):vec2(535,113);vec2 d=(px-c)/vec2(13,6);float r=dot(d,d);
        if(r<1.){s-=gaze*(1.-r);float lid=mix(-1.,.55,blink)+.25*(1.-d.x*d.x)*blink;
            if(blink>.02&&d.y<lid){s=px-vec2(0,11);lash=(1.-smoothstep(0.,.3,lid-d.y))*blink;}}}
    o=texture(img,s/size);o.rgb*=1.-.65*lash;}`));
gl.linkProgram(p);gl.useProgram(p);
const rest=[],uv=[],idx=[];
for(let j=0;j<=NY;j++)for(let i=0;i<=NX;i++){rest.push(i/NX*W,j/NY*H);uv.push(i/NX,j/NY)}
for(let j=0;j<NY;j++)for(let i=0;i<NX;i++){const a=j*(NX+1)+i,b=a+NX+1;idx.push(a,a+1,b,a+1,b+1,b)}
function buffer(name,data){const b=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,b);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(data),gl.DYNAMIC_DRAW);
    const l=gl.getAttribLocation(p,name);gl.enableVertexAttribArray(l);gl.vertexAttribPointer(l,2,gl.FLOAT,false,0,0);return b}
buffer('uv',uv);const posBuf=buffer('pos',rest), pos=new Float32Array(rest);
gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,new Uint16Array(idx), gl.STATIC_DRAW);
const U=n=>gl.getUniformLocation(p,n);
const sm=(a,b,x)=>{const t=Math.max(0,Math.min(1,(x-a)/(b-a)));return t*t*(3-2*t)};
const seg=(x,y,ax,ay,bx,by)=>{const dx=bx-ax,dy=by-ay,t=Math.max(0,Math.min(1,((x-ax)*dx+(y-ay)*dy)/(dx*dx+dy*dy)));return Math.hypot(x-ax-t*dx,y-ay-t*dy)};
const arms=[[375,340,330,520,340,810,1],[650,335,700,520,725,800,-1]];
const weights=[];
for(let k=0;k<rest.length;k+=2){const x=rest[k],y=rest[k+1];weights.push({
    head:sm(262,200,y)*sm(130,85,Math.abs(x-512)),
    face:Math.exp(-(((x-512)/48)**2)-((y-135)/70)**2),
    mouth:Math.exp(-(((x-512)/42)**2)-((y-183)/26)**2),
    chest:Math.exp(-(((x-512)/150)**2)-((y-370)/130)**2),
    lift:sm(800,320,y), sway:sm(1290,620,y),
    arms:arms.map(a=>{const u=seg(x,y,a[0],a[1],a[2],a[3]),f=seg(x,y,a[2],a[3],a[4],a[5]);
        return [sm(68,34,Math.min(u,f))*sm(335,440,y), sm(68,34,f)*sm(480,570,y)]})})}
function turn(q,cx,cy,a){const dx=q[0]-cx,dy=q[1]-cy,c=Math.cos(a),s=Math.sin(a);q[0]=cx+dx*c-dy*s;q[1]=cy+dx*s+dy*c}
// critically damped springs give ease_in and ease-out an every motion
const springs={};function spring(n,target,k,dt){const s=springs[n]||(springs[n]={x:target,v:0});s.v+=(k*(target-s.x)-2*Math.sqrt(k)*s.v)*dt;s.x+=s.v*dt;return s.x}
let last=0,nextBlink=2,blinkAt=-9,nextLook=1,look=[0,0],nextshift=4,shift=0;
const rnd=(a,b)=>a+Math.random()*(b-a);
function frame(ms){
    const t=ms/1000,dt=Math.min(.033,t-last);last=t;
    if(t>nextBlink){blinkAt=t;nextBlink=t+(Math.random()<.12?.3:rnd(2,6))}
    if(t>nextLook){look=[rnd(-1,1),rnd(-.5,.5)];nextLook=t+rnd(.8,3)}
    if(t>nextshift){shift=rnd(-1,1);nextshift=t+rnd(5,10)}
    const b=t-blinkAt, blink=b<.07?sm(0,.07,b):1-sm(.09,.2,b);
    const c=(t%4.3)/4.3, breath=c<.4?sm(0,.4,c):1-sm(.4,1,c);
    const talk=state=='talking', think=state=='thinking', hear=state=='listening';
    word*=Math.exp(-dt*7)
    const mouth=spring('m',talk?Math.max(word,Math.abs(Math.sin(t*11)*Math.sin(t*4.3))):0,220,dt);
    const tilt=spring('t',hear?.06:think?-.05:talk?Math.sin(t*1.7)*.025:look[0]*.012,30,dt);
    const nod=spring('n',talk?Math.sin(t*3.1)*2.5+word*3:hear?3:think?-3:0,60,dt);
    const yaw=spring('y',think?5:look[0]*2,25,dt), sway=spring('s',shift*7,2.5,dt);
    const gest=spring('g',talk?1:0,8,dt);
    weights.forEach((w,i)=>{const k=i*2,q=[rest[k],rest[k+1]];
        arms.forEach((a,n)=>{const[up,fore]=w.arms[n],side=a[6];
            if(fore)turn(q,a[2],a[3],side*fore*(gest*(.07+.05*Math.sin(t*2.3+n*2))+.012*Math.sin(t*.9+n)));
            if(up)turn(q,a[0],a[1],side*up*(.008*breath+gest*.015))});
        if(w.head)turn(q,511,222,tilt*w.head);
        q[0]+=(q[0]-512)*.025*breath*w.chest+yaw*w.face+sway*w.sway;
        q[1]+=-4*breath*w.lift+nod*w.head+mouth*6*w.mouth;
        pos[k]=q[0];pos[k+1]=q[1]});
    const close=state=='idle'?0:1, z=spring('z',close?1.5:1,6,dt), cy=spring('cy',close?520:768,6,dt);
    gl.bindBuffer(gl.ARRAY_BUFFER,posBuf);gl.bufferSubData(gl.ARRAY_BUFFER,0,pos);
    gl.uniform3f(U('cam'),512,cy,z);gl.uniform1f(U('blink'),blink);
    gl.uniform2f(U('gaze'),spring('gx',think?3:look[0]*2,200,dt),spring('gy',think?-2:look[1]*1.5,200,dt));
    gl.drawElements(gl.TRIANGLES,idx.length,gl.UNSIGNED_SHORT,0);
    requestAnimationFrame(frame)}
const img=new Image();img.onload=()=>{gl.bindTexture(gl.TEXTURE_2D,gl.createTexture());
    gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,true);
    gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,img);gl.generateMipmap(gl.TEXTURE_2D);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
    requestAnimationFrame(frame)};
img.src='character.png';
const api=(path,body={})=>fetch(path,{method:'POST',headers:{'X-Token':token},body:JSON.stringify(body)}).then(r=>r.json());
// ---------------- interface ---------
const names={idle:'Ready to chat',listening:'Listening...',thinking:'Thinking...',talking:'Speaking'};
setInterval(()=>$('status').textContent=names[state],200);
function show(who,text){
    $('welcome').hidden=true;
    const m=document.createElement('div');
    m.className='msg'+(who=='You'?' you':'');
    m.textContent=who=='Reminder'?'Reminder: '+text:text;
    $('log').append(m);
    $('chat').scrollTop=1e9;
    return m;
}
let live=null; // bubble that is still streaming
function stream(part){
    if(!live)live=show('AI','');
    live.textContent+=part;
    $('chat').scrollTop=1e9;
}

let job=0;
function cancel(){
    job++;state='idle';live=null;
    speechSynthesis.cancel();
    api('/cancel');
}
setInterval(()=>{
    const busy=state!='idle';
    $('send').textContent=busy?'\u25a0':'\u27a4';
    $('send').title=busy?'Stop':'Send';
},100);

function reply(text){
    const id=job;
    if(live)live.textContent=text;else show('AI',text);
    live=null;state='talking'
    const done=()=>{if(id===job)state='idle'};
    if(!$('voice').checked)return setTimeout(done,Math.min(6000,1000+text.length*30));
    const u=new SpeechSynthesisUtterance(text.slice(0,600));
    u.onboundary=()=>word=1;u.onend=u.onerror=done;
    speechSynthesis.cancel();speechSynthesis.speak(u);window.speaking=u;
}
function online(ok){
    $('online').textContent=ok?'Hommie is Online':'Hommie is Offline';
    $('online').classList.toggle('off',!ok);
}
async function poll() {
    try{
        for(const e of await api('/poll')){
            if(e.type!='reminder'&&e.id!==job)continue; //from a cancelled request
            if(e.type=='state')state=e.text;
            else if(e.type=='delta')stream(e.text);
            else if(e.type=='you')show('You',e.text);
            else if(e.type=='ai')reply(e.text);
            else if(e.type=='reminder')show('Reminder',e.text);
            else{$('what').textContent=e.text;$('ask').showModal()}
        }
        online(true);
    }catch{online(false)}
    setTimeout(poll,120);
}
function send(text){
    text=text.trim();
    if(!text||state!='idle')return;
    show('You',text);state='thinking';$('q').value='';api('/ask',{text,id:++job});
}
function talk(){if(state=='idle'){state='listening';api('/listen',{id:++job})}}
const answer=ok=>{$('ask').close();api('/confirm',{ok})};
$('yes').onclick=()=>answer(true);
$('no').onclick=()=>answer(false);
$('ask').oncancel=()=>api('/confirm',{ok:false});
$('q').onkeydown=e=>{if(e.key=='Enter')send($('q').value)};
$('send').onclick=()=>state=='idle'?send($('q').value):cancel();
$('mic').onclick=talk;
for(const b of document.querySelectorAll('[data-ask]'))b.onclick=()=>{
    const a=b.dataset.ask;
    if(a=='voice')talk();else if(a)send(a);else $('q').focus();
};
$('gear').onclick=async()=>{
    $('settings').showModal();
    const u=await api('/usage');
    $('settings').querySelector('h3').textContent=
        'Settings - today: '+u.requests+' requests, '+u.tokens+' tokens';
};
$('done').onclick=()=>$('settings').close();
$('clear').onclick=()=>{$('log').textContent='';$('welcome').hidden=false;$('settings').close()};
$('quiet').onclick=cancel;
poll();

// ------------------memory -------
const box=document.createElement('div');
box.style.cssText='max-height:40vh;overflow:auto;margin:12px 0';
$('settings').insertBefore(box,$('done'));
async function memory(){
    const items=await api('/memory');
    box.textContent=items.length?'':'Nothing saved yet.';
    for(const m of items){
        const row=document.createElement('p'),del=document.createElement('button');
        row.textContent=m.label+' ';del.textContent='Delete';
        del.onclick=async()=>{
            if(del.textContent=='Delete'){del.textContent='Sure?';return}
            await api('/forget',{kind:m.kind,id:m.id});
            if(m.kind=='chats'){$('log').textContent='';$('welcome').hidden=false}
            memory();
        };
        row.append(del);box.append(row);
    }
}
const openSettings=$('gear').onclick;
$('gear').onclick=async()=>{openSettings();memory()};
api('/history').then(list=>{
    for(const m of list)show(m.role=='user'?'You':'AI',m.content);
});

// --------- home screen and import------
const hour=new Date().getHours();
$('hello').firstChild.textContent=hour<12?'Morning, ':hour<17?'Afternoon, ':'Evening, ';
function fill(text){$('q').value=text;$('q').focus()}
for(const b of document.querySelectorAll('[data-fill'))b.onclick= () =>fill(b.dataset.fill);
$('home').onclick=()=>$('welcome').hidden=false;
$('chatnav').onclick=()=>{$('welcome').hidden=true;$('q').focus()};
function list(id,rows,empty){
    $(id).textContent='';
    for(const text of rows.length?rows:[empty]){
        const line=document.createElement('p');
        line.textContent=text;$(id).append(line);
    }
}
async function dashboard(){
    try{
        const d=await api('/dashboard');
        list('reminders',d.reminders,'No reminders');
        list('projects',d.projects.map(p=>p[0]+': '+p[1]),'No project notes yet');
        list('usage',[d.usage.requests+' requests',d.usage.tokens+' tokens'],'');
        $('model').textContent=d.model;
    }catch{}
    setTimeout(dashboard,5000);
}
dashboard();
$('import').onclick=()=>$('file').click();
$('file').onchange=()=>{
    const f=$('file').files[0];$('file').value='';
    if(!f)return;
    if(f.size>10*1024*1024)return show('AI','That file is larger than 10 MB.');
    const reader=new FileReader();
    reader.onload=async()=>{
        try{
            const r=await api('/upload',{name:f.name,data:reader.result.split(',')[1]||''});
            if(r.error)return show('AI',r.error);
            show('AI','Imported to '+r.path+(r.searchable?'. Ask me about it.':'. Saved, but I cannot read this file type.'));
            if(r.searchable)fill('Read '+r.path+' and summarise it');
        }catch{show('AI','The import failed.')}
    };
    reader.readAsDataURL(f);
}