# Solicitação de remoção

Abra uma [solicitação de remoção no GitHub](https://github.com/ksocontato-tech/leitor-opds/issues/new?template=remocao.md) e mencione @ksocontato-tech. Informe o título ou ID da obra, o link da entrada e seu vínculo com ela. Compartilhe no chamado apenas informações públicas.

A equipe retira a obra assim que tomar conhecimento do pedido do autor ou representante. O prazo para confirmar o atendimento é de até 2 dias úteis.

1. Marque a linha da obra como `removida` em `catalog/obras.csv` e atualize `atualizado_em`. Preserve o ID para impedir que ele seja reutilizado por engano.
2. Retire do repositório a capa e os arquivos que pertencem exclusivamente à obra. Se o arquivo estiver em hospedagem sob seu controle, retire a cópia de lá também.
3. Execute `python3 scripts/catalog.py`, publique a alteração em `main` e acompanhe o workflow do GitHub Pages.
4. Confira que a entrada e a capa exclusiva sumiram do site. Confirme a remoção no chamado.
