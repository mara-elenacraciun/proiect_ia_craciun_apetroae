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