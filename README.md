# Fizika togih teles v Unreal Engine

Demonstracijski projekt, ki prikaže simulacijo togih teles v pogonu Unreal Engine 5. Kroglo spustimo z višine, med izvajanjem pa ji spreminjamo **maso** in **odbojnost** ter opazujemo, kako to vpliva na padanje, odboj in trk z drugimi predmeti.

## Vsebina

- [Video](#video)
- [Utemeljitev izbire](#utemeljitev-izbire)
- [Možni scenariji uporabe](#možni-scenariji-uporabe)
- [Funkcionalnosti](#funkcionalnosti)
- [Kako deluje](#kako-deluje)
- [Blueprinti](#blueprinti)
- [Poskusi](#poskusi)
- [Viri](#viri)

## Video

[Oglejte si video demonstracije](media/demo.mp4)

## Utemeljitev izbire

Za temo sem izbral fiziko togih teles v Unreal Engine, ker:

- **je nova snov:** pri študiju smo igre razvijali v ogrodju libGDX, Unreal Engine pa ni bil obravnavan;
- **je osnova številnih iger:** padanje, trki in odboji nastopajo v skoraj vsaki 3D igri;
- **je fizika že vgrajena:** pogon vsebuje fizikalni sistem Chaos, zato trkov in gibanja ni treba programirati ročno;
- **omogoča hiter razvoj:** z vizualnim skriptnim sistemom Blueprint je mogoče lastnosti telesa spreminjati med izvajanjem brez pisanja kode v C++;
- **je rezultat preverljiv:** obnašanje v igri lahko primerjamo z enačbami iz fizike.

### Prednosti in slabosti

| Prednosti | Slabosti |
| --- | --- |
| Vgrajena 3D fizika in zaznavanje trkov | Velika namestitev in visoke strojne zahteve |
| Vizualno programiranje (Blueprint) | Binarne datoteke, ki jih je v Gitu težko primerjati |
| Lastnosti je mogoče spreminjati med izvajanjem | Za majhne 2D igre je pogon preobsežen |
| Obsežna dokumentacija in skupnost | Rezultat simulacije je odvisen od časovnega koraka |

## Možni scenariji uporabe

1. **Fizikalne uganke:** igralec z utežmi in žogami sproži mehanizme ali podre konstrukcije.
2. **Športne igre:** žoge za košarko, tenis in bowling se razlikujejo po masi in odbojnosti.
3. **Rušenje objektov:** težja krogla zid razmeče močneje kot lažja.
4. **Interaktivno okolje:** škatle, sodi in steklenice se odzovejo na igralca ali eksplozijo.
5. **Izobraževalne simulacije:** prikaz prostega pada, gibalne količine in prožnosti trkov.
6. **Navidezna resničnost:** predmeti, ki jih uporabnik prime in vrže, se obnašajo pričakovano.
7. **Logistika in robotika:** preizkus zlaganja in padanja paketov pred uporabo v resničnem okolju.
8. **Film in animacija:** realistično padanje predmetov brez ročnega animiranja.

## Funkcionalnosti

- spust krogle z višine 5 m in ponovitev poskusa
- spreminjanje mase med izvajanjem (1, 10 in 100 kg)
- spreminjanje odbojnosti med izvajanjem (0,0, 0,5 in 0,9)
- primerjalna krogla s stalno maso 10 kg, ki pade hkrati
- dva enaka kupa škatel, na katera ob zagonu padeta krogli z 1 in 100 kg
- izpis trenutne mase in odbojnosti na zaslonu
  

### Kontrole

| Tipka | Dejanje |
| --- | --- |
| `R` | ponovni spust z začetne višine |
| `1` | masa 1 kg |
| `2` | masa 10 kg |
| `3` | masa 100 kg |
| `4` | odbojnost 0,0 (brez odboja) |
| `5` | odbojnost 0,5 |
| `6` | odbojnost 0,9 (močan odboj) |

Po spremembi mase ali odbojnosti pritisnite `R`, da poskus ponovite z novo vrednostjo. Kupa škatel se ponastavita ob ponovnem zagonu z **Play**.

## Kako deluje

| Element | Naloga |
| --- | --- |
| `BP_Telo` | krogla, ki se odziva na tipke |
| `BP_Primerjava` | krogla s stalno maso za primerjavo |
| `PM_Odboj0`, `PM_Odboj5`, `PM_Odboj9` | fizikalni materiali z različno odbojnostjo |
| `PM_Tla` | fizikalni material tal |
| `L_Fizika` | raven s sceno |
| `Content/Python/pripravi_sceno.py` | skripta, ki ustvari materiale in sceno |

1. **Simulacija:** komponenta krogle ima vklopljeni možnosti *Simulate Physics* in *Enable Gravity*, zato njeno gibanje izračuna pogon.
2. **Masa:** vozlišče *Set Mass Override in Kg* nastavi maso ne glede na velikost krogle.
3. **Odbojnost:** vozlišče *Set Phys Material Override* zamenja fizikalni material krogle. Odbojnost določa lastnost *Restitution*.
4. **Tla:** `PM_Tla` ima *Restitution* 1,0 in način združevanja *Multiply*. Zmnožek je zato enak odbojnosti krogle.
5. **Ponovni spust:** krogla se prestavi na shranjeni začetni položaj, njena linearna in kotna hitrost pa se nastavita na 0.

## Blueprinti

### Začetni položaj in ponovni spust (`R`)

![Blueprint za začetni položaj in ponovni spust](media/blueprint1.png)

### Spreminjanje odbojnosti (`4`, `5`, `6`)

![Blueprint za spreminjanje odbojnosti](media/blueprint2.png)

### Spreminjanje mase (`1`, `2`, `3`)

![Blueprint za spreminjanje mase](media/blueprint3.png)

## Poskusi

### 1. Masa in čas padanja

Čas prostega pada je odvisen od višine, ne pa od mase:

$$t = \sqrt{\frac{2h}{g}} = \sqrt{\frac{2 \cdot 5}{9{,}8}} \approx 1{,}01\ \text{s}$$

Krogli z različnima masama zato pristaneta hkrati.

### 2. Masa in trk

Pri enaki hitrosti ima težja krogla večjo gibalno količino ($p = mv$). Krogla s 100 kg zato svoj kup škatel razmeče močneje kot krogla z 1 kg.

### 3. Odbojnost in višina odboja

Višina prvega odboja je odvisna od koeficienta odbojnosti $e$:

$$h_1 = e^2 \cdot h_0$$

| Odbojnost | Teoretična višina odboja (spust s 5 m) |
| --- | --- |
| 0,0 | 0 m |
| 0,5 | 1,25 m |
| 0,9 | 4,05 m |

Vrednosti v tabeli so izračunane. V simulaciji lahko nekoliko odstopajo zaradi časovnega koraka in dušenja. Zelo majhne odboje pogon zanemari, da se telo umiri.

## Viri

- [Dokumentacija Unreal Engine](https://dev.epicgames.com/documentation/unreal-engine)
- [Git LFS](https://git-lfs.com)
