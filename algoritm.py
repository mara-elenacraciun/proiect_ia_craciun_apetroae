import math
import random

def de_rand_1_bin(fitness_fn, bounds, NP=30, F=0.8, CR=0.9, max_gen=60, seed=None):
    # fitness_fn, minimizare
    # bounds, pentru fiecare parametru, un (minim, maxim), per fiecare element din params al fitness
    # NP, cati indivizi
    # F, pas mutatie
    # max_gen    -> de cate ori repetam procesul de evolutie (numarul de generatii).

    if seed is not None:
        random.seed(seed)

    D = len(bounds)  # numarul de parametri (gene)

    # populatie initiala: valori aleatoare in limite
    populatie = []
    for i in range(NP):
        individ = []
        for j in range(D):
            minim = bounds[j][0]
            maxim = bounds[j][1]
            individ.append(random.uniform(minim, maxim))
        populatie.append(individ)

    # eval populatiei initiale
    fitness = []
    for i in range(NP):
        fitness.append(fitness_fn(populatie[i]))

    istoric = [min(fitness)]

    # iterez prin toate generatiile
    for gen in range(max_gen):
        populatie_noua = []
        fitness_nou = []

        for i in range(NP):
            # 3 indivizi diferiti intre ei SI diferiti de i
            r1 = i
            while r1 == i:
                r1 = random.randint(0, NP - 1)
            r2 = i
            while r2 == i or r2 == r1:
                r2 = random.randint(0, NP - 1)
            r3 = i
            while r3 == i or r3 == r1 or r3 == r2:
                r3 = random.randint(0, NP - 1)

            # Mutatia auto referentiala m = x_r1 + F * (x_r2 - x_r3)
            mutant = []
            for j in range(D):
                valoare = populatie[r1][j] + F * (populatie[r2][j] - populatie[r3][j])
                # bounds check
                if valoare < bounds[j][0]:
                    valoare = bounds[j][0]
                if valoare > bounds[j][1]:
                    valoare = bounds[j][1]
                mutant.append(valoare)

            # incrucisare binomiala
            j_rand = random.randint(0, D - 1)  # cel putin o gena vine din mutant!!!!!
            trial = []
            for j in range(D):
                if random.random() < CR or j == j_rand:
                    trial.append(mutant[j])
                else:
                    trial.append(populatie[i][j])

            # selectie: pastram trial-ul daca nu e mai slab
            fitness_trial = fitness_fn(trial)
            if fitness_trial <= fitness[i]:
                populatie_noua.append(trial)
                fitness_nou.append(fitness_trial)
            else:
                populatie_noua.append(populatie[i])
                fitness_nou.append(fitness[i])

        populatie = populatie_noua
        fitness = fitness_nou
        istoric.append(min(fitness))

    # cel mai bun individ
    idx_best = 0
    for i in range(NP):
        if fitness[i] < fitness[idx_best]:
            idx_best = i

    return populatie[idx_best], fitness[idx_best], istoric

# Fizica pendulului inversat pe carucior (cart-pole)
def pas_pendul(x, x_dot, th, th_dot, F, m_c, m_p, l, b, dt):
    g = 9.8 # acceleratie gravitationala
    m_tot = m_c + m_p # masa totala

    # proiectiile unghiului pe axele Ox si Oy (directia pendulului)
    sin_th = math.sin(th)
    cos_th = math.cos(th)

    tmp = (F + m_p * l * th_dot * th_dot * sin_th) / m_tot # forta F + efect centrifug
    frecare = b * th_dot / (m_p * l) # amortizarea din frecare

    # acceleratia unghiulara a pendulului (Euler-Lagrange)
    th_acc = (g * sin_th - cos_th * tmp - frecare) / (
        l * (4.0 / 3.0 - m_p * cos_th * cos_th / m_tot)
    )
    x_acc = tmp - m_p * l * th_acc * cos_th / m_tot # acceleratia caruciorului

    # integrare Euler (actualizarea starii)
    x = x + dt * x_dot
    x_dot = x_dot + dt * x_acc
    th = th + dt * th_dot
    th_dot = th_dot + dt * th_acc
    return x, x_dot, th, th_dot

# Problema A: reglaj PID [Kp, Ki, Kd]
BOUNDS_PID = [(0.0, 100.0), (0.0, 20.0), (0.0, 50.0)]

def simuleaza_pid(params, theta0=0.15, steps=350, dt=0.02):
    Kp = params[0]
    Ki = params[1]
    Kd = params[2]

    # parametrii pendulului
    m_c = 1.0
    m_p = 0.1
    l = 0.5
    b = 0.01

    # starea initiala
    x = 0.0
    x_dot = 0.0
    th = theta0
    th_dot = 0.0

    integrala = 0.0
    cost = 0.0
    trace_th = []
    trace_x = []

    for t in range(steps):
        trace_th.append(th)
        trace_x.append(x)

        # forta data de PID, limitata intre -10 si 10
        integrala = integrala + th * dt
        F = Kp * th + Ki * integrala + Kd * th_dot
        if F > 10.0:
            F = 10.0
        if F < -10.0:
            F = -10.0

        x, x_dot, th, th_dot = pas_pendul(x, x_dot, th, th_dot, F, m_c, m_p, l, b, dt)

        # costul = suma erorilor de unghi
        cost = cost + abs(th) * dt

        # daca pendulul cade / cart se destabilizeaza, penalizam si oprim
        if abs(th) > 0.5 or abs(x) > 2.4:
            cost = cost + (steps - t) * dt
            break

    return cost, trace_th, trace_x

def fitness_pid(params):
    # media costurilor pentru doua unghiuri initiale diferite
    c1, _, _ = simuleaza_pid(params, theta0=-0.15)
    c2, _, _ = simuleaza_pid(params, theta0=0.12)
    return (c1 + c2) / 2

# folositi la simularea reala / benchmark
PARAMETRI_REALI = [0.30, 0.60, 0.05]  # masa pendul(m_p), lungime(l), coef frecare(b)

BOUNDS_IDENT = [(0.15, 0.80), (0.30, 1.20), (0.00, 0.10)]

# dt e pasul de timp
def simuleaza_sys(params, steps=250, dt=0.02):
    m_p = params[0]
    l = params[1]
    b = params[2]
    m_c = 1.0 # masa = 1

    # S(0) STARE INITIALA
    # pornim din pozitia de jos
    x = 0.0 # pozitie
    x_dot = 0.0 # pozitie_derivata = viteza
    th = math.pi - 0.8 # unghiul pendulului
    th_dot = 0.0 # viteza unghiulara

    trace_th = []
    trace_x = []

    for k in range(steps):
        trace_th.append(th)
        trace_x.append(x)

        # forta cunoscuta care misca caruciorul
        F = 3.0 * math.sin(2.5 * k * dt)
        x, x_dot, th, th_dot = pas_pendul(x, x_dot, th, th_dot, F, m_c, m_p, l, b, dt)

    return trace_th, trace_x

def genereaza_date_masurate(noise_std=0.015, seed=42):
    # simulam cu parametrii reali si adaugam zgomot!
    random.seed(seed)
    th_curat, x_curat = simuleaza_sys(PARAMETRI_REALI)

    th_mas = []
    x_mas = []
    for k in range(len(th_curat)):
        th_mas.append(th_curat[k] + random.gauss(0.0, noise_std))
        x_mas.append(x_curat[k] + random.gauss(0.0, noise_std))

    return th_mas, x_mas

# generam datele masurate o singura data
TH_MAS, X_MAS = genereaza_date_masurate()

def fitness_identificare(params):
    th_sim, x_sim = simuleaza_sys(params)

    # eroarea medie patratica
    suma = 0.0
    for k in range(len(TH_MAS)):
        suma = suma + (th_sim[k] - TH_MAS[k]) ** 2 + (x_sim[k] - X_MAS[k]) ** 2
    return suma / len(TH_MAS)