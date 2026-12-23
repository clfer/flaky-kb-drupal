// Local stand-in for GitHub, for the web container only. See README.md.
// 127.0.0.2 refuses like the CI reports (403, no rate-limit header, no JSON).
// 127.0.0.3 refuses like an exhausted hourly quota (documented headers).
const https = require('https'), fs = require('fs');
const tls = { key: fs.readFileSync(process.argv[2] + '/key.pem'), cert: fs.readFileSync(process.argv[2] + '/cert.pem') };
const serve = (ip, headers, body) => https.createServer(tls, (req, res) => {
  fs.appendFileSync(process.argv[2] + '/requests.log', `${ip} ${req.headers.host}${req.url}\n`);
  res.writeHead(403, headers);
  res.end(body);
}).listen(443, ip);
serve('127.0.0.2', { 'content-type': 'text/html' }, '<html>Forbidden</html>');
serve('127.0.0.3', {
  'content-type': 'application/json', 'x-ratelimit-limit': '60', 'x-ratelimit-remaining': '0',
  'x-ratelimit-reset': String(Math.floor(Date.now() / 1000) + 3600),
}, JSON.stringify({ message: 'API rate limit exceeded for 203.0.113.1.' }));
