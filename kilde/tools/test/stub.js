(function(){
  var D = window.__FIX || {};
  try { var saved = localStorage.getItem('__D'); if (saved && !window.__FRESH) D = JSON.parse(saved); } catch (e) {}
  function persist(){ try { localStorage.setItem('__D', JSON.stringify(D)); } catch (e) {} }
  window.__D = function(){ return D; };
  /* Valg for tester (fuzz_logger.py): window.__STUBOPT = { min, max } (forsinkelse i ms, halvparten hver vei), doc (egen forsinkelse for oppslag av ett dokument, f.eks. meta/draft) og echo (sanntidsekko
     etter hver skriving, som den ekte Supabase sender også til enheten som skrev). Uten valg svarer stubben med en gang som før. */
  var O = window.__STUBOPT || {}, rt = [];
  function lag(){ return O.max ? (O.min || 0) + Math.random() * (O.max - (O.min || 0)) : 0; }
  /* For stabil_mat.py: localStorage '__lat' = ms per kall, '__failCol' = samling som ikke kan hentes, '__failSet' = samling som ikke kan lagres, '__rpcLat' = tregt søk. */
  function ls(k){ try { return localStorage.getItem(k); } catch (e) { return null; } }
  function net(fn, extra){ var fast = +ls('__lat') || 0; if (fast) return new Promise(function (r) { setTimeout(function () { r(JSON.parse(JSON.stringify(fn()))); }, fast); }); if (!O.max) return Promise.resolve(fn()); var ms = (extra || lag()) / 2;
    return new Promise(function (r) { setTimeout(function () { var v = JSON.parse(JSON.stringify(fn())); setTimeout(function () { r(v); }, ms); }, ms); }); }
  function echo(col, id){ if (O.echo) setTimeout(function () { rt.forEach(function (f) { f({ new: { col: col, id: id } }); }); }, 30 + lag() / 2); }
  /* Versjon per rad (updated_at), som i den ekte databasen: update med gammel versjon treffer ingen rad. */
  var V = {}, vn = 0;
  function ver(col, id){ return V[col + '/' + id]; }
  /* En annen enhet skriver: rett i «databasen», med sanntidsmelding hit. */
  window.__remote = function (col, id, data) { (D[col] = D[col] || {})[id] = data; V[col + '/' + id] = new Date(1e12 + ++vn).toISOString(); persist(); echo(col, id); };
  function q(tbl){ var self={_tbl:tbl,_col:null,_id:null,_del:false,
    select:function(){return self}, eq:function(k,v){ if(k==='col') self._col=v; if(k==='id') self._id=v; if(k==='updated_at') self._v=v; return self},
    range:function(){ return net(function(){ if (ls('__failCol')===self._col) return {data:null,error:{message:'nett'}}; var m=D[self._col]||{}; return {data:Object.keys(m).map(function(id){return {id:id,data:m[id],updated_at:ver(self._col,id)}}),error:null}; }); },
    maybeSingle:function(){ return net(function(){ var m=D[self._col]||{}; return {data: self._tbl==='docs' && m[self._id] ? {data:m[self._id],updated_at:ver(self._col,self._id)} : null,error:null}; }, O.doc); },
    upsert:function(row){ return net(function(){ if(self._tbl==='docs'){ if (ls('__failSet')===row.col) return {error:{message:'nett'}}; (D[row.col]=D[row.col]||{})[row.id]=row.data; V[row.col+'/'+row.id]=row.updated_at; persist(); echo(row.col,row.id); } return {error:null}; }); },
    update:function(row){ self._up=row; return self; },
    delete:function(){ self._del=true; return self; },
    then:function(r,j){ return net(function(){ if(self._up && self._tbl==='docs'){ if (ls('__failSet')===self._col) return {error:{message:'nett'}}; var m=D[self._col]||{}; if(!m[self._id] || (self._v && ver(self._col,self._id) && ver(self._col,self._id)!==self._v)) return {data:[],error:null}; m[self._id]=self._up.data; V[self._col+'/'+self._id]=self._up.updated_at; persist(); echo(self._col,self._id); return {data:[{id:self._id}],error:null}; } if(self._del && self._tbl==='docs' && self._col && self._id){ if(D[self._col]) delete D[self._col][self._id]; persist(); echo(self._col,self._id); } return {data:[],error:null}; }).then(r,j); } }; return self; }
  window.supabase={createClient:function(){ return {
    from:function(t){return q(t)},
    rpc:function(fn,a){ var L=+ls('__rpcLat')||0; if(L&&!a.__d){ a=Object.assign({},a,{__d:1}); var me=this; return new Promise(function(r){ setTimeout(function(){ me.rpc(fn,a).then(r); },L); }); } var w=(a&&a.words||[]).join(' ');
      if(fn==='mvt_search') return Promise.resolve({data:[{id:'m1',name:'Kylling, bryst, uten skinn, rå',kcal:106,protein:23,carbs:0,fat:1.5},{id:'m2',name:'Kylling, lår, grillet',kcal:190,protein:26,carbs:0,fat:9.5}].filter(function(r){return /kyll/.test(w)}),error:null});
      if(fn==='off_search') return Promise.resolve({data:[{code:'7039610000318',name:'Kyllingfilet naturell',brand:'Prior',kcal:106,protein:23,carbs:0,fat:1.5,basis:'g'},{code:'7037203000046',name:'Kyllingpålegg',brand:'Den Stolte Hane',kcal:95,protein:18,carbs:1,fat:2,basis:'g'}].filter(function(r){return /kyll/.test(w)}),error:null});
      return Promise.resolve({data:[],error:null})},
    functions:{invoke:function(){return Promise.resolve({data:null,error:null})}},
    channel:function(){var c={on:function(ev,f,cb){ if(typeof cb==='function') rt.push(cb); return c},subscribe:function(){return c}};return c},
    auth:{onAuthStateChange:function(){}, getSession:function(){return Promise.resolve({data:{session:{user:{id:'u1',email:'test@example.com'}}}})}, signOut:function(){}}
  }}};
})();
