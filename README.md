# Correção dos relatórios — Física Geral III (2026/2)

App em Streamlit com a correção dos relatórios do laboratório de **medida de ε e μ do ar**.
Instituto Federal do Espírito Santo — Campus Vitória · Prof. Dr. Célio Marques.

- **Experimento 1:** permissividade elétrica do ar (ε) com um capacitor de placas paralelas.
- **Experimento 2:** permeabilidade magnética do ar (μ) com uma bobina e o magnetômetro do Phyphox.

## O que o app mostra

Cada aba corresponde a um relatório e leva o nome do primeiro integrante do grupo. As abas alternam ε e μ.
Em cada aba aparecem:

- a **nota final** e as notas dos três critérios: clareza no desenvolvimento, análise dos dados e apresentação dos dados;
- um **parecer geral**;
- três sub-abas:
  - **Pontos positivos**, que justificam a nota;
  - **Pontos negativos**, o que corrigir ou melhorar;
  - **Valor esperado**, o resultado que o grupo deveria obter com os próprios dados se a análise fosse feita corretamente, comparado ao valor relatado.

A última aba, **Velocidade da luz (turma)**, junta os resultados de todos os grupos:

1. uma tabela de ε e μ de cada grupo, com o desvio relativo e o z em relação à referência;
2. a **média simples ± desvio padrão da média** e a **média ponderada** (1/σ²), com incerteza interna e externa;
3. **c = 1/√(εμ)** com propagação de incertezas, comparando o melhor par de medidas com as médias da turma;
4. perguntas para cada grupo refletir sobre o próprio trabalho.

O **melhor par** é formado, para cada grandeza, pelo resultado de menor incerteza entre os compatíveis com a referência (|z| < 2).

As correções podem ser lidas por todos: os acertos e os erros se repetem entre os grupos e servem de aprendizado para a turma.

## Arquivos

| Arquivo | Conteúdo |
|---|---|
| `app.py` | Código do app (interface e cálculos da seção da velocidade da luz) |
| `correcoes.json` | Textos, notas e resultados de cada relatório |
| `requirements.txt` | Dependências (`streamlit`, `pandas`) |

## Executar localmente

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Publicar no Streamlit Community Cloud

1. Envie os três arquivos para a raiz de um repositório público no GitHub.
2. Em [share.streamlit.io](https://share.streamlit.io), clique em **Create app** e escolha o repositório, a branch `main` e o arquivo `app.py`.
3. Clique em **Deploy** e compartilhe o endereço `.streamlit.app` com a turma.

## Como editar uma correção

Todo o conteúdo fica em `correcoes.json`, e o código não precisa ser alterado. Cada relatório é uma entrada da lista, com estes campos:

```json
{
  "aba": "Nome do primeiro integrante",
  "experimento": "Experimento 1 — ...",
  "titulo": "Título do relatório",
  "integrantes": ["Nome 1", "Nome 2"],
  "nota": 9.0,
  "criterios": {
    "Clareza no desenvolvimento": 9.0,
    "Análise dos dados": 9.0,
    "Apresentação dos dados": 9.0
  },
  "parecer": "Texto do parecer geral",
  "positivos": ["..."],
  "negativos": ["..."],
  "valor": {
    "metodo": "Como o valor esperado foi obtido",
    "tabela": [["Grandeza", "Relatado", "Recálculo"], ["...", "...", "..."]],
    "resultado": "Valor esperado com incerteza",
    "comentario": "Comentário final"
  },
  "medida": { "grandeza": "epsilon", "valor": 8.99, "incerteza": 0.33 },
  "referencia": "Texto com o valor de referência usado"
}
```

- `medida.grandeza` deve ser `"epsilon"` (valores em 10⁻¹² F/m) ou `"mu"` (valores em 10⁻⁶ T·m/A). A seção da velocidade da luz usa esses números e se recalcula sozinha quando um valor muda ou um grupo é incluído.
- A ordem das abas é a ordem das entradas no arquivo.
- O app não abre se o arquivo tiver uma vírgula ou uma aspa faltando. Antes de salvar, valide o JSON (por exemplo, em [jsonlint.com](https://jsonlint.com)).

## Valores de referência

- ε₀ = 8,8541878188 × 10⁻¹² F/m e εr(ar seco) ≈ 1,00059, o que dá εar ≈ 8,859 × 10⁻¹² F/m
- μ₀ = 1,25663706127 × 10⁻⁶ T·m/A e μr(ar) ≈ 1,00000037
- c = 299 792 458 m/s (exato)

Constantes do CODATA 2022.
