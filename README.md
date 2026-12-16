# victorcoelhoab.github.io

Site pessoal de Victor Alberto Bueno Coelho, em português (`/`) e inglês (`/en/`).

## Como atualizar

1. Edite os textos em `conteudo.json`. Cada campo tem uma versão `pt` e uma `en`.
2. Rode `python3 build.py`. Não é preciso instalar nada além do Python 3.
3. Envie as mudanças para o `main`. O GitHub Pages publica em poucos minutos.

Para ver antes de publicar, rode `python3 -m http.server` nesta pasta e abra `http://localhost:8000`.

Não edite `index.html` nem `en/index.html` à mão: o `build.py` os reescreve.

## Arquivos

| Arquivo | Função |
| --- | --- |
| `conteudo.json` | Bio, vínculos, pesquisa, publicações, artigos na imprensa e trajetória |
| `build.py` | Gera as duas páginas, as referências (ABNT e APA) e o BibTeX. Os rótulos da interface ficam aqui, em `UI` |
| `assets/style.css` | Cores, tipografia e layout |
| `assets/app.js` | Interações |
| `images/profile.jpg` | Foto |
| `cv/resume.pdf` | Currículo em PDF. Para atualizar, rode `python3 cv/gerar_cv.py` (precisa do Google Chrome) ou substitua o arquivo mantendo o nome |
| `cv/gerar_cv.py` | Texto e layout do currículo. Publicações e imprensa vêm de `conteudo.json` |

A fonte Schibsted Grotesk é distribuída sob a SIL Open Font License (`assets/fonts/OFL.txt`).
