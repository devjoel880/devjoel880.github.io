#!/usr/bin/env python3
"""Build the site into docs/.  Run: python3 build.py

Edit the data below to change the home page. Posts live in content/posts.
"""
import json, re
from datetime import date
from html import escape, unescape
from pathlib import Path

ROOT = Path(__file__).parent
OUT = ROOT / "docs"
GH = "https://github.com/thatboringbro"
LINKS = [
    ("LinkedIn", "Gbolahan Joel Adeoye", "https://www.linkedin.com/in/gbolahan-joel-adeoye-0551bb2a1"),
    ("GitHub", "thatboringbro", GH),
    ("X", "@thatboringbro", "https://x.com/thatboringbro"),
    ("Medium", "@devjoel880", "https://medium.com/@devjoel880"),
]

# group, [(name, description, tools, repo, post slug or None)]
PROJECTS = [
    ("Cloud attack and defence", [
        ("Azure identity breach lab",
         "Uploaded a web shell to my own App Service, stole its managed identity and pulled data from Blob Storage. Then hunted the intrusion in KQL and wrote the Sentinel rule that catches it.",
         "Azure, Microsoft Sentinel, KQL", "Azure-Identity-Breach-Lab",
         "how-i-built-broke-my-own-azure-cloud-to-prove-what-happens-when-identity-gets-stolen"),
        ("Lambda secrets exposure",
         "Shows how environment variables, CloudWatch logs and one broad IAM role add up to a credential leak, with CloudTrail detection and a least-privilege fix.",
         "AWS Lambda, CloudTrail, Secrets Manager", "aws-lambda-secrets-exposure",
         "serverless-secrets-how-logging-can-turn-lambda-environment-variables-into-a-credential-leak"),
        ("Cloud-native SOC and EDR",
         "A Wazuh manager on Oracle Cloud watching Windows and Linux endpoints at home, with file integrity monitoring pushed from one central policy.",
         "Wazuh, Oracle Cloud, iptables", "cloud-native-soc-and-edr",
         "moving-my-soc-to-the-cloud-building-a-hybrid-edr-lab-with-wazuh-and-oci"),
    ]),
    ("Detection engineering", [
        ("Insider Threat I",
         "Ran a full insider attack on an Ubuntu server, found that default auditing missed everything after login, and closed the gap with kernel-level audit rules.",
         "Splunk, auditd, Metasploit", "Insider-Threat-I",
         "insider-threat-i-simulating-an-advanced-malicious-actor-and-engineering-the-splunk-telemetry"),
        ("SSH brute-force detection",
         "A custom Python attack simulator, execve auditing on the target, and a Splunk investigation that pins down the moment access was gained.",
         "Python, Splunk, auditd", "Detection-Engineering-SSH-Brute-Force", None),
        ("Home SOC lab",
         "The four-machine isolated network behind much of this work: an Ubuntu SIEM, Windows 7 and 10 endpoints, and a Kali attacker.",
         "Splunk, Sysmon, VirtualBox", "home-soc-lab",
         "engineering-the-proving-ground-a-high-fidelity-soc-lab-for-adversary-emulation"),
    ]),
    ("Malware and forensics", [
        ("Agent Tesla analysis",
         "Took apart a .NET credential stealer: its backup-tool disguise, its UAC bypass through Event Viewer, its Run-key persistence and its HTTP exfiltration.",
         "ANY.RUN, PEStudio, Wireshark, FakeNet", "malware-analysis-agent-tesla",
         "unmasking-agent-tesla-a-deep-dive-into-a-net-stealers-attack-chain"),
        ("Insider Threat II",
         "Email forensics on a spear-phish posing as Splunk support, from failed sender checks to the reverse shell hidden in its Base64 attachment.",
         "MXToolbox, CyberChef, OSINT", "Insider-Threat-II",
         "catching-the-phish-dissecting-a-targeted-email-attack-in-a-linux-soc-lab-insider-threat-ii"),
        ("NetSupport RAT investigation",
         "A packet-capture case: command-and-control traffic sent as cleartext HTTP over port 443, traced back to the host and the user account.",
         "Wireshark, Active Directory", "dfir-netsupport-rat-pcap", None),
        ("Phantom Invoice",
         "An invoice-fraud scenario worth $47,000, unpicked through a lookalike domain, a Reply-To trap and failed SPF, DKIM and DMARC.",
         "Header analysis, MITRE ATT&CK", "email-forensics-phantom-invoice", None),
    ]),
    ("Intelligence and hardening", [
        ("Nexus Zeta threat profile",
         "An investigation of an IoT botnet operator, correlating indicators with the Satori and Masuta malware families in a self-hosted MISP instance.",
         "MISP, Docker, MITRE ATT&CK", "threat-intel-misp", None),
        ("Vulnerability management with Nessus",
         "External and credentialed scans that surfaced 83 vulnerabilities, patched with an Ansible playbook and rescanned to confirm none stayed exploitable.",
         "Tenable Nessus, Ansible, Nginx", "vulnerability-assesment-with-nessus", None),
        ("devmgr",
         "A Linux command-line tool that turns cameras and Bluetooth adapters off at the kernel-module level and logs every change for audit.",
         "Python, Linux kernel modules", "devmgr", None),
    ]),
]

JOBS = [
    ("September 2026 to present", "Cybersecurity Engineer", "CyberSOC Africa", []),
    ("November 2023 to September 2026", "System Administrator and Junior Software Engineer",
     "Medserve, LUTH Cancer Centre, Lagos", [
        "Wrote Python monitoring for enterprise servers, cutting critical anomalies and incident response times by 90%.",
        "Ran Active Directory, Group Policy and VPN access for more than 150 users on least privilege.",
        "Rolled out a cloud helpdesk platform that improved service delivery by 72%.",
        "Maintained backup and disaster recovery checks for production MSSQL and MySQL, raising data availability by 60%.",
        "Handled onboarding for more than 40 new hires, from hardware to access controls.",
     ]),
    ("April to August 2026", "SOC Analyst Intern and Team Lead", "CYBLACK, United Kingdom (remote)", [
        "Led nine SOC analyst interns through several sprints, with every deliverable completed.",
        "Investigated security events in Splunk, correlating Universal Forwarder and Linux auditd logs.",
        "Scanned infrastructure with Tenable Nessus and ranked fixes by risk.",
        "Used MISP to enrich alerts and track adversary tactics.",
        "Carried out email forensics on phishing simulations and ran security awareness campaigns with the Hercules Suite.",
     ]),
    ("April to September 2023", "IT Support Intern", "Medserve, LUTH Cancer Centre, Lagos", [
        "Resolved more than 50 hardware, software and network tickets a month within SLA, lifting operational efficiency by 17%.",
        "Guided more than 20 people through setup, mail and account activation.",
     ]),
]

# AWS Student Builder Group work, newest first. Each entry is
# (date, title, description, picture in docs/img or None, link or None), for example:
# ("2027-01-20", "Title", "What happened and what came of it.", "leadership/photo.webp", "https://..."),
LEADERSHIP = []

SKILLS = [
    ("Detection and monitoring", "Microsoft Sentinel, Splunk, ELK Stack, Wazuh, Sysmon, Snort, log analysis"),
    ("Endpoint and malware analysis", "YARA, Loki, Thor, CAPA, PEStudio, FlareVM, REMnux, ANY.RUN"),
    ("Threat intelligence", "MISP, OpenCTI, VirusTotal, MalwareBazaar, Cisco Talos, MITRE ATT&CK mapping"),
    ("Networking and infrastructure", "Wireshark, Nmap, tcpdump, Metasploit, Active Directory, VPN, TCP/IP"),
    ("Programming and automation", "Python, Bash, PowerShell, C#, .NET Core, SQL, Git"),
]
EDUCATION = [
    ("B.Sc. in Cybersecurity", "Miva Open University, expected September 2027"),
    ("National Diploma in Computer Science", "Lagos State Polytechnic, December 2022"),
    ("SOC Level 1", "TryHackMe"),
    ("CCNA CyberOps Associate", "Cisco"),
    ("Python for Everybody", "Certificate"),
]

# what happened, command, what Splunk had by default, what it had with the rules
AUTH = "Login events"
STEPS = [
    ("Brute-force SSH", "ssh_login", AUTH, AUTH),
    ("Log in as richard", "ssh session", AUTH, AUTH),
    ("Spawn a stable shell", "python3 -c 'import pty; …'", None, "python3 recorded"),
    ("Serve files for theft", "python3 -m http.server 8000", None, "python3 recorded"),
    ("Delete company files", "rm", None, "rm recorded"),
]


# screenshot shown on each post's card (the post's first image is used if it is not listed)
COVERS = {
    "how-i-built": "1oND9S7o77BjEDbaNmUQ1cw.webp",
    "unmasking": "1hLI37KODfEMbpqt0DwYQ_g.webp",
    "engineering": "16ySILJbAY-pf4YX4oDU0eQ.webp",
}
# project order on the home page: large cards first, then cards with a picture, then the rest
LARGE = ["Insider Threat I", "Azure identity breach lab", "Insider Threat II", "Home SOC lab"]


def load_posts():
    posts = []
    for f in (ROOT / "content/posts").glob("*.html"):
        head, body = f.read_text().split("\n", 1)
        p = json.loads(head) | {"slug": f.stem, "body": body}
        d = date.fromisoformat(p["date"])
        p["when"] = f"{d.day} {d:%B %Y}"
        p["mins"] = max(1, round(len(re.sub(r"<[^>]+>", " ", body).split()) / 220))
        cover = next((v for k, v in COVERS.items() if f.stem.startswith(k)), None)
        p["cover"] = cover or re.search(r"img/posts/([^\"]+)", body)[1]
        posts.append(p)
    return sorted(posts, key=lambda p: p["date"], reverse=True)


def page(path, title, desc, main, root="", current="", extra=""):
    def nav(label, href, key):
        mark = ' aria-current="page"' if key == current else ""
        return f'<a href="{root}{href}"{mark}>{label}</a>'
    contact = "".join(f'<li><a href="{u}"><b>{n}</b><span>{h}</span></a></li>' for n, h, u in LINKS)
    (OUT / path).write_text(f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(title)}</title>
<meta name="description" content="{escape(desc)}">
<meta property="og:title" content="{escape(title)}">
<meta property="og:description" content="{escape(desc)}">
{extra}<link rel="icon" href="{root}assets/icon.svg" type="image/svg+xml">
<link rel="preload" href="{root}assets/geist.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{root}assets/site.css">
<script>try{{const t=localStorage.getItem('theme');if(t)document.documentElement.dataset.theme=t}}catch{{}}</script>
<script src="{root}assets/site.js" defer></script>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="wrap"><div class="bar">
<a class="me" href="{root}index.html" aria-label="Gbolahan Joel Adeoye, home"><img src="{root}img/avatar.webp" width="460" height="460" alt=""><span>Gbolahan Adeoye</span></a>
<nav aria-label="Main">{nav("Work", "index.html#work", "work")}{nav("Experience", "index.html#experience", "experience")}{nav("Leadership", "leadership.html", "leadership")}{nav("Blog", "blog/index.html", "blog")}<a href="#contact">Contact</a></nav>
<button id="theme" type="button" aria-label="Switch between light and dark"><svg viewBox="0 0 20 20" aria-hidden="true"><circle cx="10" cy="10" r="8" fill="none" stroke="currentColor" stroke-width="2"/><path d="M10 2a8 8 0 0 1 0 16z" fill="currentColor"/></svg></button>
</div></header>
<main id="main" class="wrap">
{main}
</main>
<footer id="contact" class="wrap"><div class="panel dark">
<h2>Contact</h2>
<p class="intro soft">LinkedIn is the best place to reach me about work. For lab notes and questions about a write-up, find me on X.</p>
<ul>{contact}</ul>
<p class="fine soft">© {date.today().year} Gbolahan Joel Adeoye</p>
</div></footer>
</body>
</html>
""")


def post_card(p, root, size=""):
    """root is the path to docs/ from the page the card is on."""
    return f"""<article class="card {size}"><div class="shot"><img src="{root}img/posts/{p['cover']}" alt="" loading="lazy"></div>
<div class="txt"><p class="meta soft"><time datetime="{p['date']}">{p['when']}</time>, {p['mins']} min read</p>
<h3><a href="{root}blog/{p['slug']}.html">{escape(p['title'])}</a></h3><p class="soft">{escape(p['summary'])}</p></div></article>"""


def home(posts):
    covers = {p["slug"]: p["cover"] for p in posts}
    items = [(g, *p) for g, ps in PROJECTS for p in ps]
    large = sorted((i for i in items if i[1] in LARGE), key=lambda i: LARGE.index(i[1]))
    pictured = [i for i in items if i[5] and i not in large]
    ordered = large[:2] + pictured + large[2:] + [i for i in items if not i[5]]

    def project(group, name, text, tools, repo, slug):
        size = "w3" if name in LARGE else ""
        repo = f"{GH}/{repo}"
        if slug:
            shot = f'<div class="shot"><img src="img/posts/{covers[slug]}" alt="" loading="lazy"></div>'
            link, src = f"blog/{slug}.html", f'<a class="src" href="{repo}" aria-label="{escape(name)} on GitHub">GitHub</a>'
        else:
            shot, link, src = "", repo, ""
        return (f'<article class="card {size}" data-group="{group}">{shot}<div class="txt">'
                f'<h3><a href="{link}">{escape(name)}</a></h3><p>{escape(text)}</p>'
                f'<p class="tools soft">{escape(tools)}</p>{src}</div></article>')

    filters = '<button type="button" value="" aria-pressed="true">Everything</button>' + "".join(
        f'<button type="button" value="{g}" aria-pressed="false">{g}</button>' for g, _ in PROJECTS)
    jobs = "".join(
        f'<div class="job"><div><h3>{t}</h3><p class="org">{o}</p><p class="when soft">{w}</p></div>'
        + (f'<ul>{"".join(f"<li>{escape(b)}</li>" for b in bs)}</ul>' if bs else "") + "</div>"
        for w, t, o, bs in JOBS)
    edu = "".join(f"<div><dt>{escape(a)}</dt><dd>{escape(b)}</dd></div>" for a, b in EDUCATION)
    skills = "".join(f'<div><dt>{escape(a)}</dt><dd><ul class="tags">'
                     + "".join(f"<li>{escape(s[0].upper() + s[1:] if s == 'log analysis' else s)}</li>" for s in b.split(", "))
                     + "</ul></dd></div>" for a, b in SKILLS)
    steps = "".join(
        f'<li style="--i:{i}"{"" if before else " class=miss"}><b>{escape(n)}</b><code>{escape(c)}</code><div class="seg"></div>'
        f'<div class="ev" data-before="{escape(before or "")}" data-after="{escape(after)}">{escape(before or "Nothing recorded")}</div></li>'
        for i, (n, c, before, after) in enumerate(STEPS))
    seen = sum(1 for s in STEPS if s[2])
    insider = PROJECTS[1][1][0][4]

    # one span per letter, so the name can appear letter by letter (timing is in site.css)
    name = "Gbolahan Joel Adeoye"
    count = iter(range(len(name)))
    letters = "".join(c if c == " " else f'<span style="--i:{next(count)}">{c}</span>' for c in name)

    main = f"""<div class="hero">
<div class="title"><h1 aria-label="{name}"><span aria-hidden="true">{letters}</span></h1><img src="img/avatar.webp" width="460" height="460" alt="Gbolahan’s profile picture, a cartoon of Bart Simpson slouched in a chair"></div>
<div class="under">
<p class="role">Cybersecurity Engineer<br>AWS Student Builder Group Leader, Miva Open University.</p>
<div><div class="btns"><a class="btn main" href="#work">See my work</a><a class="btn" href="blog/index.html">Read the blog</a></div></div>
</div>
<div class="trace panel dark play">
<div class="top"><h2>What Splunk saw when I attacked my own server</h2>
<div class="switch" role="group" aria-label="Logging setup"><button type="button" aria-pressed="true">Default logging</button><button type="button" aria-pressed="false">With my audit rules</button></div></div>
<ol class="steps">{steps}</ol>
<div aria-live="polite">
<p class="sum"><strong>{seen} of {len(STEPS)} steps</strong><span>Once the attacker was logged in, the trail went dead. Switch to my audit rules to see the difference.</span></p>
<p class="sum" hidden><strong>{len(STEPS)} of {len(STEPS)} steps</strong><span>Two auditd rules on the kernel’s <code>execve</code> call now record every program those users run. <a href="blog/{insider}.html">Read how I built it</a></span></p>
</div></div></div>

<section id="work">
<div class="head"><h2>Work</h2><p class="soft">Labs, investigations and tools, all documented on GitHub. The incidents are simulations or training cases.</p></div>
<article class="card w6 dark"><div class="txt"><h3><a href="{GH}/VectorOne">VectorOne</a></h3>
<p>An open-source practice platform for learning how endpoint detection and response works from the inside. Agents on Windows and Linux report new files, a local backend checks their hashes against VirusTotal and MalwareBazaar, and an analyst responds from a console.</p>
<p>I built it because most labs teach log analysis but stop before showing how telemetry is collected and turned into action.</p>
<p class="tools soft">C# and .NET 8, Python and FastAPI, React and TypeScript, SQLite</p></div>
<div class="shot"><img src="img/vectorone.webp" width="1700" height="1007" alt="VectorOne console listing three malicious files, with VirusTotal and MalwareBazaar results for one identified as Agent Tesla"></div></article>
<div class="filters" role="group" aria-label="Filter projects" style="margin-top:var(--gap)">{filters}</div>
<div class="grid" id="projects">{"".join(project(*i) for i in ordered)}</div>
</section>

<section id="experience">
<div class="head"><h2>Experience</h2></div>
<div class="panel">{jobs}</div>
<div class="duo">
<div class="panel dark aws"><h2>The first AWS Student Builder Group Leader at Miva Open University</h2>
<p class="soft">Student Builder Groups are AWS’s campus communities for students learning to build in the cloud. I’ve just started as the first person to lead one at Miva, where I’m studying for my degree in cybersecurity.</p>
<p><a class="btn" href="leadership.html">Leadership</a></p></div>
<div class="panel"><h2 class="sm">Education and certifications</h2><dl class="edu">{edu}</dl></div>
</div>
<div class="panel skills"><h2 class="sm">Skills</h2><dl>{skills}</dl></div>
</section>

<section>
<div class="head"><h2>Latest writing</h2></div>
<div class="grid">{"".join(post_card(p, "") for p in posts[:3])}</div>
<p class="allposts"><a class="btn" href="blog/index.html">All {len(posts)} posts</a></p>
</section>"""
    page("index.html", "Gbolahan Joel Adeoye | Cybersecurity Engineer",
         "Cybersecurity engineer at CyberSOC Africa. Detection engineering, malware analysis and cloud security labs.", main)


def leadership():
    def card(when, title, text, image, link):
        d = date.fromisoformat(when)
        shot = f'<div class="shot"><img src="img/{image}" alt="" loading="lazy"></div>' if image else ""
        name = f'<a href="{escape(link)}">{escape(title)}</a>' if link else escape(title)
        return (f'<article class="card w3">{shot}<div class="txt"><p class="meta soft"><time datetime="{when}">{d.day} {d:%B %Y}</time></p>'
                f'<h3>{name}</h3><p>{escape(text)}</p></div></article>')

    work = (f'<div class="grid">{"".join(card(*e) for e in LEADERSHIP)}</div>' if LEADERSHIP else
            '<div class="panel"><p class="soft">I’ve only just started. Events, workshops and projects from the group will be posted here.</p></div>')
    main = f"""<div class="bloghead"><h1>Leadership</h1>
<p class="soft">My work as an AWS Student Builder Group Leader.</p></div>
<div class="panel dark aws"><h2>The first AWS Student Builder Group Leader at Miva Open University</h2>
<p class="soft">Student Builder Groups are AWS’s campus communities for students learning to build in the cloud. I’m the first person to lead one at Miva, where I’m studying for my degree in cybersecurity.</p></div>
<section class="sbg"><div class="head"><h2>Group work</h2></div>
{work}</section>"""
    page("leadership.html", "Leadership | Gbolahan Joel Adeoye",
         "Gbolahan Joel Adeoye’s work as the first AWS Student Builder Group Leader at Miva Open University.", main, "", "leadership")


def blog(posts):
    # two large cards, then rows of three; leftovers become large so rows stay full
    n = len(posts)
    wide = {0, 1} | ({n - 2, n - 1} if (n - 2) % 3 == 2 else set())
    cards = "".join(post_card(p, "../", "w3" if i in wide else "") for i, p in enumerate(posts)).replace("h3>", "h2>")
    main = f"""<div class="bloghead"><h1>Blog</h1>
<p class="soft">Write-ups of the attacks I run, the evidence they leave and the detections I build. Also published on <a href="https://medium.com/@devjoel880">Medium</a>.</p></div>
<div class="grid">{cards}</div>"""
    page("blog/index.html", "Blog | Gbolahan Joel Adeoye",
         "Write-ups on detection engineering, cloud security, malware analysis and email forensics.", main, "../", "blog")

    for i, p in enumerate(posts):
        toc = []

        def anchor(m):
            t = unescape(m[1])
            ident = re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")
            toc.append(f'<a href="#{ident}">{escape(t)}</a>')
            return f'<h2 id="{ident}">{m[1]}</h2>'

        body = re.sub(r"<h2>(.*?)</h2>", anchor, p["body"])
        follow = posts[(i + 1) % n]
        main = f"""<div class="bar2"></div>
<div class="panel dark posthead"><h1>{escape(p['title'])}</h1>
<p class="soft"><time datetime="{p['date']}">{p['when']}</time>, {p['mins']} min read. First published on <a href="{escape(p['url'])}">Medium</a>.</p></div>
<div class="article"><nav class="toc" aria-label="In this post"><b>In this post</b>{"".join(toc)}</nav>
<article class="prose">{body}</article></div>
<a class="next panel dark" href="{follow['slug']}.html"><span><span class="soft">Read next</span><b>{escape(follow['title'])}</b></span></a>"""
        page(f"blog/{p['slug']}.html", f"{p['title']} | Gbolahan Joel Adeoye", p["summary"], main, "../", "blog",
             f'<link rel="canonical" href="{escape(p["url"])}">\n')


if __name__ == "__main__":
    posts = load_posts()
    home(posts)
    leadership()
    blog(posts)
    print(f"Built the home page, leadership page and {len(posts)} posts in {OUT}")
