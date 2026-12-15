# Leitor OPDS

Estrutura Android em Kotlin. `app` contém a tela inicial e consulta a última release estável do GitHub na abertura. `core` compara a versão instalada com a tag publicada. `reader`, `opds` e `sources` são módulos Gradle preparados para o leitor, consumo de feeds e integração de plugins.

## Build e publicação

Use JDK 17 e SDK Android 35. Execute `./gradlew test ktlintCheck detekt lintDebug assembleDebug`. O GitHub Actions executa esses checks em pushes e pull requests e disponibiliza o APK de depuração assinado como artefato.

Para distribuir, configure o ambiente `release` nas configurações do repositório com os segredos `APK_KEYSTORE_BASE64`, `APK_STORE_PASSWORD`, `APK_KEY_ALIAS` e `APK_KEY_PASSWORD`. O segredo `APK_KEYSTORE_BASE64` recebe o conteúdo do arquivo de chave em Base64. Use a mesma chave de distribuição nas releases futuras para permitir a atualização sobre a instalação anterior. A cada versão, incremente `versionCode` e atualize `versionName` em `app/build.gradle.kts`. Uma tag estável correspondente, como `v1.0.0`, inicia o workflow que verifica a assinatura, disponibiliza o APK de distribuição como artefato e o anexa à release.

Depois que a CI passar em `main` e os segredos estiverem configurados, envie a primeira tag. Se houver um rascunho no GitHub, o workflow o publica depois de anexar o APK com assinatura verificada.

```sh
git tag v1.0.0
git push origin v1.0.0
```

## Catálogo

Exporte a planilha em CSV UTF-8 com as colunas de `catalog/obras.csv`. Use datas AAAA-MM-DD. Registre somente obras e capas com autorização para a distribuição pretendida e guarde a comprovação em acesso restrito. Informe o perfil público do autor, a licença e seu link, a data da autorização, a URL HTTPS do arquivo EPUB ou PDF e a capa local em `catalog/covers/`.

Execute `python3 scripts/catalog.py` para atualizar `catalog/index.xml`. No GitHub, selecione **Settings → Pages → Source → GitHub Actions**. A implantação publica `/catalog/index.xml` e as capas das entradas ativas. O endereço previsto é `https://ksocontato-tech.github.io/leitor-opds/catalog/index.xml`.

Para solicitar retirada, consulte [TAKEDOWN.md](TAKEDOWN.md). Os plugins são mantidos no repositório separado `ksocontato-tech/leitor-opds-fontes`.

## Licença

O código do projeto é distribuído sob Apache-2.0. A licença de cada obra consta na entrada correspondente do catálogo.
