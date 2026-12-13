## EvalGate: dense+minilm vs dense - **PASS**

1000 questions · baseline 1 run(s) · candidate 1 run(s)

| | Accuracy | 95% CI | Flip rate |
|---|---|---|---|
| dense (baseline) | 71.3% | 68.4% - 74.0% | 0.0% |
| dense+minilm (candidate) | 88.3% | 86.2% - 90.3% | 0.0% |

**Difference:** +17.0% (95% CI +14.5% to +19.6%); candidate better on 189, worse on 19, tied on 792 questions; sign test p = 0.000.

**Resolution:** with this many questions, gaps smaller than about 4.0% can't be told apart from noise.

| Category | Questions | Baseline | Candidate |
|---|---|---|---|
| 1973_oil_crisis | 10 | 60.0% | 90.0% |
| Amazon_rainforest | 26 | 80.8% | 84.6% |
| Black_Death | 21 | 71.4% | 85.7% |
| Civil_disobedience | 35 | 51.4% | 77.1% |
| Computational_complexity_theory | 31 | 71.0% | 80.6% |
| Construction | 19 | 89.5% | 100.0% |
| Ctenophora | 24 | 58.3% | 79.2% |
| Economic_inequality | 54 | 63.0% | 77.8% |
| European_Union_law | 48 | 66.7% | 83.3% |
| Force | 40 | 72.5% | 90.0% |
| French_and_Indian_War | 30 | 53.3% | 73.3% |
| Fresno,_California | 19 | 78.9% | 100.0% |
| Geology | 23 | 82.6% | 95.7% |
| Harvard_University | 19 | 84.2% | 89.5% |
| Huguenot | 36 | 47.2% | 75.0% |
| Immune_system | 37 | 81.1% | 94.6% |
| Imperialism | 37 | 62.2% | 86.5% |
| Intergovernmental_Panel_on_Climate_Change | 17 | 76.5% | 94.1% |
| Islamism | 34 | 88.2% | 100.0% |
| Jacksonville,_Florida | 18 | 66.7% | 83.3% |
| Normans | 21 | 66.7% | 76.2% |
| Oxygen | 42 | 69.0% | 88.1% |
| Packet_switching | 14 | 92.9% | 92.9% |
| Pharmacy | 20 | 80.0% | 95.0% |
| Prime_number | 24 | 66.7% | 87.5% |
| Private_school | 19 | 78.9% | 94.7% |
| Rhine | 41 | 75.6% | 87.8% |
| Scottish_Parliament | 27 | 81.5% | 96.3% |
| Sky_(United_Kingdom) | 20 | 80.0% | 95.0% |
| Southern_California | 32 | 65.6% | 90.6% |
| Steam_engine | 39 | 69.2% | 94.9% |
| University_of_Chicago | 28 | 92.9% | 96.4% |
| Victoria_(Australia) | 24 | 87.5% | 100.0% |
| Warsaw | 33 | 69.7% | 93.9% |
| Yuan_dynasty | 38 | 63.2% | 89.5% |
