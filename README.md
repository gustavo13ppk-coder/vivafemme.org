# Site institucional — LBF Cosméticos

Landing page institucional (HTML, CSS e JavaScript puro) focada em levar visitantes do Perfil da Empresa no Google para o WhatsApp.
Domínio: **https://www.borgescosmeticos.com.br**

## Estrutura

```
/
├── index.html
├── assets/
│   ├── css/style.css
│   ├── js/main.js            ← número do WhatsApp fica aqui
│   └── images/               ← imagens locais (WebP/JPG)
├── favicon.ico  favicon.svg  apple-touch-icon.png
├── robots.txt
├── sitemap.xml
├── CNAME                     ← www.borgescosmeticos.com.br
├── .nojekyll
├── README.md
└── tools/gerar_imagens.py    ← (opcional) script que gerou as ilustrações
```

## 1. ⚠️ Configurar o WhatsApp (pendência obrigatória)

Abra `assets/js/main.js` e altere **uma única linha**:

```js
const WHATSAPP_NUMBER = "INSERIR_NUMERO_AQUI";
```

Informe DDD + número, só dígitos. Exemplo: `"11912345678"` (o `55` é adicionado automaticamente).
Todos os botões (cabeçalho, banner, cartões, chamada final, rodapé e botão flutuante) usam essa variável, com as mensagens:

- Principal: "Olá! Conheci a LBF Cosméticos pelo Google e gostaria de obter informações."
- Produtos: "Olá! Gostaria de conhecer os produtos da LBF Cosméticos."
- Atendimento: "Olá! Gostaria de falar com a equipe da LBF."

Enquanto o número não for informado, os botões abrem o WhatsApp com a mensagem pronta, mas sem destinatário.

## 2. Publicar no GitHub Pages

1. Crie um repositório no GitHub (ex.: `lbf-cosmeticos`).
2. Envie **o conteúdo desta pasta** para a raiz do repositório:
   ```bash
   git init
   git add .
   git commit -m "Site institucional LBF Cosméticos"
   git branch -M main
   git remote add origin https://github.com/SEU_USUARIO/lbf-cosmeticos.git
   git push -u origin main
   ```
3. No GitHub: **Settings → Pages → Build and deployment → Source: Deploy from a branch → Branch: `main` / `(root)`** → Save.
4. Em **Settings → Pages → Custom domain**, confirme `www.borgescosmeticos.com.br` (o arquivo `CNAME` já faz isso) e, quando liberado, marque **Enforce HTTPS**.

> Os caminhos do site são absolutos (`/assets/...`) e funcionam porque o site é servido na raiz do domínio personalizado. Sem o domínio, o endereço `usuario.github.io/repositorio/` não carregaria CSS e imagens — use sempre o domínio configurado.

## 3. Configurar o DNS (no Registro.br ou no provedor do domínio)

| Tipo | Nome | Valor |
|------|------|-------|
| CNAME | `www` | `SEU_USUARIO.github.io` |
| A | `@` | `185.199.108.153` |
| A | `@` | `185.199.109.153` |
| A | `@` | `185.199.110.153` |
| A | `@` | `185.199.111.153` |

Os registros A do domínio raiz fazem `borgescosmeticos.com.br` redirecionar automaticamente para `www`. Confira os IPs atuais na [documentação oficial do GitHub Pages](https://docs.github.com/pages/configuring-a-custom-domain-for-your-github-pages-site/managing-a-custom-domain-for-your-github-pages-site). A propagação pode levar de minutos a 24 h; o HTTPS é liberado depois disso.

## 4. Google

- **Perfil da Empresa:** use `https://www.borgescosmeticos.com.br/` como site.
- **Search Console:** adicione a propriedade, copie a meta tag de verificação e cole no `<head>` do `index.html` (há um comentário indicando o local). Envie `https://www.borgescosmeticos.com.br/sitemap.xml`.
- **Google Analytics:** cole o código gtag fornecido no `<head>` (local indicado no comentário). Nenhum identificador fictício foi inserido.

## 5. Imagens

As imagens em `assets/images/` são **ilustrações originais, sem marcas e sem texto**, geradas por código (não são fotografias). Para usar fotografias publicitárias geradas por IA, basta substituir os arquivos mantendo os mesmos nomes e proporções:

| Arquivo | Uso | Proporção |
|---|---|---|
| `hero-cosmeticos.webp` | Banner principal | 1:1 (exibido em 5:4) |
| `sobre-lbf.webp` | Seção "Conheça a LBF" | 4:3 |
| `card-*.webp` (4) | Vitrine de produtos | 4:5 |
| `chamada-whatsapp.webp` | Fundo da chamada final | 7:4 |
| `og-lbf-cosmeticos.jpg` | Compartilhamento (Open Graph) | 1200×630 |

## Dados da empresa utilizados

LBF COSMÉTICOS LTDA · Nome fantasia: LBF · CNPJ 60.360.557/0001-65 · Rua José Bonifácio, 209, Conjunto 987, Sé, São Paulo/SP, CEP 01003-902.
Não foram inseridos telefone, e-mail, horário, redes sociais, avaliações ou certificações.
