# Hiring-leader content flow

## Audience and outcome

Primary reader: a senior AI engineering or research hiring leader assessing Naren Srini's fit for a role. The desired next step is a role conversation. Technical peers and research collaborators remain supported, but this is not a consulting-services pitch or an announcement of availability.

## Narrative contract

The same positioning should hold from entry to detail:

1. **Identity and fit:** Senior AI Research Engineer connecting customer/business needs with research, product design and engineering.
2. **How the work gets done:** exploratory research, design, evaluation, production engineering and a maintainable handover. The user's later Home direction explicitly places this delivery journey before Selected Work.
3. **Concrete contributions:** named AI products, business setting, personal contribution, team context and known delivery/handover scope.
4. **Inspectable evidence:** scoped work overviews and the substantive Responsible AI research case; reported results stay with their evaluation population and submission status.
5. **Supporting background:** earlier engineering roles, projects, education, credentials and community work explain the trajectory without displacing the current AI-product story.
6. **Next step:** a clear role-conversation path through Contact and the approved professional profile.

## Page responsibilities

- **Home:** orient, demonstrate relevant work, explain the approach and invite a role conversation.
- **Work:** show named contributions first, then broader engineering overviews. Do not imply that role-wide methods or metrics describe an individual product.
- **Research:** lead with current Responsible AI work; frame renewable-energy publications as earlier research. Keep the educational explorer and original abstracts distinct from reproduced experiments.
- **About:** connect the engineering journey to present-day practice; retain the complete profile as supporting depth.
- **Experience:** provide chronological responsibilities, ownership and contextualized outcomes.
- **Contact:** prioritize role discussions, with research collaboration secondary.
- **Archives:** retain approved professional detail as secondary paths, not a competing primary pitch.

## Implemented corrections

- Brief role-based engineering summaries were advertised as **case studies** in Work copy/metadata and the home evaluation link. These now promise **engineering overviews** or **evaluation work**, matching the actual destination depth without inventing unpublished material.
- The Research introduction led with renewable-energy work and blurred its chronology with current AI work. It now introduces Responsible AI first and explicitly identifies the older publications as earlier work.
- The existing GitHub channel/action names remain explicit and compact. The no-branded-source policy applies to imported-profile labels, not legitimate code destinations.

`tests/test_content_flow.py` first reproduced both content-promise/chronology problems and then passed after the bounded copy changes. Existing enlarged-Contact tests also protect short, readable action labels. No layout redesign, source-URL change or new publication is part of this pass.

The independent whole-journey audit found the audience and primary positioning aligned, with no high-severity issue. Its case-study expectation finding was already addressed. Further bounded corrections make About's repeated full profile an optional native record, move its closing onward action after the actual content, prioritize the on-site career record, and add a role-conversation path after the research case. Native profile-fragment expansion works with and without JavaScript in the tested Chrome context; enlarged expanded-profile reflow is also covered.

The research case now names the supplied collaborators and attributes reported results to the team. Naren's specific responsibilities in that study still require author-approved input; they have not been inferred. Low-priority product-overview repetition and credential-order preferences do not justify inventing evidence or reopening unrelated design. The suggestion to name the external profile platform in Contact is not adopted because it conflicts with the user's explicit copy preference.

The latest Home/Experience redesign remains under its separate integration gate. The audit is not approval of later source changes or a general accessibility certification.
