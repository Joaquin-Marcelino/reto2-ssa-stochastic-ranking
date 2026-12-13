"""Interfaz gráfica (Tkinter) para ejecutar SSA-SR en una corrida.

Permite elegir problema, Pf, N, iteraciones y semilla, y muestra el
vector de diseño encontrado junto con las gráficas de convergencia
y de porcentaje de individuos factibles.
"""

import tkinter as tk
from tkinter import ttk, messagebox
import numpy as np
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from problemas import evaluarResorte, LIMITES_RESORTE, evaluarViga, LIMITES_VIGA
from ssa_sr import ejecutarSSA


class InterfazSSA:
    def __init__(self, raiz):
        self.raiz = raiz
        self.raiz.title("SSA + Stochastic Ranking - Optimización con Restricciones")
        self.raiz.geometry("1150x680")

        #PANEL IZQUIERDO: Controles y resultados
        panelIzq = ttk.Frame(raiz, padding=15)
        panelIzq.pack(side=tk.LEFT, fill=tk.Y)

        ttk.Label(panelIzq, text="Parámetros de SSA-SR", font=("Arial", 13, "bold")).pack(pady=(0, 10))

        # Selector de problema
        ttk.Label(panelIzq, text="Problema de ingeniería:").pack(anchor="w")
        self.varProblema = tk.StringVar(value="Resorte")
        comboProblema = ttk.Combobox(
            panelIzq, textvariable=self.varProblema,
            values=["Resorte", "Viga"], state="readonly", width=22
        )
        comboProblema.pack(pady=(2, 10), fill=tk.X)

        # Selector / entrada de Pf
        ttk.Label(panelIzq, text="Probabilidad Pf (0.0 a 1.0):").pack(anchor="w")
        self.varPf = tk.StringVar(value="0.2")
        comboPf = ttk.Combobox(
            panelIzq, textvariable=self.varPf,
            values=["0.2", "0.45", "0.8"], width=22
        )
        comboPf.pack(pady=(2, 10), fill=tk.X)

        # Entradas numéricas
        self.entradaN = self._crearEntrada(panelIzq, "Número de salpas (N):", "50")
        self.entradaIter = self._crearEntrada(panelIzq, "Iteraciones máximas:", "1000")
        self.entradaSemilla = self._crearEntrada(panelIzq, "Semilla aleatoria:", "42")

        # Botón de ejecución
        btnEjecutar = ttk.Button(panelIzq, text="Ejecutar optimización", command=self.correrSimulacion)
        btnEjecutar.pack(pady=15, fill=tk.X)

        ttk.Separator(panelIzq, orient="horizontal").pack(fill=tk.X, pady=10)
        ttk.Label(panelIzq, text="Resultados", font=("Arial", 12, "bold")).pack(anchor="w")

        self.textoResultados = tk.Text(panelIzq, width=32, height=14, font=("Consolas", 10), state="disabled")
        self.textoResultados.pack(pady=5, fill=tk.BOTH, expand=True)

        #PANEL DERECHO: Las dos gráficas incrustadas
        panelDer = ttk.Frame(raiz, padding=10)
        panelDer.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        self.figura = Figure(figsize=(7.5, 6.2), dpi=100)
        self.axConv = self.figura.add_subplot(2, 1, 1)
        self.axFact = self.figura.add_subplot(2, 1, 2)
        self.figura.subplots_adjust(hspace=0.4)

        self.canvas = FigureCanvasTkAgg(self.figura, master=panelDer)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    def _crearEntrada(self, contenedor, etiqueta, valorInicial):
        ttk.Label(contenedor, text=etiqueta).pack(anchor="w")
        entrada = ttk.Entry(contenedor)
        entrada.insert(0, valorInicial)
        entrada.pack(pady=(2, 10), fill=tk.X)
        return entrada

    def correrSimulacion(self):
        # 1. Leer y validar parámetros desde la interfaz
        try:
            nombreProblema = self.varProblema.get()
            pf = float(self.varPf.get())
            N = int(self.entradaN.get())
            maxIter = int(self.entradaIter.get())
            semilla = int(self.entradaSemilla.get())

            if not (0.0 <= pf <= 1.0) or N < 2 or maxIter < 1:
                raise ValueError("Valores fuera de rango.")
        except ValueError:
            messagebox.showerror("Error", "Revisa los parámetros: Pf en [0, 1], N >= 2 e iteraciones >= 1.")
            return

        # Seleccionar función y límites según el problema elegido
        if nombreProblema == "Resorte":
            func, limites = evaluarResorte,LIMITES_RESORTE
        else:
            func, limites = evaluarViga, LIMITES_VIGA

        # Ejecutar SSA-SR con los parámetros leídos de la interfaz
        F, F_f, F_phi, histF, histFact, histPct = ejecutarSSA(func, limites, N=N, maxIteraciones=maxIter, pf=pf, semilla=semilla)

        # 3. Mostrar resumen numérico en el cuadro de texto
        estado = "FACTIBLE (phi = 0)" if F_phi == 0 else "NO FACTIBLE"
        disenoTexto = "\n".join([f"  x{i+1} = {val:.6f}" for i, val in enumerate(F)])
        resumen = (
            f"Problema: {nombreProblema} ({len(F)}D)\n"
            f"Pf: {pf} | N: {N} | Iter: {maxIter}\n"
            f"Estado: {estado}\n"
            f"--------------------------\n"
            f"Mejor f(x):   {F_f:.6f}\n"
            f"Violación phi:{F_phi:.6f}\n"
            f"% fact. final:{histPct[-1]:.1f}%\n"
            f"% fact. prom: {np.mean(histPct):.1f}%\n"
            f"--------------------------\n"
            f"Mejor vector de diseño:\n{disenoTexto}"
        )

        self.textoResultados.config(state="normal")
        self.textoResultados.delete("1.0", tk.END)
        self.textoResultados.insert(tk.END, resumen)
        self.textoResultados.config(state="disabled")

        # 4. Actualizar ambas gráficas
        self.actualizarGraficas(nombreProblema, pf, histF, histFact, histPct)

    def actualizarGraficas(self, nombre, pf, histF, histFact, histPct):
        histF = np.array(histF)
        histFact = np.array(histFact)
        pctFact = np.array(histPct)
        generaciones = np.arange(1, len(histF) + 1)

        # Gráfica 1: Convergencia
        self.axConv.clear()
        self.axConv.plot(generaciones, histF, color="#1f77b4", linewidth=1.8, label=f"Mejor f(x) (Pf={pf})")
        infactibles = ~histFact
        genInf = generaciones[infactibles]
        fInf = histF[infactibles]
        paso = 25 if len(genInf) > 50 else 1
        if len(genInf) > 0:
            self.axConv.scatter(genInf[::paso], fInf[::paso], color="#d62728", marker="x", s=40, zorder=5, label="No factible")
        self.axConv.set_title(f"Convergencia - {nombre}")
        self.axConv.set_xlabel("Generación")
        self.axConv.set_ylabel("f(x)")
        self.axConv.legend()
        self.axConv.grid(True, linestyle="--", alpha=0.5)

        # Gráfica 2: Porcentaje de factibilidad
        self.axFact.clear()
        self.axFact.plot(generaciones, pctFact, color="#2ca02c", linewidth=1.8, label="% Factibles")
        self.axFact.set_title(f"Factibilidad de la población - {nombre}")
        self.axFact.set_xlabel("Generación")
        self.axFact.set_ylabel("Factibles (%)")
        self.axFact.set_ylim(-5, 105)
        self.axFact.legend()
        self.axFact.grid(True, linestyle="--", alpha=0.5)

        self.canvas.draw()


if __name__ == "__main__":
    raiz = tk.Tk()
    app = InterfazSSA(raiz)
    raiz.mainloop()