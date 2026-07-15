import { useEffect, useState } from 'react'
import { Bot, Send, Building2, X } from 'lucide-react'
import { getDepartments, sendChat } from './api'
import DepartmentSelector from './components/DepartmentSelector'
import MessageList from './components/MessageList'

export default function App(){
  const [departments,setDepartments]=useState([])
  const [department,setDepartment]=useState('')
  const [query,setQuery]=useState('')
  const [messages,setMessages]=useState([])
  const [loading,setLoading]=useState(false)
  const [departmentsLoading,setDepartmentsLoading]=useState(true)
  const [isOpen,setIsOpen]=useState(false)

  useEffect(()=>{
    if(!isOpen) return

    let active = true
    setDepartmentsLoading(true)

    getDepartments()
      .then(data=>{
        if(!active) return
        const nextDepartments = Array.isArray(data) ? data : []
        setDepartments(nextDepartments)
        setDepartment(current => nextDepartments.some(item => item.department === current) ? current : (nextDepartments[0]?.department ?? ''))
        setDepartmentsLoading(false)
      })
      .catch(()=>{
        if(!active) return
        setDepartments([])
        setDepartment('')
        setDepartmentsLoading(false)
      })

    return ()=>{ active = false }
  },[isOpen])

  async function submit(e){
    e.preventDefault(); if(!query.trim()) return
    const userMsg={role:'user', content:query, citations:[]}
    setMessages(m=>[...m,userMsg]); setQuery(''); setLoading(true)
    try{
      const data=await sendChat({department, query, top_k:5, use_cache:true})
      setMessages(m=>[...m,{role:'assistant', content:data.answer, format:'markdown', citations:data.citations, routed_to:data.routed_to}])
    }catch(err){
      setMessages(m=>[...m,{role:'assistant', content:'Request failed. Check backend logs and environment configuration.', citations:[]}])
    }finally{ setLoading(false) }
  }

  return <div className="chat-widget-root">
    <button
      type="button"
      className={`chat-launcher ${isOpen ? 'open' : ''}`}
      onClick={()=>setIsOpen(open=>!open)}
      aria-label={isOpen ? 'Close chat assistant' : 'Open chat assistant'}
      aria-expanded={isOpen}
    >
      {isOpen ? <X size={22}/> : <Bot size={24}/>}
    </button>

    <aside className={`chat-widget-panel ${isOpen ? 'open' : ''}`} aria-hidden={!isOpen}>
      <header className="chat-widget-header">
        <div className="chat-widget-brand">
          <div className="chat-widget-brand-icon"><Bot size={18}/></div>
          <div>
            <h1>Enterprise Assistant</h1>
            <p>Department-aware RAG support</p>
          </div>
        </div>
        <button
          type="button"
          className="chat-widget-close"
          onClick={()=>setIsOpen(false)}
          aria-label="Close chat panel"
        >
          <X size={18}/>
        </button>
      </header>

      <section className="chat-widget-department">
        <div className="chat-widget-section-title"><Building2 size={16}/> Department</div>
        {departmentsLoading
          ? <div className="chat-widget-hint">Loading departments...</div>
          : <>
              <DepartmentSelector departments={departments} value={department} onChange={setDepartment}/>
              <div className="chat-widget-hint">
                {departments.length
                  ? 'You can change the department anytime while continuing the conversation.'
                  : 'No active departments available right now. Please wait a moment and refresh.'}
              </div>
            </>}
      </section>

      <section className="chat-widget-chat">
        <MessageList messages={messages}/>
        {loading && <div className="loading">Thinking with enterprise context...</div>}
        <form onSubmit={submit} className="composer">
          <input
            value={query}
            onChange={e=>setQuery(e.target.value)}
            placeholder={department ? `Ask ${department} a question...` : 'Ask a question...'}
            disabled={departmentsLoading}
          />
          <button type="submit" disabled={departmentsLoading}><Send size={18}/> Send</button>
        </form>
      </section>
    </aside>
  </div>
}
