import { Link, useLocation } from "wouter";
import { LayoutDashboard, History, Activity, Zap, ShieldAlert, Network, LogOut, User, Settings } from "lucide-react";
import { cn } from '@/lib/utils';
import { useAuth } from '@/lib/auth-context';
import { Button } from '@/components/ui/button';

export function Layout({ children }: { children: React.ReactNode }) {
  const [location, setLocation] = useLocation();
  const { status, user, walletAddress, logout, login } = useAuth();

  const NavItem = ({ href, icon: Icon, label }: { href: string, icon: any, label: string }) => {
    const isActive = location === href;
    return (
      <Link href={href}>
        <button
          className={cn(
            "flex items-center gap-3 px-4 py-3 w-full text-left transition-all duration-200 border-l-2",
            isActive 
              ? "border-primary bg-primary/10 text-primary font-medium shadow-[0_0_15px_rgba(0,255,157,0.1)]" 
              : "border-transparent text-muted-foreground hover:text-foreground hover:bg-white/5"
          )}
          data-testid={`nav-${label.toLowerCase().replace(' ', '-')}`}
        >
          <Icon className={cn("w-5 h-5", isActive && "animate-pulse")} />
          <span className="font-sans tracking-wide uppercase text-sm">{label}</span>
        </button>
      </Link>
    );
  };

  return (
    <div className="min-h-screen bg-background text-foreground flex flex-col md:flex-row">
      {/* Sidebar */}
      <aside className="w-full md:w-64 bg-card border-b md:border-b-0 md:border-r border-border flex-shrink-0 flex flex-col">
        <div className="p-6 border-b border-border">
          <div className="flex items-center gap-2">
            <div className="w-8 h-8 bg-primary rounded-none flex items-center justify-center shadow-[0_0_10px_rgba(0,255,157,0.5)]">
              <Zap className="text-black w-5 h-5 fill-current" />
            </div>
            <h1 className="text-2xl font-bold tracking-widest text-white">
              TRIGGER<span className="text-primary">.BOT</span>
            </h1>
          </div>
          <div className="mt-2 flex items-center gap-2 text-xs text-muted-foreground font-mono">
            <span className="w-2 h-2 bg-green-500 rounded-full animate-pulse"></span>
            SYSTEM ONLINE
          </div>
        </div>

        <nav className="flex-1 py-6 space-y-1">
          <NavItem href="/" icon={LayoutDashboard} label="Live Feed" />
          <NavItem href="/history" icon={History} label="History" />
          <NavItem href="/manage" icon={Settings} label="Manage" />
          <NavItem href="/api" icon={Network} label="API Hub" />
        </nav>

        <div className="p-6 border-t border-border space-y-4">
          {status === 'logged-in' && user ? (
            <div className="space-y-3">
              <div className="bg-primary/10 border border-primary/30 p-4 backdrop-blur-sm">
                <div className="flex items-center gap-2 mb-2">
                  <User className="w-4 h-4 text-primary" />
                  <h4 className="text-xs font-sans uppercase text-primary tracking-widest">Connected</h4>
                </div>
                <div className="text-xs font-mono text-white break-all">
                  {walletAddress ? `${walletAddress.slice(0, 6)}...${walletAddress.slice(-4)}` : user.email || 'User'}
                </div>
              </div>
              <Button 
                onClick={logout}
                variant="outline" 
                size="sm" 
                className="w-full border-destructive/50 text-destructive hover:bg-destructive/10"
                data-testid="button-disconnect"
              >
                <LogOut className="w-4 h-4 mr-2" />
                Disconnect
              </Button>
            </div>
          ) : (
            <Button 
              onClick={() => setLocation('/login')}
              className="w-full bg-primary hover:bg-primary/90 text-black font-bold"
              data-testid="button-connect"
            >
              <User className="w-4 h-4 mr-2" />
              Connect Wallet
            </Button>
          )}
          
          <div className="bg-muted/30 border border-border p-4 backdrop-blur-sm">
            <h4 className="text-xs font-sans uppercase text-muted-foreground mb-2 tracking-widest">Network Status</h4>
            <div className="space-y-2">
              <div className="flex justify-between text-xs font-mono">
                <span>ETH Gas</span>
                <span className="text-primary">12 gwei</span>
              </div>
              <div className="flex justify-between text-xs font-mono">
                <span>Block</span>
                <span className="text-accent">18293401</span>
              </div>
            </div>
          </div>
        </div>
      </aside>

      {/* Main Content */}
      <main className="flex-1 overflow-y-auto h-screen">
        <div className="max-w-7xl mx-auto p-4 md:p-8">
           {children}
        </div>
      </main>
    </div>
  );
}
