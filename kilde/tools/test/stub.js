(function(){
  var D = window.__FIX || {};
  try { var saved = localStorage.getItem('__D'); if (saved && !window.__FRESH) D = JSON.parse(saved); } catch (e) {}
  function persist(){ try { localStorage.setItem('__D', JSON.stringify(D)); } catch (e) {} }
  window.__D = function(){ return D; };
  function q(tbl){ var self={_tbl:tbl,_col:null,_id:null,_del:false,
    select:function(){return self}, eq:function(k,v){ if(k==='col') self._col=v; if(k==='id') self._id=v; return self},
    range:function(){ var m=D[self._col]||{}; return Promise.resolve({data:Object.keys(m).map(function(id){return {id:id,data:m[id]}}),error:null}); },
    maybeSingle:function(){ var m=D[self._col]||{}; return Promise.resolve({data: self._tbl==='docs' && m[self._id] ? {data:m[self._id]} : null,error:null}); },
    upsert:function(row){ if(self._tbl==='docs'){ (D[row.col]=D[row.col]||{})[row.id]=row.data; persist(); } return Promise.resolve({error:null}); },
    delete:function(){ self._del=true; return self; },
    then:function(r,j){ if(self._del && self._tbl==='docs' && self._col && self._id){ if(D[self._col]) delete D[self._col][self._id]; persist(); } return Promise.resolve({data:[],error:null}).then(r,j); } }; return self; }
  window.supabase={createClient:function(){ return {
    from:function(t){return q(t)},
    rpc:function(fn,a){ var w=(a&&a.words||[]).join(' ');
      if(fn==='mvt_search') return Promise.resolve({data:[{id:'m1',name:'Kylling, bryst, uten skinn, rå',kcal:106,protein:23,carbs:0,fat:1.5},{id:'m2',name:'Kylling, lår, grillet',kcal:190,protein:26,carbs:0,fat:9.5}].filter(function(r){return /kyll/.test(w)}),error:null});
      if(fn==='off_search') return Promise.resolve({data:[{code:'7039610000318',name:'Kyllingfilet naturell',brand:'Prior',kcal:106,protein:23,carbs:0,fat:1.5,basis:'g'},{code:'7037203000046',name:'Kyllingpålegg',brand:'Den Stolte Hane',kcal:95,protein:18,carbs:1,fat:2,basis:'g'}].filter(function(r){return /kyll/.test(w)}),error:null});
      return Promise.resolve({data:[],error:null})},
    functions:{invoke:function(){return Promise.resolve({data:null,error:null})}},
    channel:function(){var c={on:function(){return c},subscribe:function(){return c}};return c},
    auth:{onAuthStateChange:function(){}, getSession:function(){return Promise.resolve({data:{session:{user:{id:'u1',email:'test@example.com'}}}})}, signOut:function(){}}
  }}};
})();
