# ARA 595 · Esoterismo & Bem-estar

![demo](assets/demo.gif)

<img src="assets/logo.svg" alt="logo do ARA 595" width="120" align="right">

> **Rituais, autoconhecimento e práticas de bem-estar (família ARA 5xx)** —
> uma mesa de madeira com vela acesa, incenso subindo e o diário aberto:
> você registra suas práticas e reflexões, e o caderno devolve a leitura
> da sua rotina. Tudo 100% local, sem nuvem, sem conta, sem telemetria.

> ⚠️ **Ressalva honesta:** sem promessa de efeito — esotérico, terapêutico
> ou de saúde. Este agente só **organiza registros** de práticas e
> reflexões; ele **não substitui cuidado de saúde nem acompanhamento
> profissional**. Se algo pesa, procure uma pessoa profissional de
> confiança. Nenhum número aqui diagnostica, prescreve ou promete resultado.

## O que faz

- **Práticas registradas** — cada prática tem `tipo`, `duracao_min` e
  `data`; o resumo mostra sessões, minutos, média por sessão, dias ativos
  e a distribuição por tipo (sessões, minutos e percentual).
- **Diário de reflexões** — entradas com data, título, texto e `temas`;
  o resumo conta entradas, dias com escrita, palavras (total e média) e
  os temas mais recorrentes.
- **Rotina de bem-estar** — frequência dos últimos 7 dias contra uma meta
  semanal de dias, minutos por dia da semana, **sequência (streak)** de
  dias consecutivos (a atual e a maior já registrada, com data de
  referência fixa na demo) e **equilíbrio entre práticas**: índice 0–100
  pela entropia de Shannon normalizada dos minutos por tipo (100 =
  minutos igualmente repartidos), com tipo dominante e menos praticado.
- **Gráfico SVG determinístico** gerado pelo próprio código: barras de
  minutos por prática + linha do ritmo dos últimos 7 dias.

## A mesa (interface)

`./bin/ara595 serve` sobe em **http://127.0.0.1:5950** uma mesa de tábuas
de madeira: à esquerda a **vela** de cera com chama que tremula e halo
quente; à direita o **incenso** com a fumaça subindo em espiral; no centro
o **caderno aberto** — página esquerda com o diário de reflexões (temas
como hashtags), página direita com a rotina da semana (sequência, meta,
barrinhas dos 7 dias, equilíbrio e tabela por prática). Um bilhete sobre a
mesa permite registrar uma prática nova e ver o caderno se atualizar na
hora (só na sessão local, nada sai da máquina). A ressalva fica escrita
embaixo da mesa, sempre visível.

![print da interface](assets/print.png)

![gráfico](assets/grafico.svg)

## Como rodar

Requer só Python 3.10+ (biblioteca padrão, zero dependências).

```bash
./bin/ara595 demo                              # demonstração offline determinística
./bin/ara595 analisar exemplo/rotina.json      # analisa suas práticas + diário
./bin/ara595 analisar meu.json --referencia 2026-12-15
./bin/ara595 grafico assets/grafico.svg        # regenera o gráfico SVG
./bin/ara595 serve                             # mesa em http://127.0.0.1:5950
./bin/ara595 --version                         # ara595 1.0.0
make test && make check                        # testes + demo + diff do gráfico
```

Formato do arquivo de entrada (ver `exemplo/rotina.json`):

```json
{"referencia": "2026-12-15", "meta_semanal": 5,
 "praticas": [{"tipo": "meditação", "duracao_min": 15, "data": "2026-12-15"}],
 "diario": [{"data": "2026-12-15", "titulo": "Pausa curta",
             "texto": "Dez minutos de respiração antes de começar.",
             "temas": ["atenção", "ritual"]}]}
```

## Saída real da demo (resumo conferido)

A demo usa dados fictícios fixos com referência **2026-12-15** — sempre o
mesmo resultado, offline:

- **20 sessões · 315 minutos · 14 dias ativos** (2026-12-02 a 2026-12-15),
  média de 15,8 min/sessão;
- por tipo: meditação 7×/120 min (38,1%), alongamento 4×/70 min (22,2%),
  leitura contemplativa 2×/55 min (17,5%), respiração 5×/50 min (15,9%),
  ritual da manhã 2×/20 min (6,3%);
- semana (2026-12-09 a 2026-12-15): **7/7 dias ativos**, meta de 5 dias
  atingida (140,0%), 12 sessões, 185 minutos;
- **sequência atual: 14 dias** (também a maior já registrada);
- **equilíbrio entre práticas: 91,6/100** (dominante: meditação);
- diário: **5 entradas**, tema mais recorrente **atenção** (3 entradas),
  seguido de manhã e ritual (2 cada).

Trecho da saída de `./bin/ara595 demo`:

```json
{
  "agente": "ara595",
  "referencia": "2026-12-15",
  "praticas": { "total_sessoes": 20, "total_minutos": 315, "dias_ativos": 14 },
  "rotina": {
    "dias_ativos_7d": 7, "meta_semanal_dias": 5, "meta_atingida": true,
    "sequencia": { "atual_dias": 14, "maior_dias": 14 },
    "equilibrio": { "indice": 91.6, "dominante": "meditação" }
  },
  "ressalva": "Sem promessa de efeito: este agente só organiza registros de práticas e reflexões. Não substitui cuidado de saúde nem acompanhamento profissional."
}
```

## API local (127.0.0.1:5950)

| Rota | Descrição |
|---|---|
| `GET /` | a mesa com vela, incenso e diário |
| `GET /api/health` | `{"ok": true, "agente": "ara595", "porta": 5950}` |
| `GET /api/demo` | análise da demo + dados fictícios brutos |
| `POST /api/analisar` | corpo `{praticas, diario, meta_semanal, referencia}` → análise completa (corpo vazio usa a demo) |

## Testes

```bash
python3 -m unittest discover -s tests -v   # 20 testes
make check                                  # testes + demo + analisar + diff do gráfico
```

Cobrem validação de práticas/entradas, resumos e percentuais, sequência
(inclusive viva pela véspera e quebrada depois), janela semanal e meta,
equilíbrio (igual = 100, tipo único = 0), temas do diário, demo e gráfico
determinísticos e o servidor (health, demo, página, POST e erro 400).

## Privacidade

Local e privado por desenho: servidor só em `127.0.0.1`, sem rede externa,
sem CDN, sem telemetria, sem dependências além da biblioteca padrão do
Python. Seus registros de práticas e reflexões ficam nos seus arquivos —
nada é enviado para lugar nenhum.

## Licença

MIT © 2026 allyxzs — ver [LICENSE](LICENSE).
