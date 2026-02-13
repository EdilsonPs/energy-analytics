import streamlit as st
import requests
import pandas as pd
import altair as alt
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo


if "ultimo_carregamento" not in st.session_state:
    st.session_state.ultimo_carregamento = None

API_BASE = "https://energy-analytics-api.onrender.com"


status = "online"  # vindo da sua verificação
agora = datetime.now(ZoneInfo("America/Sao_Paulo")).strftime("%H:%M:%S")


col1, col2 = st.columns(2)

col1.metric("Status API", "Deploy ✅" if status == "online" else "Offline")
col2.metric("Última verificação", agora)

with st.expander("⚙ Pipeline de dados"):
    st.markdown("""
**Fonte:** API REST construída em FastAPI  
**Hospedagem:** Render (cloud)  
**Formato:** JSON  
**Transformação:** pandas  
**Uso:** previsão de série temporal""")  

 
    st.info("""
Este dashboard consome dados em tempo real via API REST desenvolvida em FastAPI.
A arquitetura separa ingestão, processamento e modelagem,
permitindo escalabilidade e manutenção independente.
""")
    st.markdown(""" ⚠ **Observação:** por estar em instância gratuita no Render, o primeiro acesso após período de inatividade pode levar cerca de **30–60 segundos** enquanto o serviço é inicializado.
""")
    st.markdown("""
📡 **FastAPI (Render Cloud) → Processamento pandas → Modelo Prophet → Dashboard**
""")
    

st.divider()
st.title("Modelo preditivo de demanda de energia elétrica")

st.divider()

with st.expander("📘 Sobre o dataset"):
    st.markdown("""
    ### 📊 Sobre o dataset

**Dados oficiais da Empresa de Pesquisa Energética (EPE)** referentes ao consumo de energia elétrica no Ambiente de Contratação Livre (ACL), segmentado por classe de consumo e medido em GWh, no período de **2011 a 2024**.

O conjunto de dados representa diferentes perfis de demanda energética — como **residencial, industrial e comercial** — permitindo analisar a evolução temporal do consumo, identificar tendências estruturais e apoiar modelos preditivos voltados ao planejamento energético.

""")

    col1, col2 = st.columns([1,6])

    with col1:
        img_path = Path(__file__).parent.parent / "data" / "epe_lg.png"
        st.image(img_path, width=120)


    with col2:
        st.markdown("Fonte dos dados: [Empresa de Pesquisa Energética](https://www.epe.gov.br)")

st.divider()

# lista de classes disponíveis
classes = [
    "Residencial",
    "Industrial",
    "Comercial",
    "Rural",
    "Poder Publico",
    "Iluminacao Publica",
    "Servico Publico",
    "Consumo Proprio"
]

classe = st.selectbox("Escolha a classe:", classes)

if st.button("Carregar dados"):

    url = f"{API_BASE}/consumo?classe={classe}"

    try:
        with st.spinner("Carregando dados da API..."):
            response = requests.get(url)
            dados = response.json()

        df = pd.DataFrame(dados)

        if df.empty:
            st.warning("Nenhum dado encontrado")

        else:
            # -----------------------------
            # GRÁFICO
            # -----------------------------

            df_grafico = df.copy()
            df_grafico["ano"] = pd.to_datetime(df_grafico["ano"], format="%Y")
            df_grafico = df_grafico.sort_values("ano")

            st.line_chart(
                df_grafico.set_index("ano")["consumo"],
                x_label="Ano",
                y_label="GWh"
            )

            # -----------------------------
            # KPIs DESCRITIVOS
            # -----------------------------

            st.subheader("📈 Estatísticas descritivas")

            col1, col2, col3, col4 = st.columns(4)

            col1.metric(
                "Consumo médio (GWh)",
                round(df["consumo"].mean(), 2)
            )

            col2.metric(
                "Consumo máximo (GWh)",
                round(df["consumo"].max(), 2)
            )

            col3.metric(
                "Consumo mínimo (GWh)",
                round(df["consumo"].min(), 2)
            )

            col4.metric(
                "Desvio padrão",
                round(df["consumo"].std(), 2)
            )

    except:
        st.error("Erro ao conectar com a API")


st.subheader("Previsão de consumo")
with st.expander("📊 Metodologia do modelo preditivo"):

    st.markdown("""
### Contexto do modelo

O problema consiste em prever o consumo de energia elétrica por classe,
utilizando uma série temporal anual agregada. Esse tipo de dado apresenta
tendência estrutural e variações setoriais ao longo do tempo.

### Escolha do modelo — Prophet

Foi utilizado o modelo Prophet, desenvolvido para previsão de séries temporais
com tendência não estacionária. O modelo é aditivo e permite decompor a série
em tendência, componentes estruturais e erro residual.

Essa abordagem é adequada para:

- séries históricas curtas
- dados agregados anuais
- interpretação clara dos resultados

""")

anos = st.slider("Horizonte de previsão:", 1, 10, 5)

if st.button("Gerar previsão"):

    # ------------------------
    # HISTÓRICO
    # ------------------------

    hist_resp = requests.get(
        f"{API_BASE}/consumo?classe={classe}"
    )

    hist = pd.DataFrame(hist_resp.json())

    hist["data"] = pd.to_datetime(hist["ano"], format="%Y")
    hist["valor"] = hist["consumo"].round(2)
    hist["tipo"] = "Histórico"

    # ------------------------
    # FORECAST + MÉTRICAS
    # ------------------------

    payload = {
        "classe": classe,
        "anos": anos
    }

    resp = requests.post(
        f"{API_BASE}/forecast",
        json=payload
    ).json()

    forecast = pd.DataFrame(resp["forecast"])
    metricas = resp["metricas"]

    forecast["data"] = pd.to_datetime(forecast["ano"], format="%Y")
    forecast["valor"] = forecast["previsao"].round(2)
    forecast["tipo"] = "Previsão"

    # ------------------------
    # COMBINAR
    # ------------------------

    df_plot = pd.concat([
        hist[["data", "valor", "tipo"]],
        forecast[["data", "valor", "tipo"]]
    ])

    # ------------------------
    # GRÁFICO
    # ------------------------

    chart = alt.Chart(df_plot).mark_line().encode(
        x=alt.X("data:T", title="Ano"),
        y=alt.Y("valor:Q", title="Consumo (GWh)"),
        color="tipo:N",
        strokeDash="tipo:N"
    ).properties(
        width=700,
        height=400
    )

    st.altair_chart(chart, use_container_width=True)

    # ------------------------
    # MÉTRICAS
    # ------------------------

    st.subheader("Validação do Modelo")

    col1, col2 = st.columns(2)

    col1.metric("MAE (GWh)", round(metricas["MAE"], 2))
    col2.metric("MAPE (%)", round(metricas["MAPE"], 2))
    
    
with st.expander("🔍 Interpretação da validação do modelo"):

    st.markdown(f"""
### O que significam os resultados?

O modelo foi avaliado utilizando métricas clássicas de previsão de séries temporais:

- **MAE:** 
  Representa o erro absoluto médio da previsão em unidades reais de consumo.

- **MAPE:** 
  Mede o erro percentual médio, permitindo avaliar a precisão relativa.

---

### Por que esses valores são esperados?

O dataset apresenta características que influenciam a performance:

• Série temporal **anual**, com número limitado de observações  
• Dados **agregados por classe**, com variações estruturais  
• Mudanças regulatórias e expansão do mercado livre  
• Crescimento não linear ao longo do tempo  

Esses fatores aumentam a variabilidade da série, impactando métricas percentuais.

---

### Papel do Prophet neste contexto

O Prophet modela tendência estrutural e variações de longo prazo,
priorizando robustez e interpretabilidade — adequado para séries curtas
e dados agregados como os deste estudo.

---

### Conclusão técnica

O erro observado indica que o modelo captura a tendência geral do consumo,
mas deve ser interpretado como **ferramenta exploratória e analítica**,
não como previsão operacional de alta precisão.

O objetivo principal é compreender comportamento e direção da série,
não previsão pontual exata.
""")
    

st.divider() # Linha elegante + espaço


