// src/ChatBar.jsx
import { text } from '@fortawesome/fontawesome-svg-core';
import { useState, useRef } from 'react';
import File from './File';

export default function ChatBar({ onSend, disabled }) {

  const [files, setFiles] = useState([]);
  const [isDragging, setIsDragging] = useState(false);
  const [input, setInput] = useState('');

  const fileInputRef = useRef(null);

  const addFilesToState = (newFiles) => {
    const fileList = Array.from(newFiles);
    const mappedFiles = fileList.map((file) => ({
      fileObject: file,
      name: file.name,
      previewUrl: file.type.startsWith('image/') ? URL.createObjectURL(file) : null
    }));

    setFiles((prev) => [...prev, ...mappedFiles]);
  };

  const removeFile = (indexToRemove) => {
    setFiles((prev) => prev.filter((_, index) => index !== indexToRemove));
  };

  const handleFileInputChange = (e) => {
    if (e.target.files && e.target.files.length > 0) {
      addFilesToState(e.target.files);
      e.target.value = null;
    }
  };

  const handleDragOver = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setIsDragging(true);
  };

  const handleDragLeave = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setIsDragging(false);
  };

  const handleDrop = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setIsDragging(false);

    if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
      addFilesToState(e.dataTransfer.files);
    }
  };

  const handleSend = () => {
    const trimmed = input.trim();
    if ((!trimmed && files.length === 0) || disabled) return;

    onSend(trimmed, files);
    
    setInput('');
    setFiles([]);
  };

  const openFilePicker = () => {
    fileInputRef.current?.click();
  };

  function handleKeyDown(e) {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  }

  return (
    <div className="aia-chatbar"
      onDragOver={handleDragOver}
      onDragLeave={handleDragLeave}
      onDrop={handleDrop}>

      <input
        type="file"
        ref={fileInputRef}
        onChange={handleFileInputChange}
        accept=".pdf, .doc, .txt, .doc, .docx, .xls, .xlsx, .md, .csv,"
        style={{ display: 'none' }}
        multiple
      />
       <div className="upload-file-container">
      {files.length > 0 && (
          files.map((f, i) => (
            <File key={i} fileData={f} removeFile={removeFile} fileId={i} role={null} />
          ))
      )}
      </div>
      <div className="aia-chatbar-container">
        <button
          className="aia-chatbar-add-file" onClick={openFilePicker}>
          <i className="fas fa-plus"></i>
        </button>
        <textarea
          className={`aia-chatbar-input ${isDragging && 'dragging'}`}
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="Ask anything..."
          disabled={disabled}
        />
        <button
          className="aia-chatbar-send"
          onClick={handleSend}
          disabled={disabled || !input.trim()}
          aria-label="Send message">
          <i className="fas fa-arrow-up"></i>
        </button>
      </div>
    </div>
  );
}
