## EvalGate: hybrid+bge vs hybrid - **FAIL**

1000 questions · baseline 1 run(s) · candidate 1 run(s)

| | Accuracy | 95% CI | Flip rate |
|---|---|---|---|
| hybrid (baseline) | 95.7% | 94.5% - 96.9% | 0.0% |
| hybrid+bge (candidate) | 87.4% | 85.3% - 89.3% | 0.0% |

**Difference:** -8.3% (95% CI -10.5% to -6.1%); candidate better on 26, worse on 109, tied on 865 questions; sign test p = 0.000.

**Resolution:** with this many questions, gaps smaller than about 3.3% can't be told apart from noise.

| Category | Questions | Baseline | Candidate |
|---|---|---|---|
| 1973_oil_crisis | 10 | 100.0% | 90.0% |
| Amazon_rainforest | 26 | 96.2% | 88.5% |
| Black_Death | 21 | 100.0% | 71.4% |
| Civil_disobedience | 35 | 91.4% | 74.3% |
| Computational_complexity_theory | 31 | 96.8% | 90.3% |
| Construction | 19 | 100.0% | 94.7% |
| Ctenophora | 24 | 91.7% | 87.5% |
| Economic_inequality | 54 | 92.6% | 88.9% |
| European_Union_law | 48 | 95.8% | 93.8% |
| Force | 40 | 97.5% | 92.5% |
| French_and_Indian_War | 30 | 90.0% | 76.7% |
| Fresno,_California | 19 | 100.0% | 89.5% |
| Geology | 23 | 100.0% | 91.3% |
| Harvard_University | 19 | 94.7% | 89.5% |
| Huguenot | 36 | 80.6% | 72.2% |
| Immune_system | 37 | 100.0% | 100.0% |
| Imperialism | 37 | 94.6% | 64.9% |
| Intergovernmental_Panel_on_Climate_Change | 17 | 94.1% | 82.4% |
| Islamism | 34 | 100.0% | 94.1% |
| Jacksonville,_Florida | 18 | 100.0% | 83.3% |
| Normans | 21 | 90.5% | 71.4% |
| Oxygen | 42 | 95.2% | 83.3% |
| Packet_switching | 14 | 100.0% | 85.7% |
| Pharmacy | 20 | 100.0% | 95.0% |
| Prime_number | 24 | 100.0% | 95.8% |
| Private_school | 19 | 94.7% | 100.0% |
| Rhine | 41 | 92.7% | 80.5% |
| Scottish_Parliament | 27 | 96.3% | 96.3% |
| Sky_(United_Kingdom) | 20 | 95.0% | 95.0% |
| Southern_California | 32 | 96.9% | 90.6% |
| Steam_engine | 39 | 97.4% | 87.2% |
| University_of_Chicago | 28 | 100.0% | 92.9% |
| Victoria_(Australia) | 24 | 100.0% | 91.7% |
| Warsaw | 33 | 100.0% | 100.0% |
| Yuan_dynasty | 38 | 92.1% | 86.8% |

### Why it failed
- accuracy is significantly lower: -8.3% (95% CI -10.5% to -6.1%)
