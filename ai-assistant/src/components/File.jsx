// src/Message.jsx
import { useState } from 'react';
import { marked } from 'marked';
import '../assets/ai-assistant.css';


export default function File({role, fileData, fileId, removeFile}){

    return (
        <div key={fileId} className={`aia-file-chip aia-message-file ${role}`} >
             {fileData.previewUrl ? (
                <img src={fileData.previewUrl} alt={fileData.name} className="aia-chip-image" />
              ) : (
                <i className="fas fa-file"></i>
              )}
            <span className="aia-chip-name">{fileData.name}</span>
            {role === null && (
             <button
                type="button"
                className="aia-chip-remove"
                onClick={() => removeFile(fileId)}
              >
                &times;
              </button>)}
        </div>
  );
}