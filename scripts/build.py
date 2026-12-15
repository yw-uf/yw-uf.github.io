"""Generate a portable, dependency-free GitHub Pages website from content/."""
from pathlib import Path
from html import escape as esc
import json
import shutil
import argparse
import hashlib
import re

ROOT = Path(__file__).resolve().parents[1]
DATA = json.loads((ROOT/'content/site.json').read_text(encoding='utf-8'))
RESEARCH = json.loads((ROOT/'content/research.json').read_text(encoding='utf-8'))
HIGHLIGHTS = json.loads((ROOT/'content/highlights.json').read_text(encoding='utf-8'))
SCHOLAR = 'https://scholar.google.com/citations?user=vwYRxDoAAAAJ&hl=en'
PROFILE = 'https://mae.ufl.edu/people/name/yu-wang/'
EMAIL = 'yuwang1@ufl.edu'
EML_4312_NOTES = 'https://www.overleaf.com/read/qjwprxvcjvkr#a0cdeb'
EML_6048_NOTES = 'https://www.overleaf.com/project/6b216825f23eee3199173322/share#bdf80b22d5b712359079d5a8bd78f65d52e4005d8c63f36f'
EML_6352_NOTES = 'https://www.overleaf.com/read/fhtfxdwkrnvf#d30227'
STYLE_VERSION = hashlib.sha256((ROOT/'assets/style.css').read_bytes()).hexdigest()[:12]
NAV = [('index.html','Home'),('research.html','Research'),('teaching.html','Teaching'),('people.html','Team')]

def link(url, label, cls=''):
    if url == 'yu-wang.html':
        url = 'index.html'
    return f'<a href="{esc(url,quote=True)}" class="{cls}">{label}</a>'

def title(kicker, heading, description=''):
    intro = f'<p class="lede">{description}</p>' if description else ''
    return f'<header class="page-heading wrap"><p class="eyebrow">{kicker}</p><h1>{heading}</h1>{intro}</header>'

def shell(filename, heading, body):
    active = filename
    page_title = ('Yu Wang | Embodied Intelligence Lab | University of Florida'
                  if filename == 'index.html' else f'{heading} | Yu Wang')
    description = ('Yu Wang leads the Embodied Intelligence Lab at the University of Florida. '
                   'The lab studies machine learning, control theory, and formal methods for robotics.')
    nav = ''.join(f'<a href="{url}"'+(' aria-current="page"' if url==active else '')+f'>{label}</a>' for url,label in NAV)
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{page_title}</title>
<meta name="description" content="{description}">
<meta name="theme-color" content="#183851"><meta property="og:title" content="{page_title}"><meta property="og:description" content="{description}"><meta property="og:type" content="website">
<link rel="icon" href="assets/favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="assets/style.css?v={STYLE_VERSION}"><script defer src="assets/site.js"></script></head>
<body><a class="skip" href="#main">Skip to content</a>
<div class="university-bar"><div class="wrap">University of Florida <span>Mechanical &amp; Aerospace Engineering</span></div></div>
<header class="site-header"><div class="wrap header-inner">
<a class="brand" href="index.html" aria-label="Embodied Intelligence Lab home">
  <svg aria-hidden="true" width="47" height="38" viewBox="0 0 47 38" fill="none">
    <path d="M3 31C10 1 32 -10 43 30" stroke="currentColor" stroke-width="2.4"/>
    <path d="M3 31Q21 2 43 30" stroke="#148790" stroke-width="2.4"/>
    <circle cx="3.5" cy="30.5" r="3.5" fill="currentColor"/>
    <circle cx="22" cy="6" r="3.6" fill="currentColor"/>
    <circle cx="23" cy="16.3" r="3.2" fill="#148790"/>
    <circle cx="43" cy="30" r="4" fill="#dc793e"/>
  </svg>
  <span>Embodied Intelligence Lab<small>Yu Wang · University of Florida</small></span>
</a>
<button class="menu-toggle" aria-expanded="false" aria-controls="navigation">Menu <span aria-hidden="true">☰</span></button><nav id="navigation" aria-label="Main navigation">{nav}</nav></div></header>
<main id="main">{body}</main>
<footer><div class="wrap footer-grid"><div><a class="footer-brand" href="index.html">Yu Wang · University of Florida</a></div></div></footer></body></html>'''

def publications(rows):
    out = ''
    for p in rows:
        links = ''.join(link(a['url'], 'Paper ↗', 'text-link') for a in p['links'])
        out += f'<li class="publication" data-type="{esc(p["type"])}" data-year="{p["year"] or "Undated"}"><span class="pub-year">{p["year"] or "—"}</span><div><p>{esc(p["citation"])}</p>{links}<span class="pub-type">{esc(p["type"])}</span></div></li>'
    return out

def group():
    body = title('Embodied Intelligence Lab', 'Embodied Intelligence Lab', esc(RESEARCH['introduction']))
    body += '<section class="wrap section"><h2>Research themes</h2><div class="theme-grid">'
    for theme in RESEARCH['themes']:
        body += f'<a class="theme-card" href="research.html#{theme["id"]}"><img src="{theme["image"]}" alt="{esc(theme["image_alt"])}" width="1536" height="1024" loading="lazy"><h3>{esc(theme["title"])}</h3><p>{esc(theme["question"])}</p><span class="text-link">Explore research →</span></a>'
    body += '</div></section>'
    body += '<section class="wrap section home-links"><div><h2>Principal investigator</h2><p>Yu Wang<br>Assistant Professor, University of Florida<br>Mechanical and Aerospace Engineering</p>'+link('yu-wang.html','Meet the PI →','text-link')+'</div><div><h2>Our people</h2><p>Meet our researchers, students, and alumni.</p>'+link('people.html','People →','text-link')+'</div><div><h2>News</h2><p>Lab milestones, awards, and presentations.</p>'+link('news.html','Lab news →','text-link')+'</div></section>'
    return body

def home():
    body = title('Embodied Intelligence Lab', 'Embodied Intelligence Lab', esc(RESEARCH['introduction']))
    for section_id, render in [('pi',profile),('research',research),('teaching',teaching),('people',people),('news',news)]:
        content = (research(embedded=True) if section_id=='research' else render()).replace('<h1>', '<h2>').replace('</h1>', '</h2>')
        body += f'<section id="{section_id}" class="page-section">{content}</section>'
    return body

def research(embedded=False):
    body = title('Research','Research','' if embedded else esc(RESEARCH['introduction']))
    for theme in RESEARCH['themes']:
        # Retain old fragment links while replacing the old project content.
        alias = '<span id="decision-making"></span>' if theme['id']=='human-guided-learning' else ('<span id="verification"></span>' if theme['id']=='reliable-planning' else '')
        papers = ''.join('<li>'+esc(p['authors'])+', “'+ (link(p['url'],esc(p['title'])) if p['url'] else esc(p['title'])) +'.” <em>'+esc(p['venue'])+'</em>'+(', '+esc(p['details']) if p.get('details') else '')+'.</li>' for p in theme['papers'])
        body += f'<section id="{theme["id"]}" class="wrap section research-theme">{alias}<div class="theme-intro"><figure><img src="{theme["image"]}" alt="{esc(theme["image_alt"])}" width="1536" height="1024" loading="lazy"></figure><div><h2>{esc(theme["title"])}</h2><p class="theme-question">{esc(theme["question"])}</p><p>{esc(theme["description"])}</p></div></div><h3>Selected work</h3><ul class="theme-papers">{papers}</ul></section>'
    logos = ''.join(link(s['url'],f'<img src="{s["image"]}" alt="{esc(s["name"])}" loading="lazy"><span>{esc(s["name"])}</span>','sponsor') for s in RESEARCH['sponsors'])
    body += '<section class="wrap research-more">'+link(SCHOLAR,'Full publication list on Google Scholar ↗','text-link')+'</section>'
    return body + '<section class="wrap sponsors"><h2>Sponsors</h2><div class="sponsor-row">'+logos+'</div></section>'

def people():
    body = title('Our team','Team','Researchers, students, and alumni of the Embodied Intelligence Lab at the University of Florida.')
    groups = list(dict.fromkeys(p['group'] for p in DATA['people']))
    groups = [g for g in groups if g != 'Alumni'] + (['Alumni'] if 'Alumni' in groups else [])
    for group in groups:
        if group == 'Undergraduate Researchers':
            # Keep the archived names out of the current roster.
            continue
        anchor = ' id="masters-students"' if group == 'Master Students' else ''
        body += f'<section class="wrap people-section"{anchor}><h2>'+esc(group.replace('Master Students',"Master’s Students"))+'</h2><div class="people-grid">'
        members = [p for p in DATA['people'] if p['group']==group]
        if group == 'Alumni':
            def alumni_order(person):
                years = [int(year) for year in re.findall(r'\b\d{4}\b',person.get('dates',''))]
                return (-(years[-1] if years else 0), -(years[0] if years else 0), person['name'])
            members.sort(key=alumni_order)
        for p in members:
            links = ''
            for a in p['links']:
                if a.get('kind')=='video':
                    links += link(a['url'],esc(a['label'])+' ↗','text-link')
                else:
                    links += link(a['url'],esc(a['label'])+' ↗' if a.get('kind')=='overview' else esc(a.get('kind','Dissertation'))+': '+esc(a['label'])+' ↗','text-link')
            member_id = f' id="{esc(p["id"])}"' if p.get('id') else ''
            dates = f'<p class="person-dates">{esc(p["dates"])}</p>' if p.get('dates') else ''
            bio = f'<p class="person-bio">{esc(p["bio"])}</p>' if p.get('bio') and p['name']!='Yu Wang' else ''
            body += f'<article class="person"{member_id}><div class="person-copy"><h3>{esc(p["name"])}</h3><p class="person-role">{esc(p["role"])}</p>{dates}{bio}{links}</div></article>'
        body += '</div></section>'
    return body

def pubs():
    types = list(dict.fromkeys(p['type'] for p in DATA['publications']))
    years = sorted({p['year'] for p in DATA['publications'] if p['year']},reverse=True)
    body = title('Publications','Publications','Journal articles, conference proceedings, and workshop presentations on learning, verification, privacy, and control.')
    body += '<section class="wrap publications-section"><div class="pub-tools"><label>Search publications<input id="pub-search" type="search" placeholder="Title, author, or keyword…"></label><label>Publication type<select id="pub-type"><option value="">All types</option>'+''.join(f'<option>{esc(t)}</option>' for t in types)+'</select></label><label>Year<select id="pub-year"><option value="">All years</option>'+''.join(f'<option>{y}</option>' for y in years)+'<option>Undated</option></select></label></div><div class="pub-toolbar"><p id="pub-count" role="status">'+str(len(DATA['publications']))+' publications</p>'+link(SCHOLAR,'Google Scholar ↗','text-link')+'</div><p class="subtle">Publication details and submission statuses are retained from the original lab website.</p><ul class="publication-list" id="publications">'+publications(DATA['publications'])+'</ul><p id="pub-empty" hidden>No publications match these filters. Try a different keyword or year.</p></section>'
    return body

def lab_highlights():
    rows = []
    for item in HIGHLIGHTS:
        if item['text'].count('{link}') != 1:
            raise ValueError(f"Expected one link in highlight: {item['text']}")
        before, _, after = item['text'].partition('{link}')
        target = link(item['url'], esc(item['label']), 'highlight-link')
        rows.append(f'''<li><span class="highlight-date">{esc(item['date'])}</span>
            <p>{esc(before)}{target}{esc(after)}</p></li>''')
    return f'''<section class="wrap highlights" id="highlights" aria-labelledby="highlights-title">
      <h2 id="highlights-title">Lab Highlights</h2>
      <ul>{''.join(rows)}</ul>
    </section>'''

def profile():
    theme = next(t for t in RESEARCH['themes'] if t['id'] == 'physical-dynamics')
    return f'''<section class="wrap faculty-hero" aria-labelledby="faculty-name">
      <div>
        <h1 id="faculty-name">Yu Wang</h1>
        <p class="faculty-role">Assistant Professor of Mechanical &amp; Aerospace Engineering<br>University of Florida</p>
        <p class="faculty-intro">I lead the Embodied Intelligence Lab. We combine machine learning,
        control theory, and formal methods to help robots learn from human feedback,
        predict motion from noisy measurements, and plan safe actions.</p>
        <div class="hero-actions">
          <a href="research.html"><svg aria-hidden="true" viewBox="0 0 24 24"><path d="M3 3v18h18M7 15l4-5 4 2 6-8M17 4h4v4"/></svg>Research</a>
          <a href="{esc(SCHOLAR)}"><svg aria-hidden="true" viewBox="0 0 24 24"><path d="M1 9l11-5 11 5-11 5zM6 11.5v5q6 5 12 0v-5M22 10v6"/></svg>Google Scholar</a>
          <a href="mailto:{EMAIL}"><svg aria-hidden="true" viewBox="0 0 24 24"><rect x="2" y="5" width="20" height="14" rx="2"/><path d="m3 7 9 6 9-6"/></svg>Email</a>
          <a href="{PROFILE}"><svg aria-hidden="true" viewBox="0 0 24 24"><path d="m2 8 10-5 10 5H2ZM5 11v7m5-7v7m4-7v7m5-7v7M2 21h20"/></svg>UF profile</a>
        </div>
      </div>
      <a class="faculty-illustration" href="research.html#{theme['id']}" aria-label="Explore our research on learning physical dynamics">
        <img src="{esc(theme['image'])}" alt="{esc(theme['image_alt'])}" width="1536" height="1024">
      </a>
    </section>
    {lab_highlights()}
    <div class="wrap career-grid">
      <section>
        <h2>Academic Appointments</h2>
        <div class="career-item">
          <h3>University of Florida</h3>
          <p>Assistant Professor, 2021–present<br>Mechanical and Aerospace Engineering</p>
        </div>
        <div class="career-item">
          <h3>Duke University</h3>
          <p>Postdoctoral Associate, 2018–2021<br>Electrical and Computer Engineering</p>
        </div>
      </section>
      <section>
        <h2>Education</h2>
        <div class="career-item">
          <h3>University of Illinois at Urbana-Champaign</h3>
          <ul>
            <li>Ph.D. in Mechanical Engineering, 2018</li>
            <li>M.S. in Statistics, 2017</li>
            <li>M.S. in Mathematics, 2016</li>
            <li>M.S. in Mechanical Engineering, 2014</li>
          </ul>
        </div>
        <div class="career-item">
          <h3>Tsinghua University</h3>
          <p>B.E. in Engineering Mechanics, 2012</p>
        </div>
      </section>
    </div>
    <section class="wrap faculty-affiliations">
      <h2>Affiliations</h2>
      <ul>
        <li>UF Transportation Institute</li>
        <li>Florida Institute for National Security</li>
        <li>Florida Institute for Cybersecurity Research</li>
      </ul>
    </section>'''

def course(number, level, heading, url, credit):
    return f'''<section id="eml-{number}" class="wrap course section" aria-labelledby="course-{number}">
      <div class="course-number">EML<br><strong>{number}</strong><span>University of Florida</span></div>
      <div>
        <p class="eyebrow">{esc(level)} course</p>
        <h2 id="course-{number}">{esc(heading)}</h2>
        <a class="button" href="{esc(url)}" aria-label="Read the course notes on Overleaf for EML {number}">Read the course notes on Overleaf ↗</a>
        <p class="course-credit">{credit}</p>
      </div>
    </section>'''

def teaching():
    body = title('Teaching', 'Teaching', 'Course materials and notes from Yu Wang at the University of Florida.')
    credit_4312 = 'I’m grateful to Amor Menezes and Matthew Hale for sharing their notes.'
    body += course(4312, 'Undergraduate', 'Control of Mechanical Engineering Systems', EML_4312_NOTES, credit_4312)
    credit_6048 = ('These notes are based on the second edition of '
                   '<em>Reinforcement Learning: An Introduction</em> by Richard S. Sutton and Andrew G. Barto.')
    body += course(6048, 'Graduate', 'Machine Learning and System Control', EML_6048_NOTES, credit_6048)
    credit_6352 = ('I have drawn inspiration from the excellent treatments in Casella &amp; Berger’s '
                   '<em>Mathematical Statistics</em> and Bruce Hajek’s <em>Random Processes for Engineers</em>. '
                   'Special thanks to Prabir Barooah and Sanjay Lall for helping develop these materials.')
    body += course(6352, 'Graduate', 'Optimal Estimation and Kalman Filtering', EML_6352_NOTES, credit_6352)
    body += f'''<section class="wrap section course-notes" aria-labelledby="about-these-notes">
      <h2 id="about-these-notes">About these notes</h2>
      <p>I really enjoyed the pedagogical style of David Tong’s {link('https://www.damtp.cam.ac.uk/user/tong/teaching.html','lecture notes on theoretical physics')}. I try to follow his example, but I’m not quite there yet.</p>
      <p>I also used AI tools to help polish the final text.</p>
    </section>'''
    return body

def news():
    body = title('Lab news','Lab news','Awards, graduations, talks, and posters from the Embodied Intelligence Lab archive.')
    for group in dict.fromkeys(n['category'] for n in DATA['news']):
        body += '<section class="wrap section news-section"><h2>'+esc(group)+'</h2><div class="news-list">'
        for n in [n for n in DATA['news'] if n['category']==group]:
            text = n['text']
            # Separate dates without rewriting the original announcements.
            parts = text.split(' – ',1) if ' – ' in text else text.split(' — ',1)
            if len(parts)==1:
                import re
                parts = re.split(r'(?:\s+)[–—�](?:\s+)',text,maxsplit=1)
            date, announcement = parts if len(parts)==2 else ('',text)
            import re
            announcement = re.sub(r'https?://\S+','',announcement).strip()
            links = ''.join(link(a['url'],'Source ↗','text-link') for a in n['links'])
            body += f'<article class="news-item"><p class="news-date">{esc(date)}</p><div><p>{esc(announcement)}</p><div class="news-links">{links}</div></div></article>'
        body += '</div></section>'
    return body

def build():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output',default='_site')
    args = parser.parse_args()
    dest = (ROOT/args.output).resolve()
    if not dest.is_relative_to(ROOT) or dest==ROOT:
        raise ValueError('Build output must be a subdirectory of this repository')
    dest.mkdir(parents=True,exist_ok=True)
    (dest/'assets').mkdir(exist_ok=True)
    for asset in ['style.css','site.js','favicon.svg']:
        shutil.copy2(ROOT/'assets'/asset,dest/'assets'/asset)
    for directory in ['research','sponsors','videos']:
        shutil.copytree(ROOT/'assets'/directory,dest/'assets'/directory,dirs_exist_ok=True)
    # Remove obsolete generated pages when rebuilding an older local preview.
    for filename in ['group.html','publications.html','yu-wang.html','news.html']:
        (dest/filename).unlink(missing_ok=True)
    pages = [('index.html','Home',profile),('research.html','Research',research),('teaching.html','Teaching',teaching),('people.html','Team',people)]
    for filename,heading,render in pages:
        (dest/filename).write_text(shell(filename,heading,render()),encoding='utf-8')
    (dest/'.nojekyll').write_text('',encoding='utf-8')
    print(f'Built {len(pages)} pages in {dest}')

if __name__=='__main__':
    build()

