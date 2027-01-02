import{PR}from'../ground.js';import{glows}from'../lib.js';
import{city,podium,loadFlags,loadPhotos,frame,hercules,throne,table,hall,store,tanker,heli,puffs,flames,mat}from'./sets.js';
await loadFlags(['us','il','pk','tr','eg','sa','qa']);
const TJ=await(await fetch('/film/t.json')).json(),_t={};TJ.L.forEach(l=>_t[l.id]=l);export const at=i=>_t[i].a,en=i=>_t[i].b,DUR=TJ.D;window.DUR=DUR;
// a word inside a line, by its place in the text
const wd=(id,w,o=0)=>{const l=_t[id],i=l.s.indexOf(w);if(i<0)throw Error(id+' '+w);return l.a+(l.b-l.a)*i/l.s.length+o};window.wd=wd;
const CT={teh:[51.40,35.70],isf:[51.67,32.66],mas:[59.58,36.29],qom:[50.88,34.64],shi:[52.53,29.6],tab:[46.29,38.07],kar:[50.95,35.83],hor:[56.35,26.62],far:[50.17,27.99]};
