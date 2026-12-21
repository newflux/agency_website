// POST /api/contact: the contact form, sent to the studio's inbox through Resend.
// A Vercel serverless function (Node 18+). Set in the host's environment settings, never in code:
//   RESEND_API_KEY   the Resend key
//   CONTACT_TO       the inbox that receives enquiries (several allowed, comma-separated)
//   CONTACT_FROM     a sender on a domain verified in Resend, e.g. "Studio <hello@yourdomain.com>"
const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const KINDS = ['Project', 'Idea session (1:1)', 'Idea session (group)'];

module.exports = async (req, res) => {
  if (req.method !== 'POST') return res.status(405).json({ error: 'POST only' });
  let b;
  try { b = typeof req.body === 'string' ? JSON.parse(req.body || '{}') : req.body || {}; } catch { return res.status(400).json({ error: 'Bad request' }); }
  if (b.website) return res.status(200).json({ ok: true });   // the hidden field: only bots fill it
  const name = String(b.name || '').trim().slice(0, 120), email = String(b.email || '').trim().slice(0, 200);
  const message = String(b.message || '').trim().slice(0, 5000);
  const kind = KINDS.includes(b.kind) ? b.kind : 'Project';
  const services = (Array.isArray(b.services) ? b.services : []).slice(0, 12).map(s => String(s).slice(0, 60));
  if (!name || !message || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) return res.status(400).json({ error: 'Name, a valid email and a message, please.' });
  const { RESEND_API_KEY, CONTACT_TO, CONTACT_FROM } = process.env;
  if (!RESEND_API_KEY || !CONTACT_TO || !CONTACT_FROM) return res.status(500).json({ error: 'Not configured' });

  const r = await fetch('https://api.resend.com/emails', {
    method: 'POST',
    headers: { Authorization: `Bearer ${RESEND_API_KEY}`, 'Content-Type': 'application/json' },
    body: JSON.stringify({
      // the sender must be our own verified address; the visitor's name rides on it, and Reply goes to them
      from: `"${name.replace(/["\\<>\r\n]/g, '')} via Mohini" <${(CONTACT_FROM.match(/<([^>]+)>/) || [, CONTACT_FROM])[1].trim()}>`,
      to: CONTACT_TO.split(',').map(s => s.trim()).filter(Boolean),   // one inbox or several, comma-separated
      reply_to: email,
      subject: `${kind}: ${name.replace(/[\r\n]/g, ' ')}`,
      html: `<p><b>${esc(kind)}</b> from ${esc(name)} &lt;${esc(email)}&gt;</p>`
        + (services.length ? `<p>Needs: ${services.map(esc).join(', ')}</p>` : '')
        + `<p style="white-space:pre-wrap">${esc(message)}</p>`,
    }),
  });
  if (!r.ok) return res.status(502).json({ error: 'Could not send' });
  res.status(200).json({ ok: true });
};
