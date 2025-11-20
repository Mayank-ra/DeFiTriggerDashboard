import { createContext, useContext, ReactNode, useState, useCallback } from 'react';

interface AuthContextType {
  user: any;
  login: () => Promise<void>;
  logout: () => Promise<void>;
  status: 'logged-out' | 'logged-in' | 'loading';
  walletAddress: string | null;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export function CrossmintAuthWrapper({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<any>(() => {
    const stored = localStorage.getItem('auth_user');
    return stored ? JSON.parse(stored) : null;
  });
  const [status, setStatus] = useState<'logged-out' | 'logged-in' | 'loading'>(() => {
    const stored = localStorage.getItem('auth_user');
    return stored ? 'logged-in' : 'logged-out';
  });

  const login = useCallback(async () => {
    setStatus('loading');
    try {
      const mockUser = {
        email: 'user@example.com',
        wallets: [{ address: '0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb' }]
      };
      setUser(mockUser);
      setStatus('logged-in');
      localStorage.setItem('auth_user', JSON.stringify(mockUser));
    } catch (error) {
      console.error('Login failed:', error);
      setStatus('logged-out');
    }
  }, []);

  const logout = useCallback(async () => {
    setUser(null);
    setStatus('logged-out');
    localStorage.removeItem('auth_user');
  }, []);

  const walletAddress = user?.wallets?.[0]?.address || null;

  const value: AuthContextType = {
    user,
    login,
    logout,
    status,
    walletAddress,
  };

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error('useAuth must be used within CrossmintAuthWrapper');
  }
  return context;
}
