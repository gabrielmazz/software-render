# Explorar uma cena

[Instalação e execução](../README.md#executar) · [Pipeline](pipeline.md) · [Matriz](requisitos.md)

O editor sempre começa com uma [cena vazia](img/vazio.png). Clique em **Criar objeto** para desenhar a primeira peça. Os exemplos, incluindo **Ateliê de cerâmica**, continuam disponíveis no menu de cenas.

Clique na parte visível de uma peça para selecioná-la. Nos modos de arame, clique sobre uma aresta. O contorno lilás e a sobreposição roxa indicam a seleção e ficam fora do PNG exportado. Arraste a peça para movê-la em um plano paralelo à tela, mantendo a profundidade do centro em relação à câmera. Para ajustar cada coordenada, use **Objeto**.

Arraste o fundo para orbitar. A roda do mouse ajusta a janela de projeção. Com o foco no quadro, as setas orbitam, + e − controlam o zoom. A seta circular restaura a câmera inicial da cena. A órbita usa Y vertical no mundo.

## Construir um sólido

1. Escolha **Criar objeto** ou **Novo**. O eixo tracejado é o eixo de revolução. A metade direita recebe o raio, e a altura cresce para cima. A linha espelhada antecipa o contorno.
2. Clique para criar pontos e arraste para corrigi-los. **Desfazer** reverte a última operação. Também é possível digitar **Raio** e **Altura** e pressionar **Inserir** a cada ponto.
3. Experimente a sequência (0, −1), (1, −1), (1, 1), (0, 1). Use **Aplicar**, **Eixo** Y e **Fatias** 4. A seção é quadrada. Com 40 fatias, aproxima-se de um círculo.
4. Em **Objeto**, altere a posição X para separar a peça das demais. Defina rotação em graus e escala positiva. Para corrigir a geratriz, volte a **Editar**. Para remover, use **Remover objeto**. Ao remover a última peça, você volta à cena vazia.

O perfil pode ter de 2 a 256 pontos e de 3 a 512 fatias. Raio zero cria um polo. Se quiser uma abertura, termine fora do eixo. Para desenhar um vaso oco, continue da borda para dentro e desça até a base interna. Em contornos fechados, repita o primeiro ponto no final usando os campos numéricos. Evite cruzamentos e pontos consecutivos coincidentes.

## Experimentos sugeridos

| Escolha no seletor | O que fazer | O que observar |
|---|---|---|
| Ateliê de cerâmica | Escolha Wireframe e depois Só arestas | A tigela encobre a malha do vaso apenas no primeiro caso. |
| Prisma · 4 fatias | Alterne Paralela e Perspectiva | Na perspectiva, arestas paralelas podem convergir. |
| Reflexo especular | Use Comparar e aumente Expoente especular | O brilho interno se concentra em Phong. Os outros modos amostram a iluminação na face ou nos vértices. |
| Oclusão e Z-buffer | Selecione Profundidade e orbite | Tons claros indicam pixels mais próximos. A faixa é normalizada por quadro. |
| Textura em perspectiva | Em Câmera, alterne Correção de perspectiva | Examine as fileiras do xadrez junto à borda distante. |
| Pirâmide da planilha | Use Inspecionar pipeline ou renderize a 320 × 240 | Veja as duas faces restantes e o recorte. A vista original da planilha ultrapassa a tela. |

**Render** volta do diagnóstico ao modo anterior. **Normais** codifica X, Y e Z no RGB. **Comparar** produz três quadros com os mesmos parâmetros. **Inspecionar pipeline** mostra os tempos e as matrizes, além da primeira amostra do objeto selecionado que sobreviveu ao recorte. Se estiver comparando, escolha o modo no diálogo. O indicador de FPS estima a capacidade do motor com base no último quadro, somando os três tempos na comparação.

## Alterar câmera, luz e materiais

- Em **Câmera**, ajuste observador, alvo, vertical, distância do plano, near, far, janela e viewport. Use o intervalo horizontal antes do vertical, mínimo antes do máximo. Os limites da viewport são pixels de 0 a 959 e de 0 a 719. A janela usa unidades do mundo. Proporções diferentes distorcem o desenho intencionalmente.
- Em **Luz**, ajuste a fonte pontual e as intensidades RGB entre 0 e 255. **Grade e sombras de apoio** desenha um fundo opcional para cenas no plano Y = −1,45. As sombras são aproximações decorativas. Desative-as para estudar apenas a iluminação local.
- Em **Objeto**, a cor base modula ambiente e difusa. **Coeficientes RGB** expõe Ka, Kd e Ks entre 0 e 1 por canal. O expoente aceita decimais positivos até 4096. **Textura** aceita xadrez ou imagem PNG/JPEG até 2048 × 2048 e cerca de 1,5 MB antes da codificação Base64.

## Arquivos e recuperação

**Salvar** baixa JSON com os objetos, perfis, parâmetros e recursos incorporados. Salve antes de abrir outra cena, trocar de exemplo ou fechar a página. **Abrir** substitui uma cena por JSON válido ou acrescenta um OBJ em coordenadas originais. Um arquivo inválido preserva a cena anterior. O limite do editor é 6 MiB por requisição, até 24 objetos e um orçamento total de 100 mil linhas OBJ ou pontos de perfil multiplicados pelas fatias. **Exportar PNG** baixa o quadro atual ou as três imagens justapostas.

Se o objeto sumir, restaure a câmera e confira a escala e a posição. Confira a ordem dos vértices de um OBJ usando **Só arestas** e desative o descarte em **Câmera** para examinar o verso em modo sólido. Em caso de erro de entrada, o último quadro válido permanece até a correção. Se a página não se conectar, confirme a porta indicada no terminal. Para relatar um problema reproduzível, registre a versão de Python, o comando, o JSON da cena e a mensagem exibida.
