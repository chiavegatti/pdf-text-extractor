"""
Script Completo de Extração e Sanitização de PDFs

Este script realiza duas tarefas principais:
1. Extrai o texto de arquivos PDF e salva o conteúdo em arquivos `.txt` no mesmo diretório do PDF.
2. Sanitiza os arquivos `.txt`, removendo quebras de linha extras, espaços duplicados e caracteres não ASCII, e
   salva os arquivos sanitizados em um diretório 'output', mantendo o nome original.

Além disso, o script gera um arquivo de log que registra tanto o caminho original dos arquivos PDF quanto o caminho dos arquivos `.txt` sanitizados.

Estrutura geral:
1. Seleção de diretório: O script permite ao usuário selecionar um diretório contendo PDFs e arquivos `.txt` para processamento.
2. Extração de PDFs: O script percorre todos os PDFs no diretório selecionado e extrai o texto para arquivos `.txt`.
3. Sanitização de `.txt`: Após a extração, o script sanitiza os arquivos `.txt` e os salva no diretório `output`.
4. Logging: O progresso é registrado no arquivo 'processamento_completo.log', incluindo os caminhos de origem e destino dos arquivos processados.

Funções principais:
- `ja_processado`: Verifica se um arquivo já foi processado, evitando duplicidade.
- `registrar_log`: Registra no log os arquivos originais e seus correspondentes arquivos processados.
- `extract_text_from_pdf`: Extrai texto de um arquivo PDF e retorna o conteúdo.
- `sanitize_text`: Aplica regras de sanitização no texto (remoção de quebras de linha extras, espaços duplicados e caracteres não ASCII).
- `process_pdfs_in_directory`: Percorre os diretórios em busca de arquivos PDF, extrai o texto e gera arquivos `.txt`.
- `sanitize_txt_files`: Sanitiza os arquivos `.txt` e os salva no diretório 'output'.
- `listar_diretorios` e `selecionar_diretorio`: Listam e permitem ao usuário selecionar um diretório para processamento.

Requisitos:
- PyPDF2: Para extrair texto dos arquivos PDF.
- Módulos internos: os, re, glob, logging.

Uso:
1. Execute o script.
2. Escolha o diretório que contém os PDFs e arquivos `.txt`.
3. O script extrairá o texto dos PDFs e depois sanitizará os arquivos `.txt`.
"""

import os
import re
import glob
import logging
import PyPDF2

# Configuração do log
log_file = 'processamento_completo.log'
logging.basicConfig(filename=log_file, level=logging.INFO, format='%(asctime)s - %(message)s')

# Função para verificar se o arquivo PDF já foi processado
def ja_processado(txt_file):
    with open(log_file, 'r') as log:
        return txt_file in log.read()

# Função para registrar no log a origem e o destino dos arquivos processados
def registrar_log(arquivo_origem, arquivo_destino):
    logging.info(f"Arquivo original: '{arquivo_origem}' -> Processado e salvo em: '{arquivo_destino}'")

# Função para extrair texto de um arquivo PDF
def extract_text_from_pdf(pdf_path):
    try:
        with open(pdf_path, 'rb') as file:
            reader = PyPDF2.PdfReader(file)
            text = ''
            for page in reader.pages:
                text += page.extract_text()
        return text
    except Exception as e:
        logging.error(f"Erro ao processar o arquivo '{pdf_path}': {e}")
        return None

# Função para sanitizar o texto extraído
def sanitize_text(text):
    # Remover quebras de linha extras
    text = re.sub(r'\n+', '\n', text)
    
    # Remover espaços duplicados
    text = re.sub(r'\s+', ' ', text)
    
    # Remover caracteres não ASCII
    text = re.sub(r'[^\x00-\x7F]+', '', text)
    
    return text

# Função para processar PDFs e gerar arquivos .txt
def process_pdfs_in_directory(directory):
    pdf_files = glob.glob(os.path.join(directory, '**/*.pdf'), recursive=True)
    
    for pdf_file in pdf_files:
        # Extrair o nome do arquivo sem a extensão
        base_name = os.path.splitext(os.path.basename(pdf_file))[0]
        
        # Extrair o texto do PDF
        text = extract_text_from_pdf(pdf_file)
        
        if text:
            # Criar o caminho do arquivo .txt com o mesmo nome do PDF
            txt_file_path = os.path.join(os.path.dirname(pdf_file), f"{base_name}.txt")
            
            # Escrever o texto extraído no arquivo .txt
            with open(txt_file_path, 'w', encoding='utf-8') as txt_file:
                txt_file.write(text)
            
            print(f"Arquivo '{txt_file_path}' gerado com sucesso!")
            # Registrar no log
            registrar_log(pdf_file, txt_file_path)
        else:
            print(f"Erro ao processar o arquivo PDF: {pdf_file}")

# Função para sanitizar todos os arquivos .txt gerados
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

            # Registrar no log que o arquivo foi processado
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
    
    print("Selecione um diretório para processar:")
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
    # Passo 1: Extrair textos dos PDFs e gerar arquivos .txt
    process_pdfs_in_directory(input_directory)
    
    # Passo 2: Sanitizar todos os arquivos .txt gerados
    sanitize_txt_files(input_directory)
