"""Correção dos relatórios — Física Geral III (IFES Campus Vitória)
Experimentos: permissividade elétrica (capacitor) e permeabilidade magnética (bobina + Phyphox) do ar.

Executar:  streamlit run app.py
Os dados de cada relatório estão em correcoes.json (uma entrada por grupo, alternando ε e μ).
"""
import csv
import io
import json
from datetime import datetime, timezone
from pathlib import Path

import requests

import altair as alt
import numpy as np
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Correção dos relatórios — FG3", page_icon="⚡", layout="wide")


# ---------------------------------------------------------------------------
# Login por matrícula
# A lista de alunos fica nos Secrets do Streamlit (alunos_csv: "matricula,nome" por linha).
# Cada login é enviado para uma planilha do Google via Apps Script (log_url).
# Sem alunos_csv nos Secrets (ex.: execução local), o app abre sem login.
# ---------------------------------------------------------------------------
def _segredo(chave):
    try:
        return st.secrets.get(chave)
    except Exception:
        return None


def _so_digitos(x: str) -> str:
    return "".join(ch for ch in str(x) if ch.isalnum()).upper()


@st.cache_data
def carregar_alunos(texto: str) -> dict:
    alunos = {}
    for linha in csv.reader(io.StringIO(texto.strip())):
        if len(linha) < 2 or not linha[0].strip() or linha[0].strip().lower().startswith("matr"):
            continue
        alunos[_so_digitos(linha[0])] = linha[1].strip()
    return alunos


def registrar(matricula: str, nome: str, evento: str = "login") -> None:
    url = _segredo("log_url")
    if not url:
        return
    try:
        requests.post(url, json={"matricula": matricula, "nome": nome, "evento": evento,
                                 "utc": datetime.now(timezone.utc).isoformat(timespec="seconds")}, timeout=5)
    except Exception:
        pass  # o registro nunca pode impedir o aluno de ler a correção


ALUNOS_CSV = _segredo("alunos_csv")
if ALUNOS_CSV:
    alunos = carregar_alunos(ALUNOS_CSV)
    if "usuario" not in st.session_state:
        st.title("Correção dos relatórios — Física Geral III")
        st.caption("Medida de ε e μ do ar · Prof. Dr. Célio Marques · IFES Campus Vitória")
        with st.form("login"):
            mat = st.text_input("Número de matrícula", placeholder="Digite sua matrícula")
            ok = st.form_submit_button("Entrar")
        if ok:
            m = _so_digitos(mat)
            if m in alunos:
                st.session_state["usuario"] = (m, alunos[m])
                registrar(m, alunos[m])
                st.rerun()
            else:
                st.error("Matrícula não encontrada. Confira o número ou fale com o professor.")
        st.stop()
    m, nome = st.session_state["usuario"]
    with st.sidebar:
        st.markdown(f"**Conectado como:** {nome}")
        if st.button("Sair"):
            del st.session_state["usuario"]
            st.rerun()

DADOS = Path(__file__).with_name("correcoes.json")
grupos = json.loads(DADOS.read_text(encoding="utf-8"))


def fmt(x: float) -> str:
    return f"{x:.1f}".replace(".", ",")


st.title("Correção dos relatórios — Física Geral III")
st.caption(
    "Medida de ε e μ do ar · "
    "Prof. Dr. Célio Marques · IFES Campus Vitória"
)
st.markdown(
    "Cada aba traz a correção de um relatório, identificada pelo nome do primeiro integrante. "
    "A nota é a média de três critérios: **clareza no desenvolvimento**, **análise dos dados** "
    "e **apresentação dos dados**. Leiam também as correções dos outros grupos: "
    "os acertos e os erros se repetem e servem de aprendizado para todos."
)

with st.expander("Resumo das notas"):
    linhas = [
        {"Grupo (1º integrante)": g["aba"], "Experimento": g["experimento"].split(" — ")[0], **{k: fmt(v) for k, v in g["criterios"].items()}, "Nota": fmt(g["nota"])}
        for g in grupos
    ]
    st.dataframe(pd.DataFrame(linhas), hide_index=True, width="stretch")

abas = st.tabs([g["aba"] for g in grupos] + ["⚡ Velocidade da luz (turma)"])

for aba, g in zip(abas, grupos):
    with aba:
        st.caption(g["experimento"])
        st.subheader(g["titulo"])
        st.markdown("**Integrantes:** " + ", ".join(g["integrantes"]))

        cols = st.columns(len(g["criterios"]) + 1)
        cols[0].metric("Nota final", fmt(g["nota"]))
        for c, (crit, nota) in zip(cols[1:], g["criterios"].items()):
            c.metric(crit, fmt(nota))

        st.info(g["parecer"])

        t_pos, t_neg, t_val = st.tabs(["✅ Pontos positivos", "⚠️ Pontos negativos", "🎯 Valor esperado"])

        with t_pos:
            st.markdown("Pontos que justificam a nota:")
            for p in g["positivos"]:
                st.markdown(f"- {p}")

        with t_neg:
            st.markdown("Pontos a corrigir ou melhorar:")
            for i, p in enumerate(g["negativos"], 1):
                st.markdown(f"**{i}.** {p}")

        with t_val:
            v = g["valor"]
            st.markdown(
                "Valor que o grupo deveria obter **com os próprios dados**, se a análise fosse feita corretamente."
            )
            st.success(v["resultado"])
            st.markdown(f"**Como foi obtido:** {v['metodo']}")
            cab, *corpo = v["tabela"]
            st.table(pd.DataFrame(corpo, columns=cab).set_index(cab[0]))
            st.markdown(v["comentario"])
            st.caption(g["referencia"])


# ---------------------------------------------------------------------------
# Seção da turma: ε e μ de todos os grupos → velocidade da luz
# ---------------------------------------------------------------------------
C0 = 299_792_458.0
REF = {
    "epsilon": dict(valor=8.8541878188 * 1.00059, escala=1e-12, simb="ε", unid="10⁻¹² F/m"),
    "mu": dict(valor=1.25663706127 * 1.00000037, escala=1e-6, simb="μ", unid="10⁻⁶ T·m/A"),
}


def br(x: float, casas: int = 3) -> str:
    return f"{x:.{casas}f}".replace(".", ",")


def estatisticas(v: np.ndarray, s: np.ndarray) -> dict:
    n = len(v)
    out = dict(n=n, media=v.mean(), dp=v.std(ddof=1) if n > 1 else np.nan)
    out["dpm"] = out["dp"] / np.sqrt(n) if n > 1 else np.nan
    w = 1 / s**2
    mw = (w * v).sum() / w.sum()
    s_int = 1 / np.sqrt(w.sum())
    chi2nu = (w * (v - mw) ** 2).sum() / (n - 1) if n > 1 else np.nan
    s_ext = s_int * np.sqrt(chi2nu) if n > 1 else np.nan
    out.update(mw=mw, s_int=s_int, chi2nu=chi2nu, s_ext=s_ext, s_w=np.nanmax([s_int, s_ext]))
    return out


def vel_luz(e, se, m, sm):
    c = 1 / np.sqrt(e * REF["epsilon"]["escala"] * m * REF["mu"]["escala"])
    sc = c * 0.5 * np.hypot(se / e, sm / m)
    return c, sc, (c - C0) / sc


def fmt_c(c, sc, z):
    return f"({br(c/1e8)} ± {br(sc/1e8)}) × 10⁸ m/s", f"{br(abs(z), 1)}"


with abas[-1]:
    st.subheader("Velocidade da luz com os dados da turma")
    st.markdown(
        "Cada grupo mediu **ε** ou **μ**. Combinando os resultados, obtém-se a velocidade das ondas "
        "eletromagnéticas prevista por Maxwell, **c = 1/√(εμ)**. Para cada grupo, usa-se o valor da aba "
        "*Valor esperado*, isto é, o resultado com a análise feita corretamente sobre os próprios dados."
    )
    st.latex(r"c=\frac{1}{\sqrt{\varepsilon\,\mu}},\qquad "
             r"\frac{\sigma_c}{c}=\frac{1}{2}\sqrt{\left(\frac{\sigma_\varepsilon}{\varepsilon}\right)^2+"
             r"\left(\frac{\sigma_\mu}{\mu}\right)^2}")

    linhas, est = [], {}
    for q in ("epsilon", "mu"):
        sel = [g for g in grupos if g.get("medida", {}).get("grandeza") == q
               and not g["medida"].get("mesma_serie_de")]
        v = np.array([g["medida"]["valor"] for g in sel])
        sg = np.array([g["medida"]["incerteza"] for g in sel])
        est[q] = estatisticas(v, sg) | dict(v=v, s=sg, nomes=[g["aba"] for g in sel])
        for g, x, sx in zip(sel, v, sg):
            z = (x - REF[q]["valor"]) / sx
            linhas.append({"Grandeza": REF[q]["simb"], "Grupo (1º integrante)": g["aba"], "valor": x, "σ": sx,
                           "unidade": REF[q]["unid"], "z": z})
    df = pd.DataFrame(linhas)
    if any(g.get("medida", {}).get("mesma_serie_de") for g in grupos):
        st.caption("Relatórios feitos a partir da mesma série de medidas entram uma única vez nas médias.")

    st.markdown("#### 1. Resultados de cada grupo")
    show = df.copy()
    show["Valor"] = [f"{br(a)} ± {br(b)}" for a, b in zip(show["valor"], show["σ"])]
    show["Desvio"] = [f"{(a/REF['epsilon' if gq=='ε' else 'mu']['valor']-1)*100:+.1f}%".replace(".", ",")
                      for a, gq in zip(show["valor"], show["Grandeza"])]
    show["|z|"] = [br(abs(z), 1) for z in show["z"]]
    show["Compatível (|z| < 2)"] = ["sim" if abs(z) < 2 else "não" for z in show["z"]]
    st.dataframe(show[["Grandeza", "Grupo (1º integrante)", "Valor", "unidade", "Desvio", "|z|",
                       "Compatível (|z| < 2)"]], hide_index=True, width="stretch")

    cols = st.columns(2)
    for col, q in zip(cols, ("epsilon", "mu")):
        e = est[q]
        d = pd.DataFrame({"grupo": e["nomes"], "v": e["v"], "lo": e["v"] - e["s"], "hi": e["v"] + e["s"]})
        base = alt.Chart(d).encode(y=alt.Y("grupo:N", title=None, sort=None))
        pts = base.mark_point(filled=True, size=70).encode(
            x=alt.X("v:Q", title=f"{REF[q]['simb']} ({REF[q]['unid']})", scale=alt.Scale(zero=False)))
        bar = base.mark_rule().encode(x="lo:Q", x2="hi:Q")
        ref = alt.Chart(pd.DataFrame({"x": [REF[q]["valor"]]})).mark_rule(strokeDash=[6, 4], color="gray").encode(x="x:Q")
        med = alt.Chart(pd.DataFrame({"x": [e["media"]]})).mark_rule(color="orange").encode(x="x:Q")
        col.altair_chart((bar + pts + ref + med).properties(height=60 + 40 * len(d),
                         title=f"{REF[q]['simb']}: grupos (±σ), referência (tracejado) e média (laranja)"),
                         width="stretch")

    st.markdown("#### 2. Média dos grupos e propagação para c")
    st.markdown(
        "**Média simples** com o **desvio padrão da média**, σ/√n, como incerteza: ela mede quanto os resultados "
        "dos grupos discordam entre si. Para comparação, a **média ponderada** (pesos 1/σ²) tem duas incertezas: "
        "a *interna*, 1/√Σ(1/σ²), que só considera as incertezas declaradas, e a *externa*, que considera também a "
        "dispersão entre os grupos (interna × √(χ²/ν)). Quando a externa é muito maior que a interna, os "
        "resultados não são compatíveis entre si: há erros sistemáticos que as incertezas declaradas não cobrem."
    )
    tab = []
    for q in ("epsilon", "mu"):
        e = est[q]
        tab.append({"Grandeza": REF[q]["simb"], "n": e["n"],
                    "Média simples ± σ/√n": f"{br(e['media'])} ± {br(e['dpm'])}",
                    "Média ponderada ± σ interna": f"{br(e['mw'])} ± {br(e['s_int'])}",
                    "σ externa": br(e["s_ext"]), "χ²/ν": br(e["chi2nu"], 1),
                    "Referência": br(REF[q]["valor"], 4), "unidade": REF[q]["unid"]})
    st.dataframe(pd.DataFrame(tab), hide_index=True, width="stretch")

    E, M = est["epsilon"], est["mu"]
    c_s = vel_luz(E["media"], E["dpm"], M["media"], M["dpm"])
    c_w = vel_luz(E["mw"], E["s_w"], M["mw"], M["s_w"])

    st.markdown("#### 3. Comparação com o melhor par de medidas")
    st.markdown(
        "O **melhor par** é formado, para cada grandeza, pelo resultado de **menor incerteza entre os compatíveis "
        "com a referência** (|z| < 2). O critério não é o valor mais próximo da referência, porque isso tornaria "
        "a comparação circular."
    )
    melhor = {}
    for q in ("epsilon", "mu"):
        sub = df[(df["Grandeza"] == REF[q]["simb"]) & (df["z"].abs() < 2)]
        melhor[q] = sub.loc[sub["σ"].idxmin()] if len(sub) else None
    linhas_c = []
    if melhor["epsilon"] is not None and melhor["mu"] is not None:
        be, bm = melhor["epsilon"], melhor["mu"]
        c_b = vel_luz(be["valor"], be["σ"], bm["valor"], bm["σ"])
        linhas_c.append({"Estimativa": f"Melhor par: {be['Grupo (1º integrante)']} (ε) + {bm['Grupo (1º integrante)']} (μ)",
                         "c": fmt_c(*c_b)[0], "σc/c": f"{br(c_b[1]/c_b[0]*100, 1)}%", "|z|": fmt_c(*c_b)[1]})
    else:
        st.warning("Ainda não há um resultado compatível para cada grandeza.")
    linhas_c.append({"Estimativa": "Média simples de todos os grupos (σ/√n)", "c": fmt_c(*c_s)[0],
                     "σc/c": f"{br(c_s[1]/c_s[0]*100, 1)}%", "|z|": fmt_c(*c_s)[1]})
    linhas_c.append({"Estimativa": "Média ponderada (maior entre σ interna e externa)", "c": fmt_c(*c_w)[0],
                     "σc/c": f"{br(c_w[1]/c_w[0]*100, 1)}%", "|z|": fmt_c(*c_w)[1]})
    st.dataframe(pd.DataFrame(linhas_c), hide_index=True, width="stretch")
    st.caption("Valor exato: c = 299 792 458 m/s (definição do metro). |z| = |c − c_exato| / σc.")

    st.markdown("#### 4. Para refletir (cada grupo sobre o próprio trabalho)")
    st.markdown(
        "1. Seu resultado entrou no *melhor par*? Se não, foi por causa da incerteza ou da compatibilidade?\n"
        "2. Na média da turma, seu resultado puxa o valor de c para cima ou para baixo? Quanto c mudaria se ele "
        "fosse retirado?\n"
        "3. Qual erro sistemático do seu experimento, se corrigido, teria colocado seu valor entre os compatíveis? "
        "Que medida na bancada permitiria verificar isso?\n"
        "4. A média de todos os grupos tem incerteza maior ou menor que o melhor par? Por que juntar mais medidas "
        "nem sempre reduz a incerteza?\n"
        "5. Compare a incerteza interna e a externa da média ponderada. O que a diferença entre elas diz sobre os "
        "erros de cada grupo?"
    )
