function calculate({query,area='All'}){
 const tokens=(query.toLowerCase().match(/[a-z]+/g)||[]).filter(t=>t.length>1&&!M.stop.includes(t))
 const text=tokens.join(' '),w=vector(text,M.word,false,false,true),c=vector(text,M.char,true,false,true)
 const [a,b,k]=M.weights
 const scores=M.docs.map((doc,i)=>{
   let bm=0
   for(const j of w.keys()){
     const f=M.tf[i][j]||0
     bm+=2.5*f*M.idf[j]/(f+M.norm[i])
   }
   return {...doc,score:a*dot(w,M.w[i])+b*dot(c,M.c[i])+k*bm/(4+bm)}
 }).filter(d=>area==='All'||d.area===area).sort((a,b)=>b.score-a.score)
 const top=scores[0], hits=scores.slice(0,3).map(r=>({...r,score:+r.score.toFixed(4)}))
 const reject=reason=>({status:'No reliable match',hits:[],reason})
 if(!top||top.score<M.threshold)return reject('Add an exception name or a more specific error message.')
 const words=[...new Set(tokens.filter(t=>M.terms[top.id].includes(t)))]
 if(words.length<2&&!words.some(t=>t.endsWith('error')&&t.length>5))return reject('Too little shared evidence. Include the precise error and context.')
 if(scores[1]&&top.score-scores[1].score<M.margin)return {status:'Needs clarification',hits,reason:'Two guides scored similarly. Check the system and exact error.'}
 return {status:'Guide found',hits,answer:top.inspect,citation:top.id+' / inspect',mode:'Default first check'}
}
