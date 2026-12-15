"""Núcleo do ARA 595 Esoterismo & Bem-estar.

Registra práticas (tipo, duração, data), organiza o diário de reflexões
(entradas e temas) e lê a rotina de bem-estar: frequência semanal,
sequência de dias (streak) e equilíbrio entre práticas. Tudo local,
só biblioteca padrão, sem rede.

RESSALVA: ferramenta de organização e autoconhecimento. Não promete
efeito algum — esotérico, terapêutico ou de saúde — e não substitui
cuidado de saúde nem acompanhamento profissional.
"""
import json
import math
from collections import Counter
from datetime import date, timedelta

VERSAO = "1.0.0"
HOJE_DEMO = date(2026, 12, 15)  # data de referência fixa da demo
RESSALVA = ("Sem promessa de efeito: este agente só organiza registros de "
            "práticas e reflexões. Não substitui cuidado de saúde nem "
            "acompanhamento profissional.")


class ErroBemEstar(ValueError):
    pass


def _data(valor, campo="data"):
    if isinstance(valor, date):
        return valor
    try:
        return date.fromisoformat(str(valor))
    except ValueError:
        raise ErroBemEstar(f"{campo} inválida: {valor!r} (use AAAA-MM-DD)")


def _referencia(referencia):
    return _data(referencia, "referência") if referencia else HOJE_DEMO


def validar_pratica(pratica):
    """Normaliza e valida uma prática {tipo, duracao_min, data}."""
    if not isinstance(pratica, dict):
        raise ErroBemEstar("prática deve ser um objeto {tipo, duracao_min, data}")
    tipo = str(pratica.get("tipo") or "").strip().lower()
    if not tipo:
        raise ErroBemEstar("prática sem tipo")
    try:
        duracao = float(pratica.get("duracao_min"))
    except (TypeError, ValueError):
        raise ErroBemEstar(f"duração inválida em {tipo!r}: use duracao_min numérico")
    if not 0 < duracao <= 1440:
        raise ErroBemEstar(f"duração fora do intervalo (0, 1440] min: {duracao}")
    if duracao == int(duracao):
        duracao = int(duracao)
    return {"tipo": tipo, "duracao_min": duracao,
            "data": _data(pratica.get("data")).isoformat()}


def validar_entrada(entrada):
    """Normaliza e valida uma entrada do diário {data, texto, temas}."""
    if not isinstance(entrada, dict):
        raise ErroBemEstar("entrada do diário deve ser um objeto {data, texto, temas}")
    texto = str(entrada.get("texto") or "").strip()
    if not texto:
        raise ErroBemEstar("entrada do diário sem texto")
    temas = entrada.get("temas") or []
    if not isinstance(temas, list):
        raise ErroBemEstar("temas deve ser uma lista de textos")
    temas = sorted({str(t).strip().lower() for t in temas if str(t).strip()})
    return {"data": _data(entrada.get("data")).isoformat(),
            "titulo": str(entrada.get("titulo") or "").strip(),
            "texto": texto, "temas": temas}


def resumo_praticas(praticas):
    """Totais e distribuição por tipo (sessões, minutos, percentual)."""
    ps = [validar_pratica(p) for p in praticas]
    total_min = sum(p["duracao_min"] for p in ps)
    por_tipo = {}
    for p in ps:
        item = por_tipo.setdefault(p["tipo"], {"tipo": p["tipo"], "sessoes": 0,
                                               "minutos": 0})
        item["sessoes"] += 1
        item["minutos"] += p["duracao_min"]
    lista = sorted(por_tipo.values(), key=lambda i: (-i["minutos"], i["tipo"]))
    for item in lista:
        item["percentual_minutos"] = (round(100 * item["minutos"] / total_min, 1)
                                      if total_min else 0.0)
    dias = sorted({p["data"] for p in ps})
    return {"total_sessoes": len(ps), "total_minutos": total_min,
            "dias_ativos": len(dias),
            "media_min_por_sessao": (round(total_min / len(ps), 1) if ps else 0.0),
            "primeira_data": dias[0] if dias else None,
            "ultima_data": dias[-1] if dias else None,
            "por_tipo": lista}


def sequencia(praticas, referencia=None):
    """Streak: dias consecutivos com prática até a referência.

    Se não houve prática na referência mas houve na véspera, a sequência
    continua viva (conta a partir da véspera). Também devolve a maior
    sequência já registrada no histórico.
    """
    ref = _referencia(referencia)
    dias = {date.fromisoformat(p["data"])
            for p in (validar_pratica(x) for x in praticas)}
    atual, cursor = 0, ref
    if cursor not in dias and cursor - timedelta(days=1) in dias:
        cursor -= timedelta(days=1)
    while cursor in dias:
        atual += 1
        cursor -= timedelta(days=1)
    maior = corrida = 0
    anterior = None
    for dia in sorted(dias):
        corrida = corrida + 1 if anterior and dia - anterior == timedelta(days=1) else 1
        maior = max(maior, corrida)
        anterior = dia
    return {"atual_dias": atual, "maior_dias": maior,
            "referencia": ref.isoformat(),
            "ultimo_dia": max(dias).isoformat() if dias else None}


def equilibrio(praticas):
    """Índice 0–100 de equilíbrio dos minutos entre tipos (entropia de
    Shannon normalizada: 100 = minutos igualmente repartidos)."""
    resumo = resumo_praticas(praticas)
    tipos = resumo["por_tipo"]
    if len(tipos) < 2 or not resumo["total_minutos"]:
        return {"indice": 0.0, "tipos": len(tipos),
                "dominante": tipos[0]["tipo"] if tipos else None,
                "menos_praticado": tipos[-1]["tipo"] if tipos else None}
    total = resumo["total_minutos"]
    entropia = -sum((i["minutos"] / total) * math.log(i["minutos"] / total)
                    for i in tipos)
    indice = round(100 * entropia / math.log(len(tipos)), 1)
    return {"indice": indice, "tipos": len(tipos),
            "dominante": tipos[0]["tipo"], "menos_praticado": tipos[-1]["tipo"]}


def rotina(praticas, referencia=None, meta_semanal=5):
    """Frequência dos últimos 7 dias (inclui a referência), meta semanal,
    sequência e equilíbrio."""
    ref = _referencia(referencia)
    try:
        meta = int(meta_semanal)
    except (TypeError, ValueError):
        raise ErroBemEstar("meta_semanal deve ser um inteiro de dias (1–7)")
    if not 1 <= meta <= 7:
        raise ErroBemEstar("meta_semanal deve estar entre 1 e 7 dias")
    ps = [validar_pratica(p) for p in praticas]
    inicio = ref - timedelta(days=6)
    semana = [p for p in ps if inicio <= date.fromisoformat(p["data"]) <= ref]
    dias_semana = sorted({p["data"] for p in semana})
    por_dia = [{"data": (inicio + timedelta(days=i)).isoformat(),
                "sessoes": 0, "minutos": 0} for i in range(7)]
    indice = {d["data"]: d for d in por_dia}
    for p in semana:
        indice[p["data"]]["sessoes"] += 1
        indice[p["data"]]["minutos"] += p["duracao_min"]
    return {"referencia": ref.isoformat(),
            "janela": {"inicio": inicio.isoformat(), "fim": ref.isoformat()},
            "sessoes_7d": len(semana),
            "minutos_7d": sum(p["duracao_min"] for p in semana),
            "dias_ativos_7d": len(dias_semana),
            "meta_semanal_dias": meta,
            "meta_percentual": round(100 * len(dias_semana) / meta, 1),
            "meta_atingida": len(dias_semana) >= meta,
            "por_dia": por_dia,
            "sequencia": sequencia(ps, ref),
            "equilibrio": equilibrio(ps)}


def resumo_diario(entradas):
    """Entradas, temas mais recorrentes e volume de escrita."""
    es = sorted((validar_entrada(e) for e in entradas), key=lambda e: e["data"])
    temas = Counter(t for e in es for t in e["temas"])
    palavras = [len(e["texto"].split()) for e in es]
    return {"total_entradas": len(es),
            "dias_com_entrada": len({e["data"] for e in es}),
            "total_palavras": sum(palavras),
            "media_palavras": round(sum(palavras) / len(es), 1) if es else 0.0,
            "primeira_data": es[0]["data"] if es else None,
            "ultima_data": es[-1]["data"] if es else None,
            "temas": [{"tema": t, "entradas": n} for t, n in
                      sorted(temas.items(), key=lambda kv: (-kv[1], kv[0]))],
            "entradas": es}


def analisar(dados, referencia=None):
    """Análise completa: {praticas, diario, meta_semanal} → resumo."""
    if not isinstance(dados, dict):
        raise ErroBemEstar("dados devem ser um objeto {praticas, diario}")
    praticas = dados.get("praticas") or []
    diario = dados.get("diario") or []
    if not isinstance(praticas, list) or not isinstance(diario, list):
        raise ErroBemEstar("praticas e diario devem ser listas")
    ref = _referencia(referencia or dados.get("referencia"))
    return {"agente": "ara595", "referencia": ref.isoformat(),
            "praticas": resumo_praticas(praticas),
            "rotina": rotina(praticas, ref, dados.get("meta_semanal", 5)),
            "diario": resumo_diario(diario),
            "ressalva": RESSALVA}


def dados_demo():
    """Dados fictícios fixos (referência 2026-12-15), 100% offline."""
    praticas = [
        ("meditação", 15, "2026-12-02"), ("respiração", 10, "2026-12-02"),
        ("alongamento", 20, "2026-12-03"), ("meditação", 15, "2026-12-04"),
        ("leitura contemplativa", 25, "2026-12-05"),
        ("respiração", 10, "2026-12-06"), ("meditação", 20, "2026-12-07"),
        ("alongamento", 15, "2026-12-08"), ("ritual da manhã", 10, "2026-12-09"),
        ("meditação", 15, "2026-12-10"), ("respiração", 10, "2026-12-11"),
        ("alongamento", 20, "2026-12-11"), ("meditação", 20, "2026-12-12"),
        ("leitura contemplativa", 30, "2026-12-12"),
        ("ritual da manhã", 10, "2026-12-13"), ("respiração", 10, "2026-12-13"),
        ("meditação", 15, "2026-12-14"), ("alongamento", 15, "2026-12-14"),
        ("meditação", 20, "2026-12-15"), ("respiração", 10, "2026-12-15"),
    ]
    diario = [
        {"data": "2026-12-02", "titulo": "Começo devagar",
         "texto": "Acendi a vela, sentei sem pressa e percebi a respiração curta. Só observar já mudou o ritmo da manhã.",
         "temas": ["atenção", "manhã"]},
        {"data": "2026-12-05", "titulo": "Leitura e silêncio",
         "texto": "Li poucas páginas com calma e anotei o que ficou ecoando. O silêncio depois da leitura foi a melhor parte.",
         "temas": ["leitura", "silêncio"]},
        {"data": "2026-12-09", "titulo": "Ritual simples",
         "texto": "Incenso, chá e três linhas no caderno antes do trabalho. Um ritual pequeno cabe em qualquer dia.",
         "temas": ["manhã", "ritual"]},
        {"data": "2026-12-12", "titulo": "Corpo presente",
         "texto": "Alongar sem forçar me lembrou onde guardo tensão. Escrever depois ajudou a nomear o cansaço.",
         "temas": ["corpo", "atenção"]},
        {"data": "2026-12-15", "titulo": "Quinze dias",
         "texto": "Duas semanas de registros curtos. Não busco resultado, só o hábito de pausar e me escutar um pouco.",
         "temas": ["hábito", "atenção", "ritual"]},
    ]
    return {"referencia": HOJE_DEMO.isoformat(), "meta_semanal": 5,
            "praticas": [{"tipo": t, "duracao_min": d, "data": dt}
                         for t, d, dt in praticas],
            "diario": diario}


def demo():
    return analisar(dados_demo())


def grafico_svg(dados=None):
    """SVG determinístico: minutos por tipo + dias da última semana."""
    analise = analisar(dados or dados_demo())
    tipos = analise["praticas"]["por_tipo"]
    dias = analise["rotina"]["por_dia"]
    largura, altura = 760, 420
    cores = ["#b3542e", "#7a6a2f", "#4f6b4a", "#8a5a3b", "#5d4a63", "#33616b"]
    max_min = max([t["minutos"] for t in tipos] + [1])
    max_dia = max([d["minutos"] for d in dias] + [1])
    partes = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{largura}" height="{altura}" '
        f'viewBox="0 0 {largura} {altura}">',
        '<rect width="760" height="420" fill="#f7efdc"/>',
        '<rect x="14" y="14" width="732" height="392" fill="none" '
        'stroke="#8a5a3b" stroke-width="2"/>',
        '<text x="380" y="48" text-anchor="middle" font-family="Georgia,serif" '
        'font-size="24" fill="#4a3220">ARA 595 · Esoterismo &amp; Bem-estar</text>',
        '<text x="380" y="72" text-anchor="middle" font-family="Georgia,serif" '
        'font-size="13" fill="#7a5c3e">minutos por prática e ritmo dos últimos 7 dias '
        f'(referência {analise["referencia"]})</text>',
    ]
    base = 300
    if tipos:
        passo = 640 // len(tipos)
        for i, t in enumerate(tipos):
            h = round(170 * t["minutos"] / max_min)
            x = 60 + i * passo
            cor = cores[i % len(cores)]
            partes.append(f'<rect x="{x}" y="{base - h}" width="{passo - 26}" '
                          f'height="{h}" fill="{cor}"/>')
            # chama sobre a barra mais alta, como a vela da mesa
            partes.append(f'<text x="{x + (passo - 26) // 2}" y="{base - h - 8}" '
                          'text-anchor="middle" font-family="Georgia,serif" '
                          f'font-size="13" fill="#4a3220">{t["minutos"]} min</text>')
            partes.append(f'<text x="{x + (passo - 26) // 2}" y="{base + 20}" '
                          'text-anchor="middle" font-family="Georgia,serif" '
                          f'font-size="12" fill="#4a3220">{t["tipo"]}</text>')
    partes.append(f'<line x1="50" y1="{base}" x2="710" y2="{base}" '
                  'stroke="#8a5a3b" stroke-width="2"/>')
    pontos = " ".join(
        f'{70 + i * 100},{392 - round(38 * d["minutos"] / max_dia)}'
        for i, d in enumerate(dias))
    partes.append(f'<polyline points="{pontos}" fill="none" stroke="#b3542e" '
                  'stroke-width="2.5"/>')
    for i, d in enumerate(dias):
        y = 392 - round(38 * d["minutos"] / max_dia)
        partes.append(f'<circle cx="{70 + i * 100}" cy="{y}" r="4" fill="#b3542e"/>')
        partes.append(f'<text x="{70 + i * 100}" y="410" text-anchor="middle" '
                      'font-family="Georgia,serif" font-size="10" '
                      f'fill="#7a5c3e">{d["data"][5:]}</text>')
    partes.append("</svg>")
    return "\n".join(partes) + "\n"


def carregar_json(caminho):
    with open(caminho, encoding="utf-8") as arq:
        return json.load(arq)
