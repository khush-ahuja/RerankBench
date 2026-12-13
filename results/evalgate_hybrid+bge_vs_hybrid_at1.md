## EvalGate: hybrid+bge vs hybrid - **FAIL**

1000 questions · baseline 1 run(s) · candidate 1 run(s)

| | Accuracy | 95% CI | Flip rate |
|---|---|---|---|
| hybrid (baseline) | 79.1% | 76.5% - 81.5% | 0.0% |
| hybrid+bge (candidate) | 56.3% | 53.2% - 59.3% | 0.0% |

**Difference:** -22.8% (95% CI -26.2% to -19.4%); candidate better on 71, worse on 299, tied on 630 questions; sign test p = 0.000.

**Resolution:** with this many questions, gaps smaller than about 5.4% can't be told apart from noise.

| Category | Questions | Baseline | Candidate |
|---|---|---|---|
| 1973_oil_crisis | 10 | 70.0% | 40.0% |
| Amazon_rainforest | 26 | 88.5% | 65.4% |
| Black_Death | 21 | 81.0% | 33.3% |
| Civil_disobedience | 35 | 65.7% | 45.7% |
| Computational_complexity_theory | 31 | 83.9% | 77.4% |
| Construction | 19 | 89.5% | 84.2% |
| Ctenophora | 24 | 75.0% | 54.2% |
| Economic_inequality | 54 | 74.1% | 61.1% |
| European_Union_law | 48 | 79.2% | 54.2% |
| Force | 40 | 75.0% | 60.0% |
| French_and_Indian_War | 30 | 56.7% | 30.0% |
| Fresno,_California | 19 | 89.5% | 68.4% |
| Geology | 23 | 95.7% | 78.3% |
| Harvard_University | 19 | 89.5% | 52.6% |
| Huguenot | 36 | 52.8% | 33.3% |
| Immune_system | 37 | 83.8% | 91.9% |
| Imperialism | 37 | 67.6% | 43.2% |
| Intergovernmental_Panel_on_Climate_Change | 17 | 76.5% | 52.9% |
| Islamism | 34 | 97.1% | 64.7% |
| Jacksonville,_Florida | 18 | 61.1% | 55.6% |
| Normans | 21 | 57.1% | 19.0% |
| Oxygen | 42 | 73.8% | 47.6% |
| Packet_switching | 14 | 92.9% | 78.6% |
| Pharmacy | 20 | 95.0% | 55.0% |
| Prime_number | 24 | 79.2% | 70.8% |
| Private_school | 19 | 73.7% | 57.9% |
| Rhine | 41 | 78.0% | 31.7% |
| Scottish_Parliament | 27 | 88.9% | 66.7% |
| Sky_(United_Kingdom) | 20 | 90.0% | 80.0% |
| Southern_California | 32 | 84.4% | 68.8% |
| Steam_engine | 39 | 84.6% | 56.4% |
| University_of_Chicago | 28 | 96.4% | 67.9% |
| Victoria_(Australia) | 24 | 95.8% | 41.7% |
| Warsaw | 33 | 87.9% | 72.7% |
| Yuan_dynasty | 38 | 68.4% | 31.6% |

### Why it failed
- accuracy is significantly lower: -22.8% (95% CI -26.2% to -19.4%)
