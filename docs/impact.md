# Waste problem & how we'd measure success

**The problem.** Durable household items (small electronics, clothing, lamps, furniture) are thrown away while still fixable or reusable, because at the moment of disposal people lack a fast, trustworthy answer to "can this be saved, and how?" These items carry far more embodied carbon than their landfill weight suggests. By our model's factors, a 0.26 kg pair of headphones took about 5 kg of CO₂e to manufacture; repairing them avoids about 4.7 kg, while recycling them avoids under 0.5 kg.

**Success metrics.** Today the ledger records each committed choice with its route, kg diverted and CO₂e avoided, which gives metrics 2 and 3 for a single user. Metrics 1, 4 and 5 need the planned additions noted below (logging every analysis, user accounts, and a check-in).
1. **Diversion rate** (needs every analysis logged, next step): the share of analyzed items where the user commits to a non-landfill route. Target: over 70%.
2. **Up-hierarchy shift:** the share of commitments that are repair or reuse rather than recycling. This matters because in our samples repair avoids about 5–10× more CO₂e than recycling the same item (10× for headphones, about 5× for a lamp).
3. **kg diverted and kg CO₂e avoided** per user per month (needs user accounts), computed deterministically from material factors.
4. **Follow-through:** a 2-week check-in asking "did you do it?", to measure real behaviour rather than just intent (next step).
5. **Accuracy:** item identification spot-checked against a labelled photo set, with routes reviewed for safety.
