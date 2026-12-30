# Revisão da reconstrução

Comparação com `original-2023` (4c43a3d). A revisão analisou o motor, o editor e os testes antes do empacotamento final. A coluna à direita registra o tratamento de cada achado.

## Standards

Nenhuma infração demonstrável aos padrões documentados fora das verificações automatizadas. Quatro pontos de manutenção foram identificados.

| Achado | Tratamento |
|---|---|
| JSON formatado poderia superar 6 MiB mesmo com a versão compacta aceita | web/app.js usa serialização compacta, mede bytes antes de salvar e bloqueia o salvamento de cenas rejeitadas. |
| Dimensões do quadro repetidas no servidor, na câmera e na exportação | O editor recebe o viewport do motor. A exportação lê o tamanho natural da imagem. |
| Contrato implícito de índices dos parâmetros de face | layout.py fornece os deslocamentos usados em pipeline.py e raster.py. |
| Objetos novos herdavam valores da demonstração do prisma | O servidor fornece os valores padrão de Object. |

## Spec

Os oito itens da p. 4 têm implementação. A revisão levantou quatro ressalvas.

| Achado | Tratamento |
|---|---|
| Itens 1, 5 e 6. O anel final de um perfil fechado fora do eixo gerava duas normais e a inversão do perfil invertia o descarte | A área orienta o contorno e a costura compartilha índices. test_closed_profile_weld_and_orientation cobre os dois sentidos. |
| Item 8. Coordenadas misturadas na aba Gouraud | A [matriz](requisitos.md) documenta D e E em SRU. test_spreadsheet_lighting e test_gouraud_independent_of_viewport cobrem a decisão. |
| OBJ vazio era interpretado como o perfil inicial e uma cena inválida podia ser salva | test_empty_obj_keeps_demo e test_editor verificam as proteções no navegador. |
| Na comparação a barra somava três tempos e o inspetor exibia apenas Phong | O diálogo permite escolher o modo. test_editor verifica Gouraud. A estimativa de FPS exclui PNG, transferência e apresentação. |

O fundo de estúdio é uma extensão visual opcional. Não afeta a validação de profundidade.

**Resumo** — Standards teve quatro observações, com maior risco no salvamento. Spec teve quatro ressalvas, com maior impacto nas normais da costura. As correções e a decisão sobre a planilha estão registradas acima.
