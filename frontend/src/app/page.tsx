import DocumentSidebar from "@/components/DocumentSidebar";
import ChatInterface from "@/components/ChatInterface";

export default function Home() {
  return (
    <main className="flex min-h-screen bg-zinc-950 text-zinc-100 overflow-hidden font-sans">
      <DocumentSidebar />
      <ChatInterface />
    </main>
  );
}
