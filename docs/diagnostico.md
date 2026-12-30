# Diagnóstico e plano de reconstrução

Base limpa em `4c43a3dd58b7658193e7e30b099a996e1dd10983`, marcada localmente como `original-2023`. Para recuperar inclusive as imagens, bytecode, tema e exemplo antigos em outra pasta, use `git worktree add --detach ../render-original 4c43a3dd`. O lançamento antigo apaga arquivos. Execute apenas numa cópia descartável.

## Leitura inicial

O [enunciado](referencias/Trabalho%202%20-%20CG%202023.pdf) apresenta a revolução completa nas pp. 1–2 (4, 10, 20, 30, 40 e 120 fatias são exemplos), transformações e projeções na p. 2, diferenças de iluminação nas pp. 3–4 e oito itens na p. 4. A p. 5 atribui 70% ao software (item 8 eliminatório) e 30% à arguição. Para atender integralmente são necessários os oito itens. Não há modo de sombreamento opcional. Wireframe sem ocultação é ilustrativo.

| Item | Estado em 4c43a3d | Evidência e consequência |
|---|---|---|
|1. Perfil, fatias, pintor e normal | Parcial | Wireframe/screen.py registra cliques e força fechamento. object_3d.py usa linspace inclusivo, produz N−1 setores, polos e costura duplicados e acrescenta uma base. draw_mesh preenche polígonos na ordem de entrada. |
|2. Cena única e duas projeções | Parcial | Há uma lista e um seletor. Mproj_paralela apaga z. Mjp desloca v incorretamente para janelas assimétricas e projeta_ponto soma 400 novamente. |
|3. Translação e rotação XYZ, escala uniforme | Parcial | transformacoes.py compõe Rz Ry Rx corretamente, mas o desenho aplica a transformação depois de projetar. Falta deslocamento Z. |
|4. Constante + Z | Incorreto | computacao_vertices sobrescreve a geometria. visibilidade compara normal de tela a direção do mundo e o laço seguinte volta à malha sem descarte. sombreamento usa coordenadas projetadas, troca n pela normal e fixa 2,15. ferramentas soma a cor base depois. Não há Z-buffer. |
|5–6. Gouraud e Phong + Z | Ausentes | Não há normais médias, interpolação de atributos ou rasterizador próprio. |
|7. Parâmetros em execução | Parcial | SoftwareRender/screen.py (1.359 linhas) mistura eventos, parâmetros, tabelas, Matplotlib e desenho. Near/far são lidos e ignorados, materiais globais, entradas sem validação e câmera singular possível. |
|8. Algoritmos da planilha | Parcial | A base UVN é aproveitável. Faltam recorte por plano, ordenação, scanlines, teste por pixel e validação numérica. |

`main.py` apaga perfis e pressupõe a pasta ausente points_3d. Não há testes. O script de atualização altera o sistema e omite dependências importadas (SciPy, Matplotlib e Rich). O tema depende de caminhos relativos. Há cópias profundas, trigonometria por face, laços Python por vértice e impressão no caminho crítico. Não existe separação entre execução interativa e medição.

## Decisões e sequência

1. Preservar a referência Git, o PDF e as 11 abas da [planilha](referencias/Planilha.xlsx). Usar os valores salvos como oráculos independentes.
2. Manter Python e NumPy. Substituir OpenMesh (sem wheel CPython 3.12 no índice consultado) por índices e arrays. Trocar as janelas fixas Tk por HTML, CSS e JS locais, com um único framebuffer, sem WebGL. Separar modelo de cena, geometria, transformações e apresentação.
3. Testar SRU, SRC, Mpers e Mjp com as abas de câmera e projeções. Gerar polos únicos e faces sem diagonais visíveis.
4. Calcular normais e iluminação no mundo. Recortar antes da divisão e no viewport. Testar pintor e Z em caminhos distintos.
5. Validar constante, Gouraud e Phong simplificado contra as abas respectivas. Preservar interpolação afim e oferecer perspectiva correta.
6. Integrar perfil, editor, inspeção, comparação e saída PNG. Verificar interação com navegador.
7. Medir fases, regressão visual e entradas inválidas. Otimizar buffers, operações vetoriais e faixas independentes, exigindo paridade de saída.
8. Revisar a matriz, instalação limpa, pacote de fontes, documentação e limites.

A entrega histórica (ZIP de fontes até 29/05/2024, identificação e instruções por e-mail, verificação de recebimento em 48 h) e a apresentação oral antes de 03/06/2024 são procedimentos externos. A dupla e o link auxiliar eram facultativos. Não há envio ou agendamento nesta reconstrução.
