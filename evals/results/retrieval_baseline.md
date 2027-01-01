# Retrieval baseline

Offline retrieval evaluation of the rule corpus against the golden dataset.

- Corpus: `data\rules` (working rule corpus)
- Questions: 24
- Retriever: `HybridRetriever` (hashing-embedder vector search + lexical scorer, RRF fusion)
- Top-k: 5

**hit@5: 0.917** (22/24) · **MRR: 0.889**

This is a reproducible baseline with no model call. It is not the final evaluation.

| id | category | hit@k | rank | gold |
|---|---|---|---|---|
| Q01 | Advertisement | True | 1 | ra9184_irr.md#Advertisement and posting |
| Q02 | Advertisement | True | 1 | ra9184_irr.md#Advertisement and posting |
| Q03 | Advertisement | True | 1 | ra9184_irr.md#Advertisement and posting |
| Q04 | Advertisement | True | 1 | ra9184_irr.md#Advertisement and posting |
| Q05 | Eligibility | True | 1 | ra9184_irr.md#Eligibility |
| Q06 | Eligibility | True | 1 | ra9184_irr.md#Eligibility |
| Q07 | Eligibility | True | 1 | ra9184_irr.md#Eligibility |
| Q08 | Eligibility | True | 1 | ra9184_irr.md#Eligibility |
| Q09 | Eligibility | True | 1 | ra9184_irr.md#Eligibility |
| Q10 | Bid security | True | 1 | ra9184_irr.md#Bid security and performance security |
| Q11 | Bid security | True | 1 | ra9184_irr.md#Bid security and performance security |
| Q12 | Bid security | True | 1 | ra9184_irr.md#Bid security and performance security |
| Q13 | Bid security | True | 1 | ra9184_irr.md#Bid security and performance security |
| Q14 | BAC and evaluation | True | 1 | ra9184_irr.md#BAC and evaluation |
| Q15 | BAC and evaluation | True | 3 | ra9184_irr.md#BAC and evaluation |
| Q16 | BAC and evaluation | True | 1 | ra9184_irr.md#BAC and evaluation |
| Q17 | BAC and evaluation | True | 1 | ra9184_irr.md#BAC and evaluation |
| Q18 | Prohibited acts | True | 1 | ra9184_irr.md#Prohibited acts |
| Q19 | Prohibited acts | True | 1 | ra9184_irr.md#Prohibited acts |
| Q20 | Prohibited acts | True | 1 | ra9184_irr.md#Prohibited acts |
| Q21 | Protest | True | 1 | ra9184_irr.md#Protest |
| Q22 | Protest | True | 1 | ra9184_irr.md#Protest |
| Q23 | PhilGEPS | False | 0 | philgeps.md#PhilGEPS and e-procurement — working notes |
| Q24 | PhilGEPS | False | 0 | philgeps.md#PhilGEPS and e-procurement — working notes |
