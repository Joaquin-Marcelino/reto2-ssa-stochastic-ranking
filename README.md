# Reto 2. Manejo de restricciones en optimización continua

**Algoritmos Bioinspirados, ESCOM-IPN, diciembre de 2026**
Equipo: Joaquin Marcelino Medrano y Jaasiel Jared Ramírez Nieto

Implementación del Algoritmo de Enjambre de Salpas (SSA) con manejo de
restricciones mediante Jerarquías Estocásticas (*Stochastic Ranking*, SR)
de Runarsson y Yao. El algoritmo resultante, SSA-SR, se aplica a dos
problemas clásicos de diseño en ingeniería:

- **Resorte de compresión**: 3 variables, 4 restricciones. Óptimo de
  referencia: $f^* \approx 0.012665$.
- **Viga soldada**: 4 variables, 7 restricciones. Óptimo de referencia:
  $f^* \approx 1.72485$.

Para cada problema se probaron los valores $P_f \in \{0.2, 0.45, 0.8\}$
con población $N=50$, $T=1000$ iteraciones y 30 ejecuciones
independientes por caso (180 en total). El mejor valor fue $P_f=0.2$ en
ambos problemas: 30/30 corridas factibles en la viga (promedio 1.8917)
y 19/30 en el resorte (promedio 0.013453). Con $P_f=0.8$ ninguna corrida
terminó factible.

## Requisitos

- Python 3.10 o superior
- NumPy y Matplotlib (ver `requirements.txt`)
- Tkinter, incluido en la instalación estándar de Python, solo para la
  interfaz gráfica

## Instalación

```bash
git clone https://github.com/Joaquin-Marcelino/reto2-ssa-stochastic-ranking.git
cd reto2-ssa-stochastic-ranking
python -m venv .venv
source .venv/bin/activate        # En Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Ejecución

Interfaz gráfica (elegir problema, $P_f$, $N$, iteraciones y semilla, y
ver el diseño encontrado con sus gráficas de convergencia y factibilidad):

```bash
python interfaz.py
```

Experimentos completos (180 ejecuciones; imprime la tabla de resultados
y regenera las gráficas `convergencia_*.png` y `factibilidad_*.png`).
Tarda alrededor de 12 minutos en una computadora personal:

```bash
python experimentos.py
```

Pruebas rápidas de cada módulo:

```bash
python problemas.py   # Evalúa un punto de cada problema
python ssa_sr.py      # Prueba el ranking y una corrida por caso
```

Todas las corridas usan semillas explícitas
(`numpy.random.default_rng`), por lo que los resultados del reporte son
reproducibles exactamente.

## Estructura del proyecto

| Archivo | Descripción |
|---|---|
| `problemas.py` | Funciones objetivo, restricciones, violación $\phi(x)$ y límites de ambos problemas. |
| `ssa_sr.py` | Ordenamiento estocástico y algoritmo SSA-SR completo. |
| `experimentos.py` | 30 corridas por caso, estadísticas, corrida mediana y gráficas. |
| `interfaz.py` | Interfaz gráfica Tkinter para ejecutar y visualizar una corrida. |
| `reporte/main.tex` | Reporte en formato de artículo (LaTeX, plantilla IEEE). |
| `reporte/figuras/` | Gráficas de convergencia y factibilidad usadas en el reporte. |

## Compilar el reporte

El reporte está en `reporte/main.tex` con las figuras en
`reporte/figuras/`. Se compila con pdfLaTeX, por ejemplo subiendo la
carpeta `reporte/` a Overleaf (Menu > Compiler > pdfLaTeX) o con:

```bash
cd reporte
pdflatex main.tex
pdflatex main.tex
```

## Referencias principales

- T. P. Runarsson y X. Yao, "Stochastic ranking for constrained
  evolutionary optimization", *IEEE Transactions on Evolutionary
  Computation*, 4(3), 284-294, 2000.
- S. Mirjalili et al., "Salp swarm algorithm: A bio-inspired optimizer
  for engineering design problems", *Advances in Engineering Software*,
  114, 163-191, 2017.
