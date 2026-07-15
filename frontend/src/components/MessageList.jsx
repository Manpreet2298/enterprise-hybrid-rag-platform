import ReactMarkdown from 'react-markdown'

function renderMessageContent(message){
  if(message.role==='assistant' && message.format==='markdown'){
    return <ReactMarkdown>{message.content}</ReactMarkdown>
  }

  return message.content
}

function getUniqueCitations(citations = []){
  const seen = new Set()

  return citations.filter((citation) => {
    const key = [citation.source_type, citation.file_name, citation.source_label]
      .map((value) => value ?? '')
      .join('::')

    if(seen.has(key)) return false
    seen.add(key)
    return true
  })
}

export default function MessageList({messages}){
  if(messages.length===0) return <div className="empty">Select a department and ask a question.</div>
  return <div className="messages">
    {messages.map((m,i)=>{
      const uniqueCitations = getUniqueCitations(m.citations)

      return <div key={i} className={`msg ${m.role}`}>
      <div className="bubble">{renderMessageContent(m)}</div>
      {m.routed_to?.length>0 && <div className="routed">Routed to: {m.routed_to.join(', ')}</div>}
      {uniqueCitations.length>0 && <div className="citations">
        {uniqueCitations.map((c,idx)=><div key={idx} className="citation">{c.source_label}</div>)}
      </div>}
    </div>})}
  </div>
}
