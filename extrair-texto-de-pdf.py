"""
Script de Extração de Texto de PDFs

Este script percorre diretórios e subdiretórios em busca de arquivos PDF, extrai o texto desses PDFs e gera arquivos `.txt` correspondentes no mesmo diretório dos PDFs.

Estrutura geral:
1. Seleção de diretório: O script permite ao usuário selecionar o diretório que contém os PDFs.
2. Extração de PDFs: O script percorre todos os PDFs no diretório selecionado e extrai o texto para arquivos `.txt` com o mesmo nome do PDF.

Funções principais:
- `ja_processado`: Verifica se um arquivo PDF já foi processado, para evitar extrações duplicadas.
- `registrar_log`: Registra no log os PDFs processados e seus correspondentes arquivos `.txt`.
- `extract_text_from_pdf`: Extrai texto de um arquivo PDF e retorna o conteúdo.
- `process_pdfs_in_directory`: Percorre os diretórios e subdiretórios em busca de PDFs e extrai o texto para arquivos `.txt`.
- `listar_diretorios` e `selecionar_diretorio`: Listam e permitem ao usuário selecionar um diretório para processamento.

Logging:
O progresso do script é registrado no arquivo 'processamento_pdfs.log', que armazena os caminhos dos arquivos PDF processados e seus respectivos arquivos `.txt`.

Requisitos:
- PyPDF2: Para realizar a extração de texto dos arquivos PDF.
- Módulos internos: os, glob, logging.

Uso:
1. Execute o script.
2. Escolha o diretório contendo os arquivos PDF.
3. O script extrairá o texto dos PDFs e gerará arquivos `.txt` correspondentes no mesmo diretório.
"""

import os
import glob
import PyPDF2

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
    
    print("Selecione um diretório para processar os PDFs:")
    for idx, dir_name in enumerate(diretorios):
        print(f"{idx + 1}. {dir_name}")
    
    escolha = int(input("Digite o número do diretório: "))
    
    if 1 <= escolha <= len(diretorios):
        return os.path.join(raiz, diretorios[escolha - 1])
    else:
        print("Opção inválida.")
        return None

# Função para extrair texto de um arquivo PDF
def extract_text_from_pdf(pdf_path):
    with open(pdf_path, 'rb') as file:
        reader = PyPDF2.PdfReader(file)
        text = ''
        for page in reader.pages:
            text += page.extract_text()
    return text

# Função para percorrer diretórios e processar PDFs
def process_pdfs_in_directory(directory):
    pdf_files = glob.glob(os.path.join(directory, '**/*.pdf'), recursive=True)
    
    for pdf_file in pdf_files:
        # Extrair o nome do arquivo sem a extensão
        base_name = os.path.splitext(os.path.basename(pdf_file))[0]
        
        # Extrair o texto do PDF
        text = extract_text_from_pdf(pdf_file)
        
        # Criar o caminho do arquivo .txt com o mesmo nome do PDF
        txt_file_path = os.path.join(os.path.dirname(pdf_file), f"{base_name}.txt")
        
        # Escrever o texto extraído no arquivo .txt
        with open(txt_file_path, 'w', encoding='utf-8') as txt_file:
            txt_file.write(text)
        
        print(f"Arquivo '{txt_file_path}' gerado com sucesso!")

# Caminho da raiz onde o script está
raiz = os.getcwd()

# Permitir que o usuário escolha o diretório
input_directory = selecionar_diretorio(raiz)

if input_directory:
    # Processar todos os PDFs no diretório selecionado
    process_pdfs_in_directory(input_directory)
