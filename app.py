import itertools
import pandas as pd
import streamlit as st
import re

# --- Funciones lógicas ---
def implies(p, q):
    return (not p) or q

def biconditional(p, q):
    return p == q

def preparar_expresion(expr):
    expr = expr.replace("→", "->").replace("↔", "<->")
    expr = expr.replace("∧", " and ").replace("∨", " or ").replace("¬", " not ")
    expr = expr.replace("->", " implies ").replace("<->", " biconditional ")
    return expr

def obtener_variables(expr):
    # Detecta variables tipo p, q, r (letras sueltas)
    return sorted(set(re.findall(r'\b[a-z]\b', expr)))

def evaluar(expr, valores):
    entorno = {"implies": implies, "biconditional": biconditional}
    entorno.update(valores)
    return eval(expr, {}, entorno)

# --- Estado ---
if "expr" not in st.session_state:
    st.session_state.expr = ""

# --- UI ---
st.title("Calculadora de Lógica")

# Input sincronizado correctamente
st.text_input("Expresión", key="expr")

# --- Funciones botones ---
def agregar(valor):
    st.session_state.expr += valor

def borrar():
    st.session_state.expr = ""

# --- Botones tipo calculadora ---
cols = st.columns(5)

botones = [
    ("p","p"), ("q","q"), ("r","r"), ("(", "("), (")", ")"),
    ("∧"," ∧ "), ("∨"," ∨ "), ("¬"," ¬ "), ("→"," → "), ("↔"," ↔ "),
]

for i, (txt, val) in enumerate(botones):
    with cols[i % 5]:
        st.button(txt, on_click=agregar, args=(val,))

# Botón borrar
st.button("C", on_click=borrar)

# --- Generar tabla ---
if st.button("Generar tabla"):
    try:
        expr = st.session_state.expr.strip()

        if not expr:
            st.warning("Ingrese una expresión")
            st.stop()

        expr_prep = preparar_expresion(expr)
        variables = obtener_variables(expr)

        if not variables:
            st.warning("No se detectaron variables válidas")
            st.stop()

        combinaciones = list(itertools.product([False, True], repeat=len(variables)))

        tabla = []
        resultados = []

        for comb in combinaciones:
            valores = dict(zip(variables, comb))
            res = evaluar(expr_prep, valores)

            fila = [1 if v else 0 for v in comb]
            resultado = 1 if res else 0

            tabla.append(fila + [resultado])
            resultados.append(res)

        columnas = variables + ["Resultado"]
        df = pd.DataFrame(tabla, columns=columnas)

        st.dataframe(df)

        st.write(f"Variables detectadas: {', '.join(variables)}")

        if all(resultados):
            st.success("Tautología")
        elif not any(resultados):
            st.error("Contradicción")
        else:
            st.warning("Contingencia")

        csv = df.to_csv(index=False).encode("utf-8")
        st.download_button("Descargar CSV", csv, "tabla.csv", "text/csv")

    except Exception as e:
        st.error(f"Error en la expresión: {e}")