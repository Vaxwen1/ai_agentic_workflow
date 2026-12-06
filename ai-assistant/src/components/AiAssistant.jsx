// src/AiAssistant.jsx
import { useState, useRef, useEffect } from 'react';
import { useParams, useNavigate, useOutletContext } from 'react-router-dom';
import GreetingScreen from './GreetingScreen';
import ChatBar from './ChatBar';
import Message from './Message';
import File from './File';
import '../assets/ai-assistant.css';

export default function AiAssistant({ name = 'there' }) {
  const { threadId } = useParams();
  const navigate = useNavigate();
  
  // Retrieve setChats from SidebarLayout
  const { setChats } = useOutletContext();

  const lastMessageId = 0;
  const [messages, setMessages] = useState([]);
  const [isSending, setIsSending] = useState(false);
  const messagesEndRef = useRef(null);

  useEffect(() => {
    if (!threadId) {
      setMessages([]);
      return;
    }

    let isMounted = true;

    async function loadChat() {
      try {
        const res = await fetch(aiAgentServiceURL + `/chat/${threadId}/getMessages/${lastMessageId}`, {
          method: 'GET',
        });

        const rawMessages = await res.json();
        const data = rawMessages.map((message) => ({
          sender: message.sender,
          content: message.content,
          files: message.files,
          llm_usage: {
            input_tokens: message.inputTokens,
            output_tokens: message.outputTokens,
            total_tokens: message.totalTokens
          }
        }));

        if (isMounted) setMessages(data);
      } catch (err) {
        console.error("Failed to load messages", err);
      }
    }

    loadChat();

    return () => {
      isMounted = false;
    };
  }, [threadId]);

  async function handleSend(text, files) {
    setMessages((m) => [...m, { sender: 'U', content: text, files: files.length > 0 ? files.map((f) => f) : null }]);
    setIsSending(true);

    let frm = new FormData();
    const jsonData = { content: text };

    if (threadId) jsonData.threadId = threadId;

    const jsonBlob = new Blob([JSON.stringify(jsonData)], { type: 'application/json' });
    frm.append("data", jsonBlob);
    files.forEach((f) => frm.append("files", f.fileObject));

    try {
      let url = aiAgentServiceURL;
      if (threadId) {
        url += `/chat/${threadId}/message`; 
      } else {
        url += "/chat/startChat";
      }

      const res = await fetch(url, {
        method: 'POST',
        body: frm
      });

      let responseData = await res.json();

      console.log(responseData);

      let messageData = [];

      if (!threadId) {
        let newChat = responseData.chat;
        messageData = responseData.message;

        setChats((prevChats) => [newChat, ...prevChats]);

        navigate(`/chat/${newChat.threadId}`);
      } else {
        messageData = responseData;
      }

      let llmUsage = {
        input_tokens: messageData.input_tokens,
        output_tokens: messageData.output_tokens,
        total_tokens: messageData.total_tokens
      };

      setMessages((m) => [...m, { sender: 'A', content: messageData.content, llm_usage: llmUsage }]);
    } catch (err) {
      setMessages((m) => [...m, { sender: 'A', content: 'Something went wrong. Please try again.' }]);
    } finally {
      setIsSending(false);
    }
  }

  return (
    <>
      <div ref={messagesEndRef} className="aia-main">
        {!threadId && messages.length == 0 ? (
          <GreetingScreen name={name} />
        ) : (
          <>
            <div className="aia-messages">
              {messages.map((m, i) => (
                <div className="aia-message-container" key={i}>
                  {m.files && m.files.length > 0 && m.files.map((f, j) => (
                    <File key={j} className="aia-file-chip" role={m.sender} fileData={f} fileId={i} />
                  ))}
                  <Message role={m.sender} text={m.content} tokens={m.llm_usage}/>
                </div>
              ))}
            </div>
            {isSending && <div>Thinking...</div>}
          </>
        )}
      </div>
      <ChatBar onSend={handleSend} disabled={isSending} />
    </>
  );
}