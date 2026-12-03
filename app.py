import requests
import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st

st.set_page_config(page_title="FreeToGame", layout="wide")

#obtención de los datos

@st.cache_data(ttl=3600) #reutiliza datos, solo consulta cada hora
def obtener_datos():

    url = "https://www.freetogame.com/api/games"

    respuesta = requests.get(url, timeout=10)

    respuesta.raise_for_status()

    datos = respuesta.json()

    if not isinstance(datos, list):
        raise ValueError("La API no entregó una lista de videojuegos")

    if len(datos) == 0:
        raise ValueError("La API no entregó videojuegos")

    df = pd.DataFrame(datos)

    return df

#preparación de los datos

def preparar_datos(df):

    df = df.copy()

    df.info()

    print("Valores faltantes:")
    print(df.isnull().sum())

    print("Filas duplicadas:", df.duplicated().sum())

    print("ID duplicados:", df["id"].duplicated().sum())

    df = df.dropna(subset=["id"])

    df = df.drop_duplicates(subset="id")

    columnas = ["id",
                "title",
                "genre",
                "platform",
                "publisher",
                "developer",
                "release_date",
                "thumbnail",
                "game_url"]

    df = df[columnas].copy()
    print("Cantidad de géneros antes de la limpieza:", df["genre"].nunique())

    df["genre"] = df["genre"].str.strip()
    print("Cantidad de géneros después de la limpieza:", df["genre"].nunique())

    df["release_date"] = pd.to_datetime(
        df["release_date"],
        errors="coerce")

    df["año"] = df["release_date"].dt.year

    fechas_faltantes = df["año"].isnull().sum()

    df = df.dropna(subset=["año"])

    df["año"] = df["año"].astype(int)

    print("Fechas faltantes:", fechas_faltantes)

    print("Valores faltantes después de la preparación:")
    print(df.isnull().sum())

    print("Cantidad de videojuegos preparados:", len(df))

    return df, fechas_faltantes

#filtros

def filtrar_datos(df, genero, plataforma, años):

    df_filtrado = df.copy()

    if genero != "Todos":
        df_filtrado = df_filtrado[df_filtrado["genre"] == genero]

    if plataforma != "Todas":
        df_filtrado = df_filtrado[df_filtrado["platform"] == plataforma]

    df_filtrado = df_filtrado[df_filtrado["año"] >= años[0]]

    df_filtrado = df_filtrado[df_filtrado["año"] <= años[1]]

    return df_filtrado

#resumen e indicadores

def mostrar_resumen(df_filtrado, fechas_faltantes):

    st.header("Información del catálogo")

    cantidad_juegos = len(df_filtrado)

    cantidad_generos = df_filtrado["genre"].nunique()

    cantidad_desarrolladores = df_filtrado["developer"].nunique()

    col1, col2, col3 = st.columns(3)

    col1.metric("Cantidad de videojuegos", cantidad_juegos)

    col2.metric("Cantidad de géneros", cantidad_generos)

    col3.metric("Cantidad de desarrolladores", cantidad_desarrolladores)

    st.subheader("Principales resultados")

    if cantidad_juegos > 0:

        cantidad_por_genero = df_filtrado["genre"].value_counts()

        cantidad_por_plataforma = df_filtrado["platform"].value_counts()

        cantidad_por_año = df_filtrado["año"].value_counts()

        cantidad_por_año = cantidad_por_año.sort_index()

        if len(cantidad_por_genero) > 0:

            genero_principal = cantidad_por_genero.idxmax()

            st.write("Género con más videojuegos:", genero_principal)
            st.write("Cantidad de videojuegos:", cantidad_por_genero.max())

        if len(cantidad_por_plataforma) > 0:

            plataforma_principal = cantidad_por_plataforma.idxmax()

            st.write("Plataforma con más videojuegos:", plataforma_principal)
            st.write("Cantidad de videojuegos:", cantidad_por_plataforma.max())

        año_principal = cantidad_por_año.idxmax()

        st.write("Año con más lanzamientos:", int(año_principal))
        st.write("Cantidad de lanzamientos:", cantidad_por_año.max())
        st.caption("En caso de empate, se muestra una de las categorías o años con mayor cantidad.")

    else:
        st.warning("No se encontraron videojuegos con los filtros seleccionados")

    with st.expander("Propósito de la aplicación"):

        st.write("Esta aplicación permite explorar el catálogo de videojuegos gratuitos de FreeToGame, comparar sus géneros y plataformas y analizar sus años de lanzamiento.")
        st.write("Está dirigida a personas interesadas en encontrar videojuegos gratuitos y conocer las características de este catálogo.")

    with st.expander("Instrucciones de uso"):

        st.write("Selecciona el género, la plataforma y el intervalo de años en la barra lateral.")
        st.write("En la pestaña Análisis puedes consultar los gráficos correspondientes a los videojuegos seleccionados.")
        st.write("En la pestaña Catálogo puedes buscar videojuegos por su nombre y descargar los resultados.")

    with st.expander("Limitaciones de los datos"):

        st.write("Los resultados corresponden únicamente a los videojuegos registrados en FreeToGame.")
        st.write("La cantidad de videojuegos por género no representa necesariamente su popularidad entre los jugadores.")
        st.write("La cantidad de lanzamientos por año no representa todos los lanzamientos de la industria de videojuegos.")
        st.write("Videojuegos excluidos por no tener un año válido:", fechas_faltantes)

#gráficos

def mostrar_graficos(df_filtrado, años):

    st.header("Análisis de videojuegos")

    if len(df_filtrado) > 0:

        cantidad_por_genero = df_filtrado["genre"].fillna("Sin información").value_counts()

        cantidad_por_plataforma = df_filtrado["platform"].fillna("Sin información").value_counts()

        cantidad_por_año = df_filtrado["año"].value_counts()

        cantidad_por_año = cantidad_por_año.sort_index()

        grafico1, grafico2 = st.columns(2)

        with grafico1:

            fig, ax = plt.subplots(figsize=(8, 5))

            ax.bar(cantidad_por_genero.index,
                   cantidad_por_genero.values,
                   color="steelblue")

            ax.set_title("Cantidad de videojuegos por género")

            ax.set_xlabel("Género")

            ax.set_ylabel("Cantidad de videojuegos")

            plt.xticks(rotation=90)

            plt.tight_layout()

            st.pyplot(fig)

            plt.close(fig)

            st.caption("Permite comparar la cantidad de videojuegos registrados en cada género.")

        with grafico2:

            fig, ax = plt.subplots(figsize=(8, 5))

            ax.pie(cantidad_por_plataforma.values,
                   labels=cantidad_por_plataforma.index,
                   autopct="%1.1f%%")

            ax.set_title("Distribución de videojuegos por plataforma")

            plt.tight_layout()

            st.pyplot(fig)

            plt.close(fig)

            st.caption("Representa el porcentaje de videojuegos correspondiente a cada categoría de plataforma.")

        periodo = range(años[0], años[1] + 1)

        lanzamientos = cantidad_por_año.reindex(periodo, fill_value=0)

        fig, ax = plt.subplots(figsize=(12, 5))

        ax.plot(lanzamientos.index,
                lanzamientos.values,
                marker="o",
                color="steelblue")

        ax.set_title("Cantidad de lanzamientos por año")

        ax.set_xlabel("Año de lanzamiento")

        ax.set_ylabel("Cantidad de videojuegos")

        ax.set_xticks(lanzamientos.index)

        plt.xticks(rotation=90)

        plt.tight_layout()

        st.pyplot(fig)

        plt.close(fig)

        st.caption("Muestra la cantidad de videojuegos del catálogo lanzados en cada año del intervalo seleccionado.")

    else:
        st.warning("No hay datos para generar los gráficos")


#catálogo

def mostrar_catalogo(df_filtrado):

    st.header("Catálogo de videojuegos")

    busqueda = st.text_input("Buscar videojuego por nombre")

    df_catalogo = df_filtrado.copy()

    if busqueda != "":

        df_catalogo = df_catalogo[df_catalogo["title"].str.contains(
            busqueda,
            case=False,
            na=False,
            regex=False)]

    st.write("Videojuegos encontrados:", len(df_catalogo))

    mostrar_detalles = st.checkbox("Mostrar información adicional")

    if mostrar_detalles:

        columnas_tabla = ["title",
                          "genre",
                          "platform",
                          "año",
                          "developer",
                          "publisher",
                          "release_date",
                          "game_url"]

    else:

        columnas_tabla = ["title",
                          "genre",
                          "platform",
                          "año",
                          "game_url"]

    tabla = df_catalogo[columnas_tabla]

    if len(tabla) > 0:

        st.dataframe(tabla, hide_index=True)

        archivo_csv = tabla.to_csv(index=False)

        st.download_button("Descargar videojuegos",
                           data=archivo_csv,
                           file_name="videojuegos.csv",
                           mime="text/csv")

    else:
        st.warning("No se encontraron videojuegos")


#aplicación principal

st.title("Videojuegos FreeToGame")
st.write("Explorador de videojuegos gratuitos según su género, plataforma y año de lanzamiento.")

try:

    df_original = obtener_datos()

    origen = "API de FreeToGame"

except (requests.exceptions.RequestException, ValueError):

    st.warning("No se pudo conectar con la API. Se intentará utilizar el archivo de respaldo.")

    try:

        df_original = pd.read_csv("respaldo_videojuegos.csv")

        origen = "Archivo CSV de respaldo"

    except (OSError, ValueError):

        st.error("No se pudo acceder a la API ni al archivo de respaldo.")

        st.stop()

df, fechas_faltantes = preparar_datos(df_original)

if len(df) == 0:

    st.error("No existen videojuegos con datos válidos para realizar el análisis.")

    st.stop()

st.sidebar.header("Filtros")

generos = df["genre"].dropna().unique().tolist()

generos.sort()

generos.insert(0, "Todos")

genero = st.sidebar.selectbox("Género", generos)

plataformas = df["platform"].dropna().unique().tolist()

plataformas.sort()

plataformas.insert(0, "Todas")

plataforma = st.sidebar.radio("Plataforma", plataformas)

año_minimo = int(df["año"].min())

año_maximo = int(df["año"].max())

if año_minimo == año_maximo:

    años = (año_minimo, año_maximo)

    st.sidebar.write("Año de lanzamiento:", año_minimo)

else:

    años = st.sidebar.slider("Años de lanzamiento",
                             año_minimo,
                             año_maximo,
                             (año_minimo, año_maximo))

df_filtrado = filtrar_datos(df, genero, plataforma, años)

st.sidebar.write("Los filtros se aplican al resumen, los gráficos y el catálogo.")
st.sidebar.divider()
st.sidebar.subheader("Fuente de información")
st.sidebar.write(origen)

respaldo = df_original.to_csv(index=False)

st.sidebar.download_button("Descargar respaldo completo",
                           data=respaldo,
                           file_name="respaldo_videojuegos.csv",
                           mime="text/csv")

resumen, analisis, catalogo = st.tabs(["Resumen",
                                      "Análisis",
                                      "Catálogo"])

with resumen:
    mostrar_resumen(df_filtrado, fechas_faltantes)

with analisis:
    mostrar_graficos(df_filtrado, años)

with catalogo:
    mostrar_catalogo(df_filtrado)

st.divider()
st.write("Fuente de los datos: FreeToGame")
st.link_button("Visitar FreeToGame",
               "https://www.freetogame.com")
