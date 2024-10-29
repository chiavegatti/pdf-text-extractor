"""
Script de Sanitização de Arquivos `.txt`

Este script percorre diretórios e subdiretórios em busca de arquivos `.txt`, sanitiza o conteúdo desses arquivos removendo quebras de linha extras, espaços duplicados e caracteres não ASCII. Em seguida, salva os arquivos sanitizados em um diretório `output`, mantendo o nome original dos arquivos.

Estrutura geral:
1. Seleção de diretório: O script permite ao usuário selecionar o diretório que contém os arquivos `.txt` a serem sanitizados.
2. Sanitização de `.txt`: O script sanitiza os arquivos `.txt` encontrados e os salva no diretório 'output', mantendo o nome original.

Funções principais:
- `ja_processado`: Verifica se um arquivo `.txt` já foi sanitizado, para evitar duplicidade.
- `registrar_log`: Registra no log os arquivos `.txt` processados e seus correspondentes arquivos sanitizados.
- `sanitize_text`: Aplica regras de sanitização no texto (remoção de quebras de linha extras, espaços duplicados e caracteres não ASCII).
- `sanitize_txt_files`: Percorre os diretórios em busca de arquivos `.txt`, aplica a sanitização e salva os arquivos no diretório `output`.
- `listar_diretorios` e `selecionar_diretorio`: Listam e permitem ao usuário selecionar um diretório para processamento.

Logging:
O progresso do script é registrado no arquivo 'sanitizacao_txts.log', que armazena o caminho original dos arquivos `.txt` e o caminho dos arquivos sanitizados.

Requisitos:
- Módulos internos: os, re, glob, logging.

Uso:
1. Execute o script.
2. Escolha o diretório que contém os arquivos `.txt`.
3. O script sanitizará os arquivos e os salvará no diretório `output`.
"""

import os
import re
import glob
import logging

# Configuração do log
log_file = 'sanitizacao_txts.log'
logging.basicConfig(filename=log_file, level=logging.INFO, format='%(asctime)s - %(message)s')

# Função para verificar arquivos processados
def ja_processado(txt_file):
    with open(log_file, 'r') as log:
        return txt_file in log.read()

# Função para registrar no log
def registrar_log(txt_file, output_file_path):
    logging.info(f"Arquivo original: '{txt_file}' -> Sanitizado e salvo em: '{output_file_path}'")

# Função para sanitizar o texto
def sanitize_text(text):
    # Remover quebras de linha extras
    text = re.sub(r'\n+', '\n', text)
    
    # Remover espaços duplicados
    text = re.sub(r'\s+', ' ', text)
    
    # Remover caracteres não ASCII
    text = re.sub(r'[^\x00-\x7F]+', '', text)
    
    return text

# Função para processar e sanitizar todos os arquivos .txt gerados
def sanitize_txt_files(directory):
    # Criar o diretório 'output' se não existir
    output_directory = os.path.join(os.getcwd(), 'output')
    if not os.path.exists(output_directory):
        os.makedirs(output_directory)

    # Procurar por arquivos .txt em todos os diretórios e subdiretórios
    txt_files = glob.glob(os.path.join(directory, '**/*.txt'), recursive=True)
    ignorados = []  # Lista de arquivos ignorados

    for txt_file in txt_files:
        # Verificar se o arquivo já foi processado
        if ja_processado(txt_file):
            ignorados.append(txt_file)
            continue
        
        try:
            with open(txt_file, 'r', encoding='utf-8') as file:
                content = file.read()

            # Sanitizar o conteúdo
            sanitized_content = sanitize_text(content)

            # Criar o caminho para o novo arquivo dentro do diretório 'output'
            output_file_path = os.path.join(output_directory, os.path.basename(txt_file))

            # Salvar o conteúdo sanitizado no novo arquivo no diretório 'output'
            with open(output_file_path, 'w', encoding='utf-8') as file:
                file.write(sanitized_content)

            # Registrar no log que o arquivo foi processado e salvar o caminho original e o de saída
            registrar_log(txt_file, output_file_path)
            print(f"Arquivo '{output_file_path}' sanitizado com sucesso!")
        
        except Exception as e:
            logging.error(f"Erro ao processar o arquivo '{txt_file}': {e}")
            print(f"Erro ao processar '{txt_file}'. Veja o log para mais detalhes.")

    # Mostrar arquivos ignorados
    if ignorados:
        print("\nArquivos ignorados (já processados):")
        for arquivo in ignorados:
            print(arquivo)

# Função para exibir diretórios disponíveis
def listar_diretorios(raiz):
    diretorios = [d for d in os.listdir(raiz) if os.path.isdir(os.path.join(raiz, d))]
    return diretorios

# Função para exibir o prompt e permitir ao usuário escolher um diretório
def selecionar_diretorio(raiz):
    diretorios = listar_diretorios(raiz)
    
    if not diretorios:
        print("Nenhum diretório disponível.")
        return None
    
    print("Selecione um diretório para processar os arquivos .txt:")
    for idx, dir_name in enumerate(diretorios):
        print(f"{idx + 1}. {dir_name}")
    
    escolha = int(input("Digite o número do diretório: "))
    
    if 1 <= escolha <= len(diretorios):
        return os.path.join(raiz, diretorios[escolha - 1])
    else:
        print("Opção inválida.")
        return None

# Caminho da raiz onde o script está
raiz = os.getcwd()

# Permitir que o usuário escolha o diretório
input_directory = selecionar_diretorio(raiz)

if input_directory:
    # Sanitizar todos os arquivos .txt no diretório selecionado
    sanitize_txt_files(input_directory)
