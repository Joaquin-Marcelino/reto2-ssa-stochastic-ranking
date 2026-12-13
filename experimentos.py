"""Experimentos del Reto 2: 30 corridas por problema y valor de Pf.

Imprime la tabla de resultados (promedio, desviación estándar,
# factibles promedio y corridas con F factible) y genera las
gráficas de convergencia y factibilidad de la corrida mediana.
"""

import numpy as np
from problemas import evaluarViga, evaluarResorte, LIMITES_VIGA,  LIMITES_RESORTE
from ssa_sr import ejecutarSSA
import matplotlib.pyplot as plt

def criterioOrden(corrida):
    """Ordena priorizando factibilidad (phi =0) y luego el menor costo f"""
    return (corrida["phi"], corrida["f"])

def correrExperimentos(numCorridas = 30, N = 50, maxIteraciones = 1000):
    """Ejecuta las corridas independientes para ambos problemas y los 3 valores de Pf"""
    problemas = [
        ("Resorte", evaluarResorte, LIMITES_RESORTE),
        ("Viga", evaluarViga, LIMITES_VIGA),
    ]
    valoresPf = [0.2, 0.45, 0.8]

    #Aqui guardaremos la corrida mediana de cada (problema, pf) para graficar despues
    medianas = {}

    print(f"{'Problema':<8} | {'Pf':<4} | {'Optimo(prom)':<12} | {'Desv. Stand':<12} | {'#factibles(prom)':<16} | {'Corridas F factible'}")
    print("-" * 85)

    for nombre, func, lim in problemas:
        for pf in valoresPf:
            corridas = []

            for semilla in range(numCorridas):
                #Llamamos a ejecutarSSA pasando semilla y guarda el resultado
                F, F_f, F_phi, histF, histFact, histPct = ejecutarSSA(func, lim, N=N, maxIteraciones=maxIteraciones, pf=pf, semilla=semilla)

                #Guardamos todo lo de esta corrida en un diccionario
                numFactiblesFinal = (histPct[-1] / 100.0) * N
                corridas.append({
                    "semilla" : semilla,
                    "F" : F,
                    "f" : F_f,
                    "phi" : F_phi,
                    "histF" : histF,
                    "histFact" : histFact,
                    "histPct" : histPct,
                    "numFactiblesFinal" : numFactiblesFinal, 
                })

            #Extraemos arreglos con los valores finales de las 30 corridas
            listaF = np.array([c["f"]for c in corridas])
            listaPhi = np.array([c["phi"] for c in corridas])
            listaFactFinal = np.array([c["numFactiblesFinal"]for c in corridas])

            #Calculamos promedio de f, desviacion estandar de f y promedio de #factibles
            promedioF = np.mean(listaF)
            desvF = np.std(listaF)
            promFactibles = np.mean(listaFactFinal)
            corridasFactibles = np.sum(listaPhi == 0)

            #Ordenamos las corridas usando criterioOrden y sacamos las mediana
            corridasOrdenadas = sorted(corridas, key = criterioOrden)
            corridaMediana = corridasOrdenadas[numCorridas // 2]
            medianas[(nombre, pf)] = corridaMediana 

            print(
                f"{nombre :<8} | {pf :<4} | {promedioF :<12.6f} | {desvF :<12.6f} | "
                f"{promFactibles :<16.2f} | {corridasFactibles}/{numCorridas}" 
            )
    return medianas

def graficarResultados(medianas):
    """Genera y guarda las gráficas de convergencia y porcentaje de factibilidad."""
    colores = {0.2: "#1f77b4", 0.45: "#ff7f0e", 0.8: "#d62728"}
    valoresPf = [0.2, 0.45, 0.8]

    for nombre in ["Resorte", "Viga"]:
        #CONVERGENCIA (con marcadores cuando F es no factible) 
        plt.figure(figsize=(9, 5))

        for pf in valoresPf:
            corrida = medianas[(nombre, pf)]
            histF = np.array(corrida["histF"])
            histFact = np.array(corrida["histFact"])
            generaciones = np.arange(1, len(histF) + 1)

            # Línea continua del mejor f(x) por generación
            plt.plot(generaciones, histF, label=f"Pf = {pf}", color=colores[pf], linewidth=1.8)

            #Crea la máscara booleana para las generaciones NO factibles 
            infactibles = ~histFact

            genInf = generaciones[infactibles]
            fInf = histF[infactibles]

            # Si hay muchos puntos ilegales, ponemos una 'x' cada 25 generaciones para que la gráfica se entienda
            paso = 25 if len(genInf) > 50 else 1
            if len(genInf) > 0:
                plt.scatter(
                    genInf[::paso], fInf[::paso],
                    color=colores[pf], marker="x", s=45, zorder=5,
                    label=f"Pf = {pf} (no factible)"
                )

        plt.title(f"Convergencia en la corrida mediana - {nombre}")
        plt.xlabel("Generación")
        plt.ylabel("Mejor valor de f(x)")
        plt.legend()
        plt.grid(True, linestyle="--", alpha=0.5)
        plt.tight_layout()
        plt.savefig(f"convergencia_{nombre}.png", dpi=300)
        plt.close()

        # PORCENTAJE DE INDIVIDUOS FACTIBLES POR GENERACIÓN 
        plt.figure(figsize=(9, 5))

        for pf in valoresPf:
            corrida = medianas[(nombre, pf)]
            pctFact = np.array(corrida["histPct"])
            generaciones = np.arange(1, len(pctFact) + 1)

            #Calcula el porcentaje de individuos infactibles en cada generación
            pctInfact = 100.0 - pctFact
            print(
                f"{nombre:<7} | Pf={pf:<4} (mediana) -> "
                f"Prom. factibles: {np.mean(pctFact):.1f}% | Prom. infactibles: {np.mean(pctInfact):.1f}%"
            )

            plt.plot(generaciones, pctFact, label=f"Pf = {pf} (% factibles)", color=colores[pf], linewidth=1.8)

        plt.title(f"Porcentaje de individuos factibles por generación - {nombre}")
        plt.xlabel("Generación")
        plt.ylabel("Individuos factibles (%)")
        plt.ylim(-5, 105)
        plt.legend()
        plt.grid(True, linestyle="--", alpha=0.5)
        plt.tight_layout()
        plt.savefig(f"factibilidad_{nombre}.png", dpi=300)
        plt.close()

if __name__ == "__main__":
    medianas = correrExperimentos(numCorridas=30, N=50, maxIteraciones=1000)
    graficarResultados(medianas)