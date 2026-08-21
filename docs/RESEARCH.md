# Opportunity research

Research date: 2026-08-21.

## What was checked

The local workspace was inventoried before selecting the idea. It already
contains many repository/CI inspectors, file preflight tools, report generators,
desktop utilities, games, and Codex-pet projects. A contact-migration checker
was rejected because it repeated the existing input-to-audit-report pattern.

GitHub repository search was then run for these exact phrases:

- `travel capsule wardrobe optimizer`
- `onebag packing optimizer`
- `travel wardrobe solver`
- `packing list weather laundry activities`
- `carry on packing constraint solver`
- `capsule wardrobe trip planner`

Those exact searches returned no repository matches at the time of research.
Broader searches for `packing-list travel`, `onebag`, and `travel wardrobe`
mostly returned small checklist apps, AI recommenders, or unrelated projects.

This is evidence of an underserved open-source niche, not proof that nobody has
ever built anything similar. Search indexes, private repositories, and projects
described in other languages can be missed.

## Closest open-source neighbours

| Project | Observed approach | Gap left for OneBag Solver |
| --- | --- | --- |
| [aipackr](https://github.com/carolinapowers/aipackr) | AI recommendations using trip and wardrobe context | No documented deterministic optimum or laundry-capacity model |
| [pack-it-up](https://github.com/TaulantSela/pack-it-up) | Packing-list generator | Generates a list rather than solving measured wardrobe constraints |
| [packmyfit](https://github.com/shreyasnbhat/packmyfit) | Gemini and weather-assisted recommendations | Network/AI workflow, not a reproducible exact solver |
| [Wardrobe Assistant](https://github.com/AlanAAG/Wardrobe_Assistant) | Notion, weather, and AI wardrobe help | Different workflow and no baggage optimization contract |
| [smart-suitcase-packing](https://github.com/rishabhmisra/smart-suitcase-packing) | Notebook using Gemini, Imagen, and weather | Suggestion demo rather than an offline package with feasibility proof |

Repository descriptions and READMEs were inspected; star counts were used only
as a weak signal and can change after this document's date.

## User-signal check

One-bag discussions repeatedly connect packing decisions to measured item
weights, climate/activity variation, and laundry frequency. Examples include:

- [Which packing list app do you use?](https://www.reddit.com/r/onebag/comments/fdimum/which_packing_list_app_do_you_use_most_of_the/)
- [Packing-list discussion](https://www.reddit.com/r/onebag/comments/pblgyr/)
- [Trip-specific one-bag discussion](https://www.reddit.com/r/onebag/comments/1fndowh/)
- [Laundry and clothing discussion](https://www.reddit.com/r/onebag/comments/1jfjoa7/)

The repeated pain is not remembering "passport"; it is making trade-offs when
trip length, activities, capacity, and wash opportunities change. That is the
specific job this project implements.

## Why it may earn attention

- The before/after demo is concrete: a wardrobe file becomes a smaller packing
  list plus a complete proof-by-schedule.
- Results are reproducible and private: no photos, account, API key, or network.
- The JSON contract makes it scriptable, while Markdown remains useful to a
  person packing a bag.
- "Exact" and "feasible" are testable claims rather than marketing language.

Stars and traffic cannot be promised. The launch strategy is to make a narrow,
real pain easy to understand, run, verify, and share.

