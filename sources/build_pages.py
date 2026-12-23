# Builds the inner pages of the site from the data below: /work/, /work/<project>/, /services/, /about/, /contact/.
# Every page gets the same header, menu panel and footer, and its own title, description and structured data.
# python -I build_pages.py <hero dir>
import sys, json, os, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from articles import ARTICLES

ROOT = sys.argv[1].rstrip('/') + '/'
STUDIO = 'Mohini'                        # srimohini.com
EMAIL = 'hello@srimohini.com'
WHATSAPP = ''                            # digits with country code, e.g. 91XXXXXXXXXX; the WhatsApp line shows once set
INSTAGRAM = ''
LINKEDIN = 'https://www.linkedin.com/in/tushar-satish-8b1bab195/'
X = 'https://x.com/SriMohiniStudio'
PRICE_FROM = ''                          # e.g. '₹50,000'; the 'projects usually start from' line shows once set
SITE = 'https://srimohini.com'   # the live address: canonical links, sitemap and robots use it

# ---------- projects ----------
# loop: a silent screen recording (img/work/loops/<slug>.mp4); imgs: stills in img/work/cases/, first is the hero when
# there's no loop. tall marks portrait stills.
WORK = [
  dict(slug='envisys', n='01', title='Envisys', name='Envisys', type='Company website', year=2026, tags=['Website', 'Industrial'],
    client='Envisys Technologies', live='https://envisystech.com/', loop=True,
    intro='Envisys builds environmental test chambers in Bengaluru for aerospace, automotive and defence. We designed and built their site: the full chamber range, testing services, rentals and after-sales.',
    facts=[('3', 'Industries: aerospace, automotive, defence'), ('4', 'Sections: range, testing, rentals, after-sales')],
    story=[('The brief', 'Serious hardware deserves a site that looks as engineered as the chambers themselves.'),
      ('What we built', 'A dark, cinematic product site: a hero chamber in a lit studio, an anatomy view through the thermal system, payload and controls, a fleet view of the range, and an AI assistant for enquiries.'),
      ('Where it is', 'Live at envisystech.com.')]),
  dict(slug='madhwa-hrudayavaasa', n='02', title='Madhwa <em>Hrudayavaasa</em>', name='Madhwa Hrudayavaasa', type='Web platform', year=2026,
    tags=['Website', 'Automation'], live='https://madhwahrudayavasa.co.in/', loop=True,
    intro='A home on the web for a podcast channel with around 15k followers. Custom ASCII-art algorithms give it its look, and a Google API pipeline puts each new episode live the moment it is uploaded.',
    facts=[('~15k', 'Followers on the channel'), ('0', 'Manual steps to publish an episode')],
    story=[('The brief', 'A big, loyal audience needed a site that keeps itself up to date.'),
      ('What we built', 'An ASCII-art engine for the visual identity, and a pipeline that picks up every new episode and deploys it.'),
      ('Where it is', 'It runs on its own. Nobody touches it.')]),
  dict(slug='matha-app', n='03', title='Matha <em>App</em>', name='Matha App', type='Mobile application', year=2026, tags=['App', 'Payments'],
    client='Sriman Madhavateertha Matha', live='https://play.google.com/store/apps/details?id=com.muttmobile&hl=en', live_label='Google Play',
    intro='The official Android app of Sriman Madhava Teertha Matha. We built the whole React Native front end: payments, bookings, receipts and real-time analytics.',
    facts=[('100+', 'Downloads on Google Play'), ('EN · ಕನ್ನಡ', 'Bilingual')],
    story=[('The brief', 'Let devotees reach the matha from their phones: sevas, bookings, news and the daily panchanga in one place.'),
      ('What we built', 'Seva bookings with secure payments and receipts, news and discourses, the heritage and pratima gallery, a full panchanga calendar, and analytics behind it.'),
      ('Where it is', 'Live on Google Play, in English and Kannada.')]),
  dict(slug='aura', n='04', title='Aura<em>.exe</em>', name='Aura.exe', type='Applications (Windows, iOS, Android)', year=2026, tags=['Software', 'Neurotech'], client='Cogniwire',
    intro='Cogniwire\'s EEG application, on Windows, iOS and Android. We designed and built it: brain signals, read live and turned into clear reports.',
    facts=[('3', 'Platforms: Windows, iOS, Android'), ('Live', 'Signal readout'), ('PDF', 'Reports')],
    story=[('The idea', 'Raw EEG is noise until something makes sense of it. Aura is what does.'),
      ('What we built', 'The application on three platforms: the live readout, the views around it and the reports it writes.'),
      ('Where it is', 'Built for Cogniwire in 2026.')]),
  dict(slug='cogniwire', n='05', title='Cogniwire', name='Cogniwire', type='Brand & website', year=2025, tags=['Brand', 'Website', 'Neurotech'],
    live='https://cogniwire.tech/', loop=True,
    intro='A neurotech company in Bengaluru. We made its brand and its website, cogniwire.tech.',
    facts=[('Brand', 'Identity and system'), ('Web', 'cogniwire.tech')],
    story=[('The idea', 'A neurotech brand had to look as precise as the hardware behind it.'),
      ('What we built', 'The identity and cogniwire.tech: the mark, type and colour, and the site around them.'),
      ('Where it is', 'Live at cogniwire.tech.')]),
]
BY = {w['slug']: w for w in WORK}

# How each case page looks and what it shows, after Rejouice's case pages: a line under the title, what we did, then a
# long run of pictures. theme: (ground, ink, accent, light ground?). hero: the mockup up top. seq, in order:
#   ('full', x) edge to edge, ('wide', x) 16:9, ('web', x) a site still, ('pair', a, b) two portrait mockups side by side,
#   ('webpair', a, b) two site stills, ('line', text) a big sentence. x: mNN mockup, sNN/cN site still, v:<clip> a loop.
LOOK = {
  'envisys': dict(tag='Hardware this serious, shown like it.', svc=['Web design', 'Development', '3D & motion', 'AI assistant'],
    theme=('#0a0f15', '#eaf0f5', '#8fb8e8', False), hero='m01',
    seq=[('full', 'v:envisys'), ('webpair', 's01', 's09'), ('wide', 'm02'), ('web', 's15'), ('pair', 'm05', 'm06'), ('full', 's18'),
         ('line', 'A chamber goes from <em>−70 to +180 °C.</em> The site had to feel that.'), ('wide', 'm03'), ('webpair', 's25', 's30'),
         ('full', 'v:envisys-v3'), ('webpair', 's46', 's49'), ('wide', 'm07')]),
  'madhwa-hrudayavaasa': dict(tag='A podcast that publishes itself.', svc=['Web design', 'Development', 'ASCII-art engine', 'Publishing pipeline'],
    theme=('#120b06', '#f3e6d2', '#d9a14a', False), hero='m01',
    seq=[('full', 'v:madhwa-hrudayavaasa'), ('webpair', 's00', 's03'), ('wide', 'm02'), ('web', 's04'), ('pair', 'm03', 'm05'),
         ('line', 'Upload an episode. <em>It is live.</em> Nobody touches it.'), ('webpair', 's05', 's08'), ('webpair', 's07', 's12')]),
  'matha-app': dict(tag='The matha, in every pocket.', svc=['React Native app', 'Payments & bookings', 'Analytics', 'Bilingual UI'],
    theme=('#efe5d6', '#2a0f0b', '#9b1c14', True), hero='m01',
    seq=[('pair', 'm05', 'm06'), ('wide', 'm02'), ('pair', 'm07', 'm08'),
         ('line', 'Sevas, bookings and the daily panchanga. <em>In English and ಕನ್ನಡ.</em>'), ('wide', 'm03'), ('full', 'm04')]),
  'aura': dict(tag='Brain signals, read live.', svc=['Windows, iOS & Android apps', 'DSP & machine learning', 'PDF reporting', '3D visualisers'],
    theme=('#06110f', '#e6f1ee', '#4fd1b8', False), hero='m01',
    seq=[('wide', 'm02'), ('line', 'Raw EEG is noise until something <em>makes sense of it.</em>'), ('webpair', 'm03', 'm04')]),
  'cogniwire': dict(tag='Real-time EEG, without the lab budget.', svc=['Brand identity', 'Web design', 'Development'],
    theme=('#e8e6e1', '#111111', '#e42217', True), hero='m01',
    seq=[('full', 'v:cogniwire'), ('wide', 'm02'), ('webpair', 'c1', 'c2'), ('pair', 'm06', 'm07'), ('wide', 'm03'), ('web', 'c3'),
         ('line', 'Built around a headset, <em>for the people who read the brain.</em>'), ('wide', 'v:cogniwire-v2'), ('pair', 'm08', 'm04'),
         ('wide', 'm05'), ('webpair', 's07', 's11')]),
}

# ---------- services ----------
# One page each at /services/<id>/ (the id is the address, so it carries the search words). title/desc are the page's own
# search snippet; body is the page copy; faq becomes its FAQ block and FAQPage data.
SERVICES = [
  dict(id='web-design', name='Websites', h='Websites that <em>work.</em>',
    title='Web design & development in Bengaluru', desc='Company sites, product sites and web platforms, designed and coded in-house in Bengaluru: fast, findable and built to keep themselves up to date.',
    lead='Company sites, product sites and web platforms, designed and coded in-house. Fast, findable, and built to keep themselves up to date.',
    body=['We design and build every site ourselves. Envisys got a dark, cinematic product site with a 3D chamber and an AI assistant for enquiries. Madhwa Hrudayavaasa got a platform that puts each new episode live the moment it is uploaded.',
          'Every site ships fast, readable by search engines and AI answer engines, and wired to your analytics, so it keeps working after launch.'],
    items=['Design and front-end development', 'Content systems and automated publishing', '3D, motion and interactive pieces', 'AI assistants for enquiries'],
    faq=[('How long does a website take?', 'It depends on the size. A focused company site takes weeks; a platform with automation takes longer. You get a timeline with the quote, after the first call.'),
         ('Can you redesign our site without losing our search rankings?', 'Yes. We map the old addresses to the new ones, keep what already ranks, and watch Search Console after launch.'),
         ('Can our team update the site ourselves?', 'Yes. We set it up so your team can change text and images, or so it updates itself, as Madhwa Hrudayavaasa does with every new episode.')],
    work=['envisys', 'madhwa-hrudayavaasa', 'cogniwire']),
  dict(id='app-development', name='Apps & software', h='Apps and <em>software.</em>',
    title='App & software development in Bengaluru', desc='Android and iOS apps in React Native, and desktop software in C++ and Electron, with payments, bookings and real-time data behind them.',
    lead='Mobile apps and desktop software, from the first screen to the store listing, with payments, bookings and real-time data behind them.',
    body=['For the Matha we built the whole app front end: seva bookings with secure payments and receipts, the panchanga calendar, news and analytics, in English and Kannada. Aura.exe, Cogniwire\'s EEG application, runs on Windows, iOS and Android.',
          'We take an app from the first screen to the store listing, and keep it running after.'],
    items=['React Native apps for Android and iOS', 'Payments, bookings and receipts', 'Desktop software in C++ and Electron', 'Dashboards and analytics'],
    faq=[('Android, iOS or both?', 'Usually both, from one React Native codebase. When speed matters most we go native.'),
         ('Can the app take payments?', 'Yes. The Matha app takes payments for sevas and issues receipts.'),
         ('Do you publish the app to the stores?', 'Yes. We prepare the store listing and see the release through.')],
    work=['matha-app', 'aura']),
  dict(id='seo', name='SEO, AEO & GEO', h='Found on Google, and in the <em>answers.</em>',
    title='SEO, AEO & GEO agency in Bengaluru', desc='Technical SEO, site structure and content built for AI answer engines (AEO / GEO), so you are found on Google and quoted by ChatGPT, Perplexity and AI Overviews.',
    lead='Technical SEO and site structure so search engines can read you, and clear, citable pages so AI answer engines quote you.',
    body=['Search engines and AI answer engines, such as Google AI Overviews, ChatGPT and Perplexity, read your site before any customer does. We fix how they read it: structure, speed, structured data, and pages written so an answer engine can quote them.',
          'We report in plain words, from Search Console and analytics.'],
    items=['Technical audits and site structure', 'Search Console and analytics set-up', 'Structured data and page speed', 'Content built for AI answers (AEO / GEO)'],
    faq=[('What are AEO and GEO?', 'Answer engine optimisation and generative engine optimisation: making your pages easy for AI assistants to understand and cite, alongside classic SEO.'),
         ('How soon will we rank?', 'Technical fixes show within weeks; competitive keywords take months. We do not promise positions; we show you the data as it moves.'),
         ('What access do you need?', 'Read access to Search Console and analytics, so we work from your real data.')]),
  dict(id='ads', name='Ads', h='Ads that <em>pay back.</em>',
    title='Google & Meta ads management in Bengaluru', desc='Google Ads and Meta Ads tied to landing pages built to convert, with tracking set up properly and plain-word reporting.',
    lead='Search and social campaigns tied to the site they send people to, so every click lands on a page built to convert it.',
    body=['Google Ads and Meta Ads, with landing pages we build for them and tracking set up properly, so you can see what each rupee did.',
          'We start small, keep what converts and cut what does not.'],
    items=['Google Ads and Meta Ads', 'Landing pages', 'Tracking and conversion set-up', 'Monthly reporting in plain words'],
    faq=[('What budget do we need?', 'Enough to learn from. We suggest a starting budget after looking at your market, and scale only what works.'),
         ('Do you make the ads too?', 'Yes. Copy, design and video, in-house.'),
         ('How do we see results?', 'A monthly report in plain words, and a live dashboard.')]),
  dict(id='social-media-video', name='Social & video', h='Social and <em>video.</em>',
    title='Social media & video editing agency in Bengaluru', desc='Short-form video planning, direction and editing. Two accounts we run reached 245K views in 60 days.',
    lead='Content planning, shooting direction and editing for short-form video. We grow accounts on views first, then turn the attention into enquiries.',
    body=['Planning, shooting direction and editing for short-form video. On the two accounts we run, that came to 245K views in 60 days: 118,792 on one and 126,414 on the other.',
          'We grow reach first, then turn attention into enquiries, with hooks, series and a calendar you can keep up with.'],
    stat=('245K', 'views in 60 days (21 Oct – 19 Dec), across two accounts we run: 118,792 and 126,414.'),
    shots=[('account-a', 'Dashboard of the first account: 118,792 views in 60 days'), ('account-b', 'Dashboard of the second account: 126,414 views in 60 days')],
    items=['Reels and shorts, edited in-house', 'Content calendars and hooks', 'Showreels and product films', 'Account growth and reporting'],
    faq=[('Do you shoot or only edit?', 'Both. We plan and direct shoots, and edit in-house.'),
         ('Which platforms?', 'Instagram and YouTube first, where short video travels furthest.'),
         ('Will views turn into customers?', 'Not on their own. We tie the content to a clear next step: a page, a message or a booking.')]),
  dict(id='branding', name='Branding', h='Brands people <em>remember.</em>',
    title='Branding & identity design in Bengaluru', desc='Names, logos, type, colour and brand systems, made to work on a product, a website and an exhibition stand alike.',
    lead='Names, marks, type and the system that holds them together, made to work on a headset, a site and a trade-fair stand alike.',
    body=['Names, marks, type, colour and the system that holds them, made to work everywhere the brand shows up. For Cogniwire that meant a neurotech brand that works on a headset, a website and an exhibition stand.'],
    items=['Identity and logo', 'Type, colour and art direction', 'Brand guidelines', 'Pitch and exhibition material'],
    faq=[('What is in a brand identity?', 'A logo and its variants, type, colour, art direction and guidelines, and the first pieces that use them.'),
         ('Can you name our company?', 'Yes. Naming is part of it, with domain and trademark checks before you fall for a name.'),
         ('Do you rebrand existing companies?', 'Yes, carefully: we keep what people already recognise.')],
    work=['cogniwire']),
  dict(id='pcb-design', name='PCB design & industrial', h='Hardware, automation and <em>PCBs.</em>',
    title='PCB design & industrial automation in Bengaluru', desc='Custom PCB design from schematic to production files, industrial automation, firmware and R&D, from a team that also builds the software.',
    lead='Custom circuit boards for industrial hardware, from schematic to finished board, and the automation and R&D work around industrial machines.',
    body=['Custom circuit boards for industrial hardware, from schematic and layout to production files, and the automation and firmware around them.',
          'Because we also build software, the board, its firmware and the dashboard that reads it come from one team. The same team did the 3D design of Rehave, Cogniwire\'s EEG headset.'],
    img='/img/work/pcb.jpg', img_alt='A custom circuit board',
    items=['PCB design: schematic, layout and production files', 'Industrial automation', 'Prototyping and R&D', 'Firmware and data pipelines'],
    faq=[('What do you deliver for a PCB?', 'Schematics, board layout and manufacturing files (Gerbers and a bill of materials), and support through prototyping.'),
         ('Do you work on machines already running?', 'Yes: automation, sensors and data for machines already on the floor.'),
         ('Can you take a product from prototype to production?', 'We take it from the idea to a tested prototype and production files, and work with your manufacturer from there.')],
    lab=['rehave']),
  dict(id='ai-development', name='AI development', h='AI that reads, sees and <em>moves.</em>',
    title='AI development company in Bengaluru: NLP & robotics', desc='Language models for hard, narrow problems, autonomous robotics, and machine learning on live signals, built into real products.',
    lead='Language models trained for hard, narrow problems, like reading ancient scripts, and robots that find their own way. Signal processing and ML on live data.',
    body=['Language models trained for hard, narrow problems, like reading ancient scripts, and robots that find their own way. And machine learning on live signals.',
          'We build AI into products where it does real work, not as a chat box bolted on.'],
    img='/img/work/ai-robotics.jpg', img_alt='Industrial robot arms on a factory line (stock photo)', credit='Photo: Simon Kadula on Unsplash.',
    items=['NLP and language models', 'Robotics and autonomous navigation', 'Signal processing and ML on live data', 'AI features inside products'],
    faq=[('Do you train your own models?', 'Where the problem needs it, as with ancient scripts. Otherwise we build on existing models.'),
         ('Can you add AI to our product?', 'Yes: assistants, search, classification and automation, like the AI assistant on the Envisys site.'),
         ('Do you work on robotics?', 'Yes: autonomous navigation and the software that drives the robot.')],
    work=['aura'], lab=['ai']),
  dict(id='idea-sessions', name='Idea sessions', h='Bring an idea. Leave with a <em>plan.</em>',
    title='Idea sessions: 1:1 and group startup counselling in Bengaluru', desc='Counselling on any idea, one-on-one or as a group: what it needs, what it could cost and what to do first.',
    lead='Counselling on any idea, one-on-one or as a group. We look at what you want to build, what it needs, what it could cost and what to do first.',
    body=['We run workshops and sit with people and their ideas; these sessions come from the same place. You bring the idea, we ask the hard questions, and you leave with a clear view of what it needs, a rough cost and the first steps.',
          'Sessions are one-on-one for founders and makers, or in groups for teams, colleges and clubs.'],
    items=['1:1 sessions for founders and makers', 'Group sessions for teams, colleges and clubs', 'Feasibility: tech, cost and first steps', 'Follow-up notes you can act on'],
    faq=[('Who are the sessions for?', 'Founders, makers, students and teams with an idea they want to think through properly.'),
         ('What should we bring?', 'The idea, and anything you already have: sketches, numbers, a deck. Nothing is too early.'),
         ('Is it confidential?', 'Yes. Your idea stays yours.')],
    cta=('Book a session', '/contact/?type=session')),
]
SVC = {x['id']: x for x in SERVICES}
PROCESS = [('Call', 'We listen, and ask the hard questions.'), ('Plan & quote', 'Scope, timeline and price, in writing.'),
           ('Build', 'You see it take shape as we go.'), ('Launch & grow', 'We stay on to measure and improve.')]

# ---------- the lab: our own products ----------
LAB = [
  dict(slug='rehave', name='Rehave', title='Re<em>have</em>', type='3D design', client='Cogniwire', year=2026, tag='An EEG headset, made to be worn.',
    hero='/img/rehave/arc.webp',
    intro='Rehave is Cogniwire\'s EEG headset. We did its 3D design: the form, the fit, the details down to the gold seal. Shown here in close-up.',
    facts=[('3D', 'Form, fit and details'), ('Film', 'Renders and animation')],
    body=[('Why', 'An EEG headset is worn for hours. It had to fit, and look like something you would want to put on.'),
          ('What we did', 'The 3D design of the headset: form, fit and details, then the renders and the film.'),
          ('Where it is', 'Final design, 2026.')],
    seq=[('pair', '/img/rehave/bar.webp', 'The top band of the headset resting on the head, close up', '/img/rehave/seal.webp', 'The gold seal, close up'),
         ('line', 'Made to be worn for hours, <em>down to the gold seal.</em>'), ('wide', '/img/rehave/temple.webp', 'The band where it meets the temple')],
    theme=('#e6e5e2', '#121212', '#a8823f', True)),
  dict(slug='ai', name='AI development', title='AI <em>development</em>', type='NLP & robotics', year=2026, tag='Models that read. Robots that find their way.',
    hero='/img/work/ai-robotics.jpg',
    intro='Two threads run through our AI work: language models trained for hard, narrow problems, like reading ancient scripts, and robots that find their own way.',
    facts=[('NLP', 'Language models for ancient scripts'), ('Robotics', 'Autonomous navigation')],
    body=[('Language', 'Models that read scripts few people can, and turn them into text a reader can search.'),
          ('Robotics', 'A robot that maps a room and finds its own way through it.'),
          ('In products', 'The same skills run inside our client work.')],
    seq=[('wide', '/img/work/ai-nlp.jpg', 'Tamil script carved into a temple pillar (stock photo)'), ('wide', '/img/work/ai-robotics.jpg', 'Industrial robot arms on a factory line (stock photo)')],
    credit='Photos: Simon Kadula and Ritanuka Ghosh on Unsplash, used to illustrate this work.',
    theme=('#0a0b0d', '#eceae6', '#e42217', False)),
]
LABBY = {x['slug']: x for x in LAB}

FAQ = [
  ('Can we hire you for one thing, say only SEO?', 'Yes. Most clients start with one piece. It works better when the pieces are connected, so we will tell you where the others would help, and leave the choice to you.'),
  ('You do software and hardware?', 'Yes, under one roof: websites and apps, and also PCB design, industrial automation and AI. It matters when a product needs both, like a headset and the software that reads it.'),
  ('What happens in an idea session?', 'You tell us the idea; we ask the hard questions. You leave with a clear view of what it needs, a rough cost and the first steps. One-on-one or as a group.'),
  ('How do we start?', 'Write to us through the contact page with what you have in mind. We reply, set up a call, and send a plan and a quote after it.'),
]

# Google Tag Manager (GTM-WN5F7R9M), Google's snippet with consent mode: analytics cookies only after Accept on the
# small banner (choice kept in localStorage), ads always denied; Microsoft Clarity (zxdkh4rb3i) loads with it and
# follows the same choice; see the privacy page, except gtm.js starts on the first scroll or tap, or 4 s after
# load: it is the heaviest script on the page and would otherwise hold up the first paint
ICONS = '<link rel="icon" href="/favicon.ico" sizes="48x48"><link rel="icon" type="image/png" href="/icon.png"><link rel="apple-touch-icon" href="/apple-touch-icon.png">'
GTAG = '<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}var mc=null;try{mc=localStorage.getItem(\'mohini-consent\')}catch(e){}gtag(\'consent\',\'default\',{ad_storage:\'denied\',ad_user_data:\'denied\',ad_personalization:\'denied\',analytics_storage:mc===\'granted\'?\'granted\':\'denied\'});gtag(\'js\',new Date());window.clarity=window.clarity||function(){(clarity.q=clarity.q||[]).push(arguments)};clarity(\'consentv2\',{ad_Storage:\'denied\',analytics_Storage:mc===\'granted\'?\'granted\':\'denied\'});(function(){var d=0,go=function(){if(d)return;d=1;var s=document.createElement(\'script\');s.async=1;s.src=\'https://www.googletagmanager.com/gtm.js?id=GTM-WN5F7R9M\';document.head.appendChild(s);var c=document.createElement(\'script\');c.async=1;c.src=\'https://www.clarity.ms/tag/zxdkh4rb3i\';document.head.appendChild(c)};[\'scroll\',\'pointerdown\',\'keydown\',\'touchstart\'].forEach(function(e){addEventListener(e,go,{once:true,passive:true})});addEventListener(\'load\',function(){setTimeout(go,4000)})})();if(!mc)addEventListener(\'DOMContentLoaded\',function(){var b=document.createElement(\'div\');b.className=\'ck\';b.setAttribute(\'role\',\'region\');b.setAttribute(\'aria-label\',\'Cookies\');b.innerHTML=\'<style>.ck{position:fixed;right:20px;bottom:20px;z-index:9999;width:min(360px,calc(100vw - 40px));padding:18px 20px;background:#120d0a;color:#fff4e8;border:1px solid rgba(255,244,232,.14);border-radius:14px;font:400 14px/1.45 \\\'Instrument Sans\\\',system-ui,sans-serif;box-shadow:0 18px 50px rgba(0,0,0,.45)}.ck p{margin:0 0 14px}.ck a{color:inherit;text-decoration:underline}.ck div{display:flex;gap:10px;justify-content:flex-end}.ck button{font:inherit;font-weight:500;cursor:pointer;border-radius:999px;padding:8px 18px;border:1px solid rgba(255,244,232,.3);background:none;color:inherit}.ck button.y{background:#fff4e8;color:#120d0a;border-color:#fff4e8}</style><p>We use cookies to give you the best experience on our site. <a href="/privacy/">Privacy</a></p><div><button type="button">Decline</button><button type="button" class="y">Accept</button></div>\';b.addEventListener(\'click\',function(e){var t=e.target.closest(\'button\');if(!t)return;var ok=t.className===\'y\';try{localStorage.setItem(\'mohini-consent\',ok?\'granted\':\'denied\')}catch(x){}if(ok){gtag(\'consent\',\'update\',{analytics_storage:\'granted\'});clarity(\'consentv2\',{ad_Storage:\'denied\',analytics_Storage:\'granted\'})}b.remove()});document.body.appendChild(b)});</script>'

# ---------- shared parts ----------
# fonts served from our own site (no third-party round trips); the two the first screen needs are preloaded
FONTS = '<link rel="preload" href="/vendor/fonts/instrumentserif-v5-jizBRFtNs2ka5fXjeivQ4LroWlx-6zUTjg.woff2" as="font" type="font/woff2" crossorigin><link rel="preload" href="/vendor/fonts/instrumentsans-v4-pxiTypc9vsFDm051Uf6KVwgkfoSxQ0GsQv8ToedPibnr0SZe1Q.woff2" as="font" type="font/woff2" crossorigin><style>@font-face {font-family: \'Instrument Sans\';font-style: normal;font-weight: 400;font-stretch: 100%;font-display: swap;src: url(/vendor/fonts/instrumentsans-v4-pxiTypc9vsFDm051Uf6KVwgkfoSxQ0GsQv8ToedPibnr0She1YmV.woff2) format(\'woff2\');unicode-range: U+0100-02BA, U+02BD-02C5, U+02C7-02CC, U+02CE-02D7, U+02DD-02FF, U+0304, U+0308, U+0329, U+1D00-1DBF, U+1E00-1E9F, U+1EF2-1EFF, U+2020, U+20A0-20AB, U+20AD-20C4, U+2113, U+2C60-2C7F, U+A720-A7FF;}@font-face {font-family: \'Instrument Sans\';font-style: normal;font-weight: 400;font-stretch: 100%;font-display: swap;src: url(/vendor/fonts/instrumentsans-v4-pxiTypc9vsFDm051Uf6KVwgkfoSxQ0GsQv8ToedPibnr0SZe1Q.woff2) format(\'woff2\');unicode-range: U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD;}@font-face {font-family: \'Instrument Sans\';font-style: normal;font-weight: 500;font-stretch: 100%;font-display: swap;src: url(/vendor/fonts/instrumentsans-v4-pxiTypc9vsFDm051Uf6KVwgkfoSxQ0GsQv8ToedPibnr0She1YmV.woff2) format(\'woff2\');unicode-range: U+0100-02BA, U+02BD-02C5, U+02C7-02CC, U+02CE-02D7, U+02DD-02FF, U+0304, U+0308, U+0329, U+1D00-1DBF, U+1E00-1E9F, U+1EF2-1EFF, U+2020, U+20A0-20AB, U+20AD-20C4, U+2113, U+2C60-2C7F, U+A720-A7FF;}@font-face {font-family: \'Instrument Sans\';font-style: normal;font-weight: 500;font-stretch: 100%;font-display: swap;src: url(/vendor/fonts/instrumentsans-v4-pxiTypc9vsFDm051Uf6KVwgkfoSxQ0GsQv8ToedPibnr0SZe1Q.woff2) format(\'woff2\');unicode-range: U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD;}@font-face {font-family: \'Instrument Sans\';font-style: normal;font-weight: 600;font-stretch: 100%;font-display: swap;src: url(/vendor/fonts/instrumentsans-v4-pxiTypc9vsFDm051Uf6KVwgkfoSxQ0GsQv8ToedPibnr0She1YmV.woff2) format(\'woff2\');unicode-range: U+0100-02BA, U+02BD-02C5, U+02C7-02CC, U+02CE-02D7, U+02DD-02FF, U+0304, U+0308, U+0329, U+1D00-1DBF, U+1E00-1E9F, U+1EF2-1EFF, U+2020, U+20A0-20AB, U+20AD-20C4, U+2113, U+2C60-2C7F, U+A720-A7FF;}@font-face {font-family: \'Instrument Sans\';font-style: normal;font-weight: 600;font-stretch: 100%;font-display: swap;src: url(/vendor/fonts/instrumentsans-v4-pxiTypc9vsFDm051Uf6KVwgkfoSxQ0GsQv8ToedPibnr0SZe1Q.woff2) format(\'woff2\');unicode-range: U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD;}@font-face {font-family: \'Instrument Sans\';font-style: normal;font-weight: 700;font-stretch: 100%;font-display: swap;src: url(/vendor/fonts/instrumentsans-v4-pxiTypc9vsFDm051Uf6KVwgkfoSxQ0GsQv8ToedPibnr0She1YmV.woff2) format(\'woff2\');unicode-range: U+0100-02BA, U+02BD-02C5, U+02C7-02CC, U+02CE-02D7, U+02DD-02FF, U+0304, U+0308, U+0329, U+1D00-1DBF, U+1E00-1E9F, U+1EF2-1EFF, U+2020, U+20A0-20AB, U+20AD-20C4, U+2113, U+2C60-2C7F, U+A720-A7FF;}@font-face {font-family: \'Instrument Sans\';font-style: normal;font-weight: 700;font-stretch: 100%;font-display: swap;src: url(/vendor/fonts/instrumentsans-v4-pxiTypc9vsFDm051Uf6KVwgkfoSxQ0GsQv8ToedPibnr0SZe1Q.woff2) format(\'woff2\');unicode-range: U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD;}@font-face {font-family: \'Instrument Serif\';font-style: italic;font-weight: 400;font-display: swap;src: url(/vendor/fonts/instrumentserif-v5-jizHRFtNs2ka5fXjeivQ4LroWlx-6zAjgn7MsNo.woff2) format(\'woff2\');unicode-range: U+0100-02BA, U+02BD-02C5, U+02C7-02CC, U+02CE-02D7, U+02DD-02FF, U+0304, U+0308, U+0329, U+1D00-1DBF, U+1E00-1E9F, U+1EF2-1EFF, U+2020, U+20A0-20AB, U+20AD-20C4, U+2113, U+2C60-2C7F, U+A720-A7FF;}@font-face {font-family: \'Instrument Serif\';font-style: italic;font-weight: 400;font-display: swap;src: url(/vendor/fonts/instrumentserif-v5-jizHRFtNs2ka5fXjeivQ4LroWlx-6zAjjH7M.woff2) format(\'woff2\');unicode-range: U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD;}@font-face {font-family: \'Instrument Serif\';font-style: normal;font-weight: 400;font-display: swap;src: url(/vendor/fonts/instrumentserif-v5-jizBRFtNs2ka5fXjeivQ4LroWlx-6zsTjmbI.woff2) format(\'woff2\');unicode-range: U+0100-02BA, U+02BD-02C5, U+02C7-02CC, U+02CE-02D7, U+02DD-02FF, U+0304, U+0308, U+0329, U+1D00-1DBF, U+1E00-1E9F, U+1EF2-1EFF, U+2020, U+20A0-20AB, U+20AD-20C4, U+2113, U+2C60-2C7F, U+A720-A7FF;}@font-face {font-family: \'Instrument Serif\';font-style: normal;font-weight: 400;font-display: swap;src: url(/vendor/fonts/instrumentserif-v5-jizBRFtNs2ka5fXjeivQ4LroWlx-6zUTjg.woff2) format(\'woff2\');unicode-range: U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD;}@font-face {font-family: \'Reenie Beanie\';font-style: normal;font-weight: 400;font-display: swap;src: url(/vendor/fonts/reeniebeanie-v22-z7NSdR76eDkaJKZJFkkjuvWxXPq1qw.woff2) format(\'woff2\');unicode-range: U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD;}</style>'
MARK = '<span class="mark__word">Mohini</span>'   # a wordmark until there is a logo
NAV = [('/work/', 'Work'), ('/services/', 'Services'), ('/lab/', 'Lab'), ('/about/', 'About'), ('/insights/', 'Insights'), ('/contact/', 'Contact')]

def contact_lines():
    out = [f'<a href="mailto:{EMAIL}">{EMAIL}</a>']
    if WHATSAPP: out.append(f'<a href="https://wa.me/{WHATSAPP}" target="_blank" rel="noopener">WhatsApp ↗</a>')
    if INSTAGRAM: out.append(f'<a href="{INSTAGRAM}" target="_blank" rel="noopener">Instagram ↗</a>')
    # profiles as icons in one row (marks from Simple Icons, CC0)
    icons = [(LINKEDIN, 'LinkedIn', 'M20.447 20.452h-3.554v-5.569c0-1.328-.027-3.037-1.852-3.037-1.853 0-2.136 1.445-2.136 2.939v5.667H9.351V9h3.414v1.561h.046c.477-.9 1.637-1.85 3.37-1.85 3.601 0 4.267 2.37 4.267 5.455v6.286zM5.337 7.433a2.064 2.064 0 1 1 0-4.128 2.064 2.064 0 0 1 0 4.128zm1.782 13.019H3.555V9h3.564v11.452zM22.225 0H1.771C.792 0 0 .774 0 1.729v20.542C0 23.227.792 24 1.771 24h20.451C23.2 24 24 23.227 24 22.271V1.729C24 .774 23.2 0 22.222 0h.003z'),
             (X, 'X', 'M18.901 1.153h3.68l-8.04 9.19L24 22.846h-7.406l-5.8-7.584-6.638 7.584H.474l8.6-9.83L0 1.154h7.594l5.243 6.932ZM17.61 20.644h2.039L6.486 3.24H4.298Z')]
    row = ''.join(f'<a href="{u}" target="_blank" rel="noopener" aria-label="{n}" title="{n}"><svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path d="{d}"/></svg></a>' for u, n, d in icons if u)
    if row: out.append(f'<span class="socials">{row}</span>')
    return out

def menu(here):
    # the top bar carries the sections, so the panel is an index: every service, the latest reading, and a quick way in.
    # On phones, where the top links hide, the sections lead the panel (.nav__links shows under 1100px only).
    cur = ' aria-current="page"'
    links = ''.join(f'<li><a href="{h}"{cur if h == here else ""}>{t}</a></li>' for h, t in TOP)
    svc = ''.join(f'<li><a href="/services/{s["id"]}/">{s["name"]}</a></li>' for s in SERVICES)
    reads = ''.join(f'<li><a href="/insights/{a["slug"]}/">{a["title"]} <span aria-hidden="true">→</span></a></li>' for a in ARTICLES)
    return f'''<div class="nav" id="nav">
  <div class="nav__shade"></div>
  <nav class="nav__panel" aria-label="Index">
    <ul class="nav__links">{links}</ul>
    <div class="nav__block"><p class="label">What we do</p><ol class="nav__svc">{svc}</ol></div>
    <div class="nav__block"><p class="label">Read</p><ul class="nav__read">{reads}</ul></div>
    <div class="nav__foot"><p class="label">Start something</p><div class="nav__ask"><a class="pill" href="/contact/">Start a project <span aria-hidden="true">→</span></a><a class="btn-line" href="/contact/?type=session">Book an idea session</a></div>{"".join(contact_lines())}</div>
  </nav>
</div>'''

TOP = [('/', 'Home'), ('/work/', 'Work'), ('/about/', 'About'), ('/services/', 'Services'), ('/lab/', 'Lab'), ('/contact/', 'Contact')]

def top_links(here):
    cur = ' aria-current="page"'
    return '<nav class="top__links" aria-label="Primary">' + ''.join(f'<a href="{h}"{cur if h == here else ""}>{t}</a>' for h, t in TOP) + '</nav>'

def header(here):
    return f'''<header class="top">
  <p class="label">(N°01) · <span id="clock">00:00</span> IST</p>
  <a class="mark" href="/" aria-label="Home">{MARK}</a>
  <div class="top__right">
    {top_links(here)}
    <a class="pill" href="/contact/">Start a project <span aria-hidden="true">→</span></a>
    <button class="menu" aria-label="Open menu" aria-expanded="false" aria-controls="nav"><i></i><i></i></button>
  </div>
</header>'''

def cta():
    # the last screen of every page before the footer: one ask
    return '''<section class="contact"><p class="label">One connection starts it</p><h2>Let's make it <em>compound.</em></h2>
<a class="pill pill--big" href="/contact/">Start a project <span aria-hidden="true">→</span></a></section>'''

def footer():
    # revealed from underneath as the page lifts off it (position: sticky; bottom: 0 in site.css), like envisystech.com
    nav = ''.join(f'<li><a href="{h}">{t}</a></li>' for h, t in NAV)
    svc = ''.join(f'<li><a href="/services/{s["id"]}/">{s["name"]}</a></li>' for s in SERVICES)
    return f'''<footer class="foot">
  <div class="foot__top">
    <div><p class="label">Start something</p><a class="foot__mail" href="mailto:{EMAIL}">{EMAIL}</a></div>
    <nav class="foot__cols" aria-label="Footer">
      <div><p class="label">Studio</p><ul>{nav}<li><a href="/privacy/">Privacy</a></li><li><a href="/plain.html">Plain version</a></li></ul></div>
      <div><p class="label">Services</p><ul>{svc}</ul></div>
      <div><p class="label">Reach us</p><ul>{"".join(f"<li>{x}</li>" for x in contact_lines())}<li>Bengaluru, India</li></ul></div>
    </nav>
  </div>
  <p class="foot__word" aria-hidden="true"><span class="foot__sri">Sri</span><canvas></canvas></p>
  <div class="foot__row"><span>© 2026 {STUDIO}</span><span>Made with patience in Bengaluru</span><a href="#top" onclick="window.lenis?lenis.scrollTo(0):scrollTo({{top:0,behavior:'smooth'}});return false">Back to top ↑</a></div>
</footer>'''

CLOCK = "<script>(function t(){var d=new Date(Date.now()+(330+new Date().getTimezoneOffset())*6e4),c=document.getElementById('clock');if(c)c.textContent=String(d.getHours()).padStart(2,'0')+':'+String(d.getMinutes()).padStart(2,'0');setTimeout(t,15e3)})()</script>"

PAGES = []

def crumbs(path, title):
    parts, out, acc = [x for x in path.split('/') if x], [('Home', '/')], '/'
    for k, x in enumerate(parts):
        acc += x + '/'
        out.append((title.split(':')[0].split(' · ')[0] if k == len(parts) - 1 else x.replace('-', ' ').capitalize(), acc))
    return {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': SITE + u} for i, (n, u) in enumerate(out)]}

def page(path, here, title, desc, body, ld=None, theme=None, ask=True, img='/img/og/default.jpg'):
    if len(desc) > 158:  # search results cut around 160 characters: end on a whole sentence, else a whole word
        cut = desc[:158]; desc = cut[:cut.rfind('. ') + 1] if '. ' in cut else cut[:cut.rfind(' ')] + '…'
    attrs = f' class="inner{" light" if theme[3] else ""}" style="--ground:{theme[0]};--ink:{theme[1]};--accent:{theme[2]}"' if theme else ' class="inner"'
    lds = (ld if isinstance(ld, list) else [ld] if ld else []) + ([crumbs(path, title)] if path.count('/') > 1 else [])
    ld_tag = ''.join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in lds)
    PAGES.append(path)
    doc = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{html.escape(desc)}">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<link rel="canonical" href="{SITE}/{path}">
<meta property="og:type" content="website">
<meta property="og:url" content="{SITE}/{path}">
<meta property="og:image" content="{SITE}{img}">
<meta property="og:site_name" content="{STUDIO}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="{theme[0] if theme else '#070504'}">
{ICONS}
{GTAG}
{FONTS}
<link rel="stylesheet" href="/style.css">
<link rel="stylesheet" href="/site.css">
{ld_tag}
</head>
<body{attrs}>
<!-- built by sources/build_pages.py: edit the data there, not this file -->
{header(here)}
{menu(here)}
<main>
{body}
{cta() if ask else ""}
</main>
{footer()}
<a class="aa" href="/plain.html" title="Just the text" aria-label="Plain version: just the text">Aa</a>
<div class="grain" aria-hidden="true"></div>
<script src="/vendor/lenis.min.js"></script>
<script src="/site.js"></script>
{CLOCK}
</body>
</html>
'''
    os.makedirs(ROOT + path, exist_ok=True)
    with open(ROOT + path + 'index.html', 'w', encoding='utf-8') as f: f.write(doc)
    print('/' + path)

def strip(t): return t.replace('<em>', '').replace('</em>', '')

def asset(slug, x, cls='', name='', eager=False):
    # one picture or loop of a project, in a frame
    if x.startswith('v:'):
        c = x[2:]
        return f'<div class="media {cls}"><video data-loop muted loop playsinline preload="none" poster="/img/work/loops/{c}.jpg" src="/img/work/loops/{c}.mp4" aria-label="{name}, a screen recording"></video></div>'
    return f'<div class="media {cls}"><img src="/img/work/cases/{slug}-{x}.webp" alt="{name}" {"" if eager else "loading=lazy"}></div>'

def media(w, cls='', hover=False):
    # a project's cover: its hero mockup, and its site playing on hover where there is a recording
    v = f'<video muted loop playsinline preload="none" src="/img/work/loops/{w["slug"]}.mp4" aria-hidden="true"></video>' if hover and w.get('loop') else ''
    return f'<div class="media {cls}"><img src="/img/work/cases/{w["slug"]}-{LOOK[w["slug"]]["hero"]}.webp" alt="{w["name"]}" loading="lazy">{v}</div>'

def run(w):
    L, out = LOOK[w['slug']], []
    for kind, *xs in L['seq']:
        if kind == 'line': out.append(f'<p class="seq__line rv">{xs[0]}</p>'); continue
        cls = {'full': 'seq__full', 'wide': 'seq__wide', 'web': 'seq__web', 'pair': 'seq__pair', 'webpair': 'seq__pair seq__pair--web'}[kind]
        out.append(f'<div class="{cls} rv">' + ''.join(asset(w['slug'], x, name=w['name']) for x in xs) + '</div>')
    return '<div class="seq">' + ''.join(out) + '</div>'

SAME_AS = [u for u in (LINKEDIN, X, INSTAGRAM) if u]
ORG = {'@type': 'Organization', 'name': STUDIO, 'alternateName': 'Sri Mohini', 'email': EMAIL, 'logo': SITE + '/icon.png', 'sameAs': SAME_AS}

# ---------- /work/ ----------
cards = ''.join(f'''<a class="work-card rv" href="/work/{w["slug"]}/">
  {media(w, hover=True)}
  <div class="work-card__meta"><p class="label"><b>{w["n"]}</b> · {w["type"]} · {w["year"]}</p><div class="tags">{"".join(f"<span>{t}</span>" for t in w["tags"])}</div></div>
  <h2>{w["title"]}</h2>
</a>''' for w in WORK)
page('work/', '/work/', f'Work: websites, apps and software · {STUDIO}',
  'Selected work: the Envisys website, the Madhwa Hrudayavaasa platform, the Matha app, Aura.exe neuro-analysis software and the Cogniwire brand and site.',
  f'''<div class="page-head"><p class="label">Selected work · 2025–2026</p><h1>The <em>work.</em></h1>
<p>Five projects we can show, from industrial test chambers to EEG software. More is on the bench, and some of it we can't show yet.</p></div>
<div class="work-list">{cards}</div>''',
  {'@context': 'https://schema.org', '@type': 'CollectionPage', 'name': 'Work', 'publisher': ORG,
   'hasPart': [{'@type': 'CreativeWork', 'name': w['name'], 'url': f'/work/{w["slug"]}/'} for w in WORK]})

# ---------- /work/<project>/ ----------
for i, w in enumerate(WORK):
    nx, L = WORK[(i + 1) % len(WORK)], LOOK[w['slug']]
    live = f'<a class="btn-line" href="{html.escape(w["live"])}" target="_blank" rel="noopener">{w.get("live_label", "Visit site")} ↗</a>' if w.get('live') else ''
    meta = f'<b>{w["n"]}</b> · {w["type"]} · {w["year"]}' + (f' · {w["client"]}' if w.get('client') else '')
    ld = {'@context': 'https://schema.org', '@type': 'CreativeWork', 'name': w['name'], 'about': w['type'], 'dateCreated': str(w['year']),
          'description': w['intro'], 'creator': ORG, 'keywords': ', '.join(w['tags'] + L['svc'])}
    if w.get('live'): ld['url'] = w['live']
    facts = ''.join(f'<div><b>{b}</b>{t}</div>' for b, t in w['facts'])
    body = ''.join(f'<p><b>{h}</b>{t}</p>' for h, t in w['story'])
    svc = '<li class="label">What we did</li>' + ''.join(f'<li>{x}</li>' for x in L['svc'])
    page(f'work/{w["slug"]}/', '/work/', f'{w["name"]}: {w["type"]} · {STUDIO}', w['intro'],
      f'''<div class="case-head"><p class="label">{meta}</p><h1>{w["title"]}</h1><p class="case-head__tag">{L["tag"]}</p></div>
{asset(w["slug"], L["hero"], "case-hero", w["name"], eager=True)}
<div class="case-intro rv"><ul class="case-intro__svc">{svc}</ul>
<div><p class="case-intro__lead">{w["intro"]}</p><div class="case-intro__body">{body}</div><div class="facts">{facts}</div></div></div>
{run(w)}
<div class="visit">{live}<a class="btn-line" href="/work/">All work</a></div>
<a class="next" href="/work/{nx["slug"]}/"><div class="media"><img src="/img/work/cases/{nx["slug"]}-{LOOK[nx["slug"]]["hero"]}.webp" alt="" loading="lazy"></div>
<div class="next__text"><p class="label">Next project</p><h2>{nx["title"]}</h2></div></a>''', ld, L['theme'])

# ---------- /services/ and /services/<id>/ ----------
def proof(sv):
    out = ''
    if sv.get('stat'): out += f'<div class="svc__stat"><canvas class="counter" role="img" aria-label="{sv["stat"][0]} views"></canvas><p>{sv["stat"][1]}</p></div>'
    if sv.get('shots'): out += '<div class="svc__shots">' + ''.join(f'<img src="/img/proof/{n}.webp" alt="{alt}" loading="lazy">' for n, alt in sv['shots']) + '</div>'
    if sv.get('img'): out += f'<div class="media"><img src="{sv["img"]}" alt="{sv["img_alt"]}" loading="lazy"></div>' + (f'<p class="credit">{sv["credit"]}</p>' if sv.get('credit') else '')
    elif sv.get('work'): out += media(BY[sv['work'][0]])
    return out

def price_line():
    return f'<p class="price-from">Projects usually start from <b>{PRICE_FROM}</b>.</p>' if PRICE_FROM else ''

def faq_block(items, h='Questions, <em>answered.</em>'):
    qa = ''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q, a in items)
    return f'<section class="faq"><h2 class="rv">{h}</h2><div class="rv">{qa}</div></section>'

def faq_ld(items):
    return {'@context': 'https://schema.org', '@type': 'FAQPage',
            'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in items]}

rows = ''.join(f'''<li class="rv"><a class="svc-row" href="/services/{sv["id"]}/"><span class="label"><b>{k:02d}</b></span><h2>{sv["name"]}</h2><p>{sv["lead"]}</p><i aria-hidden="true">→</i></a></li>'''
               for k, sv in enumerate(SERVICES, 1))
page('services/', '/services/', f'Services: websites, apps, SEO, social, PCB design and AI · {STUDIO}',
  'Websites, apps and software, SEO and AI search, ads, social media and video, branding, PCB design and industrial automation, AI development, and idea sessions, one-on-one or in groups.',
  f'''<div class="page-head"><p class="label">What we do</p><h1>One studio, <em>every part.</em></h1>
<p>A website on its own is a brochure. Wired to search, ads and a brand people remember, every part makes the others work harder. Pick one, or let them compound.</p>{price_line()}</div>
<ol class="svc-rows">{rows}</ol>
{faq_block(FAQ)}''',
  [{'@context': 'https://schema.org', '@type': 'ItemList', 'name': 'Services',
    'itemListElement': [{'@type': 'ListItem', 'position': k, 'url': f'{SITE}/services/{sv["id"]}/', 'name': sv['name']} for k, sv in enumerate(SERVICES, 1)]},
   faq_ld(FAQ)])

for k, sv in enumerate(SERVICES, 1):
    pr = proof(sv)
    items = ''.join(f'<li>{x}</li>' for x in sv['items'])
    steps = ''.join(f'<li><b>{h}</b>{t}</li>' for h, t in PROCESS)
    related = ''.join(f'''<a class="work-card rv" href="/work/{p}/">{media(BY[p], hover=True)}<p class="label">{BY[p]["type"]}</p><h3>{BY[p]["title"]}</h3></a>''' for p in sv.get('work', []))
    related += ''.join(f'''<a class="work-card rv" href="/lab/{p}/"><div class="media"><img src="{LABBY[p]["hero"]}" alt="{LABBY[p]["name"]}" loading="lazy"></div><p class="label">Lab · {LABBY[p]["type"]}{' · ' + LABBY[p]['client'] if LABBY[p].get('client') else ''}</p><h3>{LABBY[p]["title"]}</h3></a>''' for p in sv.get('lab', []))
    nxt = SERVICES[k % len(SERVICES)]
    ask = f'<a class="btn-line" href="{sv["cta"][1]}">{sv["cta"][0]} →</a>' if sv.get('cta') else f'<a class="btn-line" href="/contact/">Start a {sv["name"].lower()} project →</a>'
    page(f'services/{sv["id"]}/', '/services/', f'{sv["title"]} · {STUDIO}', sv['desc'],
      f'''<div class="page-head page-head--svc"><p class="label"><a href="/services/">Services</a> · <b>{k:02d}</b> · {sv["name"]}</p><h1>{sv["h"]}</h1><p>{sv["lead"]}</p></div>
<section class="svc">
  <div class="rv">{"".join(f'<p class="svc__lead">{t}</p>' for t in sv["body"])}<ul>{items}</ul><div class="svc__links">{ask}</div>{price_line()}</div>
  <div class="svc__proof rv">{pr or f'<ul class="svc__big">{items}</ul>'}</div>
</section>
{f'<section class="related"><p class="label rv">The work</p><div class="related__grid">{related}</div></section>' if related else ''}
<section class="steps"><p class="label rv">How it goes</p><ol class="rv">{steps}</ol></section>
{faq_block(sv["faq"])}
<a class="svc-next" href="/services/{nxt["id"]}/"><span class="label">Next service</span><b>{nxt["name"]} →</b></a>''',
      [{'@context': 'https://schema.org', '@type': 'Service', 'name': sv['name'], 'serviceType': sv['name'], 'description': sv['desc'],
        'provider': ORG, 'areaServed': ['Bengaluru', 'India', 'Worldwide'], 'url': f'{SITE}/services/{sv["id"]}/'}, faq_ld(sv['faq'])],
      img=(sv.get('img') if sv.get('img', '').endswith('.jpg') else '/img/og/default.jpg'))

# ---------- /lab/ and /lab/<product>/ ----------
cards = ''.join(f'''<a class="work-card rv" href="/lab/{x["slug"]}/"><div class="media"><img src="{x["hero"]}" alt="{x["name"]}" loading="lazy"></div>
  <div class="work-card__meta"><p class="label">{x["type"]}{' · ' + x['client'] if x.get('client') else ''} · {x["year"]}</p></div><h2>{x["title"]}</h2></a>''' for x in LAB)
page('lab/', '/lab/', f'Lab: our own hardware and AI · {STUDIO}',
  'Our own products and research: Rehave, an EEG headset, and AI development in language models and autonomous robotics.',
  f'''<div class="page-head"><p class="label">The lab</p><h1>Made for <em>no one,</em> yet.</h1>
<p>What we build when nobody has asked yet. Some of it becomes a product; all of it makes our client work sharper.</p></div>
<div class="work-list">{cards}</div>''',
  {'@context': 'https://schema.org', '@type': 'CollectionPage', 'name': 'Lab', 'publisher': ORG})

def lab_media(src, alt, cls=''):
    return f'<div class="media {cls}"><img src="{src}" alt="{alt}" loading="lazy"></div>'

for i, x in enumerate(LAB):
    nx = LAB[(i + 1) % len(LAB)]
    seq = []
    if x.get('video') and os.path.exists(ROOT + x['video'].lstrip('/')):    # the headset animation, once it's in img/rehave/
        seq.append(f'<div class="seq__full rv"><div class="media"><video data-loop muted loop playsinline preload="none" src="{x["video"]}" aria-label="{x["name"]}, an animation"></video></div></div>')
    for kind, *v in x['seq']:
        if kind == 'line': seq.append(f'<p class="seq__line rv">{v[0]}</p>')
        elif kind == 'pair': seq.append(f'<div class="seq__pair seq__pair--web rv">{lab_media(v[0], v[1])}{lab_media(v[2], v[3])}</div>')
        else: seq.append(f'<div class="seq__{kind} rv">{lab_media(v[0], v[1])}</div>')
    facts = ''.join(f'<div><b>{b}</b>{t}</div>' for b, t in x['facts'])
    body = ''.join(f'<p><b>{h}</b>{t}</p>' for h, t in x['body'])
    page(f'lab/{x["slug"]}/', '/lab/', f'{x["name"]}: {x["type"]} · {STUDIO}', x['intro'],
      f'''<div class="case-head"><p class="label"><a href="/lab/">Lab</a> · {x["type"]}{' · ' + x['client'] if x.get('client') else ''} · {x["year"]}</p><h1>{x["title"]}</h1><p class="case-head__tag">{x["tag"]}</p></div>
<div class="media case-hero"><img src="{x["hero"]}" alt="{x["name"]}"></div>
<div class="case-intro rv"><ul class="case-intro__svc"><li class="label">What we did</li><li>{x["type"]}</li>{'<li>For ' + x['client'] + '</li>' if x.get('client') else ''}</ul>
<div><p class="case-intro__lead">{x["intro"]}</p><div class="case-intro__body">{body}</div><div class="facts">{facts}</div></div></div>
<div class="seq">{"".join(seq)}</div>{f'<p class="credit credit--seq">{x["credit"]}</p>' if x.get('credit') else ''}
<a class="next" href="/lab/{nx["slug"]}/"><div class="media"><img src="{nx["hero"]}" alt="" loading="lazy"></div>
<div class="next__text"><p class="label">Next in the lab</p><h2>{nx["title"]}</h2></div></a>''',
      {'@context': 'https://schema.org', '@type': 'CreativeWork', 'name': x['name'], 'description': x['intro'], 'creator': ORG,
       **({'about': {'@type': 'Product', 'name': x['name'], 'brand': {'@type': 'Brand', 'name': x['client']}}} if x.get('client') else {})}, x['theme'], img=x['hero'] if x['hero'].endswith('.jpg') else '/img/og/default.jpg')

# ---------- /about/ ----------
page('about/', '/about/', f'About: a studio for design, code, hardware and AI · {STUDIO}',
  'A design and engineering studio from Bengaluru for design, code, video and growth, and for the hardware and AI behind industrial machines.',
  f'''<div class="page-head"><p class="label">About</p><h1>Built with <em>patience.</em></h1>
<p>We are a small studio of designers, developers and engineers. We make websites and apps, grow accounts, and build the hardware and AI behind industrial machines, all under one roof.</p></div>
<section class="about-split"><h2 class="rv">Why it <em>compounds.</em></h2><div class="rv">
<p>A website on its own is a brochure. Wired to search, ads and a brand people remember, every part makes the others work harder. We don't ship pieces. We build networks.</p>
<p>That's also why we kept hardware. When a product is a headset and the software that reads it, or a machine and the dashboard that watches it, one team that understands both saves months.</p></div></section>
<section class="about-split"><h2 class="rv">How we <em>work.</em></h2><ol class="principles rv">
<li><div><b>Patience over polish.</b>We have rebuilt products from scratch when they did not feel right. We would rather rebuild than ship something we doubt.</div></li>
<li><div><b>Proof over promises.</b>We show numbers we can stand behind, and say so when we can't show the work.</div></li>
<li><div><b>Systems over pieces.</b>Every site, app and campaign is built to feed the others.</div></li>
<li><div><b>Hands on the hardware.</b>We design the board, write the firmware and build the screen that reads it.</div></li></ol></section>
<section class="about-split"><h2 class="rv">Out in the <em>room.</em></h2><div class="rv">
<p>We show our work at exhibitions and run workshops, and our idea sessions come from the same habit: sitting with people and their ideas.</p>
<div class="svc__links"><a class="btn-line" href="/services/idea-sessions/">Idea sessions →</a><a class="btn-line" href="/work/">See the work →</a></div></div></section>
<div class="photos">
<figure class="rv"><div class="media"><img src="/img/rehave/bar.webp" alt="The band of an EEG headset resting on the head, close up" loading="lazy"></div><figcaption>3D design: a headset, up close.</figcaption></figure>
<figure class="rv"><div class="media"><img src="/img/work/pcb.jpg" alt="Close-up of a circuit board we designed" loading="lazy"></div><figcaption>A board we designed, up close.</figcaption></figure>
</div>''',
  {'@context': 'https://schema.org', '@type': 'AboutPage', 'name': 'About', 'mainEntity': ORG})

# ---------- /contact/ ----------
chips = ''.join(f'<label><input type="checkbox" name="services" value="{s["name"]}"><span>{s["name"]}</span></label>' for s in SERVICES if s['id'] != 'idea-sessions')
page('contact/', '/contact/', f'Contact: start a project or book an idea session · {STUDIO}',
  'Start a project or book an idea session, one-on-one or as a group. Write to us through the form, or by email.',
  f'''<div class="page-head"><p class="label">Contact</p><h1>Let's make it <em>compound.</em></h1>
<p>Tell us what you have in mind. A project, a question, or an idea you want to think through with us.</p></div>
<div class="contact-grid">
<form class="form rv" data-email="{EMAIL}" novalidate>
  <fieldset><legend>I'm here for</legend><div class="chips" id="kind">
    <label><input type="radio" name="kind" value="Project" checked><span>A project</span></label>
    <label><input type="radio" name="kind" value="Idea session (1:1)"><span>An idea session, 1:1</span></label>
    <label><input type="radio" name="kind" value="Idea session (group)"><span>An idea session, group</span></label></div></fieldset>
  <label><span>Your name</span><input type="text" name="name" autocomplete="name" required maxlength="120"></label>
  <label><span>Email</span><input type="email" name="email" autocomplete="email" required maxlength="200"></label>
  <fieldset><legend>What do you need? (pick any)</legend><div class="chips">{chips}</div></fieldset>
  <label><span>Tell us about it</span><textarea name="message" rows="4" required maxlength="5000"></textarea></label>
  <label class="hp" aria-hidden="true"><span>Leave this empty</span><input type="text" name="website" tabindex="-1" autocomplete="off"></label>
  <button class="pill pill--big" type="submit">Send <span aria-hidden="true">→</span></button>
  <p class="form__status" role="status" aria-live="polite"></p>
  <p class="form__note">We use what you send only to reply to you. <a href="/privacy/">Privacy</a>.</p>
</form>
<aside class="contact-side rv">
  <div><h3>Write to us</h3><p>{"<br>".join(contact_lines())}</p></div>
  <div><h3>Idea sessions</h3><p>One-on-one or as a group. Bring the idea; leave with what it needs, a rough cost and the first steps. Pick a session in the form and tell us when suits you.</p></div>
  <div><h3>Prefer to read first?</h3><p><a href="/work/">See the work</a>, <a href="/services/">what we do</a> or <a href="/insights/">our notes</a>.</p></div>{price_line()}
</aside>
</div>
<script>if (/type=session/.test(location.search)) document.querySelector('[name=kind][value="Idea session (1:1)"]').checked = true;</script>''',
  {'@context': 'https://schema.org', '@type': 'ContactPage', 'name': 'Contact', 'mainEntity': ORG}, ask=False)

# ---------- /insights/ and /insights/<article>/ ----------
def nice(d):
    y, m, dd = d.split('-'); return f'{int(dd)} {["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"][int(m)-1]} {y}'

def post_rows(items):
    return ''.join(f'''<li class="rv"><a class="svc-row" href="/insights/{a["slug"]}/"><span class="label">{nice(a["date"])}</span><h2>{a["title"]}</h2><p>{a["desc"]}</p><i aria-hidden="true">→</i></a></li>''' for a in items)

page('insights/', '/insights/', f'Insights: notes on websites, search, video and AI · {STUDIO}',
  'Short notes from our work: AI search for manufacturers, redesigns that keep their rankings, short-form video for B2B, and more.',
  f'''<div class="page-head"><p class="label">Insights</p><h1>Notes from <em>the work.</em></h1>
<p>Short, practical pieces on what we do every day. No fluff, no secrets kept.</p></div>
<ol class="svc-rows">{post_rows(ARTICLES)}</ol>''',
  {'@context': 'https://schema.org', '@type': 'Blog', 'name': 'Insights', 'publisher': ORG,
   'blogPost': [{'@type': 'BlogPosting', 'headline': a['title'], 'url': f'{SITE}/insights/{a["slug"]}/', 'datePublished': a['date']} for a in ARTICLES]})

for a in ARTICLES:
    sv = SVC[a['svc']]
    page(f'insights/{a["slug"]}/', '/insights/', f'{a["title"]} · {STUDIO}', a['desc'],
      f'''<article class="post"><div class="page-head post__head"><p class="label"><a href="/insights/">Insights</a> · {nice(a["date"])} · {a["mins"]} min read</p><h1>{a["title"]}</h1><p>{a["lead"]}</p></div>
<div class="post__body rv">{a["body"]}</div>
<div class="post__end rv"><p class="label">Need this done?</p><a class="btn-line" href="/services/{sv["id"]}/">{sv["name"]} →</a></div></article>
<section class="related"><p class="label rv">Keep reading</p><ol class="svc-rows">{post_rows([x for x in ARTICLES if x is not a])}</ol></section>''',
      {'@context': 'https://schema.org', '@type': 'BlogPosting', 'headline': a['title'], 'description': a['desc'], 'datePublished': a['date'],
       'dateModified': a['date'], 'author': ORG, 'publisher': ORG, 'mainEntityOfPage': f'{SITE}/insights/{a["slug"]}/'})

# ---------- /privacy/ ----------
# shortcut: written for the DPDP Act 2023 without the legal entity, which does not exist yet; name it here, and have a lawyer read it, before launch
page('privacy/', '/privacy/', f'Privacy policy · {STUDIO}',
  f'How {STUDIO} collects, uses and protects the personal data you share with us, under India\'s Digital Personal Data Protection Act, 2023.',
  f'''<article class="post"><div class="page-head post__head"><p class="label">Privacy · last updated 21 Dec 2026</p><h1>Privacy, <em>plainly.</em></h1>
<p>We collect as little as we can, use it only to reply to you and do the work, and never sell it.</p></div>
<div class="post__body">
<h2>Who we are</h2><p>{STUDIO} is a design and engineering studio in Bengaluru, India. For the personal data described here, we are the data fiduciary under the Digital Personal Data Protection Act, 2023. You can reach us at <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>
<h2>What we collect</h2><ul>
<li><b>What you send us.</b> When you use the contact form or write to us: your name, email address, the services you tick and your message.</li>
<li><b>Technical data.</b> Like any website, our host records basic request data, such as your IP address, browser and the pages asked for, to keep the site running and secure.</li></ul>
<p>We count visits with Google Analytics, through Google Tag Manager, to see which pages are read. When you first visit, a small notice asks whether we may use analytics cookies. If you accept, Google Analytics stores cookies that tell visits apart, so we can see how many people come back and what they read. If you decline, no analytics cookies are stored and we only get a basic, anonymous signal. Either way Google receives basic request data, such as your browser, device and rough location, under its own privacy terms. Your choice is kept in your browser; clear this site's data to be asked again. We also use Microsoft Clarity, which records how pages are used (clicks, scrolling, page views) to help us improve the site; it hides anything you type, and follows the same cookie choice. We do not use advertising cookies.</p>
<h2>Why we use it</h2><ul>
<li>To reply to your message and discuss your project or idea session.</li>
<li>To do the work you hire us for, and to send quotes and invoices.</li>
<li>To keep the site secure and working.</li></ul>
<p>We use your data only with your consent, which you give by writing to us, or where the law allows it. We do not sell it, and we do not use it for anything you would not expect.</p>
<h2>Who else handles it</h2><p>A few services do the work for us, under their own privacy terms: our web host, which serves the site and runs the contact form, our email delivery service, which carries form messages to our inbox, and Google Analytics and Microsoft Clarity, which measure how the site is used (with cookies only if you accept them). Some of them may process data outside India.</p>
<h2>How long we keep it</h2><p>Messages and project correspondence are kept for as long as we are talking or working together, and for up to two years after, unless the law asks us to keep them longer. Then we delete them.</p>
<h2>Your rights</h2><p>You can ask us for a summary of the personal data we hold about you, ask us to correct, complete or erase it, withdraw your consent at any time, and name someone to act for you. Write to <a href="mailto:{EMAIL}">{EMAIL}</a> and we will reply within 30 days.</p>
<h2>Complaints</h2><p>If something is wrong, tell us first at <a href="mailto:{EMAIL}">{EMAIL}</a>; we will try to put it right. If we do not, you can complain to the Data Protection Board of India.</p>
<h2>Children</h2><p>The site is not meant for children. We do not knowingly collect personal data from anyone under 18.</p>
<h2>Changes</h2><p>If we change this policy, we will update it here and change the date at the top.</p>
</div></article>''',
  {'@context': 'https://schema.org', '@type': 'WebPage', 'name': 'Privacy policy', 'publisher': ORG}, ask=False)

# ---------- the home page: its search head (description, canonical, share card, who we are) ----------
HOME_DESC = ('A design and engineering studio in Bengaluru: websites, apps, SEO and AEO, ads, video, branding, '
             'PCB design and AI, under one roof.')
home_ld = [{'@context': 'https://schema.org', '@type': 'ProfessionalService', 'name': STUDIO, 'alternateName': 'Sri Mohini', 'url': SITE + '/', 'email': EMAIL,
            'image': SITE + '/img/og/default.jpg', 'logo': SITE + '/icon.png', 'sameAs': SAME_AS, 'description': HOME_DESC,
            'address': {'@type': 'PostalAddress', 'addressLocality': 'Bengaluru', 'addressRegion': 'Karnataka', 'addressCountry': 'IN'},
            'areaServed': ['Bengaluru', 'India', 'Worldwide'],
            'knowsAbout': [x['name'] for x in SERVICES],
            'hasOfferCatalog': {'@type': 'OfferCatalog', 'name': 'Services', 'itemListElement': [
                {'@type': 'Offer', 'itemOffered': {'@type': 'Service', 'name': x['name'], 'url': f'{SITE}/services/{x["id"]}/'}} for x in SERVICES]}},
           {'@context': 'https://schema.org', '@type': 'WebSite', 'name': STUDIO, 'url': SITE + '/'}]
home_head = ICONS + '\n' + GTAG + '\n' + f'''<meta name="description" content="{html.escape(HOME_DESC)}">
<link rel="canonical" href="{SITE}/">
<meta property="og:type" content="website">
<meta property="og:url" content="{SITE}/">
<meta property="og:title" content="{STUDIO}: a design &amp; engineering studio">
<meta property="og:description" content="{html.escape(HOME_DESC)}">
<meta property="og:image" content="{SITE}/img/og/default.jpg">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#070504">
{"".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in home_ld)}'''

# ---------- crawlers: sitemap, robots, and llms.txt (a plain map of the site for AI answer engines) ----------
with open(ROOT + 'sitemap.xml', 'w', encoding='utf-8') as f:
    f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            + ''.join(f'  <url><loc>{SITE}/{p}</loc></url>\n' for p in [''] + PAGES) + '</urlset>\n')
with open(ROOT + 'robots.txt', 'w', encoding='utf-8') as f:
    f.write(f'User-agent: *\nAllow: /\nDisallow: /api/\nDisallow: /fallback/\n\nSitemap: {SITE}/sitemap.xml\n')
with open(ROOT + 'llms.txt', 'w', encoding='utf-8') as f:
    f.write(f'# {STUDIO}\n\n> {HOME_DESC}\n\nContact: {EMAIL}\n\n## Services\n'
            + ''.join(f'- [{x["name"]}]({SITE}/services/{x["id"]}/): {x["desc"]}\n' for x in SERVICES)
            + '\n## Work\n' + ''.join(f'- [{w["name"]}]({SITE}/work/{w["slug"]}/): {w["intro"]}\n' for w in WORK)
            + '\n## Lab\n' + ''.join(f'- [{x["name"]}]({SITE}/lab/{x["slug"]}/): {x["intro"]}\n' for x in LAB)
            + '\n## Insights\n' + ''.join(f'- [{a["title"]}]({SITE}/insights/{a["slug"]}/): {a["desc"]}\n' for a in ARTICLES)
            + f'\n## Proof\n- Social & video: 245K views in 60 days across two accounts we run.\n')
print('sitemap.xml, robots.txt, llms.txt')

# ---------- the home page's footer, kept identical ----------
hp = ROOT + 'index.html'
h = open(hp, encoding='utf-8').read()
a, b = h.index('<!-- footer:start -->'), h.index('<!-- footer:end -->')
open(hp, 'w', encoding='utf-8').write(h[:a] + '<!-- footer:start -->\n' + footer() + '\n' + h[b:])
import re
h = open(hp, encoding='utf-8').read()
open(hp, 'w', encoding='utf-8').write(re.sub(r'<div class="nav" id="nav">.*?\n</div>', lambda m: menu(''), h, count=1, flags=re.S))
h = open(hp, encoding='utf-8').read()
a, b = h.index('<!-- head:start -->'), h.index('<!-- head:end -->')
open(hp, 'w', encoding='utf-8').write(h[:a] + '<!-- head:start -->\n' + home_head + '\n' + h[b:])
print('/ (footer)')

# the not-found page: hosts serve 404.html with a real 404 status (without it, Cloudflare Pages answers every
# unknown address with the home page). Written after the sitemap, so it never lands in it.
page('404/', '', f'Page not found · {STUDIO}', 'This page does not exist.',
     '''<div class="page-head"><p class="label">404</p><h1>Nothing <em>here.</em></h1>
<p>The page you were looking for has moved or never existed.</p>
<p><a class="btn-line" href="/">Back to the home page →</a></p></div>''', ask=False)
os.replace(ROOT + '404/index.html', ROOT + '404.html'); os.rmdir(ROOT + '404')

# cache-busting: every page links our CSS/JS with a fingerprint of the file, so a deploy never pairs new pages with a
# stylesheet or script the browser kept from before
import hashlib, glob
fp = {os.path.basename(f): hashlib.md5(open(f, 'rb').read()).hexdigest()[:8] for f in glob.glob(ROOT + '*.css') + glob.glob(ROOT + '*.js')}
for f in glob.glob(ROOT + '**/*.html', recursive=True):
    if any(k in f.replace('\\', '/') for k in ('/fallback/', '/tools/')): continue
    h = open(f, encoding='utf-8').read()
    n = re.sub(r'((?:href|src)="/?)([\w-]+\.(?:css|js))(?:\?v=\w+)?"', lambda m: f'{m[1]}{m[2]}?v={fp[m[2]]}"' if m[2] in fp else m[0], h)
    if n != h: open(f, 'w', encoding='utf-8', newline='').write(n)
