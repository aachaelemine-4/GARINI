const field = document.querySelector("#snake");
const ctx = field.getContext("2d");
const end = Number(field.dataset.end);
const size = 12, cell = field.width / size;
const vectors = {up:[0,-1],down:[0,1],left:[-1,0],right:[1,0]};
let body = [[3,6],[2,6]], direction = [0,0], next = direction, choices = [], answer, score = 0;
const feedback = document.querySelector("#feedback");
function question(){
  const a = 1 + Math.floor(Math.random()*8), b = 1 + Math.floor(Math.random()*8);
  answer = a+b;
  document.querySelector("#question").textContent = a+" + "+b+" = ?";
  const open=[];
  for(let x=0;x<size;x++) for(let y=0;y<size;y++) if(!body.some(p=>p[0]===x&&p[1]===y)) open.push([x,y]);
  choices = [answer,answer+1].map(value=>({p:open.splice(Math.floor(Math.random()*open.length),1)[0],value}));
}
function steer(name){
  const v = vectors[name];
  if(v && !(direction[0]===-v[0] && direction[1]===-v[1])) next=v;
}
field.addEventListener("keydown", e=>{
  const key=e.key.replace("Arrow","").toLowerCase();
  if(vectors[key]){e.preventDefault();steer(key);}
});
document.querySelectorAll("[data-dir]").forEach(el=>el.addEventListener("click",()=>{steer(el.dataset.dir);field.focus();}));
function draw(){
  ctx.fillStyle="#e2efda";ctx.fillRect(0,0,field.width,field.height);
  body.forEach(([x,y],i)=>{ctx.fillStyle=i?"#41826b":"#174d3d";ctx.fillRect(x*cell+2,y*cell+2,cell-4,cell-4);});
  choices.forEach(({p:[x,y],value})=>{ctx.fillStyle="#fff4bc";ctx.fillRect(x*cell,y*cell,cell,cell);ctx.fillStyle="#322f29";ctx.font="bold 18px sans-serif";ctx.textAlign="center";ctx.fillText(value,x*cell+cell/2,y*cell+21);});
}
question();draw();field.focus();
const timer=setInterval(()=>{
  const seconds=Math.max(0,Math.ceil((end-Date.now())/1000));
  document.querySelector("#time").textContent=Math.floor(seconds/60)+" min "+seconds%60+" s";
  if(!seconds){clearInterval(timer);feedback.textContent="Pause terminée ! Calculs réussis : "+score;return;}
  direction=next;
  if(!direction[0]&&!direction[1])return;
  const p=body[0].map((n,i)=>(n+direction[i]+size)%size);
  const pick=choices.find(c=>c.p[0]===p[0]&&c.p[1]===p[1]);
  if(body.slice(0,-1).some(s=>s[0]===p[0]&&s[1]===p[1])){
    body=[[3,6],[2,6]];direction=[0,0];next=direction;feedback.textContent="Choisis une direction pour repartir.";question();
  }else{
    body.unshift(p);
    if(pick?.value===answer){score++;feedback.textContent="Bravo ! Calculs réussis : "+score; if(body.length>40)body.length=40;question();}
    else {body.pop();if(pick){feedback.textContent="Essaie l’autre nombre.";}}
  }
  draw();
},320);
