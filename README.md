<p align="center">
  <img src="./docs/img/banner.svg" alt="Banner roxo do portfólio com a assinatura de Gabriel Mazzuco" width="100%">
</p>

![Vértice, Computação Gráfica em Python: modelagem por revolução e renderização de cenas na CPU](docs/img/vertice-hero.svg)

<div align="center">
  <p><sub>SOFTWARE RENDER · COMPUTAÇÃO GRÁFICA</sub></p>
  <h1 align="center"><img src="./docs/img/readme-titles/project.svg" alt="Renderizador por software" width="90%"></h1>
  <p>Modelador por revolução e laboratório de Computação Gráfica em Python.<br>Da geratriz 2D ao pixel, com geometria e iluminação calculadas na CPU.</p>
  <p>
    <a href="https://github.com/gabrielmazz/software-render">GitHub</a> ·
    <a href="docs/guia.md">Guia do editor</a> ·
    <a href="docs/pipeline.md">Arquitetura</a>
  </p>
</div>

<p align="center">
  <img src="./docs/img/readme-divider.svg" alt="" width="100%">
</p>

<p align="center">Este repositório reúne um editor local, um renderizador de CPU e experimentos de Computação Gráfica sobre cada etapa do pipeline.</p>
<p align="center"><sub>EXPLORE O PROJETO</sub></p>
<h2 align="center"><img src="./docs/img/readme-titles/neste-projeto.svg" alt="Neste projeto" width="65%"></h2>

<table align="center" width="100%">
  <tr align="center">
    <td width="33%" align="center" valign="middle">
      <p align="center"><sub>01 · EDITOR</sub><br><strong><a href="#editor">Explorar a cena</a></strong></p>
      <p align="center"><sub>Perfis, objetos, câmera e materiais</sub></p>
    </td>
    <td width="34%" align="center" valign="middle">
      <p align="center"><sub>02 · MODOS</sub><br><strong><a href="#modos">Comparar renderizações</a></strong></p>
      <p align="center"><sub>Wireframe, luz, normais e profundidade</sub></p>
    </td>
    <td width="33%" align="center" valign="middle">
      <p align="center"><sub>03 · EXECUÇÃO</sub><br><strong><a href="#executar">Rodar localmente</a></strong></p>
      <p align="center"><sub>Editor web local e CLI</sub></p>
    </td>
  </tr>
  <tr align="center">
    <td width="33%" align="center" valign="middle">
      <p align="center"><sub>04 · PIPELINE</sub><br><strong><a href="#pipeline">Entender o motor</a></strong></p>
      <p align="center"><sub>Da malha ao Z-buffer</sub></p>
    </td>
    <td width="34%" align="center" valign="middle">
      <p align="center"><sub>05 · DOCUMENTAÇÃO</sub><br><strong><a href="#documentacao">Ler os guias</a></strong></p>
      <p align="center"><sub>Uso, matemática e requisitos</sub></p>
    </td>
    <td width="33%" align="center" valign="middle">
      <p align="center"><sub>06 · DESENVOLVIMENTO</sub><br><strong><a href="#desenvolvimento">Validar e empacotar</a></strong></p>
      <p align="center"><sub>Testes, benchmark e build</sub></p>
    </td>
  </tr>
</table>

<p align="center">
  <img src="./docs/img/readme-divider.svg" alt="" width="100%">
</p>

<a name="editor"></a>
<p align="center"><sub>01 · EDITOR INTERATIVO</sub></p>
<h2 align="center"><img src="./docs/img/readme-titles/editor.svg" alt="Editor" width="65%"></h2>

Desenhe um perfil 2D, gere um sólido por revolução e explore a cena no navegador. O editor também importa modelos OBJ, permite ajustar câmera e materiais e exporta o quadro como PNG.

<p align="center">
  <img src="./docs/img/editor.png" alt="Editor do Vértice com perfil 2D, peças de cerâmica e controles de material" width="100%">
</p>

<a name="recursos"></a>
<p align="center"><sub>02 · RECURSOS</sub></p>
<h2 align="center"><img src="./docs/img/readme-titles/recursos.svg" alt="Recursos" width="65%"></h2>

| Área | O que você pode fazer |
|---|---|
| **Modelagem** | Criar sólidos por revolução em X, Y ou Z; editar perfis e ajustar o número de fatias. |
| **Cena** | Reunir objetos, importar faces OBJ com UV e ajustar posição, rotação, escala e textura. |
| **Câmera** | Orbitar a cena e comparar projeção paralela e perspectiva, recorte e ocultação de superfícies. |
| **Renderização** | Comparar wireframe, cor constante, Gouraud, Phong simplificado, normais e profundidade. |
| **Arquivos** | Salvar e abrir cenas JSON, importar OBJ e exportar imagens PNG. |
| **Linha de comando** | Renderizar cenas de exemplo ou arquivos JSON sem abrir o editor. |

<p align="center"><img src="./docs/img/readme-badges.svg" alt="Python 3.12 a 3.13, renderização na CPU e licença MIT" width="80%"></p>
<p align="center"><img src="./docs/img/readme-stack.svg" alt="Stack: Python, NumPy, Numba, Pillow, Pydantic, HTML, CSS e JavaScript" width="90%"></p>

<a name="modos"></a>
<p align="center">
  <img src="./docs/img/readme-divider.svg" alt="" width="100%">
</p>
<p align="center"><sub>03 · CENAS, LUZ E RASTERIZAÇÃO</sub></p>
<h2 align="center"><img src="./docs/img/readme-titles/modos-de-visualizacao.svg" alt="Modos de visualização" width="75%"></h2>

| **Wireframe** | **Constante** |
|---|---|
| ![Wireframe com ocultação de superfícies](docs/img/wire.png) | ![Sombreamento constante](docs/img/flat.png) |
| **Gouraud** | **Phong simplificado** |
| ![Sombreamento Gouraud](docs/img/gouraud.png) | ![Sombreamento Phong simplificado](docs/img/phong.png) |
| **Normais** | **Profundidade** |
| ![Normais codificadas em RGB](docs/img/normals.png) | ![Valores do Z-buffer](docs/img/depth.png) |

<a name="executar"></a>
<p align="center">
  <img src="./docs/img/readme-divider.svg" alt="" width="100%">
</p>
<p align="center"><sub>RODE O PROJETO NA SUA MÁQUINA</sub></p>
<h2 align="center"><img src="./docs/img/readme-titles/executar-localmente.svg" alt="Executar localmente" width="70%"></h2>

Requisitos: CPython 3.12 e [uv](https://docs.astral.sh/uv/). Na raiz do projeto:

```sh
uv sync --locked --python 3.12
uv run render
```

Abra [127.0.0.1:8080](http://127.0.0.1:8080). A primeira execução compila os kernels do Numba. O editor abre com uma [cena vazia](docs/img/vazio.png); use **Criar objeto** para desenhar um perfil ou escolha uma cena no menu. Arraste uma peça para movê-la e o fundo para orbitar a câmera. Pressione Ctrl+C no terminal para encerrar.

Para iniciar em outra porta:

```sh
uv run render --port 8090
```

Também é possível instalar com Python 3.12 e pip, sem uv:

```sh
python -m pip install .
python -m renderer
```

<p align="center">
  <img src="./docs/img/readme-divider.svg" alt="" width="100%">
</p>
<p align="center"><sub>RENDERIZE SEM ABRIR O NAVEGADOR</sub></p>
<h2 align="center"><img src="./docs/img/readme-titles/linha-de-comando.svg" alt="Renderizar pela linha de comando" width="85%"></h2>

```sh
uv run render --demo atelier --mode phong --output out/atelier.png
uv run render --demo planilha --width 320 --height 240 --output out/aula.png
uv run render --scene cena.json --width 1600 --height 1200 --threads 4 --output out/cena.png
```

O último exemplo usa uma cena JSON salva pelo editor. Rode `uv run render --help` para consultar as opções.

<a name="pipeline"></a>
<p align="center">
  <img src="./docs/img/readme-divider.svg" alt="" width="100%">
</p>
<p align="center"><sub>DA GERATRIZ AO PIXEL</sub></p>
<h2 align="center"><img src="./docs/img/readme-titles/pipeline.svg" alt="Pipeline de renderização" width="75%"></h2>

O fluxo principal é **perfil → malha → câmera → recorte → rasterização → imagem**. A malha é indexada, e o perfil pode ser revolvido em torno de qualquer eixo. A câmera oferece projeções paralela e perspectiva. Na rasterização, o motor aplica linhas DDA, scanlines, coordenadas baricêntricas e Z-buffer.

Os modos constante e Gouraud avaliam a iluminação por face ou vértice. Phong simplificado interpola normais e calcula a contribuição especular por pixel. A comparação acadêmica, matemática e as limitações conhecidas estão descritas na [arquitetura e matemática](docs/pipeline.md).

<a name="documentacao"></a>
<p align="center">
  <img src="./docs/img/readme-divider.svg" alt="" width="100%">
</p>
<p align="center"><sub>GUIAS E REFERÊNCIAS</sub></p>
<h2 align="center"><img src="./docs/img/readme-titles/documentacao.svg" alt="Documentação" width="65%"></h2>

- [Guia do editor](docs/guia.md) — modelagem, câmera, luz, materiais e arquivos.
- [Arquitetura e matemática](docs/pipeline.md) — estruturas, pipeline, fórmulas e limites.
- [Matriz de requisitos](docs/requisitos.md) — relação entre requisitos e testes.
- [Desempenho](docs/desempenho.md) — medições e benchmark reproduzível.
- [Diagnóstico da versão original](docs/diagnostico.md) e [revisão](docs/revisao.md).

<a name="desenvolvimento"></a>
<p align="center">
  <img src="./docs/img/readme-divider.svg" alt="" width="100%">
</p>
<p align="center"><sub>VALIDAÇÃO E EMPACOTAMENTO</sub></p>
<h2 align="center"><img src="./docs/img/readme-titles/desenvolvimento.svg" alt="Desenvolvimento" width="70%"></h2>

```sh
uv run playwright install chromium --only-shell
uv run pytest -q
uv run ruff check src tests tools
uv run ruff format --check src tests tools
uv run python tools/benchmark.py
uv build
uv run python tools/source_zip.py
```

O Chromium é necessário apenas para os testes do editor. Em Linux sem as bibliotecas do navegador, instale-as com `uv run playwright install --with-deps chromium --only-shell`. Para executar apenas os testes do motor, use `uv run pytest --ignore=tests/test_editor.py`. Os atalhos equivalentes do Make são `make setup`, `make run`, `make check`, `make bench`, `make build` e `make source`.

No benchmark documentado, Phong a 960 × 720 passou de 23,73 ms com uma thread para 15,41 ms com quatro, mantendo os mesmos buffers. A medição exclui o navegador.

<a name="origem"></a>
<p align="center">
  <img src="./docs/img/readme-divider.svg" alt="" width="100%">
</p>
<p align="center"><sub>TRABALHO ACADÊMICO · UNIOESTE</sub></p>
<h2 align="center"><img src="./docs/img/readme-titles/origem.svg" alt="Origem do projeto" width="65%"></h2>

Reconstrução do Trabalho 2 de Computação Gráfica da turma de 2023, Ciência da Computação, UNIOESTE, campus de Cascavel. O trabalho original é de [Gabriel Mazzuco](https://github.com/gabrielmazz) e [Rodrigo Rocha](https://github.com/Rodrigo2603), na disciplina do professor Adair Santa Catarina. Consulte o [enunciado](docs/referencias/Trabalho%202%20-%20CG%202023.pdf) e a [planilha de cálculos](docs/referencias/Planilha.xlsx). O código está sob a [licença MIT](LICENSE).

<p align="center">
  <img src="./docs/img/readme-footer.svg" alt="Gabriel Mazzuco · Software Render · Computação Gráfica · Código, clareza, propósito" width="100%">
</p>
