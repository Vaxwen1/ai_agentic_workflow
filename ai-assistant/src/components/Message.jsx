// src/Message.jsx
import { useState } from 'react';
import { marked } from 'marked';
import '../assets/ai-assistant.css';

export default function Message({role, text, tokens=0}){
    //const htmlString = marked.parse(text);

    function formatLLMResponse(llmText) {
        if(llmText)
        {
            let cleanText = llmText
            .replace(/\$\\rightarrow\$/g, '->')
            .replace(/\$\\leftarrow\$/g, '<-')
            .replace(/\$\\Rightarrow\$/g, '⇒')
            .replace(/\$\\Leftarrow\$/g, '⇐')
            .replace(/\|\s*$/g, '')
            .replace(/\*\xa0+/g, '* ');

            return marked.parse(cleanText);
        }
    }

    return (
        <>
            <div className={`aia-message ${role == 'U' ? "user" : "assistant"}`}  dangerouslySetInnerHTML={{ __html: formatLLMResponse(text) }}></div>
            {role == 'A' && tokens !=0 && <span className="ai-assistent-ussage">Input: {tokens.input_tokens}; Output: {tokens.output_tokens}; Output {tokens.total_tokens};</span>}
        </>
    );
}