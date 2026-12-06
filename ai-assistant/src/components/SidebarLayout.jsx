// components/SidebarLayout.jsx
import { React, useState, useEffect } from 'react';
import { NavLink, Outlet } from 'react-router-dom';
import '../assets/ai-assistant.css';

export default function SidebarLayout() {
  const [chats, setChats] = useState([]);

  useEffect(() => {
    const fetchChats = async () => {
      try {
        const res = await fetch(aiAgentServiceURL + "/chat/list", {
          method: "GET",
        });
        const data = await res.json();
        
        setChats(Array.isArray(data) ? data : [data]);
      } catch (err) {
        console.log(err);
      }
    };

    fetchChats();
  }, []);

  const [isCollapsed, setIsCollapsed] = useState(false);

  const toggleSidebar = () => {
    setIsCollapsed(prevState => !prevState);
  };

  return (
    <>
      <div className={`slider-container ${isCollapsed ? 'collapsed' : ''}`}>
        <div className="slider-header">
          <div className="chat-bot-name">
            <div className="chat-logo"></div>
            <span className="logo-name">Xiny</span>
          </div>
          <div className="slider-icon" onClick={toggleSidebar}>
            <i className={`fas fa-chevron-circle-${isCollapsed ? 'right' : 'left'} `}></i>
          </div>
        </div>
        <aside className="tabs-container">
          <NavLink className="nav-tab chat" to="/chat">+ New Chat</NavLink>
          <div className="loaded-chats">
            {chats.length != 0 && <span className="nav-tab">Recent</span>}
            {chats.map((chat) => (
              <NavLink 
                key={chat.threadId} 
                className={({ isActive }) => `nav-tab chat ${isActive ? 'selected' : ''}`}
                to={`/chat/${chat.threadId}`}
              >
                {(chat.title?.length > 30) ? chat.title.substring(0, 35) + '...' : chat.title}
              </NavLink>
            ))}
          </div>
        </aside>
      </div>

      <main className="chat-wrapper">
        <Outlet context={{ setChats }} />
      </main>
    </>
  );
}