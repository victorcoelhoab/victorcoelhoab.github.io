#!/usr/bin/env python3
"""Gera index.html (português) e en/index.html (inglês) a partir de conteudo.json.

Uso: python3 build.py
Não precisa instalar nada além do Python 3.
"""
import html
import json
import re
import unicodedata
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
SITE = "https://victorcoelhoab.github.io"
C = json.loads((RAIZ / "conteudo.json").read_text(encoding="utf-8"))
e = html.escape

UI = {
    "pt": {
        "lang": "pt-BR", "outro": "English", "outro_lang": "en", "outro_url": "en/",
        "pular": "Ir para o conteúdo",
        "descricao": "Victor Coelho é doutorando em Ciência Política na UFSCar e pesquisador visitante no Trinity College Dublin. Estuda religião, comportamento político e atitudes democráticas.",
        "cargo": "Cientista político",
        "nav": [("pesquisa", "Pesquisa"), ("publicacoes", "Publicações"), ("imprensa", "Imprensa"), ("trajetoria", "Trajetória"), ("contato", "Contato")],
        "nav_rotulo": "Seções",
        "ver_pub": "Ver publicações", "cv": "Baixar CV (PDF)",
        "foto": "Retrato de Victor Coelho, sorrindo, de óculos e camisa polo preta, diante de um espelho d’água",
        "sobre": "Sobre mim",
        "pe_titulo": "Pesquisa",
        "pu_titulo": "Publicações",
        "filtros": [("todos", "Tudo"), ("artigo", "Artigos"), ("congresso", "Congressos"), ("tese", "Dissertação e monografia")],
        "pu_busca": "Buscar por título, autor ou evento", "pu_filtro": "Tipo",
        "pu_vazio": "Nenhum trabalho com esse termo.", "pu_limpar": "Limpar busca",
        "pu_resumo": "Resumo", "pu_ler": "Ler o artigo", "pu_anais": "Ver nos anais",
        "pu_citar": "Copiar referência", "pu_bib": "Copiar BibTeX", "copiado": "Copiado",
        "copia_falhou": "Não foi possível copiar",
        "im_titulo": "Na imprensa",
        "meses": "janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro".split(), "data": "{m} de {a}",
        "tr_titulo": "Trajetória", "ate_hoje": "atual",
        "co_titulo": "Contato", "co_texto": "Para falar sobre pesquisa, colaborações ou entrevistas, escreva para:",
        "co_copiar": "Copiar e-mail",
    },
    "en": {
        "lang": "en", "outro": "Português", "outro_lang": "pt-BR", "outro_url": "../",
        "pular": "Skip to content",
        "descricao": "Victor Coelho is a PhD candidate in Political Science at UFSCar, Brazil, and a visiting researcher at Trinity College Dublin. He studies religion, political behavior and democratic attitudes.",
        "cargo": "Political scientist",
        "nav": [("pesquisa", "Research"), ("publicacoes", "Publications"), ("imprensa", "Press"), ("trajetoria", "Background"), ("contato", "Contact")],
        "nav_rotulo": "Sections",
        "ver_pub": "See publications", "cv": "Download CV (PDF)",
        "foto": "Portrait of Victor Coelho, smiling, in glasses and a black polo shirt, in front of a reflecting pool",
        "sobre": "About me",
        "pe_titulo": "Research",
        "pu_titulo": "Publications",
        "filtros": [("todos", "All"), ("artigo", "Articles"), ("congresso", "Conferences"), ("tese", "Theses")],
        "pu_busca": "Search by title, author or event", "pu_filtro": "Type",
        "pu_vazio": "No work matches that search.", "pu_limpar": "Clear search",
        "pu_resumo": "Summary", "pu_ler": "Read the article", "pu_anais": "See the proceedings",
        "pu_citar": "Copy reference", "pu_bib": "Copy BibTeX", "copiado": "Copied",
        "copia_falhou": "Could not copy",
        "im_titulo": "In the press",
        "meses": "January February March April May June July August September October November December".split(), "data": "{m} {a}",
        "tr_titulo": "Background", "ate_hoje": "present",
        "co_titulo": "Contact", "co_texto": "To talk about research, collaborations or interviews, write to:",
        "co_copiar": "Copy email",
    },
}


def iniciais(nome):
    return " ".join(p[0] + "." for p in nome.split() if p[0].isupper())


def tracos(p):
    return re.sub(r"(?<=\d)-(?=\d)", "–", p)


def ref_abnt(p):
    au = "; ".join(f"{s.upper()}, {iniciais(n)}" for s, n in p["autores"])
    t = p["titulo"].rstrip(".")
    fim = "" if t.endswith("?") else "."
    if p["tipo"] == "artigo":
        pg = f"p. {p['paginas']}"
        doi = f" DOI: {p['doi']}." if p.get("doi") else f" Disponível em: {p['url']}."
        return f"{au} {t}{fim} {p['veiculo']}, v. {p['volume']}, n. {p['numero']}, {pg}, {p['ano']}.{doi}"
    if p["tipo"] == "tese":
        g = "Dissertação (Mestrado em Ciência Política)" if p["grau"] == "mestrado" else "Monografia (Graduação em Ciências Sociais)"
        return f"{au} {t}{fim} {p['ano']}. {g}. {p['veiculo']}, São Carlos, {p['ano']}."
    loc = f", {p['local']}" if p.get("local") else ""
    return f"{au} {t}{fim} In: {p['veiculo']}, {p['ano']}{loc}."


def ref_apa(p):
    a = [f"{s}, {iniciais(n)}" for s, n in p["autores"]]
    au = a[0] if len(a) == 1 else ", ".join(a[:-1]) + ", & " + a[-1]
    t = p["titulo"].rstrip(".")
    fim = "" if t.endswith("?") else "."
    if p["tipo"] == "artigo":
        link = f"https://doi.org/{p['doi']}" if p.get("doi") else p["url"]
        return f"{au} ({p['ano']}). {t}{fim} {p['veiculo']}, {p['volume']}({p['numero']}), {tracos(p['paginas'])}. {link}"
    if p["tipo"] == "tese":
        g = "Master’s thesis" if p["grau"] == "mestrado" else "Bachelor’s thesis"
        return f"{au} ({p['ano']}). {t.rstrip('?')} [{g}, Universidade Federal de São Carlos]."
    loc = f", {p['local']}" if p.get("local") else ""
    return f"{au} ({p['ano']}). {t}{fim} {p['veiculo']}{loc}."


def bibtex(p):
    ascii_ = lambda s: unicodedata.normalize("NFD", s).encode("ascii", "ignore").decode()
    palavra = next(w for w in re.findall(r"[a-z]+", ascii_(p["titulo"]).lower()) if len(w) > 4)
    chave = f"{ascii_(p['autores'][0][0]).lower()}{p['ano']}{palavra}"
    campos = [("author", " and ".join(f"{s}, {n}" for s, n in p["autores"])), ("title", "{" + p["titulo"] + "}"), ("year", str(p["ano"]))]
    if p["tipo"] == "artigo":
        tipo = "article"
        campos += [("journal", p["veiculo"]), ("volume", p["volume"]), ("number", p["numero"]), ("pages", p["paginas"].replace("-", "--") if p["paginas"][0].isdigit() else p["paginas"])]
        campos += [("doi", p["doi"])] if p.get("doi") else [("url", p["url"])]
    elif p["tipo"] == "tese":
        tipo = "mastersthesis" if p["grau"] == "mestrado" else "misc"
        campos += [("school", p["veiculo"])] if tipo == "mastersthesis" else [("howpublished", "Monografia de graduação, " + p["veiculo"])]
    else:
        tipo = "inproceedings"
        campos += [("booktitle", p["veiculo"])] + ([("address", p["local"])] if p.get("local") else [])
    return "@%s{%s,\n%s\n}" % (tipo, chave, ",\n".join(f"  {k} = {{{v}}}" for k, v in campos))


def link(nome, url):
    return f'<a href="{e(url)}">{e(nome)}</a>' if url else e(nome)


def creditos(p, L):
    c = f'<p class="creditos">{e(p["creditos"][L])}</p>' if p.get("creditos") else ""
    if p.get("link"):
        c += f'<p><a href="{e(p["link"]["url"])}">{e(p["link"][L])}</a></p>'
    return c


def publicacao(p, L, t):
    outro = ""
    if L == "en" and p.get("titulo_en"):
        outro = f'<p class="traducao">{e(p["titulo_en"])}</p>'
    lang = ' lang="pt-BR"' if L == "en" and p.get("titulo_en") else (' lang="en"' if L == "pt" and not p.get("titulo_en") else "")
    if p["tipo"] == "artigo":
        onde = f'<cite>{e(p["veiculo"])}</cite>, v. {p["volume"]}, n. {p["numero"]}, ' + ("p. " if p["paginas"][0].isdigit() else "") + tracos(p["paginas"])
    elif p["tipo"] == "tese":
        onde = e(p["nota"][L])
    else:
        onde = e(p["veiculo"]) + (f', {e(p["local"])}' if p.get("local") else "")
    autores = ", ".join(f"<b>{e(n.split()[0])} {e(s)}</b>" if s == "Coelho" else f"{e(n.split()[0])} {e(s)}" for s, n in p["autores"])
    acoes = ""
    if p.get("url"):
        acoes += f'<a class="acao" href="{e(p["url"])}">{t["pu_ler"] if p["tipo"] == "artigo" else t["pu_anais"]}</a>'
    ref = ref_abnt(p) if L == "pt" else ref_apa(p)
    acoes += f'<button type="button" class="acao" data-copiar="{e(ref)}">{t["pu_citar"]}</button>'
    acoes += f'<button type="button" class="acao" data-copiar="{e(bibtex(p))}">{t["pu_bib"]}</button>'
    resumo = f'<details><summary>{t["pu_resumo"]}</summary><p>{e(p["resumo"][L])}</p></details>' if p.get("resumo") else ""
    busca = " ".join([p["titulo"], p.get("titulo_en", ""), p["veiculo"], p.get("local", ""), str(p["ano"])] + [f"{n} {s}" for s, n in p["autores"]])
    return f'''<li class="pub {p["tipo"]}" data-tipo="{p["tipo"]}" data-busca="{e(busca)}">
<span class="ano">{p["ano"]}</span>
<div><h3{lang}>{e(p["titulo"])}</h3>{outro}
<p class="onde">{autores}. {onde}</p>
{resumo}
<div class="acoes">{acoes}</div></div></li>'''


def imprensa(i, L, t):
    ano, mes = i["data"].split("-")[:2]
    quando = t["data"].format(m=t["meses"][int(mes) - 1], a=ano)
    lang = ' lang="pt-BR"' if L == "en" else ""
    outro = f'<p class="traducao">{e(i["titulo_en"])}</p>' if L == "en" else ""
    return (f'<li><p class="quando"><cite>{e(i["veiculo"])}</cite><time datetime="{i["data"]}">{quando}</time></p>'
            f'<div><h3{lang}><a href="{e(i["url"])}">{e(i["titulo"])}</a></h3>{outro}</div></li>')


def trajetoria(L, t):
    T = C["trajetoria"]
    ini, fim = T["inicio"], T["fim"]
    n = fim - ini + 1
    anos = "".join(f"<span>{a}</span>" for a in range(ini, fim + 1))
    saida = [f'<div class="linha-tempo" style="--n:{n}"><div class="anos" aria-hidden="true">{anos}</div>']
    for g in T["grupos"]:
        saida.append(f'<h3>{e(g["titulo"][L])}</h3><ul>')
        for i in g["itens"]:
            aberto = i["ate"] is None
            a, b = i["de"] - ini, (fim if aberto else i["ate"]) - ini + 1
            periodo = f'{i["de"]}' if i["ate"] == i["de"] else f'{i["de"]}–{t["ate_hoje"] if aberto else i["ate"]}'
            cls = " aberto" if aberto else ""
            cls += " destaque" if i.get("destaque") else ""
            # rótulo à direita da barra quando há espaço; caso contrário, à esquerda
            lado = "dir" if b <= 5 else "esq"
            saida.append(
                f'<li class="{lado}" style="--a:{a};--b:{b}"><span class="barra{cls}" aria-hidden="true"></span>'
                f'<p><strong>{e(i["nome"][L])}</strong> {e(i["nota"][L])} <span class="periodo">{periodo}</span></p></li>')
        saida.append("</ul>")
    saida.append("</div>")
    return "\n".join(saida)


def pagina(L, previa=False):
    t, P = UI[L], C["perfil"]
    b = "" if L == "pt" else "../"
    v = json.dumps
    pubs = sorted(C["publicacoes"], key=lambda p: -p["ano"])
    conta = {k: sum(1 for p in pubs if k in ("todos", p["tipo"])) for k, _ in t["filtros"]}
    filtros = "".join(
        f'<label><input type="radio" name="tipo" value="{k}"{" checked" if k == "todos" else ""}><span>{n} <i>{conta[k]}</i></span></label>'
        for k, n in t["filtros"])
    vinculos = "".join(
        f'<div><dt>{e(g["titulo"][L])}</dt>' + "".join(f'<dd>{link(i["nome"], i["url"])} <span>{e(i["nota"][L])}</span></dd>' for i in g["itens"]) + "</div>"
        for g in P["vinculos"])
    linhas = "".join(
        f'<article><h3>{e(p["titulo"][L])}</h3><div><p class="quando">{e(p["quando"][L])}</p><p>{e(p["texto"][L])}</p>{creditos(p, L)}</div></article>' for p in C["pesquisa"])
    dados = {k: t[k] for k in ("copiado", "copia_falhou")}
    outro_url = t["outro_url"] + ("index.html" if previa else "")
    # Na primeira visita à página em português, quem usa o navegador em outro idioma vai para a versão em inglês.
    redireciona = "" if L == "en" or previa else (
        '<script>try{var l=localStorage.getItem("idioma");if(l==="en"||(!l&&!/^pt/i.test(navigator.language||"pt")))'
        'location.replace("en/"+location.hash)}catch(_){}</script>')
    url = SITE + ("/" if L == "pt" else "/en/")
    pessoa = {
        "@context": "https://schema.org", "@type": "Person", "name": P["nome_completo"], "alternateName": P["nome"],
        "jobTitle": t["cargo"], "url": SITE + "/", "image": SITE + "/images/profile.jpg", "email": P["email"],
        "affiliation": [{"@type": "Organization", "name": "Universidade Federal de São Carlos"}, {"@type": "Organization", "name": "Trinity College Dublin"}],
        "sameAs": [x["url"] for x in P["links"]],
    }
    return f'''<!DOCTYPE html>
<html lang="{t["lang"]}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{P["nome"]}, {t["cargo"].lower()}</title>
<meta name="description" content="{e(t["descricao"])}">
{redireciona}
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="pt-BR" href="{SITE}/">
<link rel="alternate" hreflang="en" href="{SITE}/en/">
<meta property="og:type" content="profile">
<meta property="og:title" content="{P["nome"]}">
<meta property="og:description" content="{e(t["descricao"])}">
<meta property="og:image" content="{SITE}/images/profile.jpg">
<meta property="og:url" content="{url}">
<meta name="theme-color" content="#0a4a50">
<link rel="icon" href="{b}assets/icone.svg" type="image/svg+xml">
<link rel="preload" href="{b}assets/fonts/schibsted-grotesk.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{b}assets/style.css">
<script type="application/ld+json">{v(pessoa, ensure_ascii=False)}</script>
</head>
<body>
<a class="pular" href="#conteudo">{t["pular"]}</a>
<header class="topo">
<a class="marca" href="#conteudo">{P["nome"]}</a>
<nav aria-label="{t["nav_rotulo"]}">{"".join(f'<a href="#{i}">{n}</a>' for i, n in t["nav"])}</nav>
<a class="idioma" href="{outro_url}" lang="{t["outro_lang"]}" hreflang="{t["outro_lang"]}">{t["outro"]}</a>
</header>

<main id="conteudo">
<section class="abertura">
<div class="dentro">
<div class="apresenta">
<h1>{P["nome"]}</h1>
<p class="frase">{e(P["frase"][L])}</p>
<p class="botoes"><a class="botao" href="#publicacoes">{t["ver_pub"]}</a> <a class="botao vazado" href="{b}cv/resume.pdf">{t["cv"]}</a></p>
</div>
<img class="foto" src="{b}images/profile.jpg" width="1200" height="1600" alt="{e(t["foto"])}">
</div>
</section>

<section class="sobre">
<div class="dentro">
<h2 class="oculto">{t["sobre"]}</h2>
<div class="bio">{"".join(f"<p>{x}</p>" for x in P["bio"][L])}</div>
<dl class="vinculos">{vinculos}</dl>
</div>
</section>

<section class="pesquisa" id="pesquisa">
<div class="dentro">
<h2>{t["pe_titulo"]}</h2>
{linhas}
</div>
</section>

<section class="publicacoes" id="publicacoes">
<div class="dentro">
<h2>{t["pu_titulo"]}</h2>
<form class="filtros" role="search">
<fieldset><legend class="oculto">{t["pu_filtro"]}</legend>{filtros}</fieldset>
<input type="search" id="busca" aria-label="{t["pu_busca"]}" placeholder="{t["pu_busca"]}">
</form>
<ul class="lista">{"".join(publicacao(p, L, t) for p in pubs)}</ul>
<p class="vazio" hidden>{t["pu_vazio"]} <button type="button" class="acao limpar">{t["pu_limpar"]}</button></p>
</div>
</section>

<section class="imprensa" id="imprensa">
<div class="dentro">
<h2>{t["im_titulo"]}</h2>
<ul>{"".join(imprensa(i, L, t) for i in sorted(C["imprensa"], key=lambda i: i["data"], reverse=True))}</ul>
</div>
</section>

<section class="trajetoria" id="trajetoria">
<div class="dentro">
<h2>{t["tr_titulo"]}</h2>
{trajetoria(L, t)}
</div>
</section>
</main>

<footer class="contato" id="contato">
<div class="dentro">
<h2>{t["co_titulo"]}</h2>
<p>{t["co_texto"]}</p>
<p class="email"><a href="mailto:{P["email"]}">{P["email"].replace("@", "<wbr>@")}</a></p>
<p class="botoes"><button type="button" class="botao" data-copiar="{P["email"]}">{t["co_copiar"]}</button></p>
<ul class="redes">{"".join(f'<li>{link(x["nome"], x["url"])}</li>' for x in P["links"])}</ul>
</div>
</footer>
<div class="oculto" id="aviso" role="status"></div>
<script type="application/json" id="dados">{v(dados, ensure_ascii=False).replace("</", "<\\/")}</script>
<script src="{b}assets/app.js"></script>
</body>
</html>
'''


def gerar(destino=RAIZ, previa=False):
    destino = Path(destino)
    (destino / "en").mkdir(parents=True, exist_ok=True)
    (destino / "index.html").write_text(pagina("pt", previa), encoding="utf-8")
    (destino / "en" / "index.html").write_text(pagina("en", previa), encoding="utf-8")


if __name__ == "__main__":
    gerar()
    print("Gerados: index.html e en/index.html")
