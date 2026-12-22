// Sparse TF-IDF features using the vocabulary and IDF values from scikit-learn.
function vector(text,v,chars=false,bigrams=false,log=false){
 let tokens=text.split(' ').filter(t=>t.length>1), grams=[...tokens]
 if(chars){
   grams=[]
   for(let t of text.split(' ').filter(Boolean)){
     t=' '+t+' '
     for(let n=3;n<=5;n++){
       for(let i=0;i+n<=t.length;i++) grams.push(t.slice(i,i+n))
       if(t.length<=n)break
     }
   }
 }else if(bigrams)grams.push(...tokens.slice(1).map((e,i)=>tokens[i]+' '+e))
 const counts=new Map()
 for(const gram of grams){
   const j=v.vocab[gram]
   if(Number.isInteger(j))counts.set(j,(counts.get(j)||0)+1)
 }
 let sum=0
 for(const [j,c] of counts){
   const x=(log?1+Math.log(c):c)*v.idf[j]
   sum+=x*x;counts.set(j,x)
 }
 for(const [j,x] of counts)counts.set(j,x/Math.sqrt(sum))
 return counts
}
function dot(v,x){let s=0;for(const [j,w] of v)s+=w*(x[j]||0);return s}
