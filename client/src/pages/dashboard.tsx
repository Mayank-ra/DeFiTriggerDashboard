import { Layout } from '@/components/layout';
import { TriggerCard } from '@/components/trigger-card';
import { MOCK_TRIGGERS } from '@/lib/mock-data';
import { Activity } from 'lucide-react';

export default function Dashboard() {
  const activeTriggers = MOCK_TRIGGERS.filter(t => t.status === 'ACTIVE');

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

      <div className="grid grid-cols-1 lg:grid-cols-2 xl:grid-cols-3 gap-6">
        {activeTriggers.map(trigger => (
          <TriggerCard key={trigger.id} trigger={trigger} />
        ))}
      </div>
    </Layout>
  );
}
