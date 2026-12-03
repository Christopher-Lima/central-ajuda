# Central de ajuda do Catálogo Mobile

Abra `index.html` no navegador ou sirva a pasta como site estático. Cada guia tem um endereço próprio em `paginas/`.

## Editar os guias

A página inicial usa os oito artigos de `destaques` em `config.json`. Cada artigo fornece assunto, resumo, termos de busca e uma miniatura em `assets/imagens/`. Na publicação, encaminhe GET e POST de `api/visitas` ao aplicativo WSGI `visitas:application` e defina `CENTRAL_VISITAS_DB` como o caminho de um arquivo SQLite persistente fora da pasta pública, gravável pelo serviço. A contagem é de aberturas por guia e dia UTC. Os guias com visitas nos últimos 30 dias aparecem primeiro, em ordem decrescente, e os destaques editoriais preenchem as vagas restantes. Quando os oito vêm do ranking, o título muda para **Mais visitados**. A prévia local usa a seleção editorial.

1. Edite o HTML do artigo em `conteudo/`. Use os componentes presentes nos outros artigos para passos, observações, avisos, tabelas e dúvidas expansíveis.
2. Em `config.json`, mantenha o título, resumo, data e seções. Cada identificador do índice deve corresponder a um `id` no artigo.
3. Execute `python gerar.py` para atualizar a página inicial e os artigos em `paginas/`.

## Adicionar áudio e vídeo a um guia

Em `config.json`, acrescente ao artigo os campos que já têm material disponível. Execute `python gerar.py` depois de salvar.

- `audio` recebe a URL do áudio ou o caminho relativo à página do guia. Por exemplo, para um MP3 salvo em `assets/audio/ordem.mp3`, use `"audio": "../assets/audio/ordem.mp3"`.
- `youtube_id` recebe os 11 caracteres do vídeo, que aparecem depois de `v=` no link do YouTube ou depois de `youtu.be/` no link curto. Use um vídeo com incorporação permitida.

O áudio aparece logo abaixo do título. O vídeo ocupa a lateral direita em telas largas e aparece depois da resposta curta em telas menores. Os controles ficam visíveis mesmo antes do cadastro das mídias. Ao cadastrar o vídeo, a capa abre o player do YouTube dentro do guia e o link **Abrir no YouTube** oferece acesso direto.

## Organizar o fluxo

- Abra com a resposta curta. Use o índice **Neste artigo** para navegar entre caminhos e etapas.
- Coloque o aviso antes da ação que pode excluir dados ou gerar alterações indesejadas. Quando o aviso vale para todos os caminhos, coloque-o logo após a resposta.
- Coloque a observação junto da etapa em que ela ajuda a escolher uma opção, entender o resultado ou conferir o que aconteceu.
- Escreva as ações obrigatórias como passos. Mantenha orientações que valem só em alguns cenários na seção correspondente ou nas dúvidas frequentes.

## Alterar o modelo

O cabeçalho e o seletor de tema ficam em `modelo.html`. O gerador monta o índice e os links entre os artigos. A folha `assets/estilos.css` define os dois temas, os componentes e os ajustes para telas pequenas e impressão. O arquivo `assets/central.js` controla o tema e a navegação entre seções. As imagens ficam em `assets/imagens/`.

Edite as fontes e gere novamente os arquivos de saída. O projeto usa a biblioteca padrão do Python.
