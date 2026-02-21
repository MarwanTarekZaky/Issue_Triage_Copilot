
import { useEffect, useState } from 'react'

const API = (import.meta as any).env.VITE_API_BASE || 'http://localhost:8095'

export default function App(){
  const [items,setItems]=useState<any[]>([])
  const [loading,setLoading]=useState(false)

  async function fetchItems(){
    const r = await fetch(API+'/api/triage/items');
    const j = await r.json(); setItems(j)
  }
  useEffect(()=>{ fetchItems() },[])

  async function runTriage(){
    setLoading(true)
    await fetch(API+'/api/triage/run',{method:'POST'})
    await fetchItems(); setLoading(false)
  }

  async function apply(action:'labels'|'comment'){
    const numbers = items.slice(0,10).map(i=>i.number)
    await fetch(API+'/api/triage/apply',{method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({numbers, action})})
    await fetchItems()
  }

  return (
    <div style={{maxWidth:960,margin:'0 auto',padding:24,fontFamily:'system-ui,Segoe UI,Roboto,Arial'}}>
      <h1>Issue Triage Copilot</h1>
      <p>
        <button onClick={runTriage} disabled={loading}>{loading?'Running...':'Run Triage'}</button>
        <button onClick={()=>apply('labels')} style={{marginLeft:8}}>Apply Labels (first 10)</button>
        <button onClick={()=>apply('comment')} style={{marginLeft:8}}>Comment Priority (first 10)</button>
      </p>
      <table style={{width:'100%',borderCollapse:'collapse'}}>
        <thead><tr><th align='left'>#</th><th align='left'>Title</th><th align='left'>Labels</th><th>Priority</th><th>Duplicates</th></tr></thead>
        <tbody>
          {items.map(it=> (
            <tr key={it.id}>
              <td>#{it.number}</td>
              <td><a href={it.url} target='_blank'>{it.title}</a></td>
              <td>{(it.suggestions?.labels||[]).join(', ')}</td>
              <td style={{textAlign:'center'}}>{it.suggestions?.priority}</td>
              <td style={{textAlign:'center'}}>{(it.suggestions?.duplicates||[]).join(', ')||'-'}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
