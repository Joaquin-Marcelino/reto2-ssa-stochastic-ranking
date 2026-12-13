"""SSA con Jerarquías Estocásticas (SSA-SR).

Integra el Algoritmo de Enjambre de Salpas (Mirjalili et al., 2017)
con Stochastic Ranking (Runarsson y Yao, 2000) para manejar
restricciones sin coeficientes de penalización.
"""

import numpy as np
from problemas import evaluarResorte, LIMITES_RESORTE
from problemas import evaluarViga, LIMITES_VIGA

def rankingEstocastico (f, phi, pf, rng):
    """Ordena los índices de la población usando Stochastic Ranking (Runarsson y Xin Yao)."""
    N = len(f)
    indices = np.arange(N) # [0, 1, 2, ..., N-1]

    for _ in range(N):
        huboIntercambio = False

        for j in range(N-1):
            a = indices [j]
            b = indices [j + 1]
            u = rng.random()

            if (phi[a] == 0 and phi[b] == 0) or (u < pf):
                if f[a] > f[b] : 
                    indices[j], indices[j + 1] = b, a
                    huboIntercambio = True
            else:
                if phi[a] > phi[b]:
                    indices[j], indices[j + 1] = b, a
                    huboIntercambio = True

        if not huboIntercambio:
            break
    return indices

def ejecutarSSA (funcionObjetivo, limites, N = 30, maxIteraciones = 500, pf = 0.45,  semilla = 0):
    """Ejecuta el Algoritmo de Enjambre de Salpas (SSA) con Stochastic Ranking."""
    rng = np.random.default_rng(semilla)
    limiteInferior, limiteSuperior = limites
    dimension = len(limiteInferior)

    # 1. Inicializar poblacion aleatoria dentro de los limites
    X = rng.uniform(limiteInferior, limiteSuperior, size = (N, dimension))

    # Evaluar población inicial
    f = np.zeros(N)
    phi = np.zeros(N)
    for i in range(N):
        f[i], phi[i] = funcionObjetivo(X[i])

    # Elegir Fuente de Alimento F inicial con Ranking Estocastico
    indices = rankingEstocastico(f, phi, pf, rng)
    mejor = indices [0]
    F = X[mejor].copy()
    F_f = f[mejor]
    F_phi = phi[mejor]

    # Historiales para las gráficas del reporte
    historialF = []
    historialFactible = []
    historialPctFactibles = []

    # 2. Ciclo principal de generaciones
    for l in range(1, maxIteraciones + 1):
        # Coeficiente adaptativo c1 (decrece de 2 a 0)
        c1 = 2.0 * np.exp(-((4.0 * l / maxIteraciones) ** 2))

        # Actualizar la salpa líder (salpa 0) alrededor de F
        c2 = rng.random(dimension)
        c3 = rng.random(dimension)
        paso = c1 * ((limiteSuperior - limiteInferior) * c2 + limiteInferior)
        X[0] = np.where( c3 >= 0.5, F + paso, F - paso)

        # Actualizar las seguidoras (actualización sincrónica: todas usan
        # las posiciones de la iteración anterior)
        X[1:] = (X[1:] + X[:-1]) / 2

        # Asegurar que ninguna salpa se salga de los límites
        X = np.clip(X, limiteInferior,limiteSuperior)

        # Reevaluar a toda la población
        for i in range(N):
            f[i], phi[i] = funcionObjetivo(X[i])
        # Juntamos a F (en la posición 0) con las N salpas actuales (N + 1 candidatos)
        candidatosX = np.vstack([F, X])
        candidatosF = np.insert(f, 0, F_f)
        candidatosPhi = np.insert(phi, 0, F_phi)

        # Ordenamos a todos juntos con Ranking Estocástico
        indices = rankingEstocastico(candidatosF, candidatosPhi, pf, rng)
        mejor = indices[0]

        # El ganador absoluto del ranking se convierte en la nueva fuente de alimento F
        F = candidatosX[mejor].copy()
        F_f = candidatosF[mejor]
        F_phi = candidatosPhi[mejor]

        # Guardar los datos de esta generación
        historialF.append(F_f)
        historialFactible.append(F_phi == 0)

        # Porcentaje de salpas factibles en esta generación
        pctFactibles = (np.sum(phi == 0) * 100) / N
        historialPctFactibles.append(pctFactibles)

    return F, F_f, F_phi, historialF, historialFactible, historialPctFactibles

if __name__ == "__main__":
    # 4 salpas de juguete:
    # Salpa 0: factible, cara         (f=50, phi=0.0)
    # Salpa 1: muy ilegal, barata     (f=10, phi=5.0)
    # Salpa 2: factible, buen precio  (f=20, phi=0.0)
    # Salpa 3: casi legal, baratísima (f=5,  phi=0.02)
    f_prueba = np.array([50.0, 10.0, 20.0, 5.0])
    phi_prueba = np.array([0.0, 5.0, 0.0, 0.02])

    rng = np.random.default_rng(42)

    print("Con Pf = 0.0 (solo factibilidad):", rankingEstocastico(f_prueba, phi_prueba, 0.0, rng))
    print("Con Pf = 1.0 (solo costo f):     ", rankingEstocastico(f_prueba, phi_prueba, 1.0, rng))
    print("Con Pf = 0.45 (balanceado):      ", rankingEstocastico(f_prueba, phi_prueba, 0.45, rng))

    problemas = [
        ("Resorte", evaluarResorte, LIMITES_RESORTE),
        ("Viga", evaluarViga, LIMITES_VIGA),
    ]

    for nombre, func, lim in problemas:
        for pf_prueba in [0.2, 0.45, 0.8]:
            F, F_f, F_phi, hist_f, hist_fact, hist_pct = ejecutarSSA(
                func, lim, N=50, maxIteraciones=1000, pf=pf_prueba, semilla=42
            )
            print(f"{nombre:7s} | Pf={pf_prueba:<4} | f={F_f:.6f} | phi={F_phi:.6f} | %fact={hist_pct[-1]:.1f}%")