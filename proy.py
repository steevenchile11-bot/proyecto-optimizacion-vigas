import streamlit as st
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from scipy.optimize import linprog
import plotly.graph_objects as go

# ==========================================
# CONSTANTES OPERATIVAS (Sin números mágicos)
# ==========================================
CONSUMO_MAT_A = 200
CONSUMO_MAT_B = 300
CONSUMO_HRS_A = 6
CONSUMO_HRS_B = 8
COSTO_BASE_A = 100
COSTO_BASE_B = 150

# ==========================================
# FUNCIONES MODULARES (Código limpio)
# ==========================================
def seleccionar_geometria(carga_kn):
    """Selecciona el perfil según la normativa y justifica la decisión."""
    if carga_kn < 400:
        return "Rectangular", 1.0, 'silver', "La carga ingresada es baja (< 400 kN). El sistema selecciona una sección Rectangular por su simplicidad y bajo costo."
    elif carga_kn <= 800:
        return "Tipo L", 1.3, 'steelblue', f"La carga ingresada es {carga_kn} kN (Media). El sistema selecciona una sección Tipo L para optimizar la inercia perimetral."
    else:
        return "Tipo T", 1.6, 'royalblue', f"La carga ingresada es {carga_kn} kN (Alta). El sistema selecciona una sección Tipo T para soportar mayores momentos flexionantes."

def resolver_simplex(c_a, c_b, mat_disp, hrs_disp, min_a, min_b):
    """Ejecuta el algoritmo Simplex Lineal Continuo."""
    c = [c_a, c_b]
    A_ub = [[CONSUMO_MAT_A, CONSUMO_MAT_B], [CONSUMO_HRS_A, CONSUMO_HRS_B]]
    b_ub = [mat_disp, hrs_disp]
    limites = [(min_a, None), (min_b, None)]
    return linprog(c, A_ub=A_ub, b_ub=b_ub, bounds=limites, method='highs')

def dibujar_perfil_2d(tipo_viga, color_viga):
    """Genera el gráfico 2D de la sección transversal."""
    fig, ax = plt.subplots(figsize=(3, 3))
    if tipo_viga == "Rectangular":
        poly = patches.Polygon([[0,0], [0.3,0], [0.3,0.5], [0,0.5]], closed=True, color=color_viga)
    elif tipo_viga == "Tipo L":
        poly = patches.Polygon([[0,0], [0.4,0], [0.4,0.15], [0.15,0.15], [0.15,0.5], [0,0.5]], closed=True, color=color_viga)
    else: 
        poly = patches.Polygon([[0.15,0], [0.35,0], [0.35,0.4], [0.5,0.4], [0.5,0.6], [0,0.6], [0,0.4], [0.15,0.4]], closed=True, color=color_viga)
    
    ax.add_patch(poly)
    ax.set_xlim(-0.1, 0.6)
    ax.set_ylim(-0.1, 0.7)
    ax.set_aspect('equal')
    ax.axis('off')
    return fig

def agregar_bloque_3d(fig, x_min, x_max, y_min, y_max, z_min, z_max, color):
    """Dibuja prismas 3D para armar la viga."""
    x = [x_min, x_max, x_max, x_min, x_min, x_max, x_max, x_min]
    y = [y_min, y_min, y_max, y_max, y_min, y_min, y_max, y_max]
    z = [z_min, z_min, z_min, z_min, z_max, z_max, z_max, z_max]
    i, j, k = [7, 0, 0, 0, 4, 4, 6, 6, 4, 0, 3, 2], [3, 4, 1, 2, 5, 6, 5, 2, 0, 1, 6, 3], [0, 7, 2, 3, 6, 7, 1, 1, 5, 5, 7, 6]
    fig.add_trace(go.Mesh3d(x=x, y=y, z=z, i=i, j=j, k=k, color=color, opacity=0.9, flatshading=True))

def dibujar_modelo_3d(tipo_viga, color_viga):
    """Genera el render 3D interactivo."""
    fig = go.Figure()
    largo = 3.0
    if tipo_viga == "Rectangular":
        agregar_bloque_3d(fig, 0, 0.3, 0, largo, 0, 0.5, color_viga)
    elif tipo_viga == "Tipo L":
        agregar_bloque_3d(fig, 0, 0.4, 0, largo, 0, 0.15, color_viga)
        agregar_bloque_3d(fig, 0, 0.15, 0, largo, 0.15, 0.5, color_viga)
    else: 
        agregar_bloque_3d(fig, 0.15, 0.35, 0, largo, 0, 0.4, color_viga)
        agregar_bloque_3d(fig, 0, 0.5, 0, largo, 0.4, 0.6, color_viga)
    
    fig.update_layout(scene=dict(xaxis_title='Ancho(m)', yaxis_title='Largo(m)', zaxis_title='Altura(m)', aspectratio=dict(x=1, y=3, z=1)), margin=dict(l=0, r=0, b=0, t=0), height=400)
    return fig

# ==========================================
# INTERFAZ DE USUARIO (Streamlit)
# ==========================================
st.set_page_config(page_title="Optimización Didáctica", layout="wide")
st.title("Modelo Normativo y Optimización Simplex 🏗️")
st.write("Análisis Estructural y Programación Lineal para Producción de Vigas")
st.markdown("---")

col_izq, col_der = st.columns([1, 2.5])

with col_izq:
    st.header("⚙️ Parámetros")
    carga_kn = st.number_input("Carga requerida (kN)", value=500, min_value=100, step=50)
    mat_disp = st.number_input("Material Disp. (kg)", value=5000)
    hrs_disp = st.number_input("Horas-Hombre Disp.", value=160)
    min_a = st.number_input("Mínimo Lote A", value=2)
    min_b = st.number_input("Mínimo Lote B", value=2)
    
    ejecutar = st.button("Ejecutar Modelo Simplex", type="primary", use_container_width=True)

with col_der:
    if ejecutar:
        # 1. LÓGICA NORMATIVA
        tipo_viga, factor_costo, color_viga, justificacion = seleccionar_geometria(carga_kn)
        costo_a = COSTO_BASE_A * factor_costo
        costo_b = COSTO_BASE_B * factor_costo
        
        # 2. PLANTEAMIENTO DIDÁCTICO
        st.info(f"📐 **Justificación Geométrica:** {justificacion}")
        
        with st.expander("Ver Modelo Matemático Planteado", expanded=True):
            st.markdown("### Coeficientes de Producción")
            st.markdown(f"- **Viga Lote A:** Consume {CONSUMO_MAT_A} kg y {CONSUMO_HRS_A} horas. Costo: ${costo_a:.2f}")
            st.markdown(f"- **Viga Lote B:** Consume {CONSUMO_MAT_B} kg y {CONSUMO_HRS_B} horas. Costo: ${costo_b:.2f}")
            
            st.markdown("### Modelo de Programación Lineal")
            st.latex(f"\\min Z = {costo_a:.2f}x_1 + {costo_b:.2f}x_2")
            st.markdown("**Sujeto a las restricciones:**")
            st.latex(f"{CONSUMO_MAT_A}x_1 + {CONSUMO_MAT_B}x_2 \\le {mat_disp} \\quad \\text{{(Material)}}")
            st.latex(f"{CONSUMO_HRS_A}x_1 + {CONSUMO_HRS_B}x_2 \\le {hrs_disp} \\quad \\text{{(Horas-Hombre)}}")
            st.latex(f"x_1 \\ge {min_a}, \\; x_2 \\ge {min_b} \\quad \\text{{(Mínimos normativos)}}")
        
        # 3. RESOLUCIÓN
        resultado = resolver_simplex(costo_a, costo_b, mat_disp, hrs_disp, min_a, min_b)
        
        if resultado.success:
            st.success(f"✅ **Estado de Optimización:** Solución óptima encontrada en {resultado.nit} iteraciones.")
            
            # Variables continuas exactas (Teoría Matemática)
            x1_cont = resultado.x[0]
            x2_cont = resultado.x[1]
            costo_min_cont = resultado.fun
            
            # Variables redondeadas (Aproximación Industrial)
            x1_red = np.ceil(x1_cont)
            x2_red = np.ceil(x2_cont)
            
            # 4. ANÁLISIS DE RECURSOS (Holguras de la solución continua)
            mat_usado = (CONSUMO_MAT_A * x1_cont) + (CONSUMO_MAT_B * x2_cont)
            hrs_usadas = (CONSUMO_HRS_A * x1_cont) + (CONSUMO_HRS_B * x2_cont)
            
            tab1, tab2, tab3 = st.tabs(["📊 Resultados Simplex", "⚙️ Consumo de Recursos", "🧊 Geometría 3D"])
            
            with tab1:
                st.subheader("Solución del Modelo Lineal Continuo")
                c1, c2, c3 = st.columns(3)
                c1.metric("Vigas Lote A (Exacto)", f"{x1_cont:.2f}")
                c2.metric("Vigas Lote B (Exacto)", f"{x2_cont:.2f}")
                c3.metric("Costo Óptimo ($)", f"${costo_min_cont:.2f}")
                
                st.warning("⚠️ **Nota de Ingeniería:** El algoritmo Simplex asume variables continuas. Para la manufactura real, se aplica un redondeo por exceso que ajusta la producción a valores enteros, lo que puede alejar ligeramente el costo del óptimo matemático teórico y consumir más holgura.")
                
                st.markdown(f"**Aproximación para Manufactura:** Se ordenarán **{x1_red:.0f}** vigas A y **{x2_red:.0f}** vigas B.")
            
            with tab2:
                st.subheader("Análisis de Holguras (Solución Exacta)")
                r1, r2 = st.columns(2)
                r1.metric("Material Usado", f"{mat_usado:.2f} kg", f"Sobran: {(mat_disp - mat_usado):.2f} kg")
                r2.metric("Horas Usadas", f"{hrs_usadas:.2f} h", f"Sobran: {(hrs_disp - hrs_usadas):.2f} h")
            
            with tab3:
                st.subheader(f"Perfil Estructural - Viga {tipo_viga}")
                col_graf1, col_graf2 = st.columns([1, 2])
                with col_graf1:
                    st.pyplot(dibujar_perfil_2d(tipo_viga, color_viga))
                with col_graf2:
                    st.plotly_chart(dibujar_modelo_3d(tipo_viga, color_viga), use_container_width=True)
                
        else:
            st.error("⚠️ Inviable: Las restricciones actuales (material, horas o lotes mínimos) no permiten encontrar una solución en el poliedro.")