# Portfolio editorial style

## Voice and grammar

- Use natural, professional North American English. Keep the existing personal voice; avoid both inflated claims and bureaucratic source-report language.
- Write authored narrative paragraphs as complete sentences. Short headings, CTAs, labels and parallel resume bullets are intentional interface forms, not sentence errors.
- Use first person for Naren's account when the source establishes the actor. Keep actors unspecified when the original does not identify who performed a subtask; a preference for active voice is not evidence of individual authorship. Use present tense for current responsibilities and past tense for completed roles and historical projects.
- Keep lists parallel, pronoun references clear, modifiers correctly attached and subject–verb agreement consistent. Remove needless repetition and unsupported superlatives.
- Use the authoritative formal role, Senior AI Research Engineer, consistently. Do not silently rename official roles, publications, courses, products or technical identifiers. Preserve Group Benefits Knowedgebot exactly.

## Editorial boundaries

Copyediting does not supply new evidence. Preserve dates, organizations, collaborators, source URLs, tools, figures and their qualifiers. A survey remains a survey; a proposal or design study must not become a deployment. Distinguish individual contributions from team delivery and role-wide outcomes from product-specific results.

Recommendations and original research abstracts retain their original wording. Identify original abstracts clearly in the interface rather than silently rewriting published or quoted material. Keep the AAAI item a Submission and the interactive explorer explicitly illustrative.

Public copy must not reintroduce platform-branded source or importer labels. Meaningful profile, collaborator and credential hyperlinks remain available.

## Checks

`tests/fixtures/editorial-invariants.json` captures protected metadata and complete original publication/recommendation records through canonical hashes. It also records paragraph/bullet shapes and protected metrics. `tests/test_editorial_quality.py` checks these invariants and focused regressions for concrete errors identified in the copy audit; it is not a comprehensive automated grammar checker.

After copyediting, rebuild and proofread the rendered routes, including disclosures, dialogs, UI helper text and metadata. Recheck links, search, enlarged text, responsive layout and browser regressions. Use an independent proofreading pass before calling the editorial work complete. Keep evidence and publication status separate.
