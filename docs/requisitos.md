# Matriz de rastreabilidade

[Enunciado, p. 4](referencias/Trabalho%202%20-%20CG%202023.pdf) · [Planilha](referencias/Planilha.xlsx) · [Diagnóstico e plano](diagnostico.md) · [Guia de experimentos](guia.md)

Validado significa que a implementação foi executada e conferida pelos testes indicados no ambiente descrito no [relatório](desempenho.md). É uma avaliação técnica desta reconstrução. A nota e a arguição cabem ao professor.

| Item | Implementação em src/renderer | Evidência em tests | Estado |
|---|---|---|---|
| 1. Geratriz do usuário e 360° com fatias variáveis | web/profile.js, mesh.revolve, web/app.js | test_editor, test_revolution, test_closed_profile_weld_and_orientation | Validado |
| 1. Wireframe com pintor e visibilidade pela normal | pipeline._prepare, _painter, Renderer._rasterize, raster._line | test_spreadsheet_lighting, test_occlusion[wire], test_wire_culls_backface_even_when_other_modes_are_two_sided, test_parallel_and_visual[wire] | Validado |
| 2. Dois ou mais objetos na mesma janela, escolha de paralela ou perspectiva e sombreamento | Scene.objects, math3d.projection, web/viewport.js | test_editor, test_spreadsheet_projection, test_occlusion | Validado |
| 3. Posição e rotação X/Y/Z e escala uniforme | math3d.model, transform, web/inspector.js | test_transform, test_editor | Validado |
| 4. Constante com Z-buffer | shading.illuminate, pipeline._prepare, raster._triangle | test_spreadsheet_lighting, test_occlusion[flat], test_parallel_and_visual[flat] | Validado |
| 5. Gouraud com Z-buffer | mesh.normals, shading.illuminate, raster._blend | test_gouraud_independent_of_viewport, test_barycentric_and_perspective, test_occlusion[gouraud], test_parallel_and_visual[gouraud] | Validado com correção de espaço descrita abaixo |
| 6. Phong simplificado com Z-buffer | shading.directions, raster._pixel | test_phong_spreadsheet_g1471, test_specular_inside_face, test_occlusion[phong], test_intersecting_faces_change_depth_order | Validado |
| 7. Edição durante a execução | scene.py, web/inspector.js, web/app.js | test_editor, test_material_and_camera_controls, test_material_exponent_and_per_channel_coefficients, test_camera_errors, test_object_errors, test_limits, test_demo_roundtrip | Validado |
| 8. Pipeline da disciplina e algoritmos próprios | math3d, clipping, shading, mesh, pipeline, raster | test_spreadsheet_projection, test_asymmetric_window, test_spreadsheet_clip, test_z_scanline_spreadsheet, test_spreadsheet_lighting, test_phong_spreadsheet_g1471 | Validado contra amostras das abas, com as decisões abaixo |

Os testes estão em [matemática](../tests/test_math.py), [pipeline](../tests/test_pipeline.py), [rasterização](../tests/test_raster.py), [entradas](../tests/test_inputs.py), [editor](../tests/test_editor.py) e [CLI](../tests/test_cli.py). Para listar os casos parametrizados, execute `uv run pytest --collect-only -q`.

## Referências numéricas e divergências

O exemplo **Pirâmide da planilha** traz os cinco vértices, as cinco faces, a câmera, a janela e os coeficientes da aula. A resolução exata do exercício de perspectiva é 320 × 240. O modo afim é definido por `"correct": false`. Os testes usam números independentes transcritos das células e tolerâncias compatíveis com as casas decimais disponíveis.

| Aba | Referência usada |
|---|---|
| Transf. Câmera | D34:D36, translação aproximada (−17,65447, −7,55108, −82,95361) e base ortonormal |
| Vistas | Mjp, linhas 21–24. A inversão vertical também é testada fora da origem. As vistas são obtidas ajustando VRP, alvo e vertical. |
| Axonométrica e Perspectiva | Vértice A em A65:A67 e A81:A83. U = 156,53971 e 151,91423 respectivamente, z = −39,02426 em ambas |
| Pintor | Amostras com a = b = 0,5 e ordem CDE, DAE, BCE, ADCB, ABE. G21 fornece 43,47761 para ABE. B63 transcreve 43,748. Usamos o cálculo de G21. |
| Vis. Normal | Normal de ABE, linhas 25–26. ABE e DAE são frontais. |
| Z-buffer | AR30 e AS30, z de −21,81750 e −21,79211 na scanline 109 da face ABE |
| Recorte 2D | ABE gera cinco cantos após as quatro bordas, também reproduzidos em Somb. Phong Simp. B204:F205 |
| Somb. Constante | F52 resulta em 189,8586 para ABE. DAE recebe apenas 48 de ambiente. |
| Somb. Gouraud | D39:F39, F66 e F93. A e B recebem 48 e 138,94226. D e E recebem 48 no mundo. |
| Somb. Phong Simp. | F38:H38 e G1471/M1471. Para os dois primeiros pixels da linha 0 de ABE o resultado RGB8 é 76 e 77. |

Na aba Gouraud, C60:E60 e C75:E75 subtraem vértices do mundo da fonte. C102:E102, C117:E117 e C129:E129 usam D e E já em tela junto com a fonte e o VRP ainda no mundo. Isso torna a iluminação dependente da resolução. O motor usa posições do mundo em todos os vértices, inclusive E, para o qual F135 da planilha registra 113,72217. A regressão muda o viewport de 320 × 240 para 639 × 479 e confere os mesmos pontos projetados em coordenadas dobradas. A correção é intencional.

O motor mantém o algoritmo de scanlines, calculando os atributos por pesos baricêntricos equivalentes ao incremento linear nas faces triangulares. As bordas usam uma regra semiaberta uniforme. Os sólidos comuns usam correção por 1/w por padrão. A opção de interpolação afim reproduz a convenção didática. Os testes comparam pontos, propriedades e imagens de referência, sem supor igualdade integral com cada célula do XLSX.

## Extensões e critérios externos

| Extensão solicitada | Verificação |
|---|---|
| Editor, inspeção de matrizes e tempos, comparador, salvamento e recuperação | test_editor, test_empty_obj_keeps_demo, test_layout |
| Off-screen, OBJ, UV e texturas | test_offscreen, test_negative_obj_uv_and_texture, test_invalid_obj, test_texture_changes_with_perspective |
| CPU em faixas, vetorização, reutilização e diagnósticos | test_parallel_and_visual em sete modos, [benchmark e despacho SIMD](desempenho.md) |
| Wireframe sem ocultação da Figura 1, normais, profundidade | test_parallel_and_visual para xray, normals e depth |

A p. 5 define pontuação acumulativa de 0 sem o item 8, 10 para 1 e 8, 20 ao somar 2, 30 ao somar 3, 60 ao somar 4 e 7, 80 ao somar 5 e 100 ao somar 6. As condições incluem execução sem erros. O ZIP de fontes é gerado por `make source` em `dist/vertice-fontes.zip`. A identificação original e as instruções estão no README. A entrega por e-mail, a confirmação em 48 h, a opção de trabalho em dupla e o agendamento eram procedimentos acadêmicos de 2024. Nenhuma mensagem foi enviada. Para simular a arguição, execute a aplicação no equipamento de apresentação e explique a partir das cenas por que o pintor falha em interseções, por que o brilho interno muda e onde ocorre a divisão por w.
