import * as THREE from './three.module.min.js';
import {OrbitControls} from './OrbitControls.js';

const axes = [
  ['z','xy',2,[0,1],['#2563eb','#60a5fa'],1],
  ['y','xz',1,[0,2],['#059669','#34d399'],-1],
  ['x','yz',0,[1,2],['#dc2626','#fb923c'],1]
];
export const CHARTS = axes.flatMap(([axis,plane,index,uv,colors,orientation]) =>
  [1,-1].map((sign,i) => {
    const evalDisk = (u,v) => {
      const coords=[0,0,0];
      coords[uv[0]]=u;
      coords[uv[1]]=v;
      return coords;
    };
    const formula=['u','v'];
    formula.splice(index,0,(sign>0?'+':'−')+'√(1 − u² − v²)');
    return {
      id:axis+(sign>0?'+':'-'),axis,plane,sign,color:colors[i],
      outward:sign===orientation, formula:'('+formula.join(', ')+')',
      evalDisk,
      evalPhi(u,v) {
        const coords=evalDisk(u,v);
        coords[index]=sign*Math.sqrt(Math.max(0,1-u*u-v*v));
        return coords;
      }
    };
  })
);
export const CHART_MAP = new Map(CHARTS.map(chart => [chart.id,chart]));
const fmt = new Intl.NumberFormat('pt-BR',{minimumFractionDigits:3,maximumFractionDigits:3});
export function describe(mode,r,theta) {
  if (mode==='atlas') return [
    'Atlas de seis cartas',
    'Uma carta nos seis extremos dos eixos, duas nos planos coordenados fora dos eixos e três nos octantes.'
  ];
  const c=CHART_MAP.get(mode);
  const t=theta*Math.PI/180;
  const u=r*Math.cos(t), v=r*Math.sin(t);
  const pair=values=>'('+values.map(n=>fmt.format(Math.abs(n)<1e-10?0:n)).join('; ')+')';
  const area=1/Math.sqrt(1-r*r);
  return [
    'Carta '+c.id+' · plano '+c.plane+' · normal '+(c.outward?'externa':'interna'),
    'φ(u,v) = '+c.formula+' · π = ('+c.plane.split('').join(', ')+')',
    '(u,v) = '+pair([u,v])+' · φ(u,v) = '+pair(c.evalPhi(u,v)),
    'Fator de área ‖φᵤ × φᵥ‖ = '+fmt.format(area),
    ...(r>=.90?['Perto da borda do disco, o fator de área cresce sem limite quando r se aproxima de 1.']:[])
  ];
}
export function panel(mode,r,theta) {
  const box=document.createElement('div');
  box.className='atlas-hud';
  box.dataset.chart=mode;
  for (const [i,line] of describe(mode,r,theta).entries()) {
    const row=document.createElement(i===0?'strong':'div');
    row.textContent=line;
    box.append(row);
  }
  if (mode==='atlas') {
    const legend=document.createElement('ul');
    legend.className='atlas-legenda';
    for (const c of CHARTS) {
      const item=document.createElement('li');
      const swatch=document.createElement('span');
      swatch.style.backgroundColor=c.color;
      swatch.setAttribute('aria-hidden','true');
      item.append(swatch,c.id+' ('+c.plane+')');
      legend.append(item);
    }
    box.append(legend);
  }
  return box;
}
export function createScene() {
  const wrap=document.createElement('div');
  wrap.className='atlas-canvas';
  const scene=new THREE.Scene();
  scene.background=new THREE.Color('#f8fafc');
  const camera=new THREE.PerspectiveCamera(38,1,.1,100);
  camera.up.set(0,0,1);
  camera.position.set(2.9,2.7,2.1);
  let renderer;
  try {renderer=new THREE.WebGLRenderer({antialias:true});}
  catch {
    wrap.className='atlas-hud';
    wrap.textContent='WebGL indisponível neste navegador. Consulte as figuras estáticas e use o painel para conferir as coordenadas.';
    return {element:wrap,update(){},dispose(){}};
  }
  const canvas=renderer.domElement;
  canvas.setAttribute('aria-label','Esfera unitária e cartas de projeção ortogonal. Arraste para girar.');
  renderer.setPixelRatio(Math.min(devicePixelRatio||1,2));
  wrap.append(canvas);
  const controls=new OrbitControls(camera,canvas);
  controls.minDistance=1.6;
  controls.maxDistance=8;
  controls.update();
  scene.add(new THREE.AmbientLight(0xffffff,1.4));
  const light=new THREE.DirectionalLight(0xffffff,2);
  light.position.set(4,4,5);
  scene.add(light);
  const sphere=new THREE.Mesh(new THREE.SphereGeometry(1,48,32),
    new THREE.MeshStandardMaterial({color:0xcbd5e1,transparent:true,opacity:.14,depthWrite:false,side:THREE.DoubleSide}));
  scene.add(sphere);
  const axesGroup=new THREE.Group();
  for (const [i,color] of ['#dc2626','#059669','#2563eb'].entries()) {
    const direction=new THREE.Vector3().setComponent(i,1);
    const line=new THREE.Line(new THREE.BufferGeometry().setFromPoints([
      direction.clone().multiplyScalar(-1.3),direction.clone().multiplyScalar(1.42)
    ]),new THREE.LineBasicMaterial({color}));
    const label=document.createElement('canvas');
    label.width=label.height=128;
    const ctx=label.getContext('2d');
    ctx.fillStyle=color;
    ctx.font='italic bold 80px Georgia';
    ctx.textAlign='center';
    ctx.textBaseline='middle';
    ctx.fillText('xyz'[i],64,64);
    const sprite=new THREE.Sprite(new THREE.SpriteMaterial({map:new THREE.CanvasTexture(label),depthTest:false}));
    sprite.scale.set(.26,.26,1);
    sprite.position.copy(direction).multiplyScalar(1.57);
    axesGroup.add(line,sprite);
  }
  const charts=new THREE.Group(), sample=new THREE.Group();
  scene.add(axesGroup,charts,sample);
  function surface(fn,color,opacity) {
    const rings=22, segments=64, vertices=[], indices=[];
    for(let i=0;i<=rings;i++){
      const radius=.9999*Math.sin(i/rings*Math.PI/2);
      for(let j=0;j<=segments;j++){
        const a=j/segments*2*Math.PI;
        vertices.push(...fn(radius*Math.cos(a),radius*Math.sin(a)));
        if(i===0||j===0) continue;
        const d=i*(segments+1)+j, c=d-1, b=d-segments-1, a0=b-1;
        indices.push(a0,c,b,b,c,d);
      }
    }
    const g=new THREE.BufferGeometry();
    g.setAttribute('position',new THREE.Float32BufferAttribute(vertices,3));
    g.setIndex(indices);
    g.computeVertexNormals();
    return new THREE.Mesh(g,new THREE.MeshStandardMaterial({
      color,opacity,transparent:true,side:THREE.DoubleSide,depthWrite:false
    }));
  }
  function circle(c,dashed) {
    const points=Array.from({length:97},(_,i)=>{
      const t=i/96*2*Math.PI;
      return new THREE.Vector3(...c.evalDisk(Math.cos(t),Math.sin(t)));
    });
    const mat=dashed
      ? new THREE.LineDashedMaterial({color:c.color,dashSize:.06,gapSize:.045})
      : new THREE.LineBasicMaterial({color:c.color});
    const line=new THREE.Line(new THREE.BufferGeometry().setFromPoints(points),mat);
    if(dashed) line.computeLineDistances();
    return line;
  }
  function grid(fn,color){
    const points=[];
    for(const k of [-.8,-.6,-.4,-.2,0,.2,.4,.6,.8]){
      const max=Math.sqrt(.998-k*k);
      for(let i=0;i<40;i++){
        const t0=max*(i/20-1),t1=max*((i+1)/20-1);
        points.push(...fn(k,t0),...fn(k,t1),...fn(t0,k),...fn(t1,k));
      }
    }
    const g=new THREE.BufferGeometry();
    g.setAttribute('position',new THREE.Float32BufferAttribute(points,3));
    return new THREE.LineSegments(g,new THREE.LineBasicMaterial({color,opacity:.32,transparent:true}));
  }
  const dot=(size,color)=>new THREE.Mesh(new THREE.SphereGeometry(size,16,16),new THREE.MeshBasicMaterial({color}));
  const diskDot=dot(.036,0x0f172a), sphereDot=dot(.045,0xe11d48);
  const rayGeometry=new THREE.BufferGeometry();
  const rayPosition=new THREE.Float32BufferAttribute(new Float32Array(6),3);
  rayGeometry.setAttribute('position',rayPosition);
  const ray=new THREE.Line(rayGeometry,new THREE.LineBasicMaterial({color:0xe11d48}));
  ray.frustumCulled=false;
  const arrow=new THREE.ArrowHelper(new THREE.Vector3(0,0,1),new THREE.Vector3(),.42,0x15803d,.11,.065);
  sample.add(diskDot,sphereDot,ray,arrow);
  function clear(group) {
    group.traverse(obj=>{
      obj.geometry?.dispose();
      obj.material?.map?.dispose();
      obj.material?.dispose();
    });
    group.clear();
  }
  function paint(){renderer.render(scene,camera);}
  controls.addEventListener('change',paint);
  const size=new ResizeObserver(()=>{
    if(!wrap.clientWidth||!wrap.clientHeight) return;
    camera.aspect=wrap.clientWidth/wrap.clientHeight;
    camera.updateProjectionMatrix();
    renderer.setSize(wrap.clientWidth,wrap.clientHeight);
    paint();
  });
  size.observe(wrap);
  let lastMode;
  function update({mode,r,theta}){
    if(mode!==lastMode){
      lastMode=mode;
      clear(charts);
      if(mode==='atlas'){
        for(const c of CHARTS) charts.add(surface(c.evalPhi,c.color,.26));
        for(const c of CHARTS.filter(c=>c.sign>0)) charts.add(circle(c,false));
      } else {
        const c=CHART_MAP.get(mode);
        charts.add(surface(c.evalDisk,c.color,.14), grid(c.evalDisk,'#475569'),
          circle(c,true),surface(c.evalPhi,c.color,.42),grid(c.evalPhi,'#0f172a'));
      }
    }
    sample.visible=mode!=='atlas';
    if(sample.visible){
      const c=CHART_MAP.get(mode);
      const t=theta*Math.PI/180, u=r*Math.cos(t), v=r*Math.sin(t);
      diskDot.position.set(...c.evalDisk(u,v));
      sphereDot.position.set(...c.evalPhi(u,v));
      rayPosition.setXYZ(0,...diskDot.position);
      rayPosition.setXYZ(1,...sphereDot.position);
      rayPosition.needsUpdate=true;
      arrow.position.copy(sphereDot.position);
      arrow.setDirection(sphereDot.position.clone().multiplyScalar(c.outward?1:-1).normalize());
      arrow.setColor(new THREE.Color(c.outward?0x15803d:0x7c3aed));
    }
    paint();
  }
  return {element:wrap,update,dispose(){
    size.disconnect();
    controls.dispose();
    clear(charts);
    clear(axesGroup);
    sample.remove(arrow);
    arrow.dispose();
    clear(sample);
    sphere.geometry.dispose();
    sphere.material.dispose();
    renderer.dispose();
  }};
}
