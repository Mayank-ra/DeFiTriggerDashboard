import { Switch, Route } from "wouter";
import { queryClient } from "./lib/queryClient";
import { QueryClientProvider } from "@tanstack/react-query";
import { Toaster } from "@/components/ui/toaster";
import { TooltipProvider } from "@/components/ui/tooltip";
import { CrossmintAuthWrapper } from "@/lib/auth-context";
import NotFound from "@/pages/not-found";
import Dashboard from "@/pages/dashboard";
import HistoryPage from "@/pages/history";
import ApiDocs from "@/pages/api-docs";
import { LoginPage } from "@/pages/login";
import ManageTriggers from "@/pages/manage-triggers";

function Router() {
  return (
    <Switch>
      <Route path="/login" component={LoginPage} />
      <Route path="/" component={Dashboard} />
      <Route path="/history" component={HistoryPage} />
      <Route path="/manage" component={ManageTriggers} />
      <Route path="/api" component={ApiDocs} />
      <Route component={NotFound} />
    </Switch>
  );
}

function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <CrossmintAuthWrapper>
        <TooltipProvider>
          <Toaster />
          <Router />
        </TooltipProvider>
      </CrossmintAuthWrapper>
    </QueryClientProvider>
  );
}

export default App;
