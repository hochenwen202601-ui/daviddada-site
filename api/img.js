// Product image endpoint: serves self-hosted product photos (WebP) for structured data
import d1 from './_imgdata1.js';
import d2 from './_imgdata2.js';
import d3 from './_imgdata3.js';
import d4 from './_imgdata4.js';
import d5 from './_imgdata5.js';
import d6 from './_imgdata6.js';
import d7 from './_imgdata7.js';
import d8 from './_imgdata8.js';
const IMGS=Object.assign({},...[d1,d2,d3,d4,d5,d6,d7,d8]);
export default function handler(req,res){
 const p=(req.query&&req.query.p)||'';
 if(!/^[A-Za-z0-9._-]+$/.test(p)||!IMGS[p]){res.status(404).send('not found');return;}
 res.setHeader('Content-Type','image/webp');
 res.setHeader('Cache-Control','public, max-age=31536000, immutable');
 res.status(200).send(Buffer.from(IMGS[p],'base64'));
}
