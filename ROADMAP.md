# Roadmap — Profile README (`A-jota07/A-jota07`)

Projeto do repositório especial de perfil do GitHub de **Alexandre Cássio de Souza Junior** (`@A-jota07`).

---

## MVP v1.0 (Entregue localmente)

- [x] Estrutura inicial do repositório `A-jota07/` com `.gitignore`
- [x] Banner SVG próprio em `assets/banner.svg` com estética Dev Terminal / IDE (primitivas SVG puras, compatível com GitHub)
- [x] `README.md` completo em PT-BR contendo:
  - [x] Apresentação pessoal, localização e bloco de perfil `engineer`
  - [x] Interesses em tecnologia (Full-Stack, IA Aplicada, Baixo Nível/Linux, Arquitetura Resiliente)
  - [x] Formação acadêmica (Bacharelado em Ciência da Computação — UNEMAT)
  - [x] Linguagens divididas entre uso principal e sistemas/estudos
  - [x] Stack completa categorizada com badges
  - [x] Tabela com os principais projetos públicos verificados
  - [x] Foco atual de estudos e cards de estatísticas do GitHub

---

## Como Publicar no GitHub

No GitHub, o README de perfil aparece na página inicial da conta quando existe um repositório público com o **mesmo nome do usuário** (`A-jota07/A-jota07`).

Para criar o repositório e publicar a partir desta pasta:

```bash
cd /home/junior/workspace/A-jota07
git add .
git commit -m "feat: estrutura inicial MVP do profile README"
gh repo create A-jota07 --public --source=. --remote=origin --push
```

> Caso prefira criar o repositório pela interface web do GitHub (`github.com/new` com o nome `A-jota07`), basta adicionar o `remote` e fazer `git push -u origin main`.

---

## Próximos Passos (v2.0)

- [ ] **Versão bilíngue (`README.en.md`):** adicionar link no topo do `README.md` para alternar entre Português e Inglês (alinhado com a i18n do portfólio).
- [ ] **Suporte a tema claro/escuro:** usar tags `<picture>` com `prefers-color-scheme` para exibir variações clara e escura do banner e cards.
- [ ] **Stats próprios via GitHub Actions:** gerar um SVG local de métricas/commits via workflow agendado, evitando depender da disponibilidade de instâncias públicas do `github-readme-stats`.
- [ ] **Atualização dinâmica de projetos:** script ou workflow para sincronizar repositórios recentes e estrelas automaticamente.
