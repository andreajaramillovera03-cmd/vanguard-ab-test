# Vanguard: test A/B del nuevo proceso online

¿La nueva web de Vanguard consigue que más clientes terminen el proceso online? Análisis de un experimento A/B real con **más de 50.000 clientes**, usando Python, estadística inferencial y Tableau.

![Embudo Control vs Test](figures/08_embudo_control_test.png)

---

## Contexto

Vanguard, una gestora de inversiones de EEUU, rediseñó su proceso online: una interfaz más moderna y mensajes de ayuda en cada paso. Para comprobar si funcionaba mejor, hizo un **test A/B** entre el **15/03/2017 y el 20/06/2017**:

| Grupo | Qué vio | Clientes |
|---|---|---|
| **Control** | La web de siempre | 23.532 |
| **Test** | La web nueva | 26.968 |

Los dos grupos hacían el mismo proceso: `start → step_1 → step_2 → step_3 → confirm`.

## Preguntas de investigación

1. ¿Quiénes son los clientes que usan el proceso online? ¿Jóvenes o mayores, nuevos o antiguos?
2. ¿La nueva web aumenta la **tasa de finalización**?
3. ¿La mejora supera el **umbral del 5 %** que Vanguard fijó para que el rediseño compense?
4. ¿La nueva web reduce los **errores** y el **tiempo** en cada paso?
5. ¿Estuvo bien diseñado el experimento?

## Resultados principales

| KPI | Control | Test | Diferencia |
|---|---|---|---|
| Tasa de finalización | 65,6 % | **69,3 %** | **+3,7 puntos** |
| Visitas con vuelta atrás (error) | 20,5 % | 27,0 % | +6,5 puntos |
| Tiempo mediano step_3 → confirm | 76 s | **52 s** | −24 s |

| Hipótesis | Test estadístico | Resultado |
|---|---|---|
| Test completa más que Control | z de dos proporciones | ✅ Sí (p < 0,001) |
| La mejora supera los 5 puntos | z con umbral | ❌ No (IC 95 %: 2,9 a 4,5 puntos) |
| Test tiene más errores | z de dos proporciones | ⚠️ Sí (p < 0,001) |
| Grupos comparables (edad, antigüedad, saldo, género) | Mann-Whitney U, chi-cuadrado | ✅ Diferencias mínimas |

**Veredicto:** la nueva web **funciona mejor**, y la diferencia es estadísticamente significativa. Pero la mejora **no alcanza el umbral del 5 %** de Vanguard. Además, genera más vueltas atrás y su ventaja se reduce con el tiempo (posible efecto novedad).

**Recomendaciones:**
1. Lanzar la nueva web, pero antes revisar los pasos 1 y 2, donde se concentran las vueltas atrás.
2. Dar apoyo a los clientes de 70 años o más, el grupo que menos completa el proceso.
3. Alargar o repetir el test con grupos 50/50 para descartar el efecto novedad.

## Datos

Datos proporcionados por Ironhack ([descarga](https://github.com/data-bootcamp-v4/lessons/tree/main/5_6_eda_inf_stats_tableau/project/files_for_project)):

| Archivo | Contenido |
|---|---|
| `df_final_demo.txt` | Perfil de cada cliente: edad, género, antigüedad, nº de cuentas, saldo, llamadas y logins |
| `df_final_web_data_pt_1.txt` + `pt_2.txt` | Cada paso que hace cada cliente en la web, con fecha y hora |
| `df_final_experiment_clients.txt` | Grupo de cada cliente en el experimento (Control / Test) |

### Limpieza realizada
- Unión de las dos partes de los datos web y eliminación de **10.764 filas duplicadas**.
- Eliminación de **15 clientes sin datos** demográficos (0,02 %).
- Género "X" (3 casos) unificado como "U" (desconocido).
- Exclusión de **20.109 clientes** que no participaron en el experimento.
- Conversión de fechas y tipos, y renombrado de columnas.

## Estructura del proyecto

```
vanguard-ab-test/
├── config.yaml          # rutas y parámetros (alpha, umbral, colores...)
├── requirements.txt     # librerías necesarias
├── data/
│   ├── raw/             # datos originales (no se suben: ver enlace de descarga)
│   └── clean/           # datos limpios y archivos para Tableau
├── notebooks/
│   ├── 01_exploracion_limpieza.ipynb
│   ├── 02_demografia_comportamiento.ipynb
│   └── 03_kpis_hipotesis_evaluacion.ipynb
├── src/                 # funciones reutilizables
│   ├── config.py        # carga de config.yaml
│   ├── cleaning.py      # carga, limpieza y unión de datos
│   ├── kpis.py          # cálculo de KPIs
│   ├── stats_tests.py   # tests de hipótesis
│   └── plots.py         # gráficos
├── figures/             # gráficos exportados
└── tableau/             # dashboard de Tableau
```

## Cómo ejecutarlo

```bash
git clone https://github.com/TU_USUARIO/vanguard-ab-test.git
cd vanguard-ab-test
pip install -r requirements.txt
```

1. Descarga los 4 archivos `.txt` del enlace de datos y guárdalos en `data/raw/`.
2. Ejecuta los notebooks en orden: `01` → `02` → `03`.

## Tecnologías

Python (pandas, NumPy, Matplotlib, Seaborn, SciPy, statsmodels) · Jupyter · Tableau · Git/GitHub

## Gestión del proyecto

- **Tablero Kanban (Trello):** [enlace al tablero](PON_AQUI_EL_ENLACE_DE_TRELLO)
- **Presentación:** [enlace a las diapositivas](PON_AQUI_EL_ENLACE_DE_LAS_DIAPOSITIVAS)
- **Dashboard de Tableau:** [enlace a Tableau Public](PON_AQUI_EL_ENLACE_DE_TABLEAU)

## Autores

- Yassine Kherrab
- NOMBRE_DE_TU_COMPAÑERA
