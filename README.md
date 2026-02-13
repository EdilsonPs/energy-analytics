## 🚀 Acesso rápido — Demonstração do projeto

👉 **Dashboard interativo (Streamlit)**
➡ https://energy-analytics-bjdwdzews3mlbyjuycs7dr.streamlit.app/

👉 **API REST — documentação interativa (FastAPI / Swagger)**
➡ https://energy-analytics-api.onrender.com

⚠ A API roda em instância gratuita no Render.
O primeiro acesso pode levar ~1 minuto devido ao cold start.

---

## ⚙ Arquitetura — API + Pipeline de dados + Modelagem

O projeto implementa um pipeline analítico desacoplado onde ingestão de dados, processamento e modelagem preditiva são expostos como um serviço REST via **FastAPI** e consumidos por um dashboard **Streamlit**.

Fluxo:

```
Dados históricos → pandas → Prophet → API FastAPI → Dashboard Streamlit
```

Essa separação simula arquitetura real de produção:

* backend analítico independente
* frontend consumidor
* pipeline reutilizável

---

## 🔌 Como testar a API (Swagger)

Acesse:

👉 https://energy-analytics-api.onrender.com/docs

A interface Swagger permite testar os endpoints diretamente no navegador.

---

### 📊 Endpoint — Histórico de consumo

```
GET /consumo
```

Exemplo de uso:

1. Clique em **/consumo**
2. Clique em **Try it out**
3. Informe uma classe:

```
Industrial
```

4. Execute

Retorna série histórica em JSON:

* ano
* consumo

---

### 🔮 Endpoint — Forecast

```
POST /forecast
```

Payload de exemplo:

```json
{
  "classe": "Industrial",
  "anos": 5
}
```

Retorna:

* previsão futura
* métricas MAE / MAPE
* série projetada

Esse endpoint executa o pipeline completo:

```
tratamento → modelagem Prophet → previsão → resposta JSON
```

---

## 🧠 Integração com o dashboard

O dashboard Streamlit consome esses endpoints em tempo real, demonstrando:

* arquitetura desacoplada
* consumo de API REST
* visualização interativa
* pipeline analítico aplicado

O usuário seleciona a classe → o dashboard consulta a API → renderiza histórico e forecast.

---

## 🎯 Competências demonstradas

* construção de API REST com FastAPI
* pipeline de dados com pandas
* modelagem de séries temporais
* integração backend/frontend
* deploy em cloud
* visualização interativa
* arquitetura escalável

---

