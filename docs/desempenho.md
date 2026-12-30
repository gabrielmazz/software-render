# Desempenho em CPU

[Resultados brutos em JSON Lines](benchmark.jsonl) · [Script](../tools/benchmark.py) · [Arquitetura](pipeline.md)

Em 29/12/2026, Intel Core i5-14600K, Linux x86-64 em WSL2, CPython 3.12.3, NumPy 2.5.5, Numba 0.68.1, llvmlite 0.50.0 e uv 0.13.14. Execute na raiz, com o sistema ocioso sempre que possível.

```sh
uv sync --locked --python 3.12
uv run python -u tools/benchmark.py --frames 40 --legacy
```

Sem o histórico Git, omita `--legacy`. Cada linha de medição vem de um processo novo. O script separa a primeira chamada, aquece mais três vezes e cronometra 40 execuções com perf_counter. A primeira chamada pode carregar kernels já compilados em disco. Em instalação limpa, a compilação inicial pode levar segundos. O pico de memória é o RSS máximo do processo, incluindo imports, runtime e aquecimento, consultado por getrusage. Em Windows nativo o script informa null nesse campo.

## Quadro completo

Cena estática Ateliê de cerâmica, 960 × 720, três peças, 2.696 faces de entrada, 2.594 triângulos após descarte e recorte. A câmera permanece fixa. As malhas e o fundo de estúdio podem usar cache. Cada quadro executa transformações, visibilidade, iluminação, recorte e rasterização. Os tempos excluem leitura de JSON, codificação, transferência e pintura do navegador. FPS é 1.000 dividido pela média em ms. As outras colunas usam mediana e percentil 95.

| Modo | Threads | Mediana (ms) | P95 (ms) | FPS | Pico (MiB) |
|---|---:|---:|---:|---:|---:|
| Wireframe | 1 | 13,71 | 14,36 | 73,58 | 161,9 |
| Wireframe | 4 | 8,83 | 9,19 | 113,20 | 162,0 |
| Constante | 1 | 22,98 | 24,05 | 43,22 | 163,2 |
| Constante | 4 | 15,01 | 15,38 | 66,67 | 163,3 |
| Gouraud | 1 | 23,22 | 24,88 | 42,50 | 163,3 |
| Gouraud | 4 | 15,01 | 15,69 | 66,52 | 163,4 |
| Phong | 1 | 23,73 | 25,87 | 42,08 | 163,4 |
| Phong | 4 | 15,41 | 15,75 | 65,02 | 163,1 |

A mediana em Phong caiu cerca de 35%. O ganho não é linear. As faixas horizontais têm cargas diferentes, há preparação sequencial e o custo de despachar trabalho domina em cenas pequenas. Ao orbitar, o cálculo da grade também muda. Use `--threads 1` como controle. O teste de paridade compara cor e profundidade bit a bit nas sete visualizações a 240 × 180.

## Comparação histórica controlada

O código histórico não tem rasterização equivalente com Z-buffer, Gouraud e Phong. O lançamento depende de Tk, da pasta ausente points_3d e de OpenMesh, sem wheel compatível encontrado para o ambiente. Não atribuímos um FPS completo ao aplicativo antigo.

O script recupera a função de transformação do commit `4c43a3dd` e a chama por face, como fazia draw_mesh. Usa um prisma de 120 fatias, 242 vértices e 480 triângulos, nas duas variantes. Confere os resultados com tolerância absoluta de 10⁻¹². O caminho novo compõe a matriz uma vez e transforma cada vértice uma vez antes de indexar os triângulos.

| Transformação isolada | Mediana (ms) | P95 (ms) | Lotes/s | Pico (MiB) |
|---|---:|---:|---:|---:|
| Original | 4,5493 | 4,9039 | 216,84 | 107,1 |
| Em lote | 0,0220 | 0,0267 | 44.264,14 | 105,9 |

A razão de aproximadamente 207 vezes vale somente para essa operação. A diferença pequena de RSS não demonstra economia de memória generalizável.

## Estratégias e observabilidade

- Arrays NumPy em lote substituem laços de transformação em Python. A seleção SIMD é automática. Neste ambiente, a consulta abaixo indicou X86_V3 para soma e multiplicação float64, sobre a base X86_V2. Isso não implica que todo laço de pixels seja SIMD. O benchmark não separa o efeito de SIMD da redução de operações redundantes.
- O motor conserva RGB8 e profundidade float64, cerca de 7,25 MiB juntos a 960 × 720. Os lotes temporários dependem das faces visíveis. Caches limitados guardam geometria, texturas e a última configuração de fundo.
- Laços Numba sem GIL recebem faixas de linhas exclusivas. A ordem é estável em cada faixa. O descarte ocorre antes da rasterização. Faces internas evitam interseções de recorte e fragmentos ocultos evitam o cálculo de cor.
- **Inspecionar pipeline** mede preparação, geometria, atributos de luz, recorte e rasterização. A última fase inclui ordenação e trabalho por pixel. A soma pode ser inferior ao total por causa dos registros de inspeção e montagem dos lotes.

```sh
uv run python -c 'import numpy as np; print(np.lib.introspect.opt_func_info(func_name="multiply|add", signature="float64"))'
```
