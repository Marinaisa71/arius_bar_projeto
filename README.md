# Ariús Bar e Petiscaria — Dashboard Analítico

Dashboard interativo desenvolvido como projeto da disciplina **Visualização de Dados**, do curso de Ciência de Dados para Negócios da Universidade Federal da Paraíba (UFPB).

O projeto tem como objetivo transformar os dados de vendas do Ariús Bar e Petiscaria em informações visuais e indicadores que auxiliem na análise do desempenho comercial e no apoio à tomada de decisões.

## Aplicação publicada

**Acesse o dashboard:**  
https://arius-bar-projeto.onrender.com/

A aplicação está hospedada na plataforma Render.

## Sobre o projeto

O dashboard foi desenvolvido a partir de uma base de dados de vendas extraída do sistema One Click ERP, contemplando registros do período de **09/07/2026 a 01/11/2026**.

A base utilizada possui 9.522 registros e informações relacionadas a produtos, categorias, quantidades comercializadas, valores de venda e custos.

A solução permite explorar os dados de maneira interativa, acompanhar indicadores e analisar o comportamento das vendas em diferentes períodos.

## Funcionalidades

O dashboard está organizado em páginas e recursos que permitem:

- **Visão geral:** apresentação dos principais indicadores e informações sobre o desempenho do estabelecimento.
- **Análise de produtos:** exploração do desempenho dos produtos, comparações e rankings de vendas.
- **Detalhamento de produtos:** visualização de informações específicas de cada produto.
- **Análise de metas aos domingos:** acompanhamento do desempenho em relação a uma meta configurável.
- **Simulação de cenários:** exploração de possibilidades para análise de vendas.
- **Metodologia:** apresentação dos procedimentos de tratamento, preparação e análise dos dados.

### Recursos de interação

- Filtros por período, categoria e produto.
- Atualização dinâmica dos indicadores e gráficos.
- Navegação entre as páginas do dashboard.
- Persistência dos filtros por meio da URL.
- Tratamento de situações em que os filtros não retornam registros.

## Tecnologias utilizadas

| Tecnologia | Aplicação |
|---|---|
| Python | Linguagem principal |
| Dash | Desenvolvimento da aplicação web |
| Pandas | Manipulação e tratamento dos dados |
| Plotly | Construção dos gráficos interativos |
| HTML e CSS | Estrutura e estilização da interface |
| Gunicorn | Servidor de aplicação para hospedagem |
| Render | Hospedagem e publicação do dashboard |
| Git e GitHub | Versionamento e armazenamento do código |

## Estrutura do projeto

```text
Ari-s-Bar---Projeto-V.D/
│
├── app/
│   └── app.py
│
├── dados/
│   ├── base_arius_original.csv
│   └── ...
│
├── indicadores/
│   └── ...
│
├── requirements.txt
│
└── README.md
```

*Observação: a estrutura acima apresenta os principais diretórios e arquivos do projeto.*

## Como executar localmente

### 1. Clonar o repositório

```bash
git clone https://github.com/Marinaisa71/Ari-s-Bar---Projeto-V.D.git
```

### 2. Acessar a pasta do projeto

```bash
cd Ari-s-Bar---Projeto-V.D
```

### 3. Criar um ambiente virtual

```bash
python -m venv venv
```

### 4. Ativar o ambiente virtual

No Windows:

```bash
venv\Scripts\activate
```

### 5. Instalar as dependências

```bash
pip install -r requirements.txt
```

### 6. Executar a aplicação

```bash
python app/app.py
```

Após iniciar o servidor, acesse o endereço local indicado no terminal, normalmente:

http://127.0.0.1:8050/

## Dados utilizados

A aplicação utiliza uma base de dados em formato CSV, obtida a partir do sistema One Click ERP.

Os dados passaram por procedimentos de preparação e tratamento, incluindo:

- Leitura e organização dos registros.
- Conversão de datas e valores numéricos.
- Tratamento de inconsistências.
- Padronização de informações.
- Preparação das variáveis utilizadas nos indicadores e visualizações.

Os resultados apresentados dependem da base disponibilizada e dos filtros selecionados pelo usuário.

## Avaliação e validação

Durante o desenvolvimento, foram realizados testes de funcionamento, navegação, filtros, atualização dos indicadores e comportamento da aplicação em diferentes situações.

Também foi realizada uma avaliação externa por Isaac, que conseguiu executar a tarefa proposta e sugeriu alterações nos títulos dos gráficos para facilitar a interpretação das informações. A equipe incorporou essa sugestão à aplicação.

## Limitações e considerações

O dashboard foi desenvolvido como uma ferramenta analítica para exploração dos dados disponíveis.

É importante considerar que:

- Os resultados dependem da qualidade e atualização da base de dados.
- A aplicação utiliza uma base CSV, sem integração automática com o sistema de origem.
- As simulações possuem caráter exploratório e não representam garantias de resultados futuros.
- A ferramenta não substitui a análise gerencial nem a validação das informações antes de decisões operacionais.

## Equipe

**Desenvolvimento:**
- Iasmin Vieira de Lima
- Marina Isabel de Assis Moraes Andrade

**Instituição:** Universidade Federal da Paraíba (UFPB)  
**Curso:** Ciência de Dados para Negócios  
**Disciplina:** Visualização de Dados  
**Projeto:** Ariús Bar e Petiscaria  
**Ano:** 2026

---

Desenvolvido como projeto acadêmico, com foco na aplicação de técnicas de visualização e análise de dados para apoio à tomada de decisões.
