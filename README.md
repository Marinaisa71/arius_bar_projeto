# Ariús Bar e Petiscaria — Dashboard Analítico de Vendas

Aplicação interativa desenvolvida em **Python**, utilizando **Dash, Pandas e Plotly**, para visualização e análise dos dados de vendas do Ariús Bar e Petiscaria, localizado no Arius Campestre Club, em São José de Piranhas — PB.

O projeto foi desenvolvido como parte da disciplina **Visualização de Dados (PSAE00218)**, do curso de Ciência de Dados para Negócios da Universidade Federal da Paraíba (UFPB).

## Aplicação publicada

**Acesse o dashboard:**  
https://arius-bar-projeto.onrender.com/

## Sobre o projeto

O objetivo do projeto é transformar os registros de vendas do estabelecimento em informações visuais e interativas que auxiliem a gestão na compreensão do desempenho comercial.

A aplicação permite explorar o histórico de vendas, acompanhar o desempenho dos domingos em relação a uma meta estabelecida, identificar produtos de destaque e comparar cenários hipotéticos.

A solução foi desenvolvida considerando as necessidades de análise da proprietária do estabelecimento, buscando tornar a consulta aos dados mais acessível e facilitar a interpretação dos resultados.

## Tecnologias utilizadas

| Tecnologia | Aplicação no projeto |
|---|---|
| Python | Linguagem principal de desenvolvimento |
| Dash | Construção da aplicação web interativa |
| Pandas | Carregamento, preparação e manipulação dos dados |
| Plotly | Construção dos gráficos interativos |
| HTML e CSS | Organização e apresentação da interface |
| Git e GitHub | Versionamento e armazenamento do código |
| Render | Hospedagem da aplicação |

## Funcionalidades

### 1. Visão geral
- Apresentação dos principais indicadores de vendas.
- Filtros por período, categoria e produto.
- Atualização dos indicadores conforme os filtros selecionados.
- Acompanhamento da meta de faturamento aos domingos.
- Textos interpretativos que contextualizam os resultados.

### 2. Análise de produtos
- Comparação histórica de produtos.
- Rankings de produtos por faturamento e quantidade registrada.
- Identificação dos produtos de maior e menor destaque.
- Acesso a uma página de detalhamento individual dos produtos.
- Simulação de cenários alternativos de vendas.

### 3. Detalhamento de produtos
- Consulta às informações consolidadas de um produto.
- Visualização de indicadores associados ao produto selecionado.
- Identificação de registros e datas relacionados.

### 4. Metodologia
- Apresentação da origem dos dados.
- Explicação dos indicadores utilizados.
- Descrição das regras de tratamento e análise.
- Registro das limitações metodológicas da aplicação.

## Fonte de dados

A base utilizada foi obtida por meio de uma exportação do sistema de gestão **One Click ERP**.

Principais características da base analisada:

- **Quantidade de registros:** 9.522 linhas.
- **Período analisado:** 09/07/2026 a 01/11/2026.
- **Formato original:** CSV.
- **Unidade de análise:** registros de vendas de mercadorias.

Os dados passam por procedimentos de carregamento, conversão de tipos e preparação antes de serem utilizados nos indicadores e gráficos.

## Estrutura analítica

A aplicação utiliza indicadores e funções específicas para organizar as análises, incluindo:

- Receita atribuída ao restaurante.
- Quantidade de registros.
- Quantidade de produtos distintos.
- Desempenho de vendas aos domingos.
- Comparação histórica de produtos.
- Rankings individuais.
- Simulações de cenários.

Os resultados são apresentados de acordo com as regras metodológicas implementadas na aplicação.

## Como executar o projeto localmente

### Pré-requisitos

- Python instalado.
- Git instalado.
- Editor de código, como Visual Studio Code.

### 1. Clonar o repositório

```bash
git clone https://github.com/Marinaisa71/arius_bar_projeto.git
```

### 2. Acessar a pasta do projeto

```bash
cd arius_bar_projeto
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

No Linux ou macOS:

```bash
source venv/bin/activate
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

```text
http://127.0.0.1:8050/
```

## Hospedagem

A aplicação está hospedada na plataforma Render e pode ser acessada publicamente pelo endereço:

https://arius-bar-projeto.onrender.com/

O deploy está vinculado ao repositório do GitHub.

## Avaliação externa

Durante a etapa de validação, a aplicação foi avaliada por Isaac, que conseguiu concluir a tarefa proposta.

A avaliação resultou em uma sugestão de melhoria relacionada à nomenclatura dos gráficos, com o objetivo de tornar a interpretação mais clara. A equipe incorporou essa sugestão e realizou as alterações recomendadas.

## Limitações do projeto

Apesar das funcionalidades implementadas, algumas limitações devem ser consideradas:

- A atualização dos dados depende de uma nova exportação do sistema ERP e da atualização do arquivo CSV.
- A aplicação não possui integração automática com o One Click ERP.
- As quantidades fracionárias são preservadas conforme aparecem na base, sem aplicação de rateio.
- A origem de algumas quantidades fracionárias não foi confirmada.
- Os indicadores de faturamento não representam necessariamente lucro, pois não contemplam todos os componentes de custos e despesas.
- As simulações representam cenários hipotéticos e não previsões garantidas de vendas.

Portanto, a aplicação deve ser utilizada como ferramenta de apoio à análise e à tomada de decisão, considerando as limitações dos dados disponíveis.

## Equipe

Projeto desenvolvido por:

- **Iasmin Vieira de Lima**
- **Marina Isabel de Assis Moraes Andrade**

Universidade Federal da Paraíba — UFPB  
Ciência de Dados para Negócios  
Disciplina: Visualização de Dados (PSAE00218)  
Professor: Jorge Henrique Norões Viana

## Demonstração

Vídeo de apresentação e demonstração da aplicação:

https://drive.google.com/file/d/1xU6kEAPXF3rpdjh5AI0tU5zSsDGzAttu/view?usp=sharing

---

**Ariús Bar e Petiscaria — Dashboard Analítico de Vendas**  
Projeto acadêmico desenvolvido em 2026.
