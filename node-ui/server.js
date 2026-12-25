import 'dotenv/config';
import express from 'express';
import helmet from 'helmet';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

// UI delivery and transport only. All authorization and business logic stays in Python.
const app = express();
const dir = path.dirname(fileURLToPath(import.meta.url));
const backend = new URL(process.env.PYTHON_API_URL || 'http://<scrubbed-url-domain>');
if (!['http:', 'https:'].includes(backend.protocol)) throw new Error('Invalid PYTHON_API_URL');
const port = Number(process.env.UI_PORT || 3500);
app.disable('x-powered-by');
app.use(helmet({ contentSecurityPolicy: false })); // TODO: replace with tested strict CSP.
app.get('/config.js', (_req, res) => res.type('application/javascript').send('export const firebaseConfig=' + JSON.stringify({ apiKey: process.env.FIREBASE_WEB_API_KEY || '', authDomain: process.env.FIREBASE_AUTH_DOMAIN || '', projectId: process.env.FIREBASE_PROJECT_ID || '', appId: process.env.FIREBASE_APP_ID || '' }) + ';'));
app.use('/api', async (req, res) => {
  if (!['GET', 'POST', 'PATCH'].includes(req.method)) return res.sendStatus(405);
  const headers = {};
  for (const key of ['authorization', 'x-tenant-id', 'content-type']) if (req.headers[key]) headers[key] = req.headers[key];
  const target = new URL('/api' + req.url, backend);
  try {
    const response = await fetch(target, {
      method: req.method, headers,
      body: req.method === 'GET' ? undefined : req,
      duplex: req.method === 'GET' ? undefined : 'half',
      signal: AbortSignal.timeout(15000), redirect: 'manual'
    });
    res.status(response.status);
    res.set('content-type', response.headers.get('content-type') || 'application/json');
    res.send(Buffer.from(await response.arrayBuffer()));
  } catch (error) {
    console.error('Python API proxy failed:', error?.name || 'unknown');
    res.status(502).json({ error: 'Backend temporarily unavailable' });
  }
});
app.use(express.static(path.join(dir, 'public')));
app.listen(port, process.env.UI_HOST || '127.0.0.1', () => console.log(`Node.js UI listening on ${port}`));
