# Simulador de Modelos Computacionais

Projeto desenvolvido em Python para a disciplina de Teoria da Computação.

## Requisitos

- Python 3 instalado.
- Git instalado.

## Instalação

Clone o repositório:

    git clone URL_DO_REPOSITORIO
    cd NOME_DO_REPOSITORIO

### Linux / macOS

Crie o ambiente virtual:

    python3 -m venv .venv

Ative o ambiente virtual:

    source .venv/bin/activate

### Windows (PowerShell)

Crie o ambiente virtual:

    py -3 -m venv .venv

Ative o ambiente virtual:

    .\.venv\Scripts\Activate.ps1

### Windows (CMD)

Crie o ambiente virtual:

    py -3 -m venv .venv

Ative o ambiente virtual:

    .venv\Scripts\activate.bat

## Execução

Entre na pasta do projeto e, com o ambiente virtual ativado, execute:

    python main.py

O menu permite escolher o modelo computacional. Atualmente, a opção AFD lista
os exemplos JSON disponíveis em `exemplos/afd` e permite testar palavras. AFN,
AP e MT aparecem no menu como opções em desenvolvimento.

Para testar uma palavra, escolha `1` (AFD), selecione um exemplo e digite a
palavra. Pressione Enter sem digitar nada para testar a palavra vazia; digite
`:q` para voltar ao menu e `0` para voltar ou sair, conforme a tela atual.

## Estrutura

- `main.py`: ponto de entrada do programa.
- `modelos/`: implementação dos modelos computacionais.
- `exemplos/`: definições dos autômatos em arquivos JSON.

## Como adicionar os próximos modelos

Implemente cada simulador em um módulo próprio dentro de `modelos/` (por
exemplo, `afn.py`, `ap.py` e `mt.py`). Depois, crie no `main.py` uma função de
entrada para esse simulador e associe-a à opção correspondente em
`simuladores`. Assim, a seleção do menu fica centralizada e cada algoritmo
continua isolado no seu módulo.
