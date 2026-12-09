import pandas as pd
import os
import plotly.express as px

from datetime import datetime
from urllib.parse import urlencode

from dados import carregar_base as carregarBase

from indicadores import (
    indicador_meta_domingo as indicadorMetaDomingo,
    comparacao_produtos_historica as comparacaoProdutosHistorica,
    rankings_produtos_historicos as rankingsProdutosHistoricos,
    simulacao_cenarios_vendas as simulacaoCenariosVendas
)

from dash import (
    Dash,
    html,
    dcc,
    ctx,
    no_update,
    register_page,
    page_container
)

from dash.dependencies import Input, Output, State


app = Dash(
    __name__,
    use_pages=True,
    pages_folder="",
    suppress_callback_exceptions=True,
    assets_folder=os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "assets"
    )
)

server = app.server

df = carregarBase()

dataMinima = df["Data"].min().date()
dataMaxima = df["Data"].max().date()

categorias = sorted(
    df["Categoria_Mapeada"].dropna().unique().tolist()
)

produtos = sorted(
    df["Produto"].dropna().unique().tolist()
)

mapaProdutos = (
    df[["Produto", "ChaveProduto"]]
    .dropna()
    .drop_duplicates()
    .groupby("Produto")["ChaveProduto"]
    .apply(list)
    .to_dict()
)

chavesUnicas = sorted(
    df["ChaveProduto"].dropna().unique().tolist()
)

identificadoresChaves = {
    chave: str(indice)
    for indice, chave in enumerate(chavesUnicas, start=1)
}

chavesPorIdentificador = {
    identificador: chave
    for chave, identificador in identificadoresChaves.items()
}

produtoPorChave = (
    df.drop_duplicates("ChaveProduto")
    .set_index("ChaveProduto")["Produto"]
    .to_dict()
)

chavesProdutos = {
    identificador: produtoPorChave[chave]
    for identificador, chave in chavesPorIdentificador.items()
}


VERMELHO = "#B5121B"
PRETO = "#171717"
CINZA = "#F1F1F1"
BRANCO = "#FFFFFF"
TEXTO = "#333333"


def formatarMoeda(valor):
    return (
        f"R$ {valor:,.2f}"
        .replace(",", "X")
        .replace(".", ",")
        .replace("X", ".")
    )


def formatarNumero(valor):
    return f"{valor:,}".replace(",", ".")


def formatarPercentual(valor):
    if valor is None:
        return "N/D"

    return f"{valor:.1f}%".replace(".", ",")


def formatarQuantidade(valor):
    return (
        f"{valor:,.3f}"
        .replace(",", "X")
        .replace(".", ",")
        .replace("X", ".")
    )


def criarGraficoRanking(dados, coluna, titulo, cor, tipo):

    baseGrafico = dados.copy()

    if baseGrafico.empty:
        return html.Div(
            [
                html.H4(titulo, style={"color": PRETO}),
                html.P(
                    "Não existem dados suficientes para este ranking.",
                    style={"color": TEXTO}
                )
            ],
            style={
                "backgroundColor": BRANCO,
                "padding": "20px",
                "borderRadius": "8px"
            }
        )

    if tipo == "moeda":
        baseGrafico["Valor_formatado"] = (
            baseGrafico[coluna].apply(formatarMoeda)
        )
        eixoX = "Faturamento (R$)"

    else:
        baseGrafico["Valor_formatado"] = (
            baseGrafico[coluna].apply(formatarQuantidade)
        )
        eixoX = "Quantidade registrada"

    figura = px.bar(
        baseGrafico,
        x=coluna,
        y="Produto",
        orientation="h",
        text="Valor_formatado",
        color_discrete_sequence=[cor]
    )

    figura.update_traces(
        textposition="outside",
        cliponaxis=False,
        hovertemplate=(
            "<b>%{y}</b><br>"
            + eixoX
            + ": %{text}<extra></extra>"
        )
    )

    figura.update_layout(
        title={
            "text": titulo,
            "font": {
                "size": 17,
                "color": PRETO
            }
        },
        xaxis_title=eixoX,
        yaxis_title="",
        yaxis={
            "categoryorder": "array",
            "categoryarray": baseGrafico["Produto"].tolist(),
            "autorange": "reversed"
        },
        plot_bgcolor=BRANCO,
        paper_bgcolor=BRANCO,
        font={
            "family": "Arial",
            "color": TEXTO
        },
        margin={
            "l": 15,
            "r": 65,
            "t": 65,
            "b": 45
        },
        height=max(380, len(baseGrafico) * 38),
        showlegend=False
    )

    return dcc.Graph(
        figure=figura,
        config={
            "displayModeBar": False,
            "responsive": True
        },
        style={"width": "100%"}
    )


def dataValida(valor, padrao):

    try:
        data = datetime.strptime(valor, "%Y-%m-%d").date()

        if dataMinima <= data <= dataMaxima:
            return str(data)

    except (ValueError, TypeError):
        pass

    return str(padrao)


def filtrarPorPeriodo(base, dataInicio, dataFim):

    resultado = base.copy()

    if dataInicio:
        resultado = resultado[
            resultado["Data"] >= pd.to_datetime(dataInicio)
        ]

    if dataFim:
        resultado = resultado[
            resultado["Data"] <= pd.to_datetime(dataFim)
        ]

    return resultado


def criarCartao(titulo, valor, descricao):

    return html.Div(
        [
            html.P(
                titulo,
                style={
                    "fontSize": "11px",
                    "fontWeight": "bold",
                    "color": "#777777",
                    "letterSpacing": "1px"
                }
            ),

            html.H2(
                valor,
                style={
                    "fontSize": "25px",
                    "color": VERMELHO,
                    "margin": "12px 0"
                }
            ),

            html.P(
                descricao,
                style={
                    "fontSize": "12px",
                    "color": "#888888"
                }
            )
        ],
        style={
            "backgroundColor": BRANCO,
            "padding": "22px",
            "borderRadius": "8px",
            "borderLeft": f"4px solid {VERMELHO}",
            "boxShadow": "0 2px 8px rgba(0,0,0,0.04)"
        }
    )


sidebar = html.Div(
    [
        html.Div(
            [
                html.H2(
                    "ARIÚS",
                    style={
                        "color": BRANCO,
                        "margin": "0",
                        "letterSpacing": "3px"
                    }
                ),

                html.P(
                    "INTELIGÊNCIA DE VENDAS",
                    style={
                        "color": "#BBBBBB",
                        "fontSize": "10px",
                        "letterSpacing": "2px",
                        "marginTop": "5px"
                    }
                )
            ],
            style={"padding": "25px 20px"}
        ),

        html.Hr(style={"borderColor": "#444444"}),

        html.P(
            "MENU PRINCIPAL",
            style={
                "color": "#999999",
                "fontSize": "10px",
                "padding": "15px 20px 5px",
                "letterSpacing": "1px"
            }
        ),

        dcc.Link(
            "Visão geral",
            href="/",
            id="link-visao-geral",
            className="menu-link"
        ),

        dcc.Link(
            "Análise de produtos",
            href="/produtos",
            id="link-produtos",
            className="menu-link"
        ),

        dcc.Link(
            "Metodologia",
            href="/metodologia",
            id="link-metodologia",
            className="menu-link"
        )
    ],
    id="sidebar",
    className="sidebar"
)


def paginaInicial(**kwargs):

    inicio = dataValida(
        kwargs.get("inicio", str(dataMinima)),
        dataMinima
    )

    fim = dataValida(
        kwargs.get("fim", str(dataMaxima)),
        dataMaxima
    )

    if inicio > fim:
        inicio = str(dataMinima)
        fim = str(dataMaxima)

    categoriasUrl = kwargs.get("categoria", [])

    if isinstance(categoriasUrl, str):
        categoriasUrl = [categoriasUrl]

    produtosUrl = kwargs.get("produto", [])

    if isinstance(produtosUrl, str):
        produtosUrl = [produtosUrl]

    categoriasUrl = [
        categoria
        for categoria in categoriasUrl
        if categoria in categorias
    ]

    produtosUrl = [
        produto
        for produto in produtosUrl
        if produto in produtos
    ]

    return html.Div(
        [
            html.Div(
                [
                    html.P(
                        "PAINEL GERENCIAL",
                        style={
                            "color": VERMELHO,
                            "fontWeight": "bold",
                            "fontSize": "12px",
                            "letterSpacing": "2px"
                        }
                    ),

                    html.H1(
                        "Visão geral",
                        style={"color": PRETO}
                    ),

                    html.P(
                        "Acompanhe o desempenho comercial do Ariús.",
                        style={"color": "#777777"}
                    )
                ]
            ),

            html.Div(
                [
                    html.Div(
                        [
                            html.Label(
                                "Período",
                                className="filtro-label"
                            ),

                            dcc.DatePickerRange(
                                id="filtro-periodo",
                                start_date=inicio,
                                end_date=fim,
                                display_format="DD/MM/YYYY",
                                minimum_nights=0,
                                start_date_placeholder_text="Data inicial",
                                end_date_placeholder_text="Data final",
                                style={"width": "100%"}
                            )
                        ],
                        className="filtro-item filtro-periodo"
                    ),

                    html.Div(
                        [
                            html.Label(
                                "Categoria",
                                className="filtro-label"
                            ),

                            dcc.Dropdown(
                                id="filtro-categoria",
                                options=[
                                    {
                                        "label": categoria,
                                        "value": categoria
                                    }
                                    for categoria in categorias
                                ],
                                placeholder="Todas as categorias",
                                multi=True,
                                clearable=True,
                                style={"width": "100%"},
                                value=categoriasUrl or None
                            )
                        ],
                        className="filtro-item"
                    ),

                    html.Div(
                        [
                            html.Label(
                                "Produto",
                                className="filtro-label"
                            ),

                            dcc.Dropdown(
                                id="filtro-produto",
                                options=[
                                    {
                                        "label": produto,
                                        "value": produto
                                    }
                                    for produto in produtos
                                ],
                                placeholder="Todos os produtos",
                                multi=True,
                                clearable=True,
                                style={"width": "100%"},
                                value=produtosUrl or None
                            )
                        ],
                        className="filtro-item"
                    )
                ],
                className="painel-filtros"
            ),

            html.Hr(style={"borderColor": "#E5E5E5"}),

            html.Div(
                id="cartoes-principais",
                style={
                    "display": "grid",
                    "gridTemplateColumns": "repeat(3, 1fr)",
                    "gap": "20px",
                    "marginTop": "25px"
                }
            ),

            html.Div(
                [
                    html.Label(
                        "Meta de faturamento por domingo",
                        style={
                            "fontWeight": "bold",
                            "color": PRETO
                        }
                    ),

                    dcc.Slider(
                        id="meta-domingo",
                        min=6000,
                        max=16000,
                        step=1000,
                        value=10000,
                        marks={
                            6000: "R$ 6 mil",
                            8000: "R$ 8 mil",
                            10000: "R$ 10 mil",
                            12000: "R$ 12 mil",
                            14000: "R$ 14 mil",
                            16000: "R$ 16 mil"
                        }
                    ),

                    html.Div(
                        id="card-meta-domingo",
                        style={"marginTop": "30px"}
                    )
                ],
                style={
                    "backgroundColor": BRANCO,
                    "padding": "25px",
                    "borderRadius": "8px",
                    "marginTop": "25px",
                    "border": "1px solid #E5E5E5"
                }
            ),

            html.Div(
                [
                    html.H3(
                        "Desempenho comercial",
                        style={"color": PRETO}
                    ),

                    html.P(
                        "Os indicadores principais são atualizados "
                        "conforme os filtros selecionados. A comparação "
                        "da meta considera o faturamento total do "
                        "restaurante no período.",
                        style={"color": "#777777"}
                    )
                ],
                style={
                    "backgroundColor": BRANCO,
                    "padding": "25px",
                    "borderRadius": "8px",
                    "border": "1px solid #E5E5E5",
                    "marginTop": "25px"
                }
            )
        ]
    )


def paginaProdutos(**kwargs):

    comparacao = comparacaoProdutosHistorica(df)

    maisVendidos = comparacao["mais_vendido"]
    menosVendidos = comparacao["menos_vendido"]

    rankings = rankingsProdutosHistoricos(df)

    periodoHistorico = (
        f"{dataMinima.strftime('%d/%m/%Y')} a "
        f"{dataMaxima.strftime('%d/%m/%Y')}"
    )

    def criarCard(titulo, produtosCard, cor, fundo, descricao):

        if not produtosCard:
            conteudo = html.P(
                "Não há dados suficientes para determinar este resultado.",
                style={
                    "color": TEXTO,
                    "fontSize": "14px"
                }
            )

        else:
            conteudo = [
                html.Div(
                    [
                        html.H3(
                            produto["Produto"],
                            style={
                                "fontSize": "18px",
                                "color": PRETO,
                                "marginBottom": "8px"
                            }
                        ),

                        html.P(
                            f'{formatarQuantidade(produto["Quantidade"])} '
                            "quantidade registrada",
                            style={
                                "fontSize": "16px",
                                "color": cor,
                                "fontWeight": "bold",
                                "margin": "0"
                            }
                        )
                    ],
                    style={
                        "paddingBottom": "12px",
                        "borderBottom": "1px solid rgba(0,0,0,0.08)",
                        "marginBottom": "12px"
                    }
                )
                for produto in produtosCard
            ]

        return html.Div(
            [
                html.P(
                    titulo,
                    style={
                        "fontSize": "13px",
                        "color": cor,
                        "fontWeight": "bold",
                        "letterSpacing": "0.5px",
                        "marginBottom": "18px"
                    }
                ),

                html.Div(conteudo),

                html.P(
                    descricao,
                    style={
                        "fontSize": "12px",
                        "color": TEXTO,
                        "lineHeight": "1.5",
                        "marginTop": "15px"
                    }
                )
            ],
            style={
                "backgroundColor": fundo,
                "padding": "25px",
                "borderRadius": "10px",
                "borderLeft": f"5px solid {cor}",
                "boxShadow": "0 2px 8px rgba(0,0,0,0.05)",
                "flex": "1",
                "minWidth": "260px",
                "boxSizing": "border-box"
            }
        )

    opcoesProdutosDetalhe = [
        {
            "label": produto,
            "value": identificadoresChaves[chaves[0]]
        }
        for produto, chaves in mapaProdutos.items()
    ]

    return html.Div(
        [
            html.H1(
                "Análise de produtos",
                style={"color": PRETO}
            ),

            html.P(
                "Comparação histórica do desempenho dos produtos.",
                style={"color": "#777777"}
            ),

            html.Div(
                [
                    html.H3(
                        "Consultar produto individual",
                        style={
                            "color": PRETO,
                            "marginTop": "0"
                        }
                    ),

                    html.P(
                        "Selecione um produto para consultar seus "
                        "indicadores e histórico de vendas.",
                        style={
                            "color": "#777777",
                            "fontSize": "13px"
                        }
                    ),

                    dcc.Dropdown(
                        id="seletor-produto-detalhe",
                        options=opcoesProdutosDetalhe,
                        placeholder="Pesquise um produto...",
                        searchable=True,
                        clearable=True
                    ),

                    html.Button(
                        "Consultar produto",
                        id="abrir-produto-detalhe",
                        n_clicks=0,
                        style={
                            "backgroundColor": VERMELHO,
                            "color": BRANCO,
                            "border": "none",
                            "padding": "12px 20px",
                            "borderRadius": "5px",
                            "fontWeight": "bold",
                            "cursor": "pointer",
                            "marginTop": "12px"
                        }
                    )
                ],
                style={
                    "backgroundColor": BRANCO,
                    "padding": "22px",
                    "borderRadius": "8px",
                    "marginTop": "20px",
                    "border": "1px solid #E5E5E5"
                }
            ),

            html.Div(
                [
                    html.P(
                        "HISTÓRICO INTEGRAL",
                        style={
                            "fontSize": "11px",
                            "fontWeight": "bold",
                            "color": VERMELHO,
                            "letterSpacing": "1px",
                            "marginBottom": "5px"
                        }
                    ),

                    html.P(
                        "Os indicadores e rankings desta página "
                        "consideram todo o histórico disponível, "
                        "independentemente dos filtros selecionados.",
                        style={
                            "fontSize": "13px",
                            "color": TEXTO,
                            "margin": "0"
                        }
                    )
                ],
                style={
                    "backgroundColor": BRANCO,
                    "padding": "18px",
                    "borderRadius": "8px",
                    "marginTop": "25px",
                    "border": "1px solid #E5E5E5"
                }
            ),

            html.Div(
                [
                    html.H2(
                        "Simulação de cenários de vendas",
                        style={"color": PRETO}
                    ),

                    html.P(
                        "Compare o faturamento histórico com duas "
                        "hipóteses de crescimento nas vendas dos "
                        "produtos selecionados.",
                        style={
                            "color": "#777777",
                            "fontSize": "13px"
                        }
                    ),

                    html.Label(
                        "Produtos considerados na simulação",
                        style={
                            "fontWeight": "bold",
                            "color": PRETO,
                            "fontSize": "13px"
                        }
                    ),

                    dcc.Dropdown(
                        id="seletor-produtos-cenarios",
                        options=[
                            {
                                "label": produto,
                                "value": produto
                            }
                            for produto in produtos
                        ],
                        placeholder="Todos os produtos elegíveis",
                        multi=True,
                        clearable=True,
                        value=None
                    ),

                    html.Div(
                        id="resultado-cenarios",
                        style={"marginTop": "25px"}
                    )
                ],
                style={
                    "backgroundColor": BRANCO,
                    "padding": "25px",
                    "borderRadius": "8px",
                    "marginTop": "25px",
                    "border": "1px solid #E5E5E5"
                }
            ),

            html.Div(
                [
                    criarCard(
                        "↑ MAIOR SAÍDA HISTÓRICA",
                        maisVendidos,
                        "#287A3D",
                        "#EDF6EF",
                        "Maior quantidade registrada no histórico "
                        "considerado. Resultado sujeito à validação "
                        "do rateio."
                    ),

                    criarCard(
                        "⚠ MENOR SAÍDA HISTÓRICA — ATENÇÃO",
                        menosVendidos,
                        "#A87500",
                        "#FFF6DF",
                        "Menor quantidade registrada no histórico. "
                        "A baixa quantidade acumulada não significa, "
                        "isoladamente, que o produto deva ser retirado "
                        "do cardápio."
                    )
                                        
                ],
                style={
                    "display": "flex",
                    "gap": "20px",
                    "flexWrap": "wrap",
                    "marginTop": "20px",
                    "alignItems": "stretch"
                }
            ),

            html.Div(
                [
                    html.P(
                        "ESCOPO DA ANÁLISE",
                        style={
                            "fontWeight": "bold",
                            "fontSize": "12px",
                            "color": PRETO
                        }
                    ),

                    html.P(
                        f"Período histórico disponível: {periodoHistorico}.",
                        style={
                            "fontSize": "13px",
                            "color": TEXTO
                        }
                    ),

                    html.P(
                        "Status: ranking quantitativo preliminar. "
                        "As quantidades fracionadas podem decorrer "
                        "de rateio e ainda precisam ser validadas. "
                        "Os valores representam quantidades registradas, "
                        "não necessariamente unidades comerciais "
                        "efetivamente vendidas.",
                        style={
                            "fontSize": "13px",
                            "color": "#555555",
                            "lineHeight": "1.6",
                            "marginBottom": "0"
                        }
                    )
                ],
                style={
                    "backgroundColor": BRANCO,
                    "padding": "20px",
                    "borderRadius": "8px",
                    "marginTop": "25px",
                    "border": "1px solid #E5E5E5"
                }
            ),

            html.H2(
                "Rankings de desempenho",
                style={
                    "color": PRETO,
                    "marginTop": "35px"
                }
            ),

            html.P(
                "Comparação dos dez produtos de maior e menor "
                "desempenho em cada indicador.",
                style={
                    "color": "#777777",
                    "fontSize": "13px"
                }
            ),

            html.H3(
                "Desempenho por faturamento",
                style={
                    "color": PRETO,
                    "marginTop": "25px"
                }
            ),

            html.Div(
                [
                    criarGraficoRanking(
                        rankings["top10_faturamento"],
                        "Vendas_Restaurante_R$",
                        "10 maiores faturamentos",
                        "#287A3D",
                        "moeda"
                    ),

                    criarGraficoRanking(
                        rankings["bottom10_faturamento"],
                        "Vendas_Restaurante_R$",
                        "10 menores faturamentos",
                        "#A87500",
                        "moeda"
                    )
                ],
                id="graficos-faturamento",
                style={
                    "display": "grid",
                    "gridTemplateColumns": "repeat(2, minmax(0, 1fr))",
                    "gap": "20px",
                    "marginTop": "15px"
                }
            ),

            html.H3(
                "Desempenho por quantidade registrada",
                style={
                    "color": PRETO,
                    "marginTop": "35px"
                }
            ),

            html.Div(
                [
                    criarGraficoRanking(
                        rankings["top10_quantidade"],
                        "Quantidade",
                        "10 maiores quantidades registradas",
                        "#287A3D",
                        "quantidade"
                    ),

                    criarGraficoRanking(
                        rankings["bottom10_quantidade"],
                        "Quantidade",
                        "10 menores quantidades registradas",
                        "#A87500",
                        "quantidade"
                    )
                ],
                id="graficos-quantidade",
                style={
                    "display": "grid",
                    "gridTemplateColumns": "repeat(2, minmax(0, 1fr))",
                    "gap": "20px",
                    "marginTop": "15px"
                }
            ),

            html.Div(
                [
                    html.P(
                        "OBSERVAÇÃO METODOLÓGICA",
                        style={
                            "fontWeight": "bold",
                            "fontSize": "12px",
                            "color": PRETO
                        }
                    ),

                    html.P(
                        "Os rankings utilizam a base histórica integral "
                        "e excluem registros não elegíveis para ranking "
                        "individual e repasses do clube. As quantidades "
                        "são preliminares e dependem da validação do "
                        "rateio. Os rankings exibem dez produtos; "
                        "quando houver empate no limite, a seleção "
                        "poderá apresentar apenas parte dos empatados.",
                        style={
                            "fontSize": "13px",
                            "color": TEXTO,
                            "lineHeight": "1.6",
                            "marginBottom": "0"
                        }
                    )
                ],
                style={
                    "backgroundColor": BRANCO,
                    "padding": "20px",
                    "borderRadius": "8px",
                    "marginTop": "30px",
                    "border": "1px solid #E5E5E5"
                }
            )
        ]
    )


def paginaProduto(id, **kwargs):

    produto = chavesProdutos.get(str(id))

    if produto is None:
        return html.Div(
            [
                html.H1(
                    "Produto não encontrado",
                    style={"color": PRETO}
                ),

                html.P(
                    "Não foi possível localizar o produto solicitado.",
                    style={"color": TEXTO}
                ),

                dcc.Link(
                    "Voltar à análise de produtos",
                    href="/produtos",
                    style={
                        "color": VERMELHO,
                        "fontWeight": "bold"
                    }
                )
            ]
        )

    chaves = mapaProdutos[produto]

    baseProduto = df[
        df["ChaveProduto"].isin(chaves)
    ].copy()

    if baseProduto.empty:
        return html.Div(
            [
                html.H1("Não existem registros para este produto."),
                dcc.Link("Voltar à análise de produtos", href="/produtos")
            ]
        )

    faturamento = baseProduto["Vendas_Restaurante_R$"].sum()
    quantidade = baseProduto["Quantidade"].sum()
    registros = len(baseProduto)
    dias = baseProduto["Data"].nunique()

    dataInicialProduto = baseProduto["Data"].min().strftime("%d/%m/%Y")
    dataFinalProduto = baseProduto["Data"].max().strftime("%d/%m/%Y")

    return html.Div(
        [
            html.P(
                "ANÁLISE INDIVIDUAL",
                style={
                    "color": VERMELHO,
                    "fontWeight": "bold",
                    "fontSize": "12px",
                    "letterSpacing": "2px"
                }
            ),

            html.H1(
                produto,
                style={"color": PRETO}
            ),

            html.P(
                "Histórico consolidado de todas as chaves "
                "associadas a este produto.",
                style={"color": "#777777"}
            ),

            html.Div(
                [
                    criarCartao(
                        "FATURAMENTO HISTÓRICO",
                        formatarMoeda(faturamento),
                        "Receita própria registrada"
                    ),

                    criarCartao(
                        "QUANTIDADE REGISTRADA",
                        formatarQuantidade(quantidade),
                        "Quantidade acumulada na base"
                    ),

                    criarCartao(
                        "REGISTROS",
                        formatarNumero(registros),
                        "Linhas associadas ao produto"
                    ),

                    criarCartao(
                        "DIAS COM REGISTRO",
                        formatarNumero(dias),
                        "Dias distintos no histórico"
                    )
                ],
                style={
                    "display": "grid",
                    "gridTemplateColumns": "repeat(2, minmax(0, 1fr))",
                    "gap": "20px",
                    "marginTop": "25px"
                }
            ),

            html.Div(
                [
                    html.H3(
                        "Identificação do produto",
                        style={"color": PRETO}
                    ),

                    html.P(
                        f"Chaves associadas: {', '.join(chaves)}",
                        style={
                            "color": TEXTO,
                            "fontSize": "13px"
                        }
                    ),

                    html.P(
                        f"Período: {dataInicialProduto} a {dataFinalProduto}",
                        style={
                            "color": TEXTO,
                            "fontSize": "13px"
                        }
                    )
                ],
                style={
                    "backgroundColor": BRANCO,
                    "padding": "25px",
                    "borderRadius": "8px",
                    "marginTop": "25px",
                    "border": "1px solid #E5E5E5"
                }
            ),

            html.Div(
                [
                    dcc.Link(
                        "← Voltar à análise de produtos",
                        href="/produtos",
                        style={
                            "color": VERMELHO,
                            "fontWeight": "bold",
                            "textDecoration": "none"
                        }
                    )
                ],
                style={"marginTop": "25px"}
            )
        ]
    )


def paginaMetodologia(**kwargs):

    totalRegistros = len(df)
    totalProdutos = df["Produto"].nunique()
    totalCategorias = df["Categoria_Mapeada"].nunique()

    dataInicial = dataMinima.strftime("%d/%m/%Y")
    dataFinal = dataMaxima.strftime("%d/%m/%Y")

    faturamentoTotal = df["Vendas_Restaurante_R$"].sum()

    quantidadeTotal = df["Quantidade"].sum()

    def criarSecao(numero, titulo, conteudo):

        return html.Div(
            [
                html.Div(
                    [
                        html.Div(
                            numero,
                            style={
                                "backgroundColor": VERMELHO,
                                "color": BRANCO,
                                "width": "38px",
                                "height": "38px",
                                "borderRadius": "50%",
                                "display": "flex",
                                "alignItems": "center",
                                "justifyContent": "center",
                                "fontWeight": "bold",
                                "flexShrink": "0"
                            }
                        ),

                        html.H3(
                            titulo,
                            style={
                                "color": PRETO,
                                "margin": "0",
                                "fontSize": "18px"
                            }
                        )
                    ],
                    style={
                        "display": "flex",
                        "alignItems": "center",
                        "gap": "14px",
                        "marginBottom": "18px"
                    }
                ),

                html.Div(
                    conteudo,
                    style={
                        "color": TEXTO,
                        "fontSize": "13px",
                        "lineHeight": "1.8"
                    }
                )
            ],
            style={
                "backgroundColor": BRANCO,
                "padding": "25px",
                "borderRadius": "8px",
                "border": "1px solid #E5E5E5",
                "marginBottom": "20px"
            }
        )

    def criarDestaque(titulo, valor, descricao):

        return html.Div(
            [
                html.P(
                    titulo,
                    style={
                        "fontSize": "10px",
                        "fontWeight": "bold",
                        "color": "#777777",
                        "letterSpacing": "1px"
                    }
                ),

                html.H2(
                    valor,
                    style={
                        "color": VERMELHO,
                        "fontSize": "23px",
                        "margin": "10px 0"
                    }
                ),

                html.P(
                    descricao,
                    style={
                        "fontSize": "11px",
                        "color": "#777777",
                        "margin": "0"
                    }
                )
            ],
            style={
                "backgroundColor": CINZA,
                "padding": "18px",
                "borderRadius": "8px",
                "borderLeft": f"3px solid {VERMELHO}"
            }
        )

    return html.Div(
        [
            html.Div(
                [
                    html.P(
                        "DOCUMENTAÇÃO DO PROJETO",
                        style={
                            "color": VERMELHO,
                            "fontSize": "11px",
                            "fontWeight": "bold",
                            "letterSpacing": "2px"
                        }
                    ),

                    html.H1(
                        "Metodologia",
                        style={
                            "color": PRETO,
                            "marginBottom": "10px"
                        }
                    ),

                    html.P(
                        "Esta página apresenta a origem dos dados, "
                        "os procedimentos de organização, os critérios "
                        "de cálculo dos indicadores, as regras de "
                        "navegação e as limitações consideradas na "
                        "análise comercial do Ariús.",
                        style={
                            "color": "#777777",
                            "fontSize": "14px",
                            "lineHeight": "1.7",
                            "maxWidth": "850px"
                        }
                    )
                ],
                style={"marginBottom": "25px"}
            ),

            html.Div(
                [
                    criarDestaque(
                        "REGISTROS ANALISADOS",
                        formatarNumero(totalRegistros),
                        "Linhas presentes na base consolidada"
                    ),

                    criarDestaque(
                        "PRODUTOS IDENTIFICADOS",
                        formatarNumero(totalProdutos),
                        "Produtos distintos registrados"
                    ),

                    criarDestaque(
                        "CATEGORIAS",
                        formatarNumero(totalCategorias),
                        "Categorias mapeadas na base"
                    ),

                    criarDestaque(
                        "PERÍODO ANALISADO",
                        f"{dataInicial} a {dataFinal}",
                        "Intervalo temporal disponível"
                    )
                ],
                style={
                    "display": "grid",
                    "gridTemplateColumns": "repeat(4, minmax(0, 1fr))",
                    "gap": "15px",
                    "marginBottom": "25px"
                }
            ),

            criarSecao(
                "01",
                "Origem e estrutura dos dados",
                [
                    html.P(
                        "A análise foi desenvolvida a partir dos "
                        "registros comerciais disponibilizados pelo "
                        "restaurante Ariús e organizados em uma base "
                        "consolidada para exploração e acompanhamento "
                        "do desempenho comercial."
                    ),

                    html.P(
                        "A estrutura reúne informações relacionadas "
                        "às datas das operações, aos produtos, às "
                        "categorias, às quantidades registradas, aos "
                        "valores de venda e aos custos."
                    ),

                    html.P(
                        "Entre os campos utilizados estão Data, Produto, "
                        "Categoria_Mapeada, Quantidade, Val. Total, "
                        "Cust. Tot, Vendas_Restaurante_R$, EhDomingo, "
                        "EhRepasseClube e Elegivel_Ranking_Individual."
                    ),

                    html.P(
                        f"A versão atual contempla "
                        f"{formatarNumero(totalRegistros)} registros, "
                        f"distribuídos entre {dataInicial} e {dataFinal}, "
                        f"com faturamento próprio acumulado de "
                        f"{formatarMoeda(faturamentoTotal)}."
                    )
                ]
            ),

            criarSecao(
                "02",
                "Tratamento e organização dos dados",
                [
                    html.P(
                        "O carregamento da base é realizado pelo "
                        "módulo dados.py, responsável pela leitura "
                        "do arquivo consolidado e pela preparação "
                        "dos campos utilizados na aplicação."
                    ),

                    html.P(
                        "As informações são organizadas em formato "
                        "tabular, permitindo a aplicação de filtros, "
                        "agrupamentos, cálculos e comparações."
                    ),

                    html.P(
                        "As datas são convertidas para permitir "
                        "operações temporais. Os campos financeiros "
                        "e quantitativos são preparados para cálculos "
                        "numéricos e os campos de identificação são "
                        "utilizados para agrupar produtos e categorias."
                    ),

                    html.P(
                        "O dashboard utiliza também informações "
                        "auxiliares para identificar domingos, "
                        "repasses do clube e registros elegíveis "
                        "para os rankings individuais."
                    ),

                    html.P(
                        "Os valores originais de quantidade são "
                        "preservados para as análises. Não é realizado "
                        "arredondamento ou redistribuição adicional "
                        "das quantidades pelo dashboard."
                    )
                ]
            ),

            criarSecao(
                "03",
                "Indicadores e critérios de cálculo",
                [
                    html.H4(
                        "Faturamento próprio",
                        style={"color": PRETO}
                    ),

                    html.P(
                        "Calculado pela soma da coluna "
                        "Vendas_Restaurante_R$. Representa a receita "
                        "atribuída ao restaurante conforme os "
                        "registros disponíveis na base."
                    ),

                    html.H4(
                        "Quantidade registrada",
                        style={"color": PRETO}
                    ),

                    html.P(
                        "Calculada pela soma da coluna Quantidade. "
                        "Representa o volume quantitativo registrado "
                        "na base, incluindo eventuais valores "
                        "fracionados."
                    ),

                    html.H4(
                        "Registros de vendas",
                        style={"color": PRETO}
                    ),

                    html.P(
                        "Representa a quantidade de linhas presentes "
                        "no conjunto de dados após a aplicação dos "
                        "filtros selecionados."
                    ),

                    html.H4(
                        "Produtos distintos",
                        style={"color": PRETO}
                    ),

                    html.P(
                        "Corresponde à contagem de nomes de produtos "
                        "únicos presentes no resultado filtrado."
                    ),

                    html.H4(
                        "Comparação histórica de produtos",
                        style={"color": PRETO}
                    ),

                    html.P(
                        "Compara os resultados acumulados dos produtos "
                        "ao longo do histórico disponível. A análise "
                        "considera a quantidade registrada e permite "
                        "identificar os maiores e menores resultados "
                        "quantitativos."
                    ),

                    html.H4(
                        "Rankings por faturamento",
                        style={"color": PRETO}
                    ),

                    html.P(
                        "Organizam os produtos de acordo com a soma "
                        "dos valores registrados em "
                        "Vendas_Restaurante_R$, apresentando os dez "
                        "maiores e os dez menores resultados."
                    ),

                    html.H4(
                        "Rankings por quantidade",
                        style={"color": PRETO}
                    ),

                    html.P(
                        "Organizam os produtos conforme a soma da "
                        "coluna Quantidade, apresentando os dez "
                        "maiores e os dez menores resultados "
                        "registrados."
                    ),

                    html.H4(
                        "Meta de faturamento aos domingos",
                        style={"color": PRETO}
                    ),

                    html.P(
                        "Compara o faturamento próprio registrado "
                        "em cada domingo com a meta definida pelo "
                        "usuário. Os resultados são classificados "
                        "em acima, igual ou abaixo da meta."
                    ),

                    html.P(
                        "O percentual de atingimento apresentado "
                        "corresponde à proporção de domingos cujo "
                        "faturamento superou a meta definida. "
                        "Domingos sem registros não devem ser "
                        "interpretados automaticamente como dias "
                        "de faturamento zero."
                    ),

                    html.H4(
                        "Simulação de cenários",
                        style={"color": PRETO}
                    ),

                    html.P(
                        "A simulação utiliza o faturamento histórico "
                        "dos produtos elegíveis selecionados e aplica "
                        "hipóteses alternativas de crescimento. "
                        "O resultado representa cenários hipotéticos, "
                        "não previsões garantidas de faturamento."
                    )
                ]
            ),

            criarSecao(
                "04",
                "Identificação dos produtos e quantidades fracionadas",
                [
                    html.P(
                        "A identificação dos produtos considera os "
                        "campos Produto e ChaveProduto. Um mesmo "
                        "nome comercial pode estar associado a "
                        "mais de uma chave na base."
                    ),

                    html.P(
                        "Na página de detalhes, as chaves associadas "
                        "ao mesmo nome de produto são consolidadas "
                        "para apresentar uma visão histórica conjunta."
                    ),

                    html.P(
                        "A base apresenta registros com quantidades "
                        "fracionadas. A origem e a regra específica "
                        "de geração desses valores não foram "
                        "confirmadas integralmente."
                    ),

                    html.P(
                        "Esses valores são mantidos conforme "
                        "registrados na fonte, sem arredondamento "
                        "ou redistribuição adicional realizada "
                        "pelo dashboard."
                    ),

                    html.P(
                        "Por esse motivo, os resultados quantitativos "
                        "devem ser interpretados como quantidades "
                        "registradas na base, e não automaticamente "
                        "como unidades comerciais inteiras "
                        "efetivamente vendidas."
                    ),

                    html.P(
                        "Essa limitação merece atenção principalmente "
                        "na interpretação de produtos com quantidades "
                        "acumuladas muito pequenas ou em posições "
                        "extremas dos rankings."
                    )
                ]
            ),

            criarSecao(
                "05",
                "Filtros e navegação",
                [
                    html.P(
                        "A página Visão Geral disponibiliza três "
                        "dimensões principais de filtragem: período, "
                        "categoria e produto."
                    ),

                    html.P(
                        "Os cartões de indicadores principais são "
                        "atualizados conforme a combinação dos filtros "
                        "selecionados, permitindo observar o "
                        "faturamento próprio, o número de registros "
                        "e a quantidade de produtos distintos."
                    ),

                    html.P(
                        "A meta de faturamento por domingo permite "
                        "alterar o objetivo utilizado na comparação "
                        "do desempenho dominical."
                    ),

                    html.P(
                        "As seleções são representadas na URL, "
                        "permitindo preservar o contexto da consulta "
                        "durante a navegação entre as páginas "
                        "principais e compartilhar o endereço "
                        "da consulta."
                    ),

                    html.P(
                        "A página Análise de Produtos utiliza "
                        "o histórico integral disponível para "
                        "construir os rankings. Portanto, esses "
                        "rankings não devem ser interpretados "
                        "como resultados restritos aos filtros "
                        "da Visão Geral."
                    ),

                    html.P(
                        "A página individual apresenta os indicadores "
                        "consolidados das chaves associadas ao produto "
                        "selecionado."
                    )
                ]
            ),

            criarSecao(
                "06",
                "Cenários e interpretação gerencial",
                [
                    html.P(
                        "A simulação de cenários permite avaliar "
                        "como hipóteses de crescimento poderiam "
                        "alterar o faturamento associado aos "
                        "produtos elegíveis."
                    ),

                    html.P(
                        "O cenário base representa a referência "
                        "histórica utilizada pelo cálculo. As "
                        "alternativas aplicam percentuais hipotéticos "
                        "de crescimento sobre a receita considerada."
                    ),

                    html.P(
                        "Os resultados devem ser utilizados como "
                        "instrumento de análise e planejamento, "
                        "não como garantia de desempenho futuro."
                    ),

                    html.P(
                        "A interpretação dos cenários deve considerar "
                        "fatores operacionais e comerciais que não "
                        "são necessariamente incorporados ao cálculo, "
                        "como disponibilidade de estoque, capacidade "
                        "de produção, sazonalidade, demanda e "
                        "comportamento dos clientes."
                    )
                ]
            ),

            criarSecao(
                "07",
                "Limitações e cuidados na interpretação",
                [
                    html.P(
                        "Os resultados dependem da qualidade, "
                        "da completude e da consistência dos registros "
                        "disponíveis nos arquivos de origem."
                    ),

                    html.P(
                        "A existência de quantidades fracionadas "
                        "recomenda cautela na interpretação dos "
                        "rankings quantitativos, pois a regra "
                        "responsável pela geração desses valores "
                        "não foi integralmente validada."
                    ),

                    html.P(
                        "O faturamento próprio é calculado com base "
                        "na coluna Vendas_Restaurante_R$ e não deve "
                        "ser confundido automaticamente com o valor "
                        "total de todos os registros."
                    ),

                    html.P(
                        "Os rankings apresentam uma perspectiva "
                        "histórica quantitativa e financeira. "
                        "Eles não consideram isoladamente fatores "
                        "como margem de contribuição, desperdício, "
                        "sazonalidade, disponibilidade de estoque "
                        "ou estratégia comercial."
                    ),

                    html.P(
                        "A posição de um produto no ranking não "
                        "deve ser utilizada isoladamente para "
                        "determinar sua permanência ou retirada "
                        "do cardápio."
                    ),

                    html.P(
                        "Empates próximos ao limite de um ranking "
                        "podem não ser apresentados integralmente "
                        "quando a seleção retorna apenas dez "
                        "produtos."
                    ),

                    html.P(
                        "Portanto, os indicadores devem apoiar "
                        "a tomada de decisão gerencial, mas não "
                        "substituir uma análise operacional e "
                        "financeira mais abrangente."
                    )
                ]
            ),

            criarSecao(
                "08",
                "Recomendações de uso",
                [
                    html.P(
                        "Utilize os filtros da Visão Geral para "
                        "investigar períodos, categorias e produtos "
                        "específicos."
                    ),

                    html.P(
                        "Compare o desempenho dominical com a "
                        "meta estabelecida e observe a frequência "
                        "de atingimento do objetivo."
                    ),

                    html.P(
                        "Consulte os rankings como instrumentos "
                        "de identificação de padrões históricos, "
                        "considerando as limitações das quantidades "
                        "registradas."
                    ),

                    html.P(
                        "Utilize a simulação de cenários para "
                        "explorar hipóteses de crescimento e "
                        "apoiar discussões de planejamento."
                    ),

                    html.P(
                        "Sempre que necessário, complemente os "
                        "resultados com informações operacionais, "
                        "financeiras e comerciais do restaurante."
                    )
                ]
            ),

            html.Div(
                [
                    html.P(
                        "CONSIDERAÇÃO FINAL",
                        style={
                            "color": VERMELHO,
                            "fontWeight": "bold",
                            "fontSize": "11px",
                            "letterSpacing": "1px"
                        }
                    ),

                    html.H3(
                        "Dados transformados em informação para decisões.",
                        style={
                            "color": PRETO,
                            "fontSize": "20px",
                            "marginBottom": "10px"
                        }
                    ),

                    html.P(
                        "O dashboard Ariús foi desenvolvido para "
                        "organizar informações comerciais, facilitar "
                        "a identificação de padrões e apoiar o "
                        "acompanhamento do desempenho do restaurante. "
                        "Sua utilização deve considerar os critérios "
                        "metodológicos, as hipóteses de simulação "
                        "e as limitações apresentadas nesta documentação.",
                        style={
                            "color": TEXTO,
                            "fontSize": "13px",
                            "lineHeight": "1.8",
                            "marginBottom": "0"
                        }
                    )
                ],
                style={
                    "backgroundColor": "#F9EEEE",
                    "padding": "25px",
                    "borderRadius": "8px",
                    "borderLeft": f"5px solid {VERMELHO}",
                    "marginTop": "25px",
                    "marginBottom": "20px"
                }
            ),

            html.P(
                "ARIÚS | INTELIGÊNCIA DE VENDAS",
                style={
                    "textAlign": "center",
                    "fontSize": "10px",
                    "letterSpacing": "2px",
                    "color": "#999999",
                    "padding": "15px"
                }
            )
        ]
    )

register_page(
    "visao_geral",
    path="/",
    name="Visão geral",
    layout=paginaInicial
)

register_page(
    "produtos",
    path="/produtos",
    name="Análise de produtos",
    layout=paginaProdutos
)

register_page(
    "metodologia",
    path="/metodologia",
    name="Metodologia",
    layout=paginaMetodologia
)

register_page(
    "produto_detalhe",
    path_template="/produto/<id>",
    name="Detalhes do produto",
    layout=lambda id, **kwargs: paginaProduto(id, **kwargs)
)


app.layout = html.Div(
    [
        dcc.Location(
            id="url",
            refresh="callback-nav"
        ),

        html.Button(
            "☰",
            id="menu-toggle",
            n_clicks=0,
            className="menu-toggle",
            title="Abrir ou fechar menu",
            **{"aria-label": "Abrir ou fechar menu"}
        ),

        sidebar,

        html.Div(
            page_container,
            id="conteudo",
            className="conteudo-app"
        )
    ],
    className="app-shell"
)


@app.callback(
    Output("sidebar", "className"),
    Output("menu-toggle", "className"),
    Input("menu-toggle", "n_clicks"),
    Input("url", "pathname"),
    State("sidebar", "className")
)
def controlarMenu(nClicks, pathname, classeAtual):

    if ctx.triggered_id == "url":
        return "sidebar", "menu-toggle"

    if ctx.triggered_id == "menu-toggle":

        if "sidebar-open" in (classeAtual or ""):
            return "sidebar", "menu-toggle"

        return (
            "sidebar sidebar-open",
            "menu-toggle menu-toggle-open"
        )

    return "sidebar", "menu-toggle"


@app.callback(
    Output("url", "pathname"),
    Input("abrir-produto-detalhe", "n_clicks", allow_optional=True),
    State("seletor-produto-detalhe", "value", allow_optional=True),
    prevent_initial_call=True
)
def abrirPaginaProduto(nClicks, identificador):

    if not nClicks or not identificador:
        return no_update

    return f"/produto/{identificador}"


@app.callback(
    Output("card-meta-domingo", "children"),
    Input("meta-domingo", "value", allow_optional=True),
    Input("filtro-periodo", "start_date", allow_optional=True),
    Input("filtro-periodo", "end_date", allow_optional=True)
)
def atualizarCardMeta(meta, dataInicio, dataFim):

    if meta is None or dataInicio is None or dataFim is None:
        return no_update

    baseMeta = filtrarPorPeriodo(
        df,
        dataInicio,
        dataFim
    )

    resultado = indicadorMetaDomingo(
        baseMeta,
        meta
    )

    totalDomingos = resultado["total_domingos"]
    acima = resultado["acima"]
    iguais = resultado["iguais"]
    abaixo = resultado["abaixo"]
    percentual = resultado["percentual_acima"]
    datasAcima = resultado["datas_acima"]

    if meta == 10000:
        nomeCenario = "CENÁRIO BASE"

    elif meta == 6000:
        nomeCenario = "ALTERNATIVA 1"

    elif meta == 12000:
        nomeCenario = "ALTERNATIVA 2"

    else:
        nomeCenario = "META PERSONALIZADA"

    if totalDomingos == 0:

        interpretacao = (
            "Não existem domingos com registros no período selecionado. "
            "Não é possível avaliar o atingimento da meta."
        )

        percentualTexto = "N/D"

    else:

        percentualTexto = formatarPercentual(percentual)

        if percentual >= 70:

            interpretacao = (
                "O restaurante apresentou bom desempenho em relação "
                "à meta, superando o objetivo em pelo menos 70% "
                "dos domingos analisados."
            )

        elif percentual >= 40:

            interpretacao = (
                "O resultado demonstra atingimento parcial da meta. "
                "É importante acompanhar os domingos abaixo do objetivo "
                "e identificar oportunidades de melhoria."
            )

        else:

            interpretacao = (
                "Poucos domingos superaram a meta estabelecida. "
                "Recomenda-se analisar os fatores que influenciam "
                "o faturamento e desenvolver ações comerciais."
            )

    if datasAcima:

        textoDatas = (
            "Domingos acima da meta: "
            + ", ".join(datasAcima)
        )

    else:

        textoDatas = (
            "Nenhum domingo superou a meta no período analisado."
        )

    return html.Div(
        [
            html.Div(
                [
                    html.P(
                        nomeCenario,
                        style={
                            "color": VERMELHO,
                            "fontSize": "11px",
                            "fontWeight": "bold",
                            "letterSpacing": "1.5px",
                            "marginBottom": "5px"
                        }
                    ),

                    html.H2(
                        formatarMoeda(meta),
                        style={
                            "color": PRETO,
                            "fontSize": "28px",
                            "margin": "5px 0"
                        }
                    ),

                    html.P(
                        "Meta de faturamento por domingo",
                        style={
                            "color": "#777777",
                            "fontSize": "13px"
                        }
                    )
                ],
                style={"marginBottom": "20px"}
            ),

            html.Div(
                [
                    html.Div(
                        [
                            html.P(
                                "DOMINGOS ANALISADOS",
                                style={
                                    "fontSize": "10px",
                                    "color": "#777777",
                                    "fontWeight": "bold"
                                }
                            ),

                            html.H2(
                                formatarNumero(totalDomingos),
                                style={"color": PRETO}
                            )
                        ],
                        style={
                            "backgroundColor": CINZA,
                            "padding": "18px",
                            "borderRadius": "8px",
                            "flex": "1"
                        }
                    ),

                    html.Div(
                        [
                            html.P(
                                "ACIMA DA META",
                                style={
                                    "fontSize": "10px",
                                    "color": "#777777",
                                    "fontWeight": "bold"
                                }
                            ),

                            html.H2(
                                formatarNumero(acima),
                                style={"color": VERMELHO}
                            )
                        ],
                        style={
                            "backgroundColor": CINZA,
                            "padding": "18px",
                            "borderRadius": "8px",
                            "flex": "1"
                        }
                    ),

                    html.Div(
                        [
                            html.P(
                                "IGUAIS À META",
                                style={
                                    "fontSize": "10px",
                                    "color": "#777777",
                                    "fontWeight": "bold"
                                }
                            ),

                            html.H2(
                                formatarNumero(iguais),
                                style={"color": PRETO}
                            )
                        ],
                        style={
                            "backgroundColor": CINZA,
                            "padding": "18px",
                            "borderRadius": "8px",
                            "flex": "1"
                        }
                    ),

                    html.Div(
                        [
                            html.P(
                                "ABAIXO DA META",
                                style={
                                    "fontSize": "10px",
                                    "color": "#777777",
                                    "fontWeight": "bold"
                                }
                            ),

                            html.H2(
                                formatarNumero(abaixo),
                                style={"color": PRETO}
                            )
                        ],
                        style={
                            "backgroundColor": CINZA,
                            "padding": "18px",
                            "borderRadius": "8px",
                            "flex": "1"
                        }
                    )
                ],
                style={
                    "display": "flex",
                    "gap": "15px",
                    "flexWrap": "wrap"
                }
            ),

            html.Div(
                [
                    html.P(
                        "PERCENTUAL DE DOMINGOS ACIMA DA META",
                        style={
                            "fontSize": "11px",
                            "fontWeight": "bold",
                            "color": "#777777"
                        }
                    ),

                    html.H2(
                        percentualTexto,
                        style={
                            "fontSize": "30px",
                            "color": VERMELHO,
                            "margin": "5px 0"
                        }
                    ),

                    html.P(
                        interpretacao,
                        style={
                            "fontSize": "13px",
                            "color": TEXTO,
                            "lineHeight": "1.6"
                        }
                    ),

                    html.P(
                        textoDatas,
                        style={
                            "fontSize": "12px",
                            "color": "#777777",
                            "lineHeight": "1.6"
                        }
                    )
                ],
                style={
                    "backgroundColor": BRANCO,
                    "padding": "20px",
                    "borderRadius": "8px",
                    "borderLeft": f"4px solid {VERMELHO}",
                    "marginTop": "20px"
                }
            )
        ]
    )


@app.callback(
    Output("link-visao-geral", "href"),
    Output("link-produtos", "href"),
    Output("link-metodologia", "href"),
    Input("url", "search"),
    Input("filtro-periodo", "start_date", allow_optional=True),
    Input("filtro-periodo", "end_date", allow_optional=True),
    Input("filtro-categoria", "value", allow_optional=True),
    Input("filtro-produto", "value", allow_optional=True)
)
def atualizarLinksComFiltros(
    search,
    dataInicio,
    dataFim,
    categoriasSelecionadas,
    produtosSelecionados
):

    if ctx.triggered_id == "url" or not ctx.triggered:
        query = (search or "").lstrip("?")

    else:

        parametros = {}

        if dataInicio:
            parametros["inicio"] = dataInicio

        if dataFim:
            parametros["fim"] = dataFim

        if categoriasSelecionadas:
            parametros["categoria"] = categoriasSelecionadas

        if produtosSelecionados:
            parametros["produto"] = produtosSelecionados

        query = urlencode(parametros, doseq=True)

    sufixo = f"?{query}" if query else ""

    return (
        f"/{sufixo}",
        f"/produtos{sufixo}",
        f"/metodologia{sufixo}"
    )


@app.callback(
    Output("cartoes-principais", "children"),
    Input("filtro-periodo", "start_date", allow_optional=True),
    Input("filtro-periodo", "end_date", allow_optional=True),
    Input("filtro-categoria", "value", allow_optional=True),
    Input("filtro-produto", "value", allow_optional=True)
)
def atualizarCartoesPrincipais(
    dataInicio,
    dataFim,
    categoriasSelecionadas,
    produtosSelecionados
):

    if dataInicio is None or dataFim is None:
        return no_update

    base = filtrarPorPeriodo(
        df,
        dataInicio,
        dataFim
    )

    if categoriasSelecionadas:
        base = base[
            base["Categoria_Mapeada"].isin(categoriasSelecionadas)
        ]

    if produtosSelecionados:
        base = base[
            base["Produto"].isin(produtosSelecionados)
        ]

    totalVendasFiltrado = base["Vendas_Restaurante_R$"].sum()
    totalRegistrosFiltrado = len(base)
    totalProdutosFiltrado = base["Produto"].nunique()

    return [
        criarCartao(
            "FATURAMENTO PRÓPRIO",
            formatarMoeda(totalVendasFiltrado),
            "Receita registrada para o restaurante"
        ),

        criarCartao(
            "REGISTROS DE VENDAS",
            formatarNumero(totalRegistrosFiltrado),
            "Linhas registradas na base filtrada"
        ),

        criarCartao(
            "PRODUTOS CADASTRADOS",
            formatarNumero(totalProdutosFiltrado),
            "Produtos distintos no resultado filtrado"
        )
    ]


@app.callback(
    Output("resultado-cenarios", "children"),
    Input("seletor-produtos-cenarios", "value")
)
def atualizarCenarios(produtosSelecionados):

    resultado = simulacaoCenariosVendas(
        df,
        produtosSelecionados or None
    )

    cenarios = [
        resultado["cenario_base"],
        resultado["alternativa_1"],
        resultado["alternativa_2"]
    ]

    cards = []

    for cenario in cenarios:

        cards.append(
            html.Div(
                [
                    html.P(
                        cenario["nome"],
                        style={
                            "fontSize": "12px",
                            "fontWeight": "bold",
                            "color": "#777777"
                        }
                    ),

                    html.H2(
                        formatarMoeda(
                            cenario["faturamento_simulado"]
                        ),
                        style={
                            "color": VERMELHO,
                            "fontSize": "23px"
                        }
                    ),

                    html.P(
                        f'Acréscimo: {formatarMoeda(cenario["incremento"])}',
                        style={
                            "fontSize": "12px",
                            "color": TEXTO
                        }
                    ),

                    html.P(
                        f'Aumento hipotético: '
                        f'{formatarPercentual(cenario["percentual"])}',
                        style={
                            "fontSize": "12px",
                            "color": "#777777"
                        }
                    )
                ],
                style={
                    "backgroundColor": CINZA,
                    "padding": "20px",
                    "borderRadius": "8px",
                    "borderTop": f"4px solid {VERMELHO}",
                    "minWidth": "200px",
                    "flex": "1"
                }
            )
        )

    dadosGrafico = pd.DataFrame([
        {
            "Cenário": cenario["nome"],
            "Faturamento": cenario["faturamento_simulado"]
        }
        for cenario in cenarios
    ])

    figura = px.bar(
        dadosGrafico,
        x="Cenário",
        y="Faturamento",
        text="Faturamento",
        color_discrete_sequence=[VERMELHO]
    )

    figura.update_traces(
        texttemplate="R$ %{y:,.2f}",
        textposition="outside",
        cliponaxis=False
    )

    figura.update_layout(
        title="Comparação do faturamento por cenário",
        plot_bgcolor=BRANCO,
        paper_bgcolor=BRANCO,
        font={"family": "Arial", "color": TEXTO},
        yaxis_title="Faturamento (R$)",
        xaxis_title="",
        showlegend=False,
        margin={"l": 20, "r": 20, "t": 65, "b": 30}
    )

    return html.Div(
        [
            html.Div(
                cards,
                style={
                    "display": "flex",
                    "gap": "15px",
                    "flexWrap": "wrap"
                }
            ),

            dcc.Graph(
                figure=figura,
                config={"displayModeBar": False}
            ),

            html.P(
                f'A simulação considera {resultado["quantidade_produtos"]} '
                'produto(s) elegível(is). Os percentuais representam '
                'hipóteses de crescimento, não previsões. O faturamento '
                'base permanece integral; o acréscimo é calculado '
                'sobre a receita dos produtos selecionados.',
                style={
                    "fontSize": "12px",
                    "color": "#777777",
                    "lineHeight": "1.6"
                }
            )
        ]
    )


if __name__ == "__main__":
    app.run(debug=True)
