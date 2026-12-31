// Chất đất nặn: màu loang nhẹ, vết lõm ngón tay, vân tay. Dùng chung cho phòng và nhân vật.
import*as T from'./three.module.js';import{RoundedBoxGeometry as RB}from'./RoundedBoxGeometry.js';
export const NHIEU=`float hs(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
vec3 h3(vec3 p){p=fract(p*vec3(.1031,.1030,.0973));p+=dot(p,p.yxz+33.33);return fract((p.xxy+p.yxx)*p.zyx);}
float nh(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(hs(i),hs(i+vec3(1,0,0)),f.x),mix(hs(i+vec3(0,1,0)),hs(i+vec3(1,1,0)),f.x),f.y),mix(mix(hs(i+vec3(0,0,1)),hs(i+vec3(1,0,1)),f.x),mix(hs(i+vec3(0,1,1)),hs(i+vec3(1,1,1)),f.x),f.y),f.z);}
float lomTay(vec3 p){vec3 q=p+1.5*nh(p*.46),i=floor(q),f=fract(q);float s=0.;for(int x=-1;x<2;x++)for(int y=-1;y<2;y++)for(int z=-1;z<2;z++){vec3 g=vec3(x,y,z),d=g+h3(i+g)-f;s+=exp(-9.*dot(d,d));}return -log(s+1e-4)/9.;}
float dat(vec3 p,float k){float h=lomTay(p*6.5)*.050*k+nh(p*11.)*.008+nh(p*42.)*.0018;vec3 c=floor(p*3.2),o=(c+.40+.2*h3(c+5.))/3.2;float d=length((p-o)*vec3(1.,.72,1.));return h+.00050*sin(d*270.+3.*nh(p*9.))*smoothstep(.13,.05,d)*step(.45,hs(c+9.));}
`;
export const LOI=`{float h=HH;vec3 sx=dFdx(-vViewPosition),sy=dFdy(-vViewPosition),r1=cross(sy,normal),r2=cross(normal,sx);float de=dot(sx,r1);vec3 g=sign(de)*(dFdx(h)*r1+dFdy(h)*r2);normal=normalize(abs(de)*normal-g);}`;
const KHO=new Map;
export function mau(c,o={}){ // c: [đỏ, lục, lam] 0..1 như trong noi.py
 const kh=c.join()+JSON.stringify(o);if(KHO.has(kh))return KHO.get(kh);const m=new T.MeshStandardMaterial({color:new T.Color(c[0]**2,c[1]**2,c[2]**2),roughness:o.bong??.74,metalness:0});if(o.sang){m.emissive=m.color.clone();m.emissiveIntensity=o.sang}
 m.onBeforeCompile=s=>{s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vG;').replace('#include <begin_vertex>','#include <begin_vertex>\nvG=(modelMatrix*vec4(position,1.)).xyz;');
  s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 vG;'+NHIEU).replace('#include <normal_fragment_maps>',LOI.replace('HH',`dat(vG,${(o.lom??1).toFixed(2)})*${(o.k??.8).toFixed(2)}`)).replace('#include <color_fragment>','diffuseColor.rgb*=(.88+.22*nh(vG*4.))*(1.-.10*smoothstep(.35,.8,nh(vG*13.)));')};
 m.customProgramCacheKey=()=>'dat'+(o.lom??1)+(o.k??.8);KHO.set(kh,m);return m}
export const hop=(w,h,d,r=.04)=>new RB(2*w,2*h,2*d,3,Math.min(r,w*.99,h*.99,d*.99)); // nửa cạnh
export const tru=(r0,r1,h,n=36)=>{const e=Math.min(.02,h*.6,Math.min(r0,r1)*.5),p=[[0,-h],[r0-e,-h],[r0-e*.3,-h+e*.3],[r0,-h+e],[r1,h-e],[r1-e*.3,h-e*.3],[r1-e,h],[0,h]].map(q=>new T.Vector2(...q));return new T.LatheGeometry(p,n)};
export const cau=(r,n=24)=>new T.SphereGeometry(r,n,Math.round(n*.7));
export const vong=(R,r,cung=Math.PI*2)=>new T.TorusGeometry(R,r,12,48,cung);
const Y=new T.Vector3(0,1,0);
export function dat3(cha,g,m,x=0,y=0,z=0,o={}){const v=new T.Mesh(g,m);v.position.set(x,y,z);if(o.r)v.rotation.set(...o.r);if(o.s)v.scale.set(...o.s);v.castShadow=o.bong??true;v.receiveShadow=true;cha.add(v);return v}
export function que(cha,a,b,r,m,o={}){const A=new T.Vector3(...a),B=new T.Vector3(...b),d=B.clone().sub(A),v=new T.Mesh(new T.CapsuleGeometry(r,d.length(),5,14),m);v.position.copy(A).add(B).multiplyScalar(.5);v.quaternion.setFromUnitVectors(Y,d.normalize());v.castShadow=o.bong??true;v.receiveShadow=true;cha.add(v);return v}
export const nhom=(cha,x=0,y=0,z=0,ry=0)=>{const g=new T.Group;g.position.set(x,y,z);g.rotation.y=ry;cha.add(g);return g};
