## EvalGate: dense+bge vs dense - **FAIL**

1000 questions · baseline 1 run(s) · candidate 1 run(s)

| | Accuracy | 95% CI | Flip rate |
|---|---|---|---|
| dense (baseline) | 89.8% | 87.9% - 91.5% | 0.0% |
| dense+bge (candidate) | 82.7% | 80.3% - 84.8% | 0.0% |

**Difference:** -7.1% (95% CI -9.5% to -4.7%); candidate better on 47, worse on 118, tied on 835 questions; sign test p = 0.000.

**Resolution:** with this many questions, gaps smaller than about 3.6% can't be told apart from noise.

| Category | Questions | Baseline | Candidate |
|---|---|---|---|
| 1973_oil_crisis | 10 | 100.0% | 80.0% |
| Amazon_rainforest | 26 | 92.3% | 84.6% |
| Black_Death | 21 | 95.2% | 66.7% |
| Civil_disobedience | 35 | 77.1% | 71.4% |
| Computational_complexity_theory | 31 | 90.3% | 87.1% |
| Construction | 19 | 89.5% | 84.2% |
| Ctenophora | 24 | 79.2% | 83.3% |
| Economic_inequality | 54 | 81.5% | 83.3% |
| European_Union_law | 48 | 85.4% | 87.5% |
| Force | 40 | 97.5% | 92.5% |
| French_and_Indian_War | 30 | 80.0% | 56.7% |
| Fresno,_California | 19 | 100.0% | 89.5% |
| Geology | 23 | 100.0% | 91.3% |
| Harvard_University | 19 | 94.7% | 84.2% |
| Huguenot | 36 | 58.3% | 63.9% |
| Immune_system | 37 | 100.0% | 100.0% |
| Imperialism | 37 | 89.2% | 64.9% |
| Intergovernmental_Panel_on_Climate_Change | 17 | 94.1% | 82.4% |
| Islamism | 34 | 94.1% | 85.3% |
| Jacksonville,_Florida | 18 | 100.0% | 83.3% |
| Normans | 21 | 71.4% | 52.4% |
| Oxygen | 42 | 97.6% | 81.0% |
| Packet_switching | 14 | 92.9% | 92.9% |
| Pharmacy | 20 | 100.0% | 95.0% |
| Prime_number | 24 | 91.7% | 91.7% |
| Private_school | 19 | 89.5% | 94.7% |
| Rhine | 41 | 95.1% | 68.3% |
| Scottish_Parliament | 27 | 88.9% | 85.2% |
| Sky_(United_Kingdom) | 20 | 90.0% | 95.0% |
| Southern_California | 32 | 90.6% | 84.4% |
| Steam_engine | 39 | 92.3% | 84.6% |
| University_of_Chicago | 28 | 96.4% | 92.9% |
| Victoria_(Australia) | 24 | 100.0% | 87.5% |
| Warsaw | 33 | 90.9% | 100.0% |
| Yuan_dynasty | 38 | 86.8% | 81.6% |

### Why it failed
- accuracy is significantly lower: -7.1% (95% CI -9.5% to -4.7%)
