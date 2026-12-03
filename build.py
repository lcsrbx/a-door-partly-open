from pathlib import Path
from html.parser import HTMLParser
import re, json, html, hashlib

ROOT = Path(__file__).parent
OUT = ROOT / 'docs'
PAGES = [
 ('opening','Opening','1875 — 1965'), ('exclusion','Exclusion','1875 — 1882'),
 ('lives','Wong Kim Ark','1895 — 1898'), ('wartime','Wartime pressure','1943'),
 ('repeal','Repeal','17 DEC 1943'), ('legacy','Later changes','1952 — 1965'),
 ('sources','Sources','THE RECORD')]

def cite(ids):
 return '<span class="citations">'+' · '.join(f'<a href="#{i}">{i.upper()}</a>' for i in ids.split())+'</span>' if ids else ''
def p(text,ids=''):
 return f'<p data-count>{text}{cite(ids)}</p>'
def figure(file,alt,source,caption,kind='document'):
 return f'<figure class="archive {kind}"><a href="#{source}" data-evidence="{source}" class="image-link" aria-label="Look at {html.escape(alt)}"><img src="assets/{file}" alt="{html.escape(alt)}"><span class="inspect">Take a closer look</span></a><figcaption><span data-count>{caption}</span><a href="#{source}">{source.upper()}</a></figcaption></figure>'
def head(title,deck=''):
 return f'<header class="chapter-head"><h2 tabindex="-1">{title}</h2>{p(deck) if deck else ""}</header>'
def moment(key,year,detail,title,body,extra=''):
 return f'<article id="{key}" class="timeline-moment {extra}" data-year="{year}" data-label="{year} · {detail}"><div class="moment-date"><span class="moment-year">{year}</span><span class="moment-detail">{detail}</span></div><div class="moment-body">{head(title)}{body}</div></article>'
def scene(key,body):
 label=next(label for slug,label,date in PAGES if slug==key)
 return f'<section id="{key}" class="story-scene scene-{key}" aria-label="{label}">{body}</section>'

EVIDENCE = {'p1': '<img src="assets/exclusion-1882.jpg" alt="First handwritten page of the Chinese Exclusion Act, May 6, 1882">',
 'p2': '<div class="scan-pair"><img src="assets/magnuson-1.jpg" alt="Statutes at Large page 600, Chapter 344 begins '
       'below the preceding act"><img src="assets/magnuson-2.jpg" alt="Statutes at Large page 601, sections 2 and 3 at '
       'the top"></div><a class="text-link" href="assets/magnuson-1943.pdf">Read the original two-page PDF</a>',
 'p3': '<div class="transcript"><h3>Transcribed excerpt</h3><blockquote>“I regard this legislation as important in the '
       'cause of winning the war and of establishing a secure peace.”</blockquote></div>',
 'p4': '<div class="transcript"><h3>Transcribed excerpt · page 776</h3><blockquote>“However, they each expressed their '
       'desire to make some gesture to China because of the war.”</blockquote></div>',
 'p5': '<div class="transcript"><h3>Transcribed excerpt · opening paragraph</h3><blockquote>“it would establish a '
       'principle which would have a good psychological effect on the people of China.”</blockquote></div>',
 'p6': '<div class="transcript"><h3>Transcribed excerpt · quota calculation</h3><blockquote>“Section 2 establishes an '
       'immigration quota for Chinese (which has been computed at 105 annually)”</blockquote></div>',
 'p7': '<img class="portrait-evidence" src="assets/wong-kim-ark.gif" alt="Wong Kim Ark identification photograph from '
       'his immigration affidavit">',
 's6': '<div class="transcript"><h3>Transcribed editorial footnote excerpt</h3><blockquote>“A bill introduced by '
       'Representative Magnuson on June 29, 1943”</blockquote></div>',
 's1': '',
 's2': '',
 's3': '',
 's4': '',
 's5': ''}
BIBLIOGRAPHY = json.loads((ROOT/'research/annotated-bibliography.json').read_text())
ANNOTATIONS = {entry['id']:entry['annotation'] for entry in BIBLIOGRAPHY}
ACCESS_DATES = {entry['id']:entry['accessed'] for entry in BIBLIOGRAPHY}
SOURCES = [(entry['id'],entry['type'],entry['citation_html'],entry['url'],EVIDENCE.get(entry['id'],'')) for entry in BIBLIOGRAPHY]


def illustration(name, extra=''):
 return f'<div class="cultural-art story-motion {extra}" data-motion="illustration" data-illustration="{name}" aria-hidden="true">'+(ROOT/'illustrations'/f'{name}.svg').read_text()+'</div>'

GATE = '<div class="citizenship-window" aria-hidden="true"><svg class="citizenship-door" viewBox="0 0 240 200" focusable="false"><path class="door-floor-light" d="M114 158H168L192 190H90Z"/><path class="door-ground" d="M38 158H190"/><rect class="door-opening" x="60" y="14" width="108" height="144"/><polygon class="door-panel" points="60,14 114,28 114,144 60,158"/><circle class="door-handle" cx="104" cy="86" r="2.5"/></svg></div>'
QUOTA = '<figure class="quota-visual"><div class="quota-field" role="img" aria-label="105 annual quota places. Each dot is one place, not an actual arrival.">'+''.join('<span class="quota-dot" aria-hidden="true"></span>' for _ in range(105))+'</div><figcaption>One dot per annual quota place.</figcaption></figure>'
BIRTHRIGHT = '<div class="birthright-paths story-motion" data-motion="birthright" role="img" aria-label="The 1898 ruling affirmed citizenship by birth. Chinese immigrants still could not naturalize."><div><span>Birthright</span><svg viewBox="0 0 200 20" aria-hidden="true"><path class="path-base" d="M5 10H195"/><path class="path-fill birth-path" pathLength="1" d="M5 10H195"/><circle class="path-end" cx="195" cy="10" r="4"/></svg></div><div><span>Naturalization</span><svg viewBox="0 0 200 20" aria-hidden="true"><path class="path-base" d="M5 10H195"/><path class="path-fill barred-path" pathLength="1" d="M5 10H142"/><path class="path-bar" d="M146 3V17"/></svg></div></div>'
RETURN = '<figure class="return-story story-motion" data-motion="return" role="img" aria-label="A schematic of Wong Kim Ark’s right to return. Entry from China was denied in 1895. The Supreme Court affirmed his citizenship in 1898."><div class="route-places"><span>China</span><span>San Francisco</span></div><div class="return-lane denied-lane"><div class="route-caption"><span class="year">1895</span><span>Denied entry</span></div><svg viewBox="0 0 300 26" aria-hidden="true"><path class="path-base" d="M10 13H290"/><path class="path-fill denied-path" pathLength="1" d="M10 13H230"/><path class="path-bar" d="M234 4V22"/><circle class="route-traveler denied-traveler" cx="10" cy="13" r="4"/><circle class="path-end" cx="290" cy="13" r="4"/></svg></div><div class="return-lane affirmed-lane"><div class="route-caption"><span class="year">1898</span><span>Citizenship affirmed</span></div><svg viewBox="0 0 300 26" aria-hidden="true"><path class="path-base" d="M10 13H290"/><path class="path-fill affirmed-path" pathLength="1" d="M10 13H290"/><path class="path-bar lifted-bar" d="M234 4V22"/><circle class="route-traveler affirmed-traveler" cx="10" cy="13" r="4"/><circle class="path-end affirmed-end" cx="290" cy="13" r="4"/></svg></div><figcaption><a href="#s3">S3</a></figcaption></figure>'


# All original narration follows the timeline. Quotations and citations retain their wording.
thesis="In 1943, the United States repealed Chinese exclusion, largely to strengthen its wartime alliance with China. Chinese immigrants could finally apply for citizenship, but the annual immigration quota was just 105. That’s why we see repeal as a door partly open. It changed who could become a citizen without giving families an easy way to reunite."
opening=f'<section id="opening" class="story-scene scene-opening" aria-label="Opening"><div class="scene-inner"><div class="home-hero"><div class="hero-copy"><h1 tabindex="-1"><span class="title-line">A Door</span> <em class="title-line">Partly Open</em></h1><h2 class="subtitle">Chinese Exclusion and the Limits of Repeal</h2><div class="byline">Lucas Sun and Eric Wong</div><div class="period-line" aria-label="The timeline runs from 1875 to 1965"><span>1875</span><span class="period-track" aria-hidden="true"></span><span>1965</span></div></div>{illustration("gateway","hero-art")}</div><div class="argument"><div class="eyebrow">WHY THIS MATTERS</div>{p(thesis,"p2 p6 s1")}</div></div></section>'

exclusion=moment('page-act','1875','The Page Act','Families are kept apart','<div class="split cultural-split"><div>'+p('The Page Act made it harder for Chinese women to enter the United States. Officials treated many of them with suspicion, often keeping wives in China while their husbands lived in America.','s2')+'</div>'+illustration('courtyard')+'</div>')
exclusion+=moment('exclusion-act','1882','The Exclusion Act','Exclusion becomes law',f'<div class="split"><div>{p("Congress then barred Chinese laborers from entering and stopped Chinese immigrants from becoming citizens through naturalization. The ban was supposed to last ten years. Later laws extended it for decades.","p1 s3")}</div>{figure("exclusion-1882.jpg","the first page of the 1882 Chinese Exclusion Act","p1","The 1882 law put these restrictions in writing.")}</div>')

lives=moment('denied-entry','1895','Wong Kim Ark','Born here, but kept out',f'<div class="split lives"><div>{p("Wong Kim Ark was born in San Francisco. Yet when he came back from China in 1895, officials refused to let him enter. He had to fight in court to come home.","s3")}{p("His wife and first child had stayed in China when he returned to America in 1890.","s3")}</div>{figure("wong-kim-ark.gif","Wong Kim Ark’s identification photograph","p7","Wong Kim Ark in a later identification photograph from 1904.","portrait")}</div>')
lives+=moment('citizenship-ruling','1898','The Supreme Court','The court affirms his citizenship',f'<div class="split ruling"><div>{p("The Supreme Court ruled that Wong was a U.S. citizen by birth. But this didn’t give Chinese immigrants the right to become citizens through naturalization. That barrier was still there.","s3")}{BIRTHRIGHT}</div>{RETURN}</div>')

perspectives='<div class="perspectives"><section><h3>Change</h3>'+p('Samuel Dickstein wanted Chinese immigrants to have immigration and citizenship rights.')+'</section><section><h3>Compromise</h3>'+p('Sam Rayburn and other House leaders wanted to show support for China while keeping immigration limited.')+'</section><section><h3>Opposition</h3>'+p('Allen and McGehee opposed Chinese and other Asian immigration. They worried that an exception would weaken exclusion.')+'</section></div>'+p('Their June meeting shows why supporting repeal didn’t mean agreeing on equality.','p4')
wartime=moment('wartime-debate','1943','June','The war changes the debate',p('China and the United States were now allies against Japan. Exclusion was hard to square with that alliance, and Japanese propaganda used the contradiction against America.','s1')+p('The Chinese ambassador asked Secretary of State Cordell Hull to support repeal. Even a small immigration allowance, he argued, would show that America treated China as an equal. Warren Magnuson introduced his bill on June 29.','p5 s6')+perspectives)
quote_text='I regard this legislation as important in the cause of <span class="purpose-phrase purpose-war">winning the war</span> and of establishing <span class="purpose-phrase purpose-peace">a secure peace</span>.'
quote_sheet=f'<div class="quote-sheet story-motion" data-motion="purpose"><div class="eyebrow">IN ROOSEVELT’S WORDS</div><blockquote class="statement"><span class="quote-mark" aria-hidden="true">“</span><p>{quote_text}</p><cite>Franklin D. Roosevelt · Message to Congress</cite></blockquote><a class="text-link" data-evidence="p3" href="#p3">Read the source</a><div class="sheet-foot">THE AMERICAN PRESIDENCY PROJECT · P3</div></div>'
wartime+=moment('roosevelt-message','1943','October 11','Roosevelt calls for repeal',f'<div class="split war"><div>{p("Roosevelt urged Congress to pass the bill. He called exclusion an injustice, but he also stressed how repeal would help the war effort. At the same time, he reassured lawmakers that very few immigrants would be allowed in.","p3")}</div>{quote_sheet}</div>')

comparison=f'<div class="comparison story-motion" data-motion="repeal"><section><div class="eyebrow">CITIZENSHIP</div><h3>A path<br><em>opens</em></h3>{GATE}{p("Eligible Chinese immigrants could apply to become citizens. They still had to go through naturalization, but race no longer automatically barred them.","p2")}</section><section><div class="eyebrow">IMMIGRATION</div><div class="quota-heading"><div class="big-number" aria-label="105"><span aria-hidden="true">1</span><span aria-hidden="true">0</span><span aria-hidden="true">5</span></div><h3 class="quota-label">places in the annual quota</h3></div>{QUOTA}{p("The yearly quota was just 105 places for Chinese people worldwide, with specific exceptions. Becoming a citizen and being allowed into the country were still very different things.","p2 p6")}</section></div>'
repeal=moment('magnuson-act','1943','December 17','The door opens, but only partway',p('Roosevelt signed the Magnuson Act. What changed depended on whether you were trying to become a citizen or enter the country.','p2')+comparison+p('For families hoping to live together, the small quota left little room. Some people qualified for exceptions, but relatives had no unrestricted right to enter. Repeal also couldn’t erase the discrimination Chinese Americans faced.','p6 s1')+'<a class="text-link" data-evidence="p2" href="#p2">Look at the original law</a>')

legacy=moment('nationality-act','1952','Another change in the law','Citizenship opens further',p('The Immigration and Nationality Act <span class="reading-claim">ended racial restrictions on naturalization</span>. But it kept small Asian immigration quotas. Family ties and job skills received preference, while entry remained tightly limited.','s4'), 'law-moment story-motion')
legacy+=moment('immigration-act','1965','The quota system changes','Families get more opportunities','<div class="split cultural-split"><div>'+p('Congress <span class="reading-claim">ended national origins quotas</span> and gave more weight to <span class="reading-claim">family reunification and job skills</span>. Immigration still had limits, but the rules created more opportunities for families to come together.','s5')+'</div>'+illustration('bridge')+'</div><div class="closing"><div class="eyebrow">LOOKING BACK</div>'+p('These changes took new laws and more than twenty years. The 1943 repeal was an important start. It let Chinese immigrants seek citizenship, even as the same law kept most prospective immigrants out. That gap between belonging and being allowed in is what makes this history matter.')+'</div>', 'law-moment story-motion')
legacy=legacy.replace('class="timeline-moment law-moment story-motion"','class="timeline-moment law-moment story-motion" data-motion="law"')

sourcebody=head('Annotated bibliography')+p('Here’s what we used to tell this story and how it helped.')+'<a class="text-link bibliography-download" href="assets/annotated-bibliography.pdf" download>Download the bibliography</a>'
for group,title in [('primary','Primary sources'),('secondary','Secondary sources')]:
 sourcebody+=f'<section class="bibliography"><h3>{title}</h3>'
 for sid,typ,citation,url,evidence in SOURCES:
  if typ!=group: continue
  sourcebody+=f'<article id="{sid}" class="source-entry"><span class="source-id">{sid.upper()}</span><div><p class="bib-citation">{citation}</p><p class="source-url">{url}</p><p class="access-date">Accessed {html.escape(ACCESS_DATES[sid])}.</p><p class="source-annotation">{html.escape(ANNOTATIONS[sid])}</p>'
  if evidence:
   sourcebody+=f'<details class="evidence-detail"><summary>See the evidence</summary><div class="evidence-body">{evidence}</div></details>'
  sourcebody+='</div></article>'
 sourcebody+='</section>'
sourcebody+='<section class="rights"><h3>Image and document credits</h3><p class="bib-citation">P1 and P2 are public-domain federal records. P7 comes from the National Archives, which does not identify the photographer. We kept the scans unchanged and typed the quoted excerpts. Original illustrations use Chinese-inspired architectural and landscape motifs.</p></section>'
sources=scene('sources','<div class="scene-inner">'+sourcebody+'</div>')
chronology='<div class="chronology" aria-label="Historical timeline from 1875 to 1965"><div class="chronology-rail" aria-hidden="true"><span></span></div>'+scene('exclusion',exclusion)+scene('lives',lives)+scene('wartime',wartime)+scene('repeal',repeal)+scene('legacy',legacy)+'</div>'

nav=''.join(f'<a href="#{slug}">{label}</a>' for slug,label,date in PAGES)
chapter_links=''.join(f'<a class="chapter-choice" href="#{slug}"><span class="choice-label">{label}</span><span class="choice-date mono">{date}</span></a>' for slug,label,date in PAGES)
chapter_menu='<dialog id="chapter-menu" aria-labelledby="chapter-menu-title"><h2 id="chapter-menu-title" class="sr-only">Choose a chapter</h2><button id="close-chapters" aria-label="Close chapters"><span class="menu-close-label">Close</span><span class="plus-icon" aria-hidden="true"></span></button><nav class="chapter-choices" aria-label="Chapters">'+chapter_links+'</nav><div class="menu-foot"><button id="motion-toggle" aria-pressed="false" hidden>Reduce motion</button></div></dialog>'
asset_version = hashlib.sha256((OUT/'assets/app.js').read_bytes() + (OUT/'assets/style.css').read_bytes()).hexdigest()[:12]
page=f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="description" content="Follow Chinese exclusion, wartime repeal, and the changes that came after it through a timeline from 1875 to 1965. A History Day project by Lucas Sun and Eric Wong."><title>A Door Partly Open — Chinese Exclusion and the Limits of Repeal</title><link rel="icon" href="assets/favicon.svg"><link rel="stylesheet" href="assets/style.css?v={asset_version}"><script defer src="assets/app.js?v={asset_version}"></script></head><body><a class="skip" href="#main">Skip to content</a><header class="site-header"><a class="brand" href="#opening"><span class="door-icon" aria-hidden="true"></span>A Door Partly Open</a><nav aria-label="Explore the timeline">{nav}</nav><span class="header-current" aria-hidden="true">1875 — 1965</span><button id="open-chapters" aria-haspopup="dialog" aria-controls="chapter-menu" aria-expanded="false" hidden>Chapters <span class="plus-icon" aria-hidden="true"></span></button><div class="reading-progress" aria-hidden="true"></div></header><main id="main">{opening}{chronology}{sources}</main><footer><span>A History Day project</span><span>Lucas Sun and Eric Wong</span><a href="#opening">Back to the beginning</a></footer>{chapter_menu}<dialog id="evidence-viewer" aria-labelledby="viewer-title"><div class="viewer-top"><h2 id="viewer-title">Evidence</h2><button id="close-viewer">Close evidence</button></div><div class="zoom-controls"><label for="zoom">Zoom</label><select id="zoom"><option value="1">Fit</option><option value="1.5">150%</option><option value="2">200%</option></select></div><div id="viewer-scroll"><div id="viewer-content"></div></div></dialog></body></html>'''

# The count remains available in the review files, not in the website interface.
def count(text): return len(re.findall(r"\b[\w]+(?:[’'–-][\w]+)*\b",html.unescape(re.sub('<[^>]+>',' ',text))))
class WordAudit(HTMLParser):
 def __init__(self):
  super().__init__(); self.stack=[]; self.parts=[]
 def handle_starttag(self,tag,attrs):
  attrs=dict(attrs); classes=set(attrs.get('class','').split())
  parent_excluded=bool(self.stack and self.stack[-1][1])
  excluded=parent_excluded or tag in {'head','h1','h2','h3','h4','blockquote','cite','script','style'} or bool(classes & {'brand','citations','eyebrow','mono','year','source-id','source-url','access-date','sheet-foot','vertical-label','counts','chapter-links','cover-title','moment-date','period-line'})
  # Bibliographic citations are exempt. Original credit explanations count.
  if 'bib-citation' in classes and any(x[0]=='article' for x in self.stack): excluded=True
  if tag=='a' and any(x[0]=='figcaption' for x in self.stack): excluded=True
  if tag not in {'img','meta','link','br','hr','input','source','wbr'}: self.stack.append((tag,excluded))
 def handle_endtag(self,tag):
  for i in range(len(self.stack)-1,-1,-1):
   if self.stack[i][0]==tag: self.stack=self.stack[:i];break
 def handle_data(self,data):
  if not(self.stack and self.stack[-1][1]): self.parts.append(data)
parser=WordAudit(); parser.feed(page)
total=count(' '.join(parser.parts))
assert total<=1200, total
assert 'student-composed words' not in page and 'seconds of audio' not in page
OUT.mkdir(exist_ok=True)
(OUT/'index.html').write_text(page)
counts={key:sum(count(s) for s in re.findall(r'<(?:p|span) data-count>(.*?)</(?:p|span)>',value,re.S)) for key,value in [('opening',opening),('exclusion',exclusion),('lives',lives),('wartime',wartime),('repeal',repeal),('legacy',legacy),('sources',sourcebody)]}
(ROOT/'word-count.json').write_text(json.dumps({'narrative_and_original_captions':counts,'all_counted_words_by_page':{'continuous_timeline':total},'counted_total':total,'displayed_on_website':False,'bibliography_annotation_words':sum(count(value) for value in ANNOTATIONS.values()),'limit':1200,'audio_video_seconds':0,'method':'Counted from generated HTML. Includes original prose, captions, bibliography annotations, credit explanations, bylines, navigation, footer and viewer controls. Excludes headings, timeline dates, source citations and IDs, and quotations. Hyphenated compounds count as one. Alternative image text and HTML metadata are not displayed prose. Counts are kept in this review record at the user’s request.'},indent=2)+'\n')
print(json.dumps({'words':total,'annotation_words':sum(count(value) for value in ANNOTATIONS.values()),'timeline_years':re.findall(r'data-year="(\d+)"',page),'count_display':False},indent=2))
