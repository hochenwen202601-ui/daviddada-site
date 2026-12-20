// 訪客 IP 記錄：把 IP、頁面、來源、裝置寫進 Vercel function logs（VISIT_LOG）
// 不回傳任何資料、不存密碼；IP 只進後台 log，不出現在公開頁面。
export default function handler(req, res) {
  try {
    const xff = req.headers['x-forwarded-for'] || '';
    const ip = String(xff).split(',')[0].trim() || req.socket?.remoteAddress || '';
    const page = (req.query && req.query.page) || '';
    console.log('VISIT_LOG ' + JSON.stringify({
      t: new Date().toISOString(),
      ip: ip,
      page: String(page).slice(0, 200),
      ref: String(req.headers['referer'] || '').slice(0, 200),
      ua: String(req.headers['user-agent'] || '').slice(0, 200),
      country: req.headers['x-vercel-ip-country'] || '',
      city: req.headers['x-vercel-ip-city'] || ''
    }));
  } catch (e) { /* 記錄失敗不影響訪客 */ }
  res.status(204).end();
}
