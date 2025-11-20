import { Layout } from '@/components/layout';
import { TriggerCard } from '@/components/trigger-card';
import { Activity } from 'lucide-react';
import { useQuery } from '@tanstack/react-query';
import { Trigger } from '@/lib/mock-data';

async function fetchTriggers(): Promise<Trigger[]> {
  const response = await fetch('/api/triggers');
  if (!response.ok) {
    throw new Error('Failed to fetch triggers');
  }
  return response.json();
}

export default function Dashboard() {
  const { data: triggers = [], isLoading, error } = useQuery({
    queryKey: ['triggers'],
    queryFn: fetchTriggers,
    refetchInterval: 3000,
  });

  const activeTriggers = triggers.filter(t => t.status === 'PENDING' || t.status === 'VOTING');

  return (
    <Layout>
      <div className="flex items-end justify-between mb-8 border-b border-border pb-4">
        <div>
          <h2 className="text-3xl font-bold text-white tracking-wider mb-1">LIVE FEED</h2>
          <p className="text-muted-foreground font-mono text-sm">
            Monitoring <span className="text-primary">14</span> protocols across <span className="text-primary">3</span> chains
          </p>
        </div>
        <div className="flex items-center gap-2 text-primary animate-pulse">
          <Activity className="w-4 h-4" />
          <span className="text-xs font-mono font-bold uppercase">Real-time</span>
        </div>
      </div>

      {isLoading && (
        <div className="text-center text-muted-foreground font-mono py-12">
          <div className="animate-pulse">Loading triggers...</div>
        </div>
      )}

      {error && (
        <div className="text-center text-destructive font-mono py-12 border border-destructive/50 bg-destructive/10 p-6">
          Error loading triggers. Please check your API connection.
        </div>
      )}

      {!isLoading && !error && (
        <div className="grid grid-cols-1 lg:grid-cols-2 xl:grid-cols-3 gap-6">
          {activeTriggers.map(trigger => (
            <TriggerCard key={trigger.id} trigger={trigger} />
          ))}
        </div>
      )}
    </Layout>
  );
}
