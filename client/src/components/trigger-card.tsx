import { useState } from 'react';
import { motion } from 'framer-motion';
import { AlertTriangle, TrendingUp, Activity, Clock } from 'lucide-react';
import { Trigger, TriggerType, Vote, Action } from '@/lib/mock-data';
import { cn } from '@/lib/utils';
import { formatDistanceToNow } from 'date-fns';
import { useMutation, useQueryClient } from '@tanstack/react-query';

interface TriggerCardProps {
  trigger: Trigger;
}

async function submitVote(triggerId: string, choiceId: string) {
  const response = await fetch('/api/webhook/vote', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      triggerId,
      userId: `web-user-${Date.now()}`,
      choiceId,
      weight: 1
    })
  });
  
  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || 'Failed to submit vote');
  }
  
  return response.json();
}

export function TriggerCard({ trigger }: TriggerCardProps) {
  const [voted, setVoted] = useState<string | null>(null);
  const queryClient = useQueryClient();

  const voteMutation = useMutation({
    mutationFn: ({ triggerId, choiceId }: { triggerId: string, choiceId: string }) =>
      submitVote(triggerId, choiceId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['triggers'] });
    },
  });

  const handleVote = (actionId: string) => {
    if (voted || voteMutation.isPending) return;
    
    setVoted(actionId);
    voteMutation.mutate({ triggerId: trigger.id, choiceId: actionId });
  };

  const getTypeStyles = (type: TriggerType) => {
    switch (type) {
      case 'RISK':
        return {
          border: 'border-destructive/50',
          badge: 'bg-destructive/10 text-destructive border-destructive/20',
          icon: AlertTriangle,
          glow: 'shadow-[0_0_20px_rgba(255,0,85,0.15)] hover:shadow-[0_0_30px_rgba(255,0,85,0.25)]'
        };
      case 'OPPORTUNITY':
        return {
          border: 'border-primary/50',
          badge: 'bg-primary/10 text-primary border-primary/20',
          icon: TrendingUp,
          glow: 'shadow-[0_0_20px_rgba(0,255,157,0.15)] hover:shadow-[0_0_30px_rgba(0,255,157,0.25)]'
        };
      case 'HEALTH':
        return {
          border: 'border-accent/50',
          badge: 'bg-accent/10 text-accent border-accent/20',
          icon: Activity,
          glow: 'shadow-[0_0_20px_rgba(0,234,255,0.15)] hover:shadow-[0_0_30px_rgba(0,234,255,0.25)]'
        };
      default:
        return {
          border: 'border-border',
          badge: 'bg-muted text-muted-foreground',
          icon: Activity,
          glow: ''
        };
    }
  };

  const styles = getTypeStyles(trigger.type);
  const Icon = styles.icon;
  const timeLeft = new Date(trigger.expiresAt) > new Date() 
    ? formatDistanceToNow(new Date(trigger.expiresAt)) 
    : 'Expired';

  return (
    <motion.div 
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className={cn(
        "bg-card border p-6 relative overflow-hidden group transition-all duration-300",
        styles.border,
        styles.glow
      )}
      data-testid={`trigger-card-${trigger.id}`}
    >
      <div className="flex justify-between items-start mb-4">
        <div className={cn(
          "inline-flex items-center gap-2 px-3 py-1 border uppercase text-xs font-bold tracking-wider",
          styles.badge
        )}>
          <Icon className="w-4 h-4" />
          {trigger.type}
        </div>
        
        <div className="flex items-center gap-2 text-xs font-mono text-muted-foreground">
          <Clock className="w-3 h-3" />
          <span>Ends in {timeLeft}</span>
        </div>
      </div>

      <h3 className="text-xl font-bold text-foreground mb-2 font-sans tracking-wide group-hover:text-white transition-colors">
        {trigger.title}
      </h3>
      <p className="text-muted-foreground mb-6 text-sm leading-relaxed">
        {trigger.description}
      </p>

      <div className="space-y-4">
        <div className="flex justify-between text-xs uppercase tracking-widest text-muted-foreground mb-2">
          <span>Governance Vote</span>
          <span>{trigger.totalVotes.toLocaleString()} Votes Cast</span>
        </div>

        {trigger.actions.map((action: Action) => {
          const voteData = trigger.votes.find(v => v.choiceId === action.id) || { percentage: 0, count: 0 };
          const isSelected = voted === action.id;
          
          return (
            <div key={action.id} className="relative">
              <button
                onClick={() => handleVote(action.id)}
                disabled={!!voted || voteMutation.isPending}
                className={cn(
                  "w-full text-left p-3 border relative z-10 transition-all group/btn flex justify-between items-center",
                  isSelected 
                    ? "border-primary bg-primary/10" 
                    : "border-border hover:border-primary/50 hover:bg-white/5",
                  (voted || voteMutation.isPending) && !isSelected && "opacity-50"
                )}
                data-testid={`btn-vote-${action.id}`}
              >
                <span className={cn(
                  "text-sm font-medium font-mono",
                  isSelected ? "text-primary" : "text-foreground"
                )}>
                  {action.description}
                </span>
                
                <span className="text-xs font-bold font-mono">
                  {voteData.percentage}%
                </span>

                <span className="absolute top-0 right-0 w-2 h-2 border-t border-r border-transparent group-hover/btn:border-primary transition-all" />
                <span className="absolute bottom-0 left-0 w-2 h-2 border-b border-l border-transparent group-hover/btn:border-primary transition-all" />
              </button>

              <motion.div 
                initial={{ width: `${voteData.percentage}%` }}
                animate={{ width: `${voteData.percentage}%` }}
                className={cn(
                  "absolute top-0 left-0 h-full opacity-10 pointer-events-none z-0 transition-all",
                  trigger.type === 'RISK' ? 'bg-destructive' : 'bg-primary'
                )}
              />
            </div>
          );
        })}
      </div>

      <div className="absolute bottom-0 right-0 p-4 opacity-20 pointer-events-none">
        <div className="flex gap-1">
          <div className="w-1 h-1 bg-foreground rounded-full" />
          <div className="w-1 h-1 bg-foreground rounded-full" />
          <div className="w-1 h-1 bg-foreground rounded-full" />
        </div>
      </div>
    </motion.div>
  );
}
