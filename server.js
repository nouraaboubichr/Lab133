const http = require('node:http');
const version = process.env.APP_VERSION || '1.0';
const port = Number(process.env.PORT || 80);
const server = http.createServer((req, res) => {
  res.setHeader('Content-Type', 'application/json; charset=utf-8');
  if (req.method !== 'GET') {
    res.writeHead(405); return res.end(JSON.stringify({ error: 'Method not allowed' }));
  }
  if (req.url === '/health') return res.end(JSON.stringify({ status: 'OK', version }));
  if (req.url === '/') return res.end(JSON.stringify({ message: 'Hello from Docker Registry Lab!', version }));
  res.writeHead(404); res.end(JSON.stringify({ error: 'Not found' }));
});
server.listen(port, '0.0.0.0', () => console.log('App version ' + version + ' listening on port ' + server.address().port));
