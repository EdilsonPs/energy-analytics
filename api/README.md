# API — Energy Analytics

API REST desenvolvida em **FastAPI** para consulta de dados históricos e previsão de consumo de energia elétrica por classe.

A API serve como camada de dados e modelagem do projeto, fornecendo informações para o dashboard analítico.

---

## Stack

* FastAPI
* Pandas
* Prophet
* Uvicorn

---

## Endpoints

### Histórico de consumo

```
GET /consumo?classe=Industrial
```

Retorna a série histórica de consumo da classe selecionada.

---

### Previsão de consumo

```
POST /forecast
```

Exemplo de payload:

```json
{
  "classe": "Industrial",
  "anos": 5
}
```

Retorna projeções futuras e métricas de validação do modelo.

---

## Objetivo

Demonstrar pipeline de dados aplicado a séries temporais energéticas:

**dados → API → modelagem → dashboard**
