const q=new URLSearchParams(location.search);
const LOGO=(s,c='#e3bc69',p='#fff')=>`<svg width="${s}" height="${s}" viewBox="196 196 632 632" fill="none"><circle cx="512" cy="512" r="272" stroke="${c}" stroke-width="56"/><ellipse cx="512" cy="512" rx="272" ry="104" stroke="${c}" stroke-width="48"/><circle cx="512" cy="512" r="56" fill="${p}"/></svg>`;
const ez=t=>{t=Math.max(0,Math.min(1,t));return t*t*t*(t*(6*t-15)+10)};
