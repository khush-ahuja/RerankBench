## EvalGate: dense+bge vs dense - **FAIL**

1000 questions · baseline 1 run(s) · candidate 1 run(s)

| | Accuracy | 95% CI | Flip rate |
|---|---|---|---|
| dense (baseline) | 71.3% | 68.4% - 74.0% | 0.0% |
| dense+bge (candidate) | 54.4% | 51.3% - 57.3% | 0.0% |

**Difference:** -16.9% (95% CI -20.3% to -13.5%); candidate better on 90, worse on 259, tied on 651 questions; sign test p = 0.000.

**Resolution:** with this many questions, gaps smaller than about 5.2% can't be told apart from noise.

| Category | Questions | Baseline | Candidate |
|---|---|---|---|
| 1973_oil_crisis | 10 | 60.0% | 40.0% |
| Amazon_rainforest | 26 | 80.8% | 65.4% |
| Black_Death | 21 | 71.4% | 23.8% |
| Civil_disobedience | 35 | 51.4% | 42.9% |
| Computational_complexity_theory | 31 | 71.0% | 77.4% |
| Construction | 19 | 89.5% | 84.2% |
| Ctenophora | 24 | 58.3% | 54.2% |
| Economic_inequality | 54 | 63.0% | 59.3% |
| European_Union_law | 48 | 66.7% | 45.8% |
| Force | 40 | 72.5% | 62.5% |
| French_and_Indian_War | 30 | 53.3% | 30.0% |
| Fresno,_California | 19 | 78.9% | 68.4% |
| Geology | 23 | 82.6% | 82.6% |
| Harvard_University | 19 | 84.2% | 52.6% |
| Huguenot | 36 | 47.2% | 33.3% |
| Immune_system | 37 | 81.1% | 91.9% |
| Imperialism | 37 | 62.2% | 43.2% |
| Intergovernmental_Panel_on_Climate_Change | 17 | 76.5% | 47.1% |
| Islamism | 34 | 88.2% | 64.7% |
| Jacksonville,_Florida | 18 | 66.7% | 50.0% |
| Normans | 21 | 66.7% | 19.0% |
| Oxygen | 42 | 69.0% | 47.6% |
| Packet_switching | 14 | 92.9% | 78.6% |
| Pharmacy | 20 | 80.0% | 35.0% |
| Prime_number | 24 | 66.7% | 75.0% |
| Private_school | 19 | 78.9% | 57.9% |
| Rhine | 41 | 75.6% | 29.3% |
| Scottish_Parliament | 27 | 81.5% | 55.6% |
| Sky_(United_Kingdom) | 20 | 80.0% | 80.0% |
| Southern_California | 32 | 65.6% | 65.6% |
| Steam_engine | 39 | 69.2% | 53.8% |
| University_of_Chicago | 28 | 92.9% | 64.3% |
| Victoria_(Australia) | 24 | 87.5% | 37.5% |
| Warsaw | 33 | 69.7% | 72.7% |
| Yuan_dynasty | 38 | 63.2% | 31.6% |

### Why it failed
- accuracy is significantly lower: -16.9% (95% CI -20.3% to -13.5%)
