#!/usr/bin/env python3
"""Gera cv/resume.pdf (em inglês).

Uso: python3 cv/gerar_cv.py
Precisa do Google Chrome instalado. Publicações e artigos na imprensa vêm de
conteudo.json; o restante do texto é editado aqui.
"""
import html
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(RAIZ))
from build import C, UI, iniciais, tracos  # noqa: E402

e = html.escape
UFSCAR = "Federal University of São Carlos (UFSCar), Brazil"


def item(quando, titulo, *linhas):
    return f'<div class="item"><p class="quando">{quando}</p><div><h3>{titulo}</h3>{"".join(f"<p>{x}</p>" for x in linhas)}</div></div>'


def secao(titulo, *itens):
    # o título nunca fica sozinho no fim da página
    return f'<section><div class="junto"><h2>{titulo}</h2>{itens[0]}</div>{"".join(itens[1:])}</section>'


def autores(p):
    a = [f"<b>{s}, {iniciais(n)}</b>" if s == "Coelho" else f"{s}, {iniciais(n)}" for s, n in p["autores"]]
    return a[0] if len(a) == 1 else ", ".join(a[:-1]) + ", &amp; " + a[-1]


def obra(p):
    t = e(p["titulo"])
    en = f' [{e(p["titulo_en"])}]' if p.get("titulo_en") else ""
    if p["tipo"] == "artigo":
        link = f'https://doi.org/{p["doi"]}' if p.get("doi") else p["url"]
        onde = f'<i>{e(p["veiculo"])}</i>, {p["volume"]}({p["numero"]}), {tracos(p["paginas"])}. <a href="{e(link)}">{e(link.replace("https://", ""))}</a>'
    else:
        onde = e(p["veiculo"]) + (f', {e(p["local"])}' if p.get("local") else "") + "."
    ponto = "" if t.endswith("?") and not en else "."
    return f'<div class="item"><p class="quando">{p["ano"]}</p><div><p>{autores(p)} {t}{en}{ponto} {onde}</p></div></div>'


def imprensa(i):
    ano, mes = i["data"].split("-")[:2]
    quando = f'{UI["en"]["meses"][int(mes) - 1][:3]} {ano}'
    return (f'<div class="item"><p class="quando">{quando}</p><div><p><a href="{e(i["url"])}">{e(i["titulo"])}</a> '
            f'[{e(i["titulo_en"])}]. <i>{e(i["veiculo"])}</i>.</p></div></div>')


obras = lambda tipo: [obra(p) for p in sorted(C["publicacoes"], key=lambda p: -p["ano"]) if p["tipo"] == tipo]
email = C["perfil"]["email"]
# fontes estáticas: com a variável, o Chrome gera texto em Type 3, pior para copiar e imprimir
fontes = "".join(
    f'@font-face {{ font-family: "CV"; src: url("{f.as_uri()}") format("woff2"); font-weight: {f.stem[:3]}; font-style: {f.stem[4:]}; }}\n'
    for f in sorted((AQUI / "fontes").glob("*.woff2")))

pagina = f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>Victor Alberto Bueno Coelho, Curriculum Vitae</title>
<style>
{fontes}@page {{ size: A4; margin: 19mm 20mm 20mm; @bottom-left {{ content: "Victor Alberto Bueno Coelho"; font: 9pt "CV"; color: #43656a; }} @bottom-right {{ content: counter(page) " / " counter(pages); font: 9pt "CV"; color: #43656a; }} }}
* {{ box-sizing: border-box; margin: 0; }}
body {{ font: 400 11pt/1.42 "CV", sans-serif; color: #06292d; }}
a {{ color: inherit; text-decoration: underline; text-decoration-thickness: .5pt; text-underline-offset: 1.5pt; text-decoration-color: #7fa3a3; }}
b {{ font-weight: 700; }}
h1 {{ font-size: 25pt; font-weight: 900; letter-spacing: -.03em; line-height: 1.05; color: #0a4a50; }}
.cargo {{ margin-top: 7pt; font-size: 12pt; line-height: 1.4; }}
.contato {{ margin-top: 10pt; display: grid; grid-template-columns: 1fr 1fr; gap: 1pt 20pt; }}
.interesses {{ margin-top: 12pt; }}
h2 {{ margin: 20pt 0 8pt; padding-bottom: 3pt; border-bottom: 1.2pt solid #0a4a50; font-size: 14pt; font-weight: 700; letter-spacing: -.01em; line-height: 1.2; color: #0a4a50; }}
h3 {{ font-size: 11pt; font-weight: 700; line-height: 1.42; }}
.item {{ display: grid; grid-template-columns: 29mm 1fr; margin-bottom: 7pt; break-inside: avoid; }}
.junto {{ break-inside: avoid; }}
.quando {{ color: #43656a; }}
p {{ orphans: 3; widows: 3; overflow-wrap: anywhere; }}
</style></head><body>
<header>
<h1>Victor Alberto Bueno Coelho, MSc</h1>
<p class="cargo">PhD Candidate in Political Science, {UFSCAR}<br>Visiting Researcher, TRiSS, Trinity College Dublin, Ireland</p>
<div class="contato">
<p>Email: <a href="mailto:{email}">{email}</a></p>
<p>ORCID: <a href="https://orcid.org/0000-0002-7840-0675">0000-0002-7840-0675</a></p>
<p>Website: <a href="https://victorcoelhoab.github.io/en/">victorcoelhoab.github.io</a></p>
<p>Lattes: <a href="http://lattes.cnpq.br/4244548410455671">lattes.cnpq.br/4244548410455671</a></p>
</div>
<p class="interesses"><b>Research interests:</b> political behavior, religion and politics, political psychology, experimental methods.</p>
</header>
{secao("Positions",
  item("2026–2027", "Visiting Researcher, Trinity College Dublin, Ireland", "Trinity Research in Social Sciences (TRiSS). Supervisor: Gizem Arikan. Funded by CNPq."),
  item("2024–present", "Researcher, INCT ReDem, Brazil", "National Institute of Science and Technology on Representation and Democratic Legitimacy. Coordinators: Adriano Codato and Ednaldo Ribeiro."))}
{secao("Education",
  item("2025–present", "PhD in Political Science", UFSCAR + ".", "Dissertation: Who Influences Whom? Elites and Voters in Evangelical Congregations. Four survey experiments on political influence between pastors and congregants in Brazil.", "Supervisor: Gabriel Ávila Casalecchi. Visiting period at Trinity College Dublin supervised by Gizem Arikan."),
  item("2023–2025", "MSc in Political Science", UFSCAR + ".", "Thesis: Atitudes democráticas e evangélicos no Brasil: conservadorismo ou antidemocratismo? [Democratic attitudes and evangelicals in Brazil: conservatism or antidemocratism?]", "Supervisor: Gabriel Ávila Casalecchi. Co-supervisor: Paul Charles Freston."),
  item("2018–2022", "BSc in Social Sciences", UFSCAR + ".", "Thesis: Efeitos da filiação religiosa sobre as atitudes democráticas e o autoritarismo no Brasil [Effects of religious affiliation on democratic attitudes and authoritarianism in Brazil].", "Supervisor: Gabriel Ávila Casalecchi. Co-supervisor: Paul Charles Freston."))}
{secao("Journal articles", *obras("artigo"))}
{secao("Conference papers and presentations", *obras("congresso"))}
{secao("Newspaper articles", *[imprensa(i) for i in sorted(C["imprensa"], key=lambda i: i["data"], reverse=True)])}
{secao("Fellowships and grants",
  item("2026–2027", "Visiting research fellowship, Trinity College Dublin", "National Council for Scientific and Technological Development (CNPq), Brazil."),
  item("2025–2028", "PhD fellowship", "Coordination for the Improvement of Higher Education Personnel (CAPES), Brazil. BRL 148,000."),
  item("2023–2025", "Master’s fellowship", "CNPq, Brazil. BRL 50,400."),
  item("2023–2024", "Catalyst grant", "Logos and Cosmos Initiative, John Templeton Foundation. USD 800."),
  item("2020–2021", "Undergraduate research fellowship", "CNPq, Brazil. BRL 4,800."))}
{secao("Research projects",
  item("2023–present", "Democratic Advances and Setbacks in South America", "Coordinator: Maria do Socorro Sousa Braga."),
  item("2022–present", "Representation and Democratic Legitimacy (INCT ReDem)", "Coordinators: Adriano Codato and Ednaldo Ribeiro."))}
{secao("Teaching",
  item("2025", "Teaching assistant, Topics in Contemporary Politics II", UFSCAR + "."),
  item("2024", "Teaching assistant, Contemporary Brazilian Politics", UFSCAR + "."))}
{secao("Academic service",
  item("2026–present", "Peer reviewer, <i>Ciencias Sociales y Religión</i>"),
  item("2024–present", "Peer reviewer, <i>Agenda Política</i>"),
  item("2025", "Organizer, 7th Political Science Week", UFSCAR + "."))}
{secao("Affiliations",
  item("Member", "Research groups", "VOX, Center for the Study of Political Behavior (UFSCar)", "NEPPLA, Research Center on Latin American Political Parties (UFSCar)"),
  item("Associate member", "Professional associations", "ABCP (Brazil), ALACIP (Latin America), ISPP (International Society of Political Psychology) and IPSA (International Political Science Association)"))}
{secao("Methods training",
  item("2024", "Introduction to Data Science (60 hours)", "Fundação Getulio Vargas (FGV), Brazil."),
  item("2024", "Data Analysis in R (20 hours) and Data Science series (31 hours)", "Statistics, regression, classification, clustering and topic discovery in text. National School of Public Administration (ENAP), Brazil."),
  item("2024", "Multivariate, factor and conjoint analysis (10 hours)", "FGV, Brazil."),
  item("2023", "Introduction to R and quantitative analysis (9 hours); qualitative research design and techniques (9 hours)", UFSCAR + "."))}
</body></html>'''

chrome = next((c for c in (shutil.which(n) for n in ("google-chrome", "google-chrome-stable", "chromium", "chrome")) if c), None) or next(
    (c for c in ("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", r"C:\Program Files\Google\Chrome\Application\chrome.exe") if Path(c).exists()), None)
if not chrome:
    sys.exit("Google Chrome não encontrado.")
with tempfile.TemporaryDirectory() as tmp:
    fonte_html = Path(tmp) / "cv.html"
    fonte_html.write_text(pagina, encoding="utf-8")
    destino = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else AQUI / "resume.pdf"
    subprocess.run([chrome, "--headless", "--disable-gpu", "--no-sandbox", "--allow-file-access-from-files", f"--user-data-dir={tmp}/perfil",
                    "--virtual-time-budget=4000", "--no-pdf-header-footer", f"--print-to-pdf={destino}", fonte_html.as_uri()], check=True, capture_output=True)
print("Gerado:", destino)
