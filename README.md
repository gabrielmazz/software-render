# Vértice · Software Renderer

De uma linha desenhada em 2D a uma cena iluminada, pixel a pixel na CPU. Vértice é um modelador por revolução e um laboratório de Computação Gráfica em Python. Permite acompanhar um vértice da malha até a tela, editar os parâmetros do experimento e comparar três formas de sombrear a mesma superfície.

![Editor com geratriz, três peças de cerâmica, seleção de sombreamento e controles de material](docs/img/editor.png)

[Guia do editor](docs/guia.md) · [Matemática e arquitetura](docs/pipeline.md) · [Matriz dos requisitos](docs/requisitos.md) · [Benchmarks](docs/desempenho.md) · [Diagnóstico original](docs/diagnostico.md) · [Revisão](docs/revisao.md)

## Executar

Use CPython 3.12 e [uv](https://docs.astral.sh/uv/). Em um terminal na raiz do projeto, execute os comandos abaixo. A primeira instalação precisa de rede. O editor roda localmente.

```sh
uv sync --locked --python 3.12
uv run render
```

Abra [127.0.0.1:8080](http://127.0.0.1:8080). Aguarde a compilação inicial do Numba. O editor sempre abre com a [cena vazia](docs/img/vazio.png). Clique em **Criar objeto**, desenhe o perfil e use **Aplicar**, ou escolha **Ateliê de cerâmica** no menu de cenas. Arraste uma peça para movê-la ou o fundo para orbitar a câmera. Para encerrar, pressione Ctrl+C no terminal. Se a porta estiver ocupada, use `uv run render --port 8090`.

Alternativa em um ambiente virtual com Python 3.12 e pip, sem uv ou Make, para executar a aplicação instalada.

```sh
python -m pip install .
python -m renderer
```

## Renderizar sem navegador

```sh
uv run render --demo atelier --mode phong --output out/atelier.png
uv run render --demo planilha --width 320 --height 240 --output out/aula.png
uv run render --scene cena.json --width 1600 --height 1200 --threads 4 --output out/cena.png
```

O terceiro comando usa uma cena baixada com **Salvar**. Consulte `uv run render --help` para ver todos os modos.

| Wireframe oculto | Constante | Gouraud |
|---|---|---|
| ![Arestas visíveis](docs/img/wire.png) | ![Cor por face](docs/img/flat.png) | ![Cor por vértice](docs/img/gouraud.png) |
| **Phong simplificado** | **Normais** | **Profundidade** |
| ![Normal por pixel](docs/img/phong.png) | ![Normais em RGB](docs/img/normals.png) | ![Valores do Z-buffer](docs/img/depth.png) |

## Como funciona

- Malhas indexadas por revolução de 360° em X, Y ou Z e importação de faces OBJ com UV.
- Câmera UVN, projeções paralela e perspectiva, recorte em seis planos e descarte pela normal.
- Pintor global e linhas DDA no wireframe. Scanlines, coordenadas baricêntricas, Z-buffer e interpolação opcionalmente corrigida por perspectiva nos sólidos.
- NumPy para operações em lote, Numba para compilar os laços escritos no projeto, Pillow para imagens e Pydantic para validação. A interface HTML/CSS/JS recebe o quadro pronto. Nenhuma etapa geométrica ou de iluminação usa WebGL, GPU ou motor 3D externo.

No [ensaio documentado](docs/desempenho.md), Phong a 960 × 720 passou de 23,73 ms com uma thread para 15,41 ms com quatro, com buffers idênticos nos testes. O custo do navegador fica fora dessa medição.

## Verificar e empacotar

```sh
uv run playwright install chromium --only-shell
uv run pytest -q
uv run ruff check src tests tools
uv run ruff format --check src tests tools
uv run python tools/benchmark.py
uv build
uv run python tools/source_zip.py
```

O Chromium é necessário apenas para os testes de interface. No Linux sem bibliotecas de navegador, use `uv run playwright install --with-deps chromium --only-shell` em ambiente com permissão para instalar pacotes do sistema. Para isolar o motor, execute `uv run pytest --ignore=tests/test_editor.py`. Com Make, os atalhos são `make setup`, `make run`, `make check`, `make bench`, `make build` e `make source`.

## Origem

Reconstrução do Trabalho 2 de Computação Gráfica da turma de 2023, Ciência da Computação, UNIOESTE, campus de Cascavel. Trabalho original de [Gabriel Mazzuco](https://github.com/gabrielmazz) e [Rodrigo Rocha](https://github.com/Rodrigo2603), disciplina do professor Adair Santa Catarina. [Enunciado original](docs/referencias/Trabalho%202%20-%20CG%202023.pdf) e [planilha de cálculos](docs/referencias/Planilha.xlsx). Código sob [licença MIT](LICENSE).

O [diagnóstico](docs/diagnostico.md) mostra como recuperar a versão de 2024. Os [limites do motor](docs/pipeline.md#limites-e-próximos-experimentos) incluem a ordenação de superfícies que se cruzam no pintor, a aproximação de Phong e o subconjunto de OBJ aceito.
