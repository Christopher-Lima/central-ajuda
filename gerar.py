"""Gera a central estática a partir dos artigos e de um único modelo."""
import json
import re
from html import escape
from pathlib import Path
from string import Template

ROOT = Path(__file__).resolve().parent


def link(href, label, css=None):
    attribute = f' class="{css}"' if css else ""
    return f'<a{attribute} href="{escape(href)}">{escape(label)}</a>'


def article_audio(article):
    audio = article.get("audio")
    source = f' src="{escape(audio)}"' if audio else ""
    label = "Ouvir a explicação" if audio else "Áudio indisponível"
    return f'''<div class="audio-guia"><span id="titulo-audio">{label}</span>
      <audio controls preload="metadata" aria-labelledby="titulo-audio"{source}></audio></div>'''


def article_video(article):
    if video := article.get("youtube_id"):
        if not re.fullmatch(r"[A-Za-z0-9_-]{11}", video):
            raise ValueError(f'ID do YouTube inválido em {article["slug"]}')
        url = f"https://www.youtube.com/watch?v={video}"
        player = f'''
      <a class="capa-video" href="{url}" data-video="{video}" data-titulo="{escape(article['titulo'])}">
        <img src="https://i.ytimg.com/vi/{video}/hqdefault.jpg" alt="" loading="lazy">
        <span>▶ Assistir ao passo a passo</span>
      </a>
      <a href="{url}" target="_blank" rel="noopener">Abrir no YouTube</a>
    '''
    else:
        player = '<video controls playsinline preload="none" aria-label="Vídeo ainda indisponível"></video>'
    return f'<aside class="video-guia" aria-label="Vídeo do guia"><p class="index-title">Vídeo do guia</p>{player}</aside>'


def article_body(article, articles):
    sections = "\n".join(link(f"#{key}", label) for key, label in article["secoes"])
    related = "\n".join(
        f'<li>{link(other["slug"] + ".html", other["titulo"])}</li>'
        for other in articles if other != article
    )
    source = ROOT / "conteudo"
    content = (source / (article["slug"] + ".html")).read_text(encoding="utf-8-sig")
    title, rest = content.split("</h1>", 1)
    content = f"{title}</h1>\n{article_audio(article)}{rest}"
    header, remainder = content.split("</header>", 1)
    introduction = ""
    if shared := article.get("introducao_compartilhada"):
        introduction = (source / "compartilhado" / shared).read_text(encoding="utf-8")
    content = f"{header}</header>\n{article_video(article)}\n{introduction}{remainder}"
    return f'''<div class="layout">
  <nav class="side" aria-label="Neste artigo">
    <p class="index-title">Neste artigo</p>
    <details class="article-index" open><summary>Neste artigo</summary>
      <div class="index-links">{sections}</div>
    </details>
  </nav>
  <main data-guia="{escape(article["slug"])}">{content}
    <nav class="related" aria-label="Outros artigos"><h2>Outros artigos</h2><ul>{related}</ul></nav>
    <footer>Atualizado em {escape(article["atualizado"])}</footer>
  </main>
</div>'''


def home_body(articles, featured):
    groups = {}
    highlights = {}
    for article in articles:
        topic = article["assunto"]
        keywords = " ".join([topic, article.get("busca", ""), *[label for _, label in article["secoes"]]])
        slug = escape(article["slug"])
        title = escape(article["titulo"])
        href = f"paginas/{slug}.html"
        thumb = escape(article.get("miniatura", ""))
        image = f'<img src="assets/imagens/{thumb}" alt="">' if thumb else escape(topic)
        highlights[slug] = f'<a class="feature" href="{href}"><span class="thumb">{image}</span><strong>{title}</strong></a>'
        card = f'''<a href="{href}" data-slug="{slug}" data-miniatura="{thumb}" data-assunto="{escape(topic)}"
          data-resumo="{escape(article["resumo"])}" data-busca="{escape(keywords)}">{title}</a>'''
        groups.setdefault(topic, []).append(card)
    topics = "\n".join(
        f'<section class="home-topic"><h3>{escape(topic)}</h3>{"".join(cards)}</section>'
        for topic, cards in groups.items()
    )
    return f'''<main class="home">
  <header class="home-intro">
    <h1>O que você precisa fazer no catálogo?</h1>
    <form class="help-search" role="search" hidden>
      <label for="busca-guias">Buscar na central de ajuda</label>
      <input type="search" id="busca-guias" placeholder="Ex.: apagar um produto ou trocar uma foto">
    </form>
  </header>
  <p class="search-status" role="status"></p>
  <div class="results"></div>
  <button class="search-empty" hidden>Explorar por assunto</button>
  <div class="browse">
    <section><h2 id="feature-title">Guias em destaque</h2><div class="features">{"".join(highlights[s] for s in featured)}</div></section>
    <section><h2 id="topic-title" tabindex="-1">Explorar por assunto</h2><div class="topics">{topics}</div></section>
  </div>
</main>'''


def main():
    config = json.loads((ROOT / "config.json").read_text(encoding="utf-8-sig"))
    template = Template((ROOT / "modelo.html").read_text(encoding="utf-8"))
    articles = config["artigos"]
    pages = ROOT / "paginas"
    pages.mkdir(exist_ok=True)
    def write_page(path, title, description, body, prefix):
        page = template.substitute(
            idioma=escape(config["idioma"]), nome=escape(config["nome"]),
            central=escape(config["subtitulo"]), titulo=escape(title),
            descricao=escape(description), prefix=prefix, body=body,
        )
        path.write_text(page, encoding="utf-8")

    for article in articles:
        write_page(pages / (article["slug"] + ".html"), article["titulo"], article["resumo"],
                   article_body(article, articles), "../")
    write_page(ROOT / "index.html", config["subtitulo"], "Guias para cuidar do seu catálogo",
               home_body(articles, config["destaques"]), "")
    print(f'{len(articles)} guias gerados.')


if __name__ == "__main__":
    main()
