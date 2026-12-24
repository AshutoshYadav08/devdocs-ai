import { useState } from "react";
import type { Source } from "./ChatInterface";

export default function SourceCard({ source }: { source: Source }) {
  const [isExpanded, setIsExpanded] = useState(false);

  return (
    <div className="relative group/card">
      <button
        onClick={() => setIsExpanded(!isExpanded)}
        className="flex items-center space-x-2 px-3 py-1.5 rounded-full bg-zinc-800 border border-zinc-700 hover:border-blue-500/50 hover:bg-zinc-700/50 transition-all text-xs font-medium text-zinc-300"
      >
        <svg className="w-3.5 h-3.5 text-blue-400" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"></path></svg>
        <span>{source.source}</span>
      </button>

      {/* Popover */}
      {isExpanded && (
        <div className="absolute z-20 bottom-full mb-2 left-0 w-80 p-4 rounded-xl bg-zinc-800 border border-zinc-700 shadow-2xl shadow-black/50 transform transition-all">
          <div className="flex justify-between items-start mb-2">
            <h4 className="text-sm font-semibold text-zinc-100 flex items-center">
              <span className="truncate">{source.source}</span>
            </h4>
            <button 
              onClick={() => setIsExpanded(false)}
              className="text-zinc-500 hover:text-zinc-300"
            >
              <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M6 18L18 6M6 6l12 12"></path></svg>
            </button>
          </div>
          <div className="text-xs text-zinc-400 mb-3 flex items-center justify-between">
            <span>Chunk: {source.chunk_id}</span>
            <span className="text-blue-400/80">Relevance: {(source.score * 100).toFixed(1)}%</span>
          </div>
          <div className="text-sm text-zinc-300 bg-zinc-900/50 p-3 rounded-lg border border-zinc-800 max-h-48 overflow-y-auto whitespace-pre-wrap font-sans leading-relaxed">
            {source.text}
          </div>
        </div>
      )}
    </div>
  );
}
