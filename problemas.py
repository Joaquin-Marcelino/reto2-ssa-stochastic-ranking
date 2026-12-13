"""Problemas de diseño en ingeniería con restricciones.

Cada función de evaluación devuelve (f, phi): el valor de la función
objetivo y la violación total de restricciones
phi(x) = sum(max(0, g_i(x))**2). Una solución es factible si phi == 0.
"""

import numpy as np

def evaluarResorte(t):
    """Evalúa el resorte de compresión. t = [t1, t2, t3]. Devuelve (f, phi)."""
    # 1. Sacamos las 3 variables del vector t
    t1, t2, t3 = t
    # 2. Función objetivo:
    f = (t3 + 2) * t2 * (t1 ** 2)

    # 3. Restricciones g(t) <= 0
    g1 = 1 - (((t2 ** 3) *t3) / (71785 * (t1 ** 4)) )

    denom = ((12566) * ((t2 * t1 ** 3) - t1 ** 4))

    if abs(denom) < 1e-12:
      g2 = 1e6  
    else:
        g2 = ((4 * (t2 ** 2) - t1 * t2) / denom ) + ((1) / (5108 * t1 ** 2)) - 1

    g3 = 1 - ((140.45 * t1) / ( t2 ** 2 * t3 ))

    g4 = ((t1 + t2) / 1.5 ) - 1

    # 4. Metemos las 4 restricciones en un arreglo y calculamos phi
    g = np.array ([g1, g2, g3, g4])
    phi = np.sum(np.maximum(0,g) ** 2)

    return f, phi


def evaluarViga(x):
    """Evalúa la viga soldada. x = [x1, x2, x3, x4]. Devuelve (f, phi)."""

    x1, x2, x3, x4 = x

    #Constantes fisicas del acero 
    P = 6000.0
    L = 14.0
    E = 30e6
    G = 12e6
    tau_max = 13600.0
    sigma_max = 30000.0
    delta_max = 0.25

    # 2. Función objetivo: minimizar el costo de la viga
    f = 1.10471 * (x1 ** 2) * x2 + 0.04811 * x3 * x4 * (14.0 + x2)

    # 3. Cálculos físicos auxiliares
    tau_prima = P / (np.sqrt(2) * x1 * x2)
    M = P * (L + x2 / 2.0)
    R = np.sqrt((x2 ** 2) / 4.0 + ((x1 + x3) / 2.0) ** 2)
    J = 2.0 * (np.sqrt(2) * x1 * x2 * ((x2 ** 2) / 12.0 + ((x1 + x3) / 2.0) ** 2))
    tau_biprima = (M * R) / J

    tau = np.sqrt(tau_prima ** 2 + 2.0 * tau_prima * tau_biprima * (x2 / (2.0 * R)) + tau_biprima ** 2)
    sigma = (6.0 * P * L) / (x4 * (x3 ** 2))
    delta = (4.0 * P * (L ** 3)) / (E * (x3 ** 3) * x4)
    Pc = (4.013 * E * np.sqrt((x3 ** 2) * (x4 ** 6) / 36.0) / (L ** 2)) * (1.0 - (x3 / (2.0 * L)) * np.sqrt(E / (4.0 * G)))

    # 4. Las 7 restricciones g(x) <= 0
    g1 = tau - tau_max
    g2 = sigma - sigma_max
    g3 = x1 - x4
    g4 = 0.10471 * x1 ** 2 + 0.04811 * x3 * x4 * (14.0 + x2) - 5.0
    g5 = 0.125 - x1
    g6 = delta - delta_max
    g7 = P - Pc

    # 5. Arma el arreglo g y calcula phi igual que en el resorte
    g = np.array([g1, g2, g3, g4, g5, g6, g7])
    phi = np.sum(np.maximum(0,g) ** 2)
    return f, phi


# Límites de cada problema (para usarlos con np.clip en SSA)
LIMITES_RESORTE = (np.array([0.05, 0.25, 2.0]), np.array([2.0, 1.30, 15.0]))
LIMITES_VIGA = (np.array([0.1, 0.1, 0.1, 0.1]), np.array([2.0, 10.0, 10.0, 2.0]))

if __name__ == "__main__":
    fR, phiR = evaluarResorte(np.array([0.06, 0.5, 10.0]))
    print("Resorte -> f:", fR, "phi:", phiR)

    fV, phiV = evaluarViga(np.array([0.5, 5.0, 8.0, 0.5]))
    print("Viga -> f:", fV, "phi:", phiV)