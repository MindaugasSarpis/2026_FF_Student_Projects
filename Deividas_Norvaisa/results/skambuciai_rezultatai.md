# Ar vadovu nusisnekejimas prognozuoja akciju reakcija (isankstines registracijos testas)

Imtis: 5250 skambuciu, 133 imoniu. Be kainu: 17 imoniu.

D (nusisnekejimas - imones norma): vid -0.004, SD 0.137. CAR[0,+1]: vid -0.0001, SD 0.0541.


## H1 (pagrindine): CAR ~ D + D_ilg, klasterizuotos SE pagal imone, spejimas beta_D < 0

beta_D = -0.0084 (SE 0.0061), 95 % PI [-0.0202; 0.0035]
Vienpusis p = 0.0843 | permutacinis vienpusis p = 0.0720 (2000 permutaciju imones viduje)
Prasme: D padidejus 10 proc. punktu, CAR keiciasi -0.08 proc. punkto.
**Kriterijus (p < 0.05, beta_D < 0): NEIVYKDYTAS**

## H2 (antrine): |CAR| ~ D, spejimas beta_D > 0

beta_D = -0.0039 (SE 0.0035), vienpusis p = 0.8681
**Kriterijus: NEIVYKDYTAS**

## Papildoma (NEREGISTRUOTA, tik tyrinejimui)

CAR apkarpytas 1-99 %: beta_D = -0.0084, dvipusis p = 0.1440
Absoliutus lygis vietoj D (CAR ~ nus_dalis): beta = 0.0000

Vidutinis CAR pagal D decilius (1 = daug mazesnis nusisnekejimas nei iprastai, 10 = daug didesnis):

```
              D     CAR      se    n
decilis                             
1       -0.2414  0.0019  0.0026  525
2       -0.1447  0.0002  0.0026  525
3       -0.0960 -0.0040  0.0025  525
4       -0.0564  0.0035  0.0023  525
5       -0.0204 -0.0028  0.0023  525
6        0.0133  0.0004  0.0022  526
7        0.0472  0.0029  0.0023  524
8        0.0851  0.0006  0.0021  525
9        0.1340 -0.0003  0.0023  525
10       0.2416 -0.0038  0.0024  525
```