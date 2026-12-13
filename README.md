# Simulador de Modelos Computacionais

Projeto desenvolvido em Python para a disciplina de Teoria da Computação.

## Requisitos

- Python 3.6 ou superior.
- Não há dependências externas para instalar; o projeto usa apenas a biblioteca
  padrão do Python.

## Como obter o projeto

### Pelo Moodle

Descompacte o arquivo enviado pelo Moodle e entre na pasta do projeto.

### Pelo repositório (opcional)

    git clone https://github.com/Joao-gv/TeoriaDaComputacao.git
    cd TeoriaDaComputacao

## Ambiente virtual (opcional)

O ambiente virtual é opcional. Se quiser usá-lo, crie e ative-o conforme seu
sistema operacional:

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

Na raiz do projeto, execute:

    python3 main.py

No Windows, use `py -3 main.py`.

No menu, escolha AFD, AFN, AP ou MT, selecione um exemplo (ou escolha `+ Criar nova
linguagem`) e digite uma palavra para verificar. Pressione Enter sem digitar nada
para testar a palavra vazia; digite `voltar` para voltar à seleção de modelos.
Digite `0` para voltar ou sair, conforme a tela atual.

## Criando novas linguagens pelo menu

Além de adicionar arquivos `.json` manualmente em `exemplos/`, você pode criar
novas linguagens de forma interativa selecionando `+ Criar nova linguagem` dentro
de **AFD**, **AFN**, **AP** ou **MT**.

O assistente solicita o nome do arquivo, o alfabeto, os estados e as transições
em sintaxe curta (uma regra por linha até digitar `fim`), valida o modelo
imediatamente, permite testar palavras antes de gravar e salva o `.json` na pasta
correspondente (`exemplos/afd/`, `exemplos/afn/`, `exemplos/ap/` ou `exemplos/mt/`).

Durante a entrada das transições, também estão disponíveis os comandos
`ajuda`, `desfazer` e `cancelar`.

### Sintaxe curta das transições

- **AFD:** `<estado> <simbolo> -> <destino>`
  - Aceita múltiplos símbolos separados por vírgula (`q0 0,1 -> q0`) e `*` para
    preencher os símbolos ainda sem transição daquele estado (`q1 * -> erro`).
  - Se restarem transições ausentes ao digitar `fim`, o assistente oferece
    direcioná-las automaticamente para um estado de erro (padrão `erro`).
- **AFN:** `<estado> <simbolo> -> <destino1> [destino2 ...]`
  - Use `-` ou `vazio` no destino para representar conjunto vazio (`q2 0 -> -`).
- **AP (DPDA):** `<estado> <entrada|eps> <topo> -> <destino> <substituir... | ->`
  - Use `eps` (ou `epsilon`) para transição vazia (`null` no JSON).
  - Use `-` (ou `vazio`) para desempilhar sem empilhar nada (`[]` no JSON).
  - Os símbolos de substituição são informados da base para o topo da pilha
    (`inicial a $ -> le_a $ A`).
- **MT:** `<estado> <ler> -> <proximo_estado> <escrever> <L|R|S>`
  - O movimento do cabeçote aceita `L` (esquerda), `R` (direita) ou `S` (parado).
  - Exemplo: `procura_mais + -> soma_operando 1 R`.

## Testes

Na raiz do projeto, execute a suíte automatizada:

    python3 -m unittest discover -s testes -v

No Windows, use `py -3 -m unittest discover -s testes -v`.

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

## AP: linguagens e exemplos

O modelo implementa um DPDA, com um estado inicial, um símbolo inicial de
pilha e transições determinísticas. Os exemplos usam `$` como símbolo inicial
e marcador de fundo da pilha. Nos arquivos JSON de `exemplos/ap/`, cada
transição informa estado, entrada (`null` representa epsilon), topo da pilha,
estado de destino e a lista de símbolos que substitui o topo. Essa lista está
ordenada da base para o topo da pilha.

O AP aceita por estado final: a palavra é aceita assim que toda a entrada foi
consumida e o autômato está em um estado final; a pilha não precisa estar
vazia. Se não houver transição aplicável, nem epsilon, a execução para e a
palavra é rejeitada.

Para evitar que uma execução entre em um ciclo infinito de transições epsilon,
`aceita()` tem um limite de 100.000 passos e retorna `False` se esse limite for
atingido. Isso pode rejeitar uma palavra válida que precise de mais passos.

- **`palindromo_com_separador.json`** reconhece `{w c w^r | w ∈ {a,b}*}`.
- **`a_n_b_n.json`** reconhece `{a^n b^n | n ≥ 0}`.
- **`parenteses_balanceados.json`** reconhece sequências de parênteses
  balanceados sobre o alfabeto formado por `(` e `)`.

## MT: linguagens e exemplos

O modelo implementa uma Máquina de Turing determinística de uma fita, infinita
nos dois sentidos. A fita começa com a palavra de entrada e brancos nas demais
células. Cada regra JSON informa estado, símbolo lido, próximo estado, símbolo
escrito e movimento do cabeçote (`L`, `R` ou `S`). A função de transição é
parcial: se não houver regra aplicável, a máquina rejeita. Ao aceitar,
`aceita()` retorna `True` e deixa o conteúdo não branco da fita em
`conteudo_fita`; o menu também mostra esse resultado.

- **`termina_em_01.json`** reconhece cadeias binárias terminadas em `01`, uma
  linguagem regular.
- **`a_n_b_n.json`** reconhece `{a^n b^n | n ≥ 0}`, uma linguagem livre de
  contexto.
- **`soma_unaria.json`** calcula `1^m + 1^n` em unário e escreve `1^(m+n)` na
  fita. Por exemplo, `11+111` resulta em `11111`.

Para prevenir execuções que não terminam, a simulação tem um limite de 100.000
passos. Se ele for atingido, `aceita()` retorna `False`; isso pode rejeitar uma
palavra válida que precise de mais passos.

## Relatórios

Os relatórios do trabalho estão disponíveis no [Google Drive](https://drive.google.com/drive/folders/1YO0PIJMxrJrjvtkTMh8znOaZiqyPxqOC?usp=sharing).

## Estrutura

- `main.py`: ponto de entrada do programa.
- `criador_linguagens.py`: assistente interativo para criar, validar e salvar novas linguagens em JSON.
- `modelos/`: implementação dos modelos computacionais.
- `exemplos/`: definições dos autômatos em arquivos JSON.
- `testes/`: testes automatizados dos simuladores.

## Como adicionar os próximos modelos

Implemente cada simulador em um módulo próprio dentro de `modelos/` (por
exemplo, `mt.py`). Depois, crie no `main.py` uma função de entrada para esse
simulador e associe-a à opção correspondente em `simuladores`. Caso queira
habilitar também a criação interativa de linguagens para o novo modelo, basta
registrar seu perfil em `PERFIS_MODELOS` dentro de `criador_linguagens.py`. Assim,
a seleção do menu fica centralizada e cada algoritmo continua isolado no seu
módulo.
