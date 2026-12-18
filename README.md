# ECO346-A4-FA24-BED-096

Assignment 4 (Fall 2026), Data Visualization Techniques for Economists (ECO346, Section B).\
**Student:** FA24-BED-096\
**Focus district (k = 96):** Tharparkar (code 327)

## Repository structure

* `code/a4.py`: Python script (reads every file from the course repository)
* `figures/`: `q2_own_vs_fisher_jenks.svg`, `q3_province_vs_district.svg`, `q5_redesign_intervals.svg`
* `README.md`: numbers and written answers

Projection of all maps: Albers equal-area conic (lat1 24, lat2 36, lon0 70). Source: PBS PSLM 2019-20. Share = survey-weighted (`hhweight`) percentage of households with `hh_inc_remit_for > 0`; 19 households with a missing value are left out.

---

## Question 1: District shares and the join

* Districts with a share: **126**
* Map units receiving a value: **126** of 133 (the other 7 are Gilgit-Baltistan, Azad Jammu and Kashmir, and five unsurveyed Balochistan districts)
* Districts with fewer than 50 households: **7** (Awaran 46, Duki 37, Gwadar 49, Kohlu 44, Lasbela 43, Shaheed Sikandar Abad 37, Sherani 26)
* Districts with a share of exactly zero: **43**

---

## Question 2: When quantiles break down

### 2.1 Five-class quantile breaks

* Break values (20th, 40th, 60th, 80th percentile): **0.0, 0.8, 3.6, 9.6** (maximum 37.7)
* What goes wrong: 34.1% of districts (43 of 126) have a share of exactly zero, so the 20th percentile is 0 and equals the minimum. Two class edges coincide, one class is empty, and the map has only four usable classes. The zero districts are also not one clean group.

### 2.2 Own classification beside Fisher-Jenks

![Own classification vs Fisher-Jenks](figures/q2_own_vs_fisher_jenks.svg)

| Map | Class upper bounds (% of households) | Districts per class |
| --- | --- | --- |
| Own: zero class + quartiles of positive shares | 0.0, 2.0, 5.3, 11.8, 37.7 | 43, 21, 21, 20, 21 |
| Fisher-Jenks (5 classes) | 2.7, 8.4, 15.8, 25.9, 37.7 | 71, 28, 16, 6, 5 |

### 2.3 Defence of my classification (max 80 words)

*(Draft, rewrite in your own words.)*\
Zero is a meaningful value here, so giving it its own class keeps the 43 districts with no recorded recipients visibly separate from districts with small positive shares. Fisher-Jenks lumps 71 districts into one pale class, because a few very high districts pull the breaks upward. My quartile classes of positive shares spread districts evenly, so differences among low and medium districts stay visible, and the zero class is easy to explain to a reader.

---

## Question 3: Province against district

### 3.1 Provincial weighted shares

| Province | Share (%) |
| --- | ---: |
| Khyber Pakhtunkhwa | 12.7 |
| Punjab (incl. Islamabad) | 5.6 |
| Sindh | 0.3 |
| Balochistan | 0.4 |

### 3.2 Province map beside district map (common color scale)

![Province vs district](figures/q3_province_vs_district.svg)

### 3.3 What the province map hides (max 80 words)

*(Draft, rewrite in your own words.)*\
The province map shows one flat color per province, hiding large differences inside it. Khyber Pakhtunkhwa averages 12.7%, but Hangu is at 37.7% and Kurram at 36.1%, while only 2 of its 32 surveyed districts are below 2%. Punjab averages 5.6%, yet Gujrat reaches 29.1%. A reader of the province map would assume every district looks like its average, and would miss these clusters of high receipt.

---

## Question 4: Focus district (Tharparkar)

### 4.1 Numbers

* Share: **0.0%** (exactly zero)
* Households in the file: **131** (all 131 have a valid value)
* Fisher-Jenks class (1 = lowest): **1**

### 4.2 Does a zero share mean no household receives money from abroad? (max 80 words)

*(Draft, rewrite in your own words.)*\
No. A zero is a sample result: none of the 131 surveyed households in Tharparkar reported foreign remittances. Some households in the district may still receive them, but a small number of recipients can be missed by a sample of this size. So Tharparkar means "very low or no receipt in this sample", and the zero should be reported together with its sample size rather than as proof of none.

---

## Question 5: Critique and redesign

### Three weaknesses of my Fisher-Jenks map

1. **Classification:** 71 of 126 districts fall in the lowest class (0.0 to 2.7), so most of the map has the same pale color and districts at 0% and 2% look identical.
2. **Sample sizes:** all districts look equally reliable, though sample sizes range from 26 to 706 households. The small-sample dots only flag 7 districts.
3. **Color and encoding:** a classed map gives large sparsely populated districts the most ink, and the legend does not say how many households each class represents.

### Redesigned figure

![Shares with 95% intervals](figures/q5_redesign_intervals.svg)

### What the redesign shows and what it gives up (max 150 words)

*(Draft, rewrite in your own words.)*\
The redesign is a dot plot of all 126 districts, sorted by share, with a 95% Wilson interval and a dot sized by number of households. It shows how uncertain each district is: the median interval is about 6 percentage points wide, and Kurram's is 23 points. Districts at exactly zero get intervals above zero, so the plot cannot be read as "none receive". Small-sample districts such as Sherani are visibly less certain, and provinces are separated by color, so the north-south pattern still appears. What it gives up is geography: neighbours cannot be seen next to each other, so spatial clusters, such as the Khyber Pakhtunkhwa cluster, are harder to spot. It also uses a simple Wilson interval, which ignores survey clustering and so understates uncertainty a little.
