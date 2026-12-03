# Code review do grupo 37

Antes de começar, rode o servidor, abra a coleção do Postman e deixe models.py, serializers.py, views.py e config/urls.py em abas separadas. O grupo escolhe um apresentador e informa o professor antes da apresentação. Todos devem conseguir explicar as decisões.

| Tempo | Mostrar | Explicar ou demonstrar |
|---|---|---|
| 0:00–1:00 | README e árvore de arquivos | “Quando a luz do corredor apaga, o morador registra o problema. O síndico acompanha os chamados e documenta a solução.” Mostre config, ocorrencias e a migration inicial. |
| 1:00–2:00 | Ocorrencia e OcorrenciaSerializer | Mostre por que apartamento aceita 101A, por que andar é numérico e como choices limita o tipo. Localize as duas validações e os campos gerados pelo servidor. |
| 2:00–3:30 | router, ModelViewSet e resumo | Crie uma ocorrência no Postman. Use o ID retornado para detalhar. Mostre como o roteador associa os verbos aos métodos de CRUD e como a função resumo agrupa registros por status. |
| 3:30–5:00 | Listagem e ação resolver | Filtre manutenção e aberta. Envie resolver sem resposta e mostre o 400. Repita com uma providência concreta e leia o novo status. Exclua o registro da demonstração e consulte o mesmo ID para mostrar o 404. |

## Perguntas para os cinco minutos seguintes

1. **Por que PUT pode falhar com um corpo que PATCH aceita?** O DRF faz validação parcial no PATCH. No PUT ele cobra os campos obrigatórios do serializer, mesmo que já existam no banco.
2. **Onde nasce o 404?** A busca de detalhe do ViewSet chama get_object(). Quando o ID não existe, o DRF converte a falha em resposta HTTP 404.
3. **Como impedir duas respostas na mesma ocorrência?** A atualização da ação só encontra linhas cujo status ainda permite encerramento. Uma segunda tentativa não altera linha alguma e retorna 409.
4. **Por que o resumo tem uma rota própria?** Ele agrega toda a coleção. A função com @api_view aceita GET e o Django resolve a rota literal antes das rotas do router.
5. **Por que versionar a migration?** Ela permite recriar o esquema no computador de cada integrante. Cada pessoa gera o banco e seu superusuário localmente.
6. **O que acontece com resolver sem resposta?** O serializer da ação devolve 400 antes de executar a atualização. O teste confere que o chamado continua aberto.
7. **Como conferir se os filtros combinam?** Crie ocorrências de tipos e status diferentes. Um GET com tipo e status retorna somente as linhas que atendem aos dois critérios.

## Organização no GitHub

O líder cria o repositório da equipe e concede acesso aos colegas. Cada integrante clona o repositório, desenvolve e testa a própria contribuição e registra pelo menos três commits reais com mensagens específicas. Revisem os resultados antes do merge. Usem este material para estudar, reproduzir e adaptar o trabalho que cada um consegue explicar.

| Frente sugerida | Três contribuições que a pessoa pode desenvolver e revisar |
|---|---|
| Integração | Configurar o ambiente, integrar rotas, validar uma instalação limpa |
| Modelagem | Modelar os campos, revisar a migration, configurar o admin |
| API | Implementar o CRUD, validar entradas, implementar a resolução |
| Qualidade | Testar o CRUD, cobrir erros, conferir filtros e paginação |
| Documentação | Documentar instalação, preparar coleção, ensaiar e ajustar o roteiro |

O líder confere a participação no histórico e o acesso do professor, escolhe com a turma quem apresenta e envia o link do repositório na plataforma até 04/12/2026. A prévia sobre Morador, Apartamento, Bloco e Sindico se refere à Entrega 2.
