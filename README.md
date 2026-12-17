# proiect_ia_craciun_apetroae
<br><br>
# Proiect Evolutie Diferentiala: pendulul inversat

Proiectul aplica varianta standard a algoritmului de <b> Evolutie Diferentiala</b> (mutatie diferentiala, incrucisare binomiala si selectie greedy) pe doua probleme diferite, ambele legate de pendulul inversat. In ambele cazuri, fiecare individ din populatie este un vector real, iar functia de fitness nu are o formula analitica simpla, fiind calculata printr-o simulare numerica a sistemului.

# Problema 1: optimizarea parametrilor unui controller PID<br>
Fiecare individ este un vector real cu constantele de reglaj (Kp, Ki, Kd). Fitness-ul este calculat printr-o simulare care penalizeaza devierea de la verticala si oscilatiile. Algoritmul evolueaza acesti parametri pana cand pendulul este stabilizat rapid.

# Problema 2: identificarea parametrilor sistemului <br>
Fiecare individ este un vector real cu parametrii fizici ai pendulului (masa, lungimea, coeficientul de frecare). Fitness-ul este eroarea patratica medie dintre traiectoria unghiului simulata cu parametrii candidati si o traiectorie masurata (generata cu parametri cunoscuti si zgomot). Algoritmul cauta parametrii care reproduc cel mai bine comportamentul sistemului real.

# Experimente <br>
Se testeaza mai multe valori pentru dimensiunea populatiei, factorul de mutatie si probabilitatea de incrucisare, cu minimum 30 de rulari independente pentru fiecare combinatie, raportand media si abaterea standard. Se afiseaza grafice de convergenta si rezultatele finale pentru ambele probleme.
