import { Layout } from '@/components/layout';
import { Check, Copy, Terminal } from 'lucide-react';
import { useState } from 'react';
import { cn } from '@/lib/utils';

export default function ApiDocs() {
  return (
    <Layout>
      <div className="flex items-end justify-between mb-8 border-b border-border pb-4">
        <div>
          <h2 className="text-3xl font-bold text-white tracking-wider mb-1">API HUB</h2>
          <p className="text-muted-foreground font-mono text-sm">
            Integration endpoints for AI Agents and Telegram Bots
          </p>
        </div>
      </div>

      <div className="grid gap-8">
        <EndpointCard 
          method="POST" 
          path="/api/webhook/trigger" 
          description="Ingest new risk or opportunity alerts from the AI Engine."
          payload={`{
  "type": "RISK",
  "title": "Liquidation Warning",
  "description": "Vault #992 collateral ratio < 110%",
  "actions": [
    { "id": "repay", "description": "Repay Debt" },
    { "id": "boost", "description": "Boost Collateral" }
  ]
}`}
        />

        <EndpointCard 
          method="POST" 
          path="/api/webhook/vote" 
          description="Submit a vote from an external interface (e.g. Telegram)."
          payload={`{
  "triggerId": "trig-001",
  "userId": "telegram-12345",
  "choiceId": "repay",
  "weight": 1
}`}
        />

        <EndpointCard 
          method="GET" 
          path="/api/active-triggers" 
          description="Fetch currently active triggers for external display."
          payload={`// Response
[
  {
    "id": "trig-001",
    "status": "ACTIVE",
    "expiresIn": 300,
    ...
  }
]`}
        />
      </div>
    </Layout>
  );
}

function EndpointCard({ method, path, description, payload }: { method: string, path: string, description: string, payload: string }) {
  const [copied, setCopied] = useState(false);

  const handleCopy = () => {
    navigator.clipboard.writeText(payload);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div className="bg-card border border-border p-6 rounded-none relative group">
      <div className="absolute top-0 left-0 w-1 h-full bg-border group-hover:bg-primary transition-colors" />
      
      <div className="flex items-start justify-between mb-4 pl-4">
        <div>
          <div className="flex items-center gap-3 mb-2">
            <span className={cn(
              "px-2 py-1 text-xs font-bold font-mono uppercase",
              method === 'POST' ? "bg-accent/10 text-accent" : "bg-primary/10 text-primary"
            )}>
              {method}
            </span>
            <span className="font-mono text-white tracking-wide">{path}</span>
          </div>
          <p className="text-sm text-muted-foreground">{description}</p>
        </div>
      </div>

      <div className="pl-4 mt-4">
        <div className="bg-black/50 border border-border p-4 font-mono text-xs text-muted-foreground relative group/code">
          <button 
            onClick={handleCopy}
            className="absolute top-2 right-2 p-2 hover:bg-white/10 rounded-none transition-colors"
          >
            {copied ? <Check className="w-3 h-3 text-green-500" /> : <Copy className="w-3 h-3" />}
          </button>
          <pre className="overflow-x-auto">
            {payload}
          </pre>
        </div>
      </div>
    </div>
  );
}
