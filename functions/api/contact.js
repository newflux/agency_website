// POST /api/contact: the contact form, sent to the studio's inbox through Resend.
// A Cloudflare Pages Function. Set in Pages > Settings > Variables and secrets, never in code:
//   RESEND_API_KEY   the Resend key (as a secret)
//   CONTACT_TO       the inbox that receives enquiries (several allowed, comma-separated)
//   CONTACT_FROM     a sender on a domain verified in Resend, e.g. "Mohini <hello@srimohini.com>"
// shortcut: same logic as api/contact.js (Vercel); delete that one once the site is off Vercel.
const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const KINDS = ['Project', 'Idea session (1:1)', 'Idea session (group)'];
const json = (body, status = 200) => Response.json(body, { status });

export async function onRequestPost({ request, env }) {
  let b;
  try { b = await request.json(); } catch { return json({ error: 'Bad request' }, 400); }
  b = b || {};
  if (b.website) return json({ ok: true });   // the hidden field: only bots fill it
  const name = String(b.name || '').trim().slice(0, 120), email = String(b.email || '').trim().slice(0, 200);
  const message = String(b.message || '').trim().slice(0, 5000);
  const kind = KINDS.includes(b.kind) ? b.kind : 'Project';
  const services = (Array.isArray(b.services) ? b.services : []).slice(0, 12).map(s => String(s).slice(0, 60));
  if (!name || !message || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) return json({ error: 'Name, a valid email and a message, please.' }, 400);
  const { RESEND_API_KEY, CONTACT_TO, CONTACT_FROM } = env;
  if (!RESEND_API_KEY || !CONTACT_TO || !CONTACT_FROM) return json({ error: 'Not configured' }, 500);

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
  if (!r.ok) return json({ error: 'Could not send' }, 502);
  return json({ ok: true });
}

export const onRequest = () => json({ error: 'POST only' }, 405);
