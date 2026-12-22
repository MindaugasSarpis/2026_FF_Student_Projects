# Nusišnekėjimo profilis: Buffett

Atsakymų: 236 | modelis: `clarity_v2` | sesijos: CNBC 2014-05-05, CNBC 2018-05-07

Nevertinta 37 porų (replikoje nėra klausimo). Nutrauktų atsakymų tarp vertinamų: 13%.

> **Patikra su žmonėmis** (107 Johnsono poros, 7 žymėtojai): NUSIŠNEKA dalis sutampa su žmonių vertinimu (modelis 63 %, žmonės 59 %); modelis su žmonėmis sutaria ne blogiau nei žmonės tarpusavyje (kapa 0,37 ir 0,26); atpažįsta neaiškius atsakymus geriau nei vien ilgis (AUC 0,77 ir 0,64; LR testas kontroliuojant ilgį p = 0,0004). Tuščios kalbos ir temos keitimo skirstymas NEPATVIRTINTAS: modelis su žmonėmis šiame lygyje nesutampa, o NKA rodikliai nelenkia atsakymo ilgio.

## Pagrindinis matas (dalis atsakymų, 95 % bootstrap intervalas)

| Matas | CNBC 2014-05-05 | CNBC 2018-05-07 | Visos |
|---|---|---|---|
| **NUSIŠNEKA (neatsako tiesiogiai)** | 63% [53%–72%] | 60% [52%–68%] | 61% [55%–68%] |

Atskaitos taškas (Bull, 2003): politikai TV interviu aiškiai atsako į 39–46 % klausimų, ne politikai į 70–89 %. Palyginimas apytikslis, nes apibrėžimai nevisiškai sutampa.

## Orientaciniai matai (nepatvirtinti, nenaudoti išvadoms)

| Matas | CNBC 2014-05-05 | CNBC 2018-05-07 | Visos |
|---|---|---|---|
| KALBA TUSCIAI | 9% [5%–15%] | 7% [3%–12%] | 8% [5%–11%] |
| KEICIA TEMA | 48% [38%–57%] | 44% [36%–53%] | 46% [39%–52%] |
| NEZINO / NEPRISIMENA | 3% [0%–7%] | 5% [2%–9%] | 4% [2%–7%] |
| ATSISAKO ATSAKYTI | 2% [0%–5%] | 2% [0%–5%] | 2% [0%–4%] |

Patikroje žmonės tuščia kalba laikė 34 % atsakymų, modelis 4 %; temos keitimu žmonės 14 %, modelis 47 %. Nežino ar neprisimena: žmonės 3 %, modelis 8 %.

## Aprašomoji informacija

Dažniausiai kartojamos frazės:

- „in the united states“ (6 atsakymuose)
- „all kinds of things“ (5 atsakymuose)
- „a lot of money“ (5 atsakymuose)
- „that sort of thing“ (4 atsakymuose)
- „rest of the world“ (4 atsakymuose)
- „from time to time“ (3 atsakymuose)
- „i bought that stock“ (3 atsakymuose)
- „you not gon na“ (3 atsakymuose)
- „not gon na get“ (3 atsakymuose)
- „love the idea of“ (3 atsakymuose)

Dažniausiai atsakymuose įvedami asmenys ir organizacijos, kurių nebuvo klausime:

- Charlie (19)
- it-- (11)
- American (8)
- It-- (8)
- Coca-Cola (6)
- Apple (5)
- Bill (5)
- World War II (3)
- Warren (3)
- about-- (3)

## Neaiškių atsakymų pavyzdžiai (didžiausia modelio tikimybė)

- **K:** Well, that's a problem too. It's still a generational issue. I don't get to answer for Bill.
  **A:** But you set it up in a case there in the sense that if I didn't give it all to philanthropy, I can arrange it so it's greater than this. But I could certainly create 60 percent that would be dynastic wealth. And if I was really concerned about dynastic wealth, as many people are, I could set it up so that far more than 60 percent went to — *(neaiškus, p=0.99)*

- **K:** So the question is this, and I don't know if -- you've ever heard it. Would you want to battle a – one horse sized duck or 100 duck sized horses? And there's huge debate on the internet about what the right answer is to this question.
  **A:** Well, you've gone to the wrong place to find the answer. I'll-- I will-- go out and buy a bunch of ducks that meet the test and horses that meet the test and we'll have a real life illustration. But-- I do not bring any insight into that one. Bill probably knows the answer already. *(neaiškus, p=0.99)*

- **K:** Neither of them. Okay. Warren?
  **A:** Why the light goes on when you hit the switch, but I couldn't understand the book. I had to move on. I read (former U.S. Treasury Secretary) Tim Geithner's book which will be out in another week or so, and anybody, politician or financial manager, financial supervisor should read that book. Tim correctly says that you're going to run into more panics in the future, and there's not a thing about th… *(neaiškus, p=0.98)*

- **K:** Why do you think this is? Is this a sign of concern about what's happening? What would be your guess?
  **A:** I don't know. I'm not good on interest rates. One thing I know ten years from now they probably won't be at 2.57 or 3.57. *(neaiškus, p=0.98)*

## Aiškių atsakymų pavyzdžiai

- **K:** About $4 billion. I just wonder, as a shareholder, as someone who has a big stake in the company, did that concern you?
  **A:** No. The answer is no. It did not affect the Gap net worth, the GAP earnings or anything of that sort. And, actually, the change they're making with our preferred adds 5 billion to regulatory capital. *(aiškus, p=0.87)*

- **K:** Did that concern you?
  **A:** Sure, it concerned me. One of the companies had been on a cash basis and one on a trade-day basis and somehow they never got it worked out. We had a situation in our savings and loan many, many years ago where we couldn't work it out. So we just ran out the bank account and started all over again. *(aiškus, p=0.86)*
