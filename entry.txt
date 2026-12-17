// CSV dedupe: first wins, order+header kept.
// quote-free rows: indexOf memchr jump; byte scan around
// quotes (quoted , \n "" survive), CRLF/blanks dropped.
// Latin1 keys in Set: O(n), O(unique) RAM, no
// split/parse/decode. Exact-record ("a",b!=a,b); hash-only
// risks drops.
let S=new Set,{stdin,stdout:W}=process,O='',b=Buffer.of(),q=0,f=1,i=0,j,m;
const emit=r=>{if(r.at(-1)==10)r=r.subarray(0,-1);if(r.at(-1)==13)r=r.subarray(0,-1);if(!r.length)return;
const k=r.toString('latin1');if(!S.has(k)){S.add(k);O+=k+'\n'}
if(O.length>1<<16){W.write(O,'latin1');O=''}};
for await(const ch of stdin){b=Buffer.concat([b,ch]);
for(;;){while(!q&&(j=b.indexOf(10,i))>=0&&!b.subarray(i,j).includes(34))
{emit(b.subarray(0,j));b=b.subarray(j+1);i=0;f=1}
m=0;for(;i<b.length;i++){
if(b[i]==34){if(q){if(i+1>=b.length)break;b[i+1]==34?i++:q=0}else{q=f;f=0}}
else if(!q){if(b[i]==10){emit(b.subarray(0,i));b=b.subarray(i+1);i=0;f=1;m=1;break}
else f=b[i]==44}}
if(!m)break}}
emit(b);W.write(O,'latin1');
