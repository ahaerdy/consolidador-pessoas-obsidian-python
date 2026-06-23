#!/usr/bin/env python3
"""
consolida_pessoas.py

Lê todos os arquivos .md de uma pasta de notas do Obsidian (ex: pasta "Pessoas"),
extrai o nome de cada nota e seu frontmatter YAML, e gera um único arquivo
consolidado com todas as entradas em ordem alfabética.

Uso:
    python3 consolida_pessoas.py <pasta_entrada> <arquivo_saida>

Exemplos:
    python3 consolida_pessoas.py ~/Obsidian/Pessoas ~/Downloads/consolidado_pessoas.txt
    python3 consolida_pessoas.py /mnt/cofre/Pessoas /tmp/pessoas.md
"""

import os
import re
import sys
import argparse


# =============================================================================
# EXTRAÇÃO DO FRONTMATTER
# =============================================================================

def extrair_frontmatter(conteudo: str) -> str | None:
    """
    Extrai o bloco frontmatter YAML de um arquivo Markdown.

    O frontmatter é o bloco de metadados delimitado por '---' no início do arquivo:
        ---
        nome: Arthur
        cargo: Engenheiro
        ---
        Conteúdo livre da nota...

    A função reconstrói o bloco incluindo os delimitadores para que a saída
    seja um YAML válido e legível.

    Args:
        conteudo (str): Conteúdo completo do arquivo Markdown como string.

    Returns:
        str | None:
            - str com o bloco frontmatter (incluindo '---') se encontrado
            - None se o arquivo não tiver frontmatter
    """
    # re.compile pré-compila o padrão — boa prática quando a regex é usada em loop
    # re.DOTALL: '.' casa com '\n', permitindo capturar o conteúdo multilinha do frontmatter
    # .match() busca apenas no início da string (diferente de .search() que busca em qualquer posição)
    padrao = re.compile(r"^---\s*\n(.*?)\n---", re.DOTALL)

    # .lstrip("\ufeff") remove o BOM (Byte Order Mark) — um caractere invisível que
    # editores Windows podem inserir no início de arquivos UTF-8.
    # Sem essa remoção, o regex falharia em arquivos com BOM.
    match = padrao.match(conteudo.lstrip("\ufeff"))

    if match:
        # Reconstrói o bloco com os delimitadores para saída legível
        return "---\n" + match.group(1) + "\n---"
    return None


# =============================================================================
# UTILITÁRIOS
# =============================================================================

def nome_da_nota(nome_arquivo: str) -> str:
    """
    Remove a extensão .md do nome do arquivo para obter o título da nota.

    Args:
        nome_arquivo (str): Nome do arquivo com extensão (ex: 'Arthur Silva.md').

    Returns:
        str: Nome sem extensão (ex: 'Arthur Silva').
    """
    # os.path.splitext retorna uma tupla ('nome', '.ext') — pegamos apenas o nome
    return os.path.splitext(nome_arquivo)[0]


# =============================================================================
# VALIDAÇÃO DE ARGUMENTOS
# =============================================================================

def validar_argumentos(pasta_entrada: str, arquivo_saida: str) -> None:
    """
    Valida os caminhos de entrada e saída antes de iniciar o processamento.

    Testa:
        1. Se a pasta de entrada existe e é um diretório acessível.
        2. Se o diretório pai do arquivo de saída existe (não cria automaticamente,
           pois criar pastas inesperadas pode confundir o usuário).

    Args:
        pasta_entrada (str): Caminho para a pasta com os arquivos .md.
        arquivo_saida (str): Caminho completo para o arquivo consolidado de saída.

    Raises:
        SystemExit: Termina o script com código de erro 1 se alguma validação falhar.
    """
    # Verifica se a pasta de entrada existe e é realmente um diretório (não um arquivo)
    if not os.path.isdir(pasta_entrada):
        print(f"[ERRO] Pasta de entrada não encontrada: {pasta_entrada}", file=sys.stderr)
        sys.exit(1)

    # Obtém o diretório pai do arquivo de saída para verificar se ele existe
    # Ex: '/home/arthur/Downloads/saida.txt' → '/home/arthur/Downloads'
    pasta_saida = os.path.dirname(os.path.abspath(arquivo_saida))

    if not os.path.isdir(pasta_saida):
        print(f"[ERRO] Pasta de destino para o arquivo de saída não encontrada: {pasta_saida}", file=sys.stderr)
        print(f"       Crie a pasta manualmente antes de executar o script.", file=sys.stderr)
        sys.exit(1)


# =============================================================================
# PROCESSAMENTO PRINCIPAL
# =============================================================================

def main():
    """
    Função principal: configura a CLI, valida os caminhos, processa os arquivos
    e grava o consolidado final.

    Fluxo:
        1. Parse dos argumentos de linha de comando com argparse
        2. Expansão de '~' e validação dos caminhos
        3. Listagem e ordenação alfabética dos arquivos .md
        4. Para cada arquivo: lê o conteúdo, extrai o frontmatter, acumula na saída
        5. Grava o arquivo consolidado
        6. Exibe resumo no terminal
    """
    # --- Configuração da interface de linha de comando ---
    # argparse gera automaticamente --help e mensagens de erro para argumentos inválidos
    parser = argparse.ArgumentParser(
        description="Consolida frontmatters de notas de pessoas do Obsidian em um único arquivo.",
        formatter_class=argparse.RawDescriptionHelpFormatter,  # Preserva formatação do epilog
        epilog="""
Exemplos:
  %(prog)s ~/Obsidian/Pessoas ~/Downloads/consolidado_pessoas.txt
  %(prog)s /mnt/cofre/02-Areas/Pessoas /tmp/pessoas.md
        """
    )

    # Argumentos posicionais: obrigatórios e sem flag '--'
    parser.add_argument(
        "pasta_entrada",
        help="Caminho para a pasta com os arquivos .md das notas de pessoas"
    )
    parser.add_argument(
        "arquivo_saida",
        help="Caminho completo para o arquivo de saída a ser gerado"
    )

    args = parser.parse_args()

    # os.path.expanduser converte '~' para o diretório home do usuário em qualquer SO
    pasta_entrada = os.path.expanduser(args.pasta_entrada)
    arquivo_saida = os.path.expanduser(args.arquivo_saida)

    # --- Validação dos caminhos antes de qualquer processamento ---
    validar_argumentos(pasta_entrada, arquivo_saida)

    # --- Listagem dos arquivos .md em ordem alfabética ---
    # os.listdir retorna os arquivos sem ordem garantida; sorted() com key=lower
    # garante ordenação case-insensitive (ex: 'ana' vem antes de 'Bruno')
    arquivos = sorted(
        [f for f in os.listdir(pasta_entrada) if f.endswith(".md")],
        key=lambda x: x.lower()
    )

    if not arquivos:
        print("[AVISO] Nenhum arquivo .md encontrado na pasta de entrada.")
        sys.exit(0)  # Encerra sem erro — ausência de arquivos não é uma falha do script

    print(f"Encontrados {len(arquivos)} arquivo(s) .md. Processando...\n")

    linhas_saida = []   # Acumula todas as linhas do arquivo consolidado
    processados = 0     # Contador de notas com frontmatter extraído com sucesso
    ignorados = 0       # Contador de notas sem frontmatter

    for nome_arquivo in arquivos:
        caminho = os.path.join(pasta_entrada, nome_arquivo)
        nota = nome_da_nota(nome_arquivo)  # Título da nota sem a extensão .md

        # Leitura do arquivo com encoding UTF-8 explícito — necessário para nomes e
        # caracteres especiais (acentos, emojis) que são comuns em notas pessoais
        with open(caminho, "r", encoding="utf-8") as f:
            conteudo = f.read()

        frontmatter = extrair_frontmatter(conteudo)

        if frontmatter:
            # Estrutura de saída por nota: nome da pessoa → frontmatter → linha em branco
            linhas_saida.append(nota)
            linhas_saida.append(frontmatter)
            linhas_saida.append("")  # Linha em branco para separar visualmente as entradas
            processados += 1
            print(f"  [OK] {nome_arquivo}")
        else:
            # Notas sem frontmatter são ignoradas com aviso — não interrompem o processo
            ignorados += 1
            print(f"  [AVISO] Sem frontmatter: {nome_arquivo} — nota ignorada.")

    # --- Gravação do arquivo consolidado ---
    # '\n'.join() é mais eficiente que concatenação em loop para listas grandes
    with open(arquivo_saida, "w", encoding="utf-8") as f:
        f.write("\n".join(linhas_saida))

    # --- Resumo final ---
    print(f"\n✅ Consolidado gerado com sucesso!")
    print(f"   Arquivo: {arquivo_saida}")
    print(f"   Notas processadas: {processados}")
    print(f"   Notas ignoradas (sem frontmatter): {ignorados}")


# Guard padrão do Python: garante que main() só seja chamada quando o script
# é executado diretamente — não quando importado como módulo por outro script.
if __name__ == "__main__":
    main()