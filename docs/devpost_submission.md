# Devpost submission: Second Life (Arbiter Hacks V1, Theme track: Rethinking Waste)

> Paste each section into the matching Devpost field. Fill in the [brackets] yourself.

**Project name:** Second Life
**Tagline (≤200 chars):** Snap the thing you're about to throw away. Second Life finds the best way to keep it out of the landfill (repair steps, reuse, or the right recycling) and shows the CO₂ you saved.
**Track:** Theme: Rethinking Waste
**Built with:** python, fastapi, pydantic, sqlite, javascript, html, css, claude, anthropic, ollama
**Links:** GitHub repo [URL] · Demo video [YouTube URL]

## Inspiration
[Make this yours: a real moment, e.g. "My headphones cracked and I almost threw them out…"]. Things like this get thrown away all the time, not because they can't be fixed but because nobody knows how in the 10 seconds before the bin. The US landfills about 146 million tons of municipal waste a year. We wanted to make the right choice the easy one.

## What it does
Take a photo of something you're about to throw away. Second Life identifies it, estimates its weight and materials, spots the likely fault, and flags hazards such as lithium batteries. It then gives you 3–5 options ranked by the waste hierarchy (repair, reuse/resell/donate, repurpose, recycle, landfill). Each option comes with step-by-step instructions, cost, time, where to take it, and its impact: kg kept out of landfill, CO₂e avoided and money saved. Tap "I'll do this" and it goes into your impact ledger, which tracks your totals over time.

## How we built it
- A **FastAPI** backend with a vanilla JS mobile-first frontend and a **SQLite** impact ledger.
- A **vision model** returns structured JSON validated against a Pydantic schema. It runs on **Claude** (Anthropic API) or fully locally through **Ollama**, so photos can stay on your device. A demo mode with recorded answers means anyone can run it.
- **We don't let the AI make up carbon numbers.** The model only estimates what the item is made of and how much it weighs. A deterministic module computes the impacts from fixed material factors rounded from the US EPA WARM model and product life-cycle studies.
- Automated tests cover the impact math, the API and the ledger.
- AI disclosure: we used Claude (Anthropic) as a coding assistant while building, and Claude/Ollama models power the photo analysis.

## Challenges we ran into
- Keeping the impact numbers honest. A CO₂ figure written by a language model can't be checked, so we kept the model to what it's good at (recognising the item and its materials) and put every impact number in plain, tested code.
- Safety: repair advice for electronics can be dangerous, so the model must flag batteries and mains power, and never suggest opening sealed batteries.
- [Add one of your own, e.g. getting the local model to return valid JSON.]

## Accomplishments that we're proud of
- It shows *why* repair beats recycling: fixing headphones avoids about 10× more CO₂e than recycling them.
- It works offline with a local model. No account or API key is needed.

## What we learned
The waste hierarchy in practice: recycling is the second-to-last resort, and most of an object's footprint is in making it. [Add your own.]

## What's next for Second Life
- A local map of repair cafés and drop-off points.
- A 2-week "did you fix it?" check-in to measure real follow-through.
- A shared household or classroom leaderboard.

## Theme track: the waste problem & how we'd measure success
Durable household items are thrown away while still fixable, because people lack a fast, trustworthy answer at the moment of disposal. Their embodied carbon is far larger than their landfill weight: by our factors, repairing a pair of headphones avoids about 4.7 kg CO₂e, while recycling them avoids under 0.5 kg. Today the ledger records each committed choice and its route, kg and CO₂e. The full set of success metrics we'd track:
(1) the **diversion rate**, the share of analyzed items that avoid landfill (target over 70%);
(2) the **up-hierarchy share**, how many commitments are repair or reuse rather than recycling;
(3) **kg diverted and kg CO₂e avoided** per user per month;
(4) **follow-through**, measured by a 2-week check-in.
