// Product image endpoint: serves self-hosted photos as AVIF/WebP/JPG variants.
// URL: /api/img?p=<name>-<hash8>-<width>w.<avif|webp|jpg>  (hash = source content hash)
// Legacy: /api/img?p=<name>.jpg  -> original WebP (structured data compat)
// Variants are transcoded once, then cached immutable by CDN + browser.
import sharp from 'sharp';

function shardOf(name) {
  let crc = 0xffffffff;
  for (let i = 0; i < name.length; i++) {
    crc ^= name.charCodeAt(i);
    for (let k = 0; k < 8; k++) crc = (crc >>> 1) ^ (0xedb88320 & -(crc & 1));
  }
  return ((crc ^ 0xffffffff) >>> 0) % 8 + 1;
}

const TYPES = { avif: 'image/avif', webp: 'image/webp', jpg: 'image/jpeg' };

export default async function handler(req, res) {
  const p = (req.query && req.query.p) || '';
  let name, hash, width, ext;
  let m = /^([A-Za-z0-9._-]+)-([0-9a-f]{8})-(\d{2,4})w\.(avif|webp|jpg)$/.exec(p);
  if (m) { [, name, hash, width, ext] = m; width = parseInt(width, 10); }
  else {
    m = /^([A-Za-z0-9._-]+)\.jpg$/.exec(p);
    if (!m) { res.status(404).send('not found'); return; }
    name = m[1]; ext = 'webp'; width = 0;
  }
  let data;
  try {
    data = (await import(`./_imgdata${shardOf(name)}.js`)).default;
  } catch { res.status(404).send('not found'); return; }
  const entry = data[name];
  if (!entry) { res.status(404).send('not found'); return; }
  const [srcHash, srcW, , b64] = entry;
  if (hash && hash !== srcHash) { res.status(404).send('not found'); return; }
  if (width && width !== srcW && width !== 350) { res.status(404).send('not found'); return; }
  const src = Buffer.from(b64, 'base64');
  let out;
  if (ext === 'webp' && (!width || width === srcW)) {
    out = src;
  } else {
    let pipe = sharp(src);
    if (width && width < srcW) pipe = pipe.resize({ width });
    if (ext === 'avif') pipe = pipe.avif({ quality: 55, effort: 4 });
    else if (ext === 'webp') pipe = pipe.webp({ quality: 80 });
    else pipe = pipe.jpeg({ quality: 82, mozjpeg: true });
    out = await pipe.toBuffer();
  }
  res.setHeader('Content-Type', TYPES[ext]);
  res.setHeader('Cache-Control', 'public, max-age=31536000, immutable');
  res.setHeader('CDN-Cache-Control', 'public, s-maxage=31536000, immutable');
  res.setHeader('X-Content-Type-Options', 'nosniff');
  res.status(200).send(out);
}
