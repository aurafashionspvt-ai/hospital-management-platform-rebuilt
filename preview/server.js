import express from 'express';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
const dir=path.dirname(fileURLToPath(import.meta.url));
const app=express();app.use(express.static(path.join(dir,'public')));
app.listen(3500,'127.0.0.1',()=>console.log('Dashboard preview http://<scrubbed-url-domain>'));
