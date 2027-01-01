export const sat=x=>Math.min(1,Math.max(0,x))
export const mix=(a,b,u)=>a+(b-a)*u
export function suave(a,b,t){const p=sat((t-a)/(b-a));return p*p*(3-2*p)}
export function azar(s){return ()=>((s=Math.imul(1664525,s)+1013904223|0)>>>0)/4294967296}
