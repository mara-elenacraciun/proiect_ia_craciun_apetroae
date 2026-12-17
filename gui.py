import tkinter as tk
import numpy as np
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

import algoritm as cod_algo


# Functie pentru rularea Problemei A de reglaj PID
def problema_a():
    # Preluare parametri din campuri, rulare DE si simulare de test
    NP = int(entry_np.get())
    F = float(entry_f.get())
    CR = float(entry_cr.get())
    gens = int(entry_gen.get())

    sol, cost, hist = cod_algo.de_rand_1_bin(cod_algo.fitness_pid, cod_algo.BOUNDS_PID, NP=NP, F=F, CR=CR, max_gen=gens, seed=42)
    
    _, trace_th, _ = cod_algo.simuleaza_pid(sol, theta0=0.20)

    # Afisare rezultate numerice in zona de text
    text_rezultate.delete("1.0", tk.END)
    text_rezultate.insert(tk.END, "Problema A - Reglaj PID\n")
    text_rezultate.insert(tk.END, f"Kp = {sol[0]:.2f}\n")
    text_rezultate.insert(tk.END, f"Ki = {sol[1]:.2f}\n")
    text_rezultate.insert(tk.END, f"Kd = {sol[2]:.2f}\n")
    text_rezultate.insert(tk.END, f"Cost = {cost:.4f}\n")

    # Actualizare grafic de convergenta si grafic unghi pendul
    ax1.clear()
    ax1.plot(hist)
    ax1.set_title("Convergenta DE - Problema A (PID)")
    ax1.set_xlabel("Generatie")
    ax1.set_ylabel("Cost")
    ax1.grid(True)

    timp = np.arange(len(trace_th)) * 0.02
    ax2.clear()
    ax2.plot(timp, trace_th)
    ax2.set_title("Unghiul pendulului în timp (test θ_0 = 0.20 rad)")
    ax2.set_xlabel("Timp (s)")
    ax2.set_ylabel("Unghi (rad)")
    ax2.grid(True)

    fig.tight_layout()
    canvas.draw()


# Functie pentru rularea Problemei B de identificare parametri
def problema_b():
    # Preluare parametri din campuri, rulare DE si simulare sistem
    NP = int(entry_np.get())
    F = float(entry_f.get())
    CR = float(entry_cr.get())
    gens = int(entry_gen.get())

    sol, mse, hist = cod_algo.de_rand_1_bin(cod_algo.fitness_identificare, cod_algo.BOUNDS_IDENT, NP=NP, F=F, CR=CR, max_gen=gens, seed=42)
    
    th_sim, _ = cod_algo.simuleaza_sys(sol)

    # Afisare parametri reali, parametri gasiti si eroare MSE
    r = cod_algo.PARAMETRI_REALI
    text_rezultate.delete("1.0", tk.END)
    text_rezultate.insert(tk.END, "Problema B - Identificare param sistem\n\n")
    text_rezultate.insert(tk.END, f"Real:  m={r[0]:.3f}, l={r[1]:.3f}, b={r[2]:.3f}\n")
    text_rezultate.insert(tk.END, f"Gasit: m={sol[0]:.3f}, l={sol[1]:.3f}, b={sol[2]:.3f}\n")
    text_rezultate.insert(tk.END, f"MSE = {mse:.6f}\n")

    # Actualizare grafic de convergenta si comparatie traiectorie masurata cu cea simulata
    ax1.clear()
    ax1.plot(hist)
    ax1.set_title("Convergenta DE - Problema B (Identificare param)")
    ax1.set_xlabel("Generatie")
    ax1.set_ylabel("MSE")
    ax1.grid(True)

    timp = np.arange(len(cod_algo.TH_MAS)) * 0.02
    ax2.clear()
    ax2.plot(timp, cod_algo.TH_MAS, ".", markersize=3, label="Masurat (zgomot)")
    ax2.plot(timp, th_sim, "-", label="Simulat (DE)")
    ax2.set_title("Traiectorie masurata vs. simulata")
    ax2.set_xlabel("Timp (s)")
    ax2.set_ylabel("Unghi (rad)")
    ax2.legend()
    ax2.grid(True)

    fig.tight_layout()
    canvas.draw()


# Initializare fereastra principala
root = tk.Tk()
root.title("Evolutie Diferentiala - Pendul Inversat")

# Panou stanga cu campuri de intrare, butoane de rulare si camp de rezultate
panou_stanga = tk.Frame(root, padx=10, pady=10)
panou_stanga.pack(side=tk.LEFT, fill=tk.Y)

tk.Label(panou_stanga, text="NP (populatie):").pack(anchor="w")
entry_np = tk.Entry(panou_stanga)
entry_np.insert(0, "30")
entry_np.pack(fill=tk.X, pady=(0, 5))

tk.Label(panou_stanga, text="F (amplificare):").pack(anchor="w")
entry_f = tk.Entry(panou_stanga)
entry_f.insert(0, "0.8")
entry_f.pack(fill=tk.X, pady=(0, 5))

tk.Label(panou_stanga, text="CR (incrucisare):").pack(anchor="w")
entry_cr = tk.Entry(panou_stanga)
entry_cr.insert(0, "0.9")
entry_cr.pack(fill=tk.X, pady=(0, 5))

tk.Label(panou_stanga, text="Generatii:").pack(anchor="w")
entry_gen = tk.Entry(panou_stanga)
entry_gen.insert(0, "60")
entry_gen.pack(fill=tk.X, pady=(0, 10))

tk.Button(panou_stanga, text="Ruleaza Problema A (PID)", command=problema_a).pack(fill=tk.X, pady=3)
tk.Button(panou_stanga, text="Ruleaza Problema B (Identificare param)", command=problema_b).pack(fill=tk.X, pady=3)

text_rezultate = tk.Text(panou_stanga, width=38, height=16)
text_rezultate.pack(fill=tk.BOTH, expand=True, pady=(10, 0))

# Panou dreapta pentru afisarea celor doua grafice in fereastra
fig = Figure(figsize=(7, 5))
ax1 = fig.add_subplot(2, 1, 1)
ax2 = fig.add_subplot(2, 1, 2)

canvas = FigureCanvasTkAgg(fig, master=root)
canvas.get_tk_widget().pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

root.mainloop()