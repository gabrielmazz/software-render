# Arquitetura e matemática

[Guia do editor](guia.md) · [Testes por requisito](requisitos.md) · [Desempenho](desempenho.md)

## Organização

| Caminho a partir da raiz | Responsabilidade |
|---|---|
| `src/renderer/scene.py`, `scenes/` | Modelos imutáveis e validados de cena, objeto, material, luz e câmera. Exemplos em JSON. |
| `src/renderer/mesh.py` | Revolução, leitura OBJ, índices, coordenadas UV por canto e normais. |
| `src/renderer/math3d.py` | Vetores, bases, matrizes e transformações em lote. |
| `src/renderer/pipeline.py` | Preparação por objeto, visibilidade, ordenação global, buffers reutilizáveis, métricas e distribuição por faixa. |
| `src/renderer/shading.py`, `layout.py` | Modelo de reflexão, leitura de imagens e índices dos parâmetros por face. |
| `src/renderer/clipping.py`, `raster.py` | Recorte, DDA, scanlines, interpolação, Z e avaliação por pixel. |
| `src/renderer/studio.py` | Fundo didático opcional sem escrita no Z-buffer. |
| `src/renderer/__main__.py`, `server.py`, `web/` | CLI, transporte HTTP local e editor sem dependências de frontend. |
| `tests/`, `tests/golden/` | Validação matemática, navegador, CLI e imagens de referência. |
| `tools/`, `docs/` | Benchmarks e pacote de entrega, especificação, matriz, medições e imagens. |

O fluxo é editor ou CLI → Scene → Renderer → Frame. A API Python também funciona diretamente.

```python
from renderer import Renderer, demo

motor = Renderer(320, 240, threads=4)
quadro = motor.render(demo("planilha"))
imagem = quadro.rgb.copy()
profundidade = motor.depth.copy()
print(quadro.stats, quadro.trace[0])
```

O quadro referencia o buffer do motor até a chamada seguinte. Copie os arrays se precisar conservá-los. Cada instância deve receber uma cena por vez. O servidor escuta no loopback e serializa os acessos ao motor. O navegador envia JSON e recebe metadados JSON, um mapa de seleção comprimido com zlib e a imagem PNG, nessa ordem. Os dois primeiros blocos têm prefixos de tamanho em bytes (uint32 big-endian). Cada pixel do mapa guarda zero para o fundo ou o índice do objeto visível mais um. O editor desenha o destaque em uma camada separada. Durante um gesto o cliente mantém o pedido em andamento e a última alteração pendente.

## Da geratriz ao mundo

Cada par (r, h) gera, no eixo Y, pontos (r cos θ, h, −r sen θ) com θ = 2πj/N e 0 ≤ j < N. Uma permutação cíclica produz X ou Z. O último setor se liga ao primeiro. Os polos são vértices únicos. Um anel explicitamente repetido ao fechar o perfil compartilha índices e mantém UV distintos. A área orientada no plano raio-altura determina o sentido de um perfil fechado. Em perfis abertos, a ordem preferida é da base para cima.

Cada faixa produz quadriláteros e, nos polos, triângulos. Um triângulo repete o terceiro índice no quarto campo. A normal de cada face é a direção unitária de (B−A) × (C−A). A normal média unitária de um vértice soma as normais unitárias incidentes antes do descarte e normaliza o resultado. Um vetor nulo permanece nulo. O atributo U acompanha a volta completa e V segue o comprimento acumulado da geratriz.

Usamos vetores coluna, sistema destro e coordenadas homogêneas com w = 1 para pontos. A matriz de modelo é M = T Rz Ry Rx S. A escala uniforme positiva vem antes das rotações e da translação. As normais são calculadas sobre posições transformadas no mundo. A malha local nunca recebe os resultados de projeção.

## Visibilidade e luz

A amostra C segue a aba Pintor. Para o triângulo ABC, os pesos a = b = 0,5 em B + a(A−B) + b(C−B) resultam no ponto médio de AC. Para ABCD usa-se a média das amostras de ABC e ACD. Esse ponto é uma convenção da aula e difere do centroide geométrico.

Em perspectiva, uma face é frontal se N · unit(VRP−C) > 0. Na paralela usa-se a direção constante do eixo da câmera voltado ao observador. O wireframe com ocultação ordena as faces frontais de todos os objetos pela distância euclidiana de C a VRP, da maior para a menor. Cada face cobre o interior com o fundo antes de traçar seu perímetro por DDA, com passos no maior deslocamento de tela. A triangulação interna não cria novas linhas. O modo Só arestas dispensa tanto o preenchimento como o descarte.

Para cada canal, sejam L a direção unitária até a lâmpada, S a direção até o observador e d = max(0, N · L). O termo ambiente é Ila Ka. O termo difuso é Il Kd d. Ambos são multiplicados pela cor base normalizada. Com d positivo, acrescenta-se Il Ks max(0, R · S)^n, com R = 2dN − L. As operações de cor são por canal em intensidades da aula, com saturação e arredondamento para RGB8 na saída.

- **Constante** avalia a equação em C e replica a cor por toda a face.
- **Gouraud** avalia a equação nos vértices usando as normais médias e interpola RGB.
- **Phong simplificado** usa L e H = unit(L + S) calculados em C. Interpola a normal média, normaliza por pixel e usa max(0, N · H)^n no termo especular com d positivo. É a bissetriz da última aba, com posição da lâmpada e do observador aproximadas por face.

Uma textura opcional modula o RGB iluminado pelo texel mais próximo. Os UV se repetem módulo 1, com origem inferior esquerda. A comparação acadêmica usa materiais sem textura.

## Câmera, projeção e recorte

A base UVN usa n = unit(VRP − alvo), u = unit(up × n), v = n × u. A matriz V contém u, v, n nas linhas e a translação −R VRP. Pontos à frente têm z negativo no SRC. O algoritmo de Sutherland-Hodgman recorta primeiro em −far ≤ z ≤ −near. Nas arestas que atravessam um plano, a fração de interseção é t = d₀/(d₀ − d₁) com distâncias orientadas. Todos os atributos acompanham essa fração.

A projeção paralela preserva w = 1. A perspectiva atribui w = −z/DP. A matriz composta é Mjp P V M. Dividem-se as duas primeiras componentes por w. A profundidade preserva z de câmera. Para janela [l, r] × [b, t] e viewport [u₀, u₁] × [v₀, v₁], dados x e y já projetados, o resultado é

```text
u = u₀ + (x − l) (u₁ − u₀) / (r − l)
v = v₁ − (y − b) (v₁ − v₀) / (t − b)
```

A origem do quadro fica no alto à esquerda. O recorte 2D segue esquerda, direita, inferior e superior. Faces completamente internas evitam os passes de interseção. Uma face convexa de quatro cantos ganha no máximo seis interseções líquidas. O recorte usa duas áreas temporárias de dez cantos cada.

## Rasterização e profundidade

Triangulamos em leque após recortar. A cada scanline inteira, interpolamos as interseções das arestas não horizontais. Os intervalos de amostragem são semiabertos no fim, do teto do menor valor até antes do teto do maior. Isso atribui a aresta compartilhada a um único triângulo. As amostras ficam em coordenadas inteiras, com a convenção superior/esquerda. O limite direito e o inferior exatos podem ficar sem preenchimento. DDA inclui os extremos.

Para ponto p e triângulo ABC resolvemos p − A = u(B − A) + v(C − A) pelo determinante 2D. As coordenadas baricêntricas são λ = (1−u−v, u, v). Descartamos triângulos de área desprezível. Para atributo a e qᵢ = 1/wᵢ, calculamos

```text
a(p) = Σ λᵢ aᵢ qᵢ / Σ λᵢ qᵢ
```

O recorte 2D já transporta aᵢ qᵢ e qᵢ. Essa fórmula vale também para z. Com a correção desligada qᵢ = 1 e a interpolação é afim em tela, como na planilha. O maior z vence o teste contra um buffer inicialmente em −∞. O primeiro fragmento vence empates exatos. Fragmentos ocultos não passam pelo cálculo de cor por pixel. A imagem de profundidade remapeia somente amostras finitas para cinza entre 35 e 255.

## Limites e próximos experimentos

- O pintor é aproximado em sobreposições cíclicas e faces que se interceptam. Use um dos três modos com Z-buffer para esses casos.
- OBJ aceita posições, UV opcionais, índices negativos e faces triangulares ou quadriláteros convexos. Exporte faces planas com orientação consistente. Normais são recalculadas. Grupos, MTL, normais de arquivo e polígonos maiores não são interpretados. Perfis autointersectantes não são reparados.
- Uma luz ambiente e uma pontual, sem atenuação, transparência ou oclusão da luz. O fundo de estúdio calcula uma grade e manchas de contato analíticas em Y = −1,45. Elas não representam sombras projetadas pela malha e podem se desalinhar ao mover peças. São opcionais.
- A imagem do editor é 960 × 720 redimensionada proporcionalmente. A CLI aceita dimensões de 2 a 4096 por eixo. Para outra proporção, ajuste a janela. Um viewport explícito deve caber no novo quadro.
- A aplicação local foi testada em Linux x86-64 com CPython 3.12 e Chromium sem janela. A primeira execução compila kernels. Não há garantia de tempo real para malhas grandes. O servidor é para uso local.
- Experimentos futuros incluem MSAA, mipmaps, subdivisão de faces para o pintor, reavaliação de L e S por fragmento e distribuição dinâmica das faixas por carga.
