import type { Express } from "express";
import { createServer, type Server } from "http";
import { storage } from "./storage";

export async function registerRoutes(app: Express): Promise<Server> {
  app.all("/api/*", async (req, res) => {
    const apiPath = req.path.replace('/api', '');
    const pythonApiUrl = `http://localhost:8000/api${apiPath}`;
    
    try {
      let body = undefined;
      if (req.method !== 'GET' && req.method !== 'HEAD') {
        body = typeof req.body === 'string' ? req.body : JSON.stringify(req.body);
      }
      
      const response = await fetch(pythonApiUrl, {
        method: req.method,
        headers: {
          'Content-Type': 'application/json',
          ...req.headers as Record<string, string>,
        },
        body,
      });
      
      const data = await response.json();
      res.status(response.status).json(data);
    } catch (error) {
      console.error('Error proxying to Python API:', error);
      res.status(500).json({ error: 'Failed to connect to API backend' });
    }
  });

  const httpServer = createServer(app);

  return httpServer;
}
