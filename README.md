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

No menu, escolha AFD ou AFN, selecione um exemplo e digite uma palavra para
verificar. Pressione Enter sem digitar nada para testar a palavra vazia; digite
`voltar` para voltar à seleção de modelos. AP e MT aparecem como opções em
desenvolvimento. Digite `0` para voltar ou sair, conforme a tela atual.

## AFD: linguagens e exemplos

Os exemplos de AFD ficam em `exemplos/afd/`:

- **`divisiveis_por_3.json`** reconhece números decimais não vazios divisíveis
  por 3. O alfabeto é `{0, 1, 2, 3, 4, 5, 6, 7, 8, 9}`. A palavra vazia é
  rejeitada.
- **`paridade_a_b.json`** reconhece palavras sobre `{a, b}` que possuem uma
  quantidade par de `a` e uma quantidade par de `b`.
- **`multiplos_de_5_a.json`** reconhece palavras sobre `{a, b}` cuja quantidade
  de `a` é múltipla de 5. O símbolo `b` não altera essa contagem; este AFD tem
  cinco estados.

Nos dois últimos exemplos, a palavra vazia é aceita, pois contém zero ocorrências
de cada símbolo, e zero é par e múltiplo de 5.

## AFN: linguagens e exemplos

Os exemplos de AFN ficam em `exemplos/afn/`:

- **`termina_em_01.json`** implementa a tabela de transição especificada no
  trabalho, sobre `{0, 1}`, com estado inicial `q0` e estado final `q2`
  (reconhece palavras terminadas em `01`).
- **`reais_ponto_flutuante.json`** reconhece números reais positivos e negativos
  em ponto flutuante no formato `[+-]?[0-9]+.[0-9]+`.
- **`sufixo_abc_ou_bca.json`** reconhece a linguagem `{a, b, c}* {abc, bca}`
  sobre `{a, b, c}`, utilizando 6 estados.

## Relatórios

Os relatórios do trabalho estão disponíveis no [Google Drive](https://drive.google.com/drive/folders/1YO0PIJMxrJrjvtkTMh8znOaZiqyPxqOC?usp=sharing).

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
