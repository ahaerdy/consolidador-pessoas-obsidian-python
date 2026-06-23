# 👥 Consolidador de Notas de Pessoas do Obsidian

Script Python para varrer uma pasta de notas do Obsidian dedicada a pessoas, extrair os metadados (frontmatter YAML) de cada nota e consolidar tudo em um único arquivo de texto estruturado, ordenado alfabeticamente.

---

## Sumário

- [Contexto e Motivação](#contexto-e-motivação)
- [Como funciona a pasta de Pessoas no Obsidian](#como-funciona-a-pasta-de-pessoas-no-obsidian)
- [Estrutura esperada das notas](#estrutura-esperada-das-notas)
- [Campos suportados no frontmatter](#campos-suportados-no-frontmatter)
- [Instalação](#instalação)
- [Como usar](#como-usar)
- [Explicação detalhada do código](#explicação-detalhada-do-código)
- [Exemplo de saída](#exemplo-de-saída)
- [Diferenças em relação ao consolidador de diário](#diferenças-em-relação-ao-consolidador-de-diário)
- [Limitações e próximos passos](#limitações-e-próximos-passos)

---

## Contexto e Motivação

Uma prática comum em sistemas de gestão de conhecimento pessoal (PKM) no Obsidian é criar uma nota dedicada para cada pessoa relevante — colegas, clientes, mentores, familiares. Essas notas funcionam como um CRM pessoal, registrando contexto, histórico de interações, características e metadados sobre cada pessoa.

Com dezenas ou centenas dessas notas, torna-se difícil ter uma visão agregada de toda a rede de pessoas. Este script resolve isso: varre a pasta inteira, extrai o frontmatter YAML de cada nota e gera um único arquivo consolidado em ordem alfabética — pronto para leitura rápida, pesquisa manual ou análise por IA.

---

## Como funciona a pasta de Pessoas no Obsidian

Diferentemente das Daily Notes (que seguem uma estrutura de data), as notas de pessoas costumam ficar em uma pasta plana:

```
Pessoas/
├── Ana Souza.md
├── Bruno Lima.md
├── Carlos Mendes.md
└── ...
```

Cada arquivo `.md` representa uma pessoa. O nome do arquivo é o identificador principal e será usado como título na saída consolidada.

> O script processa **apenas** arquivos `.md` na raiz da pasta informada. Subpastas são ignoradas.

---

## Estrutura esperada das notas

Cada nota de pessoa deve ter um bloco de frontmatter YAML no início, delimitado por `---`:

```markdown
---
nome_completo: Ana Paula Souza
cargo: Gerente de Produto
empresa: TechCorp
email: ana@techcorp.com
telefone: +55 11 99999-0000
cidade: São Paulo
como_conheceu: Evento DevConf 2025
ultima_interacao: 2026-04-15
tags: [produto, parceira, mentora]
notas_rapidas: Especialista em discovery. Prefere WhatsApp. Tem filha de 3 anos.
---

## Histórico de conversas

- **2026-04-15** — Reunião sobre roadmap Q2...
```

O script extrai apenas o frontmatter — o corpo da nota (histórico, anotações livres) é ignorado.

---

## Campos suportados no frontmatter

O script é **agnóstico aos campos**: ele extrai **todos** os pares `chave: valor` presentes no frontmatter de cada nota, sem lista pré-definida. Isso significa total flexibilidade — cada nota pode ter seus próprios campos.

Exemplos de campos comuns em notas de pessoas:

| Campo | Descrição |
|-------|-----------|
| `nome_completo` | Nome completo da pessoa |
| `cargo` | Cargo ou função atual |
| `empresa` | Empresa ou organização |
| `email` | Endereço de e-mail |
| `telefone` | Telefone de contato |
| `cidade` | Cidade onde mora ou trabalha |
| `como_conheceu` | Contexto do primeiro contato |
| `ultima_interacao` | Data da interação mais recente |
| `tags` | Categorias, grupos ou papéis |
| `notas_rapidas` | Informações rápidas e contextuais |

> Diferente do consolidador de diário (que tem uma lista canônica de campos), aqui cada nota define seus próprios campos. A saída reflete exatamente o que está em cada frontmatter.

---

## Instalação

Nenhuma dependência externa. O script usa apenas a biblioteca padrão do Python 3.

**Requisitos:**
- Python 3.10 ou superior (usa a sintaxe `str | None` para type hints)

**Clone o repositório:**
```bash
git clone https://github.com/seu-usuario/consolidador-pessoas-obsidian-python.git
cd consolidador-pessoas-obsidian-python
```

---

## Como usar

```
python consolida_pessoas.py <pasta_entrada> <arquivo_saida>
```

### Argumentos

| Argumento | Obrigatório | Descrição |
|-----------|-------------|-----------|
| `pasta_entrada` | ✅ | Caminho para a pasta com as notas `.md` das pessoas |
| `arquivo_saida` | ✅ | Caminho completo para o arquivo consolidado a ser gerado |

### Validações automáticas

O script verifica antes de processar:
- Se a `pasta_entrada` existe e é um diretório válido
- Se o **diretório pai** do `arquivo_saida` existe (a pasta de destino deve existir; o script não a cria)

### Exemplos

```bash
# Consolida todas as notas de pessoas do cofre
python consolida_pessoas.py ~/Obsidian/Pessoas ~/Downloads/consolidado_pessoas.txt

# Com caminho absoluto
python consolida_pessoas.py /mnt/cofre/02-Areas/Pessoas /home/usuario/Downloads/pessoas.md

# Saída temporária para teste
python consolida_pessoas.py ~/Obsidian/Pessoas /tmp/pessoas_test.txt
```

### Saída esperada no terminal

```
Encontrados 47 arquivo(s) .md. Processando...

  [OK] Ana Souza.md
  [OK] Bruno Lima.md
  [AVISO] Sem frontmatter: rascunho.md — nota ignorada.
  [OK] Carlos Mendes.md
  ...

✅ Consolidado gerado com sucesso!
   Arquivo: /home/usuario/Downloads/consolidado_pessoas.txt
   Notas processadas: 46
   Notas ignoradas (sem frontmatter): 1
```

---

## Explicação detalhada do código

O script está organizado em quatro funções com responsabilidades bem separadas:

### `extrair_frontmatter(conteudo)`
Usa uma expressão regular pré-compilada com `re.DOTALL` para capturar o bloco entre os dois delimitadores `---` no início do arquivo. Diferencial importante: aplica `.lstrip("\ufeff")` para remover o **BOM (Byte Order Mark)** — um caractere invisível que editores Windows podem inserir no início de arquivos UTF-8 e que quebraria o regex sem esse tratamento.

```python
padrao = re.compile(r"^---\s*\n(.*?)\n---", re.DOTALL)
match = padrao.match(conteudo.lstrip("\ufeff"))
```

Usa `.match()` em vez de `.search()` porque o frontmatter **deve** estar no início do arquivo — isso evita falsos positivos com blocos `---` no meio do conteúdo.

### `nome_da_nota(nome_arquivo)`
Remove a extensão `.md` do nome do arquivo usando `os.path.splitext()`, retornando o título limpo da nota. Ex: `'Ana Souza.md'` → `'Ana Souza'`.

### `validar_argumentos(pasta_entrada, arquivo_saida)`
Centraliza a validação dos caminhos antes de qualquer I/O:
- Verifica se `pasta_entrada` é um diretório existente com `os.path.isdir()`
- Verifica se o **diretório pai** do `arquivo_saida` existe, usando `os.path.dirname(os.path.abspath(...))` para converter caminhos relativos antes da verificação
- Encerra com `sys.exit(1)` e mensagem clara em caso de falha — sem exceções não tratadas

### `main()`
Função de entrada que orquestra todo o fluxo:

1. **argparse** configura os dois argumentos posicionais obrigatórios e gera `--help` automaticamente
2. `os.path.expanduser()` converte `~` para o home do usuário antes da validação
3. A listagem usa `sorted(..., key=lambda x: x.lower())` para ordenação **case-insensitive** — garante que `'ana.md'` venha antes de `'Bruno.md'`
4. Notas sem frontmatter são **ignoradas com aviso**, sem interromper o processamento
5. `'\n'.join(linhas_saida)` é mais eficiente que concatenação em loop para listas grandes

---

## Exemplo de saída

```
Ana Souza
---
nome_completo: Ana Paula Souza
cargo: Gerente de Produto
empresa: TechCorp
email: ana@techcorp.com
como_conheceu: Evento DevConf 2025
ultima_interacao: 2026-04-15
---

Bruno Lima
---
nome_completo: Bruno Lima
cargo: Engenheiro de Software
empresa: StartupX
email: bruno@startupx.io
tags: [tech, parceiro, indicacao]
---

Carlos Mendes
---
nome_completo: Carlos Mendes
cargo: Diretor Comercial
...
---
```

---

## Diferenças em relação ao consolidador de diário

| Característica | [Consolidador de Diário](https://github.com/seu-usuario/consolidador-diario-obsidian-python) | Este script |
|---|---|---|
| Estrutura de entrada | `base_path/YYYY/MM/YYYYMMDD.md` | Pasta plana com um `.md` por pessoa |
| Seleção de arquivos | Por intervalo de datas | Todos os `.md` da pasta |
| Campos da saída | Lista canônica pré-definida | Todos os campos presentes no frontmatter |
| Ordenação | Cronológica | Alfabética (case-insensitive) |
| Argumento de entrada | 3–4 argumentos (path + output + datas) | 2 argumentos (pasta + saída) |
| Campos ausentes | Emitidos como vazios | Simplesmente ausentes na saída |

---

## Limitações e próximos passos

- **Parser YAML simples:** o frontmatter é extraído como bloco de texto — não há parse dos valores individuais. Para filtrar por campo ou exportar para JSON/CSV, seria necessário usar `PyYAML`.
- **Sem recursão em subpastas:** apenas arquivos `.md` na raiz da pasta informada são processados.
- **Encoding fixo em UTF-8:** arquivos em outras codificações precisarão de ajuste.

**Melhorias planejadas:**
- [ ] Exportação para CSV (útil para importar em planilhas ou ferramentas de CRM)
- [ ] Filtro por tag ou campo específico do frontmatter
- [ ] Suporte a subpastas com flag `--recursivo`
- [ ] Parser YAML completo com `PyYAML` para análise dos valores

---

## Licença

MIT — use, modifique e distribua à vontade.