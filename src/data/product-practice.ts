export const products = [
  {
    name: "Manulife Advisor AI Underwriting Assistant",
    context: "Canada Individual Insurance Underwriting",
    contribution:
      "Built the assistant and handed it over for continued engineering and maintenance.",
    anchor: "advisor-underwriting",
    status: "Built & handed over",
    details: {
      businessContext:
        "I built this assistant for Canada Individual Insurance Underwriting at Manulife as part of my work on AI products for insurance teams.",
      contribution:
        "I built the Manulife Advisor AI Underwriting Assistant as part of a team and handed it over for continued engineering and maintenance.",
      delivery:
        "I handed over the assistant so other engineers could continue its development and maintenance. Internal implementation documents and product-specific benchmarks are not included here.",
      broaderRoleContext:
        "In my Manulife AI Engineer role, I worked with product, engineering, actuarial and customer-experience teams on generative AI solutions for insurance operations. My responsibilities also included agent architecture and the evaluation of grounding, reasoning and tool use. These describe my broader role, not a confirmed feature list for this assistant.",
      sourceBoundary:
        "This overview covers my contribution within a team. Internal architecture, tooling and product-specific performance figures are not disclosed here; broader role outcomes are not attributed to this assistant.",
      sources: [
        {
          label: "Professional experience",
          url: "https://www.linkedin.com/in/snarayanan-dev/details/experience/",
        },
        {
          label: "Professional profile",
          url: "https://www.linkedin.com/in/snarayanan-dev/",
        },
      ],
    },
  },
  {
    name: "Group Benefits Knowedgebot",
    context: "Canada Group Benefits",
    contribution:
      "Built an AI product for the Canada Group Benefits team, applying a research-to-product approach.",
    anchor: "group-benefits",
    status: "Product engineering",
    details: {
      businessContext:
        "Group Benefits Knowedgebot was built for Canada Group Benefits at Manulife, a different business setting from Individual Insurance Underwriting.",
      contribution:
        "I built this product for Canada Group Benefits using a research-to-product approach. In my wider practice, I connect domain understanding and research with product design and engineering, treating the model as one part of the product.",
      delivery:
        "I built this product for Canada Group Benefits. Internal release and operating details are not included in this overview.",
      broaderRoleContext:
        "As an AI Engineer, I worked within Global Customer Advanced Analytics and AI across Group Benefits, Individual Insurance, Life Insurance and other insurance applications. My work included collaboration across product teams, agent evaluation and shared engineering utilities. These are broader role responsibilities, not a technical specification for Knowedgebot.",
      sourceBoundary:
        "This overview covers my product-engineering contribution for Canada Group Benefits. Role-wide results, architecture choices and tooling are not presented as product-specific facts.",
      sources: [
        {
          label: "Professional experience",
          url: "https://www.linkedin.com/in/snarayanan-dev/details/experience/",
        },
      ],
    },
  },
  {
    name: "VOICE Bot",
    context: "Global Marketing · Voice of customer",
    contribution:
      "Built an AI product for the Voice of customer initiative, connecting a business problem with an engineered solution.",
    anchor: "voice-bot",
    status: "Product engineering",
    details: {
      businessContext:
        "VOICE Bot was built for the Voice of customer initiative in Manulife’s Global Marketing business group. Its business context was customer perspectives and marketing, rather than underwriting or Group Benefits.",
      contribution:
        "I built an AI product for this initiative, starting with the business problem and developing an engineered solution. This work brought my product-building approach to a different business group, with business context guiding the engineering decisions.",
      delivery:
        "I built VOICE Bot for the Voice of customer initiative in Global Marketing. Internal workflows and customer data remain private.",
      broaderRoleContext:
        "Across my Manulife roles, I work with stakeholders and product, engineering and customer-experience teams to turn technical possibilities into business value. My broader work also includes evaluation, observability and operational reliability. Those responsibilities describe my practice; they do not establish which tools or features VOICE Bot uses.",
      sourceBoundary:
        "This overview covers my contribution to the Voice of customer initiative in Global Marketing. Internal functionality, architecture, delivery dates and performance figures are not included.",
      sources: [
        {
          label: "Professional experience",
          url: "https://www.linkedin.com/in/snarayanan-dev/details/experience/",
        },
      ],
    },
  },
] as const;

export const lifecycle = [
  {
    id: "discover",
    title: "Discover",
    heading: "Understand the problem before proposing a model.",
    description:
      "I work with customers and stakeholders to understand the domain, the business request and the experience that needs to change. Together, we establish baselines, desired outcomes and the constraints that will shape the product.",
    output:
      "A shared problem definition, stakeholder baselines and business goals.",
  },
  {
    id: "research",
    title: "Research",
    heading: "Explore possibilities, then build evidence.",
    description:
      "I investigate techniques, compare possible approaches and use exploratory analysis to reach a defensible direction. I use that research to introduce new methods, tooling and patterns that address the business problem.",
    output:
      "Exploratory findings, candidate approaches and a direction for ideation.",
  },
  {
    id: "design",
    title: "Design",
    heading: "Think through the whole product.",
    description:
      "Customer needs, user experience, interface design and engineering architecture belong in the same conversation. I translate research into product ideas, clarify the interaction and shape the system around the outcome it needs to deliver.",
    output: "A user experience, a product direction and an engineering design.",
  },
  {
    id: "build",
    title: "Build",
    heading: "Make the idea tangible in a sandbox.",
    description:
      "I engineer a working solution, integrate the necessary systems and prepare demonstrations that make the idea understandable. Presentations and demos let stakeholders see the approach, challenge it and help shape what comes next.",
    output: "A working sandbox, demonstrations and concrete feedback.",
  },
  {
    id: "validate",
    title: "Validate",
    heading: "Review, evaluate, learn and iterate.",
    description:
      "I combine stakeholder feedback with engineering evidence. For AI systems, I evaluate grounding, reasoning and tool use, analyze errors, and review Responsible AI considerations and guardrails. The findings inform the next design and engineering iteration.",
    output: "Evaluation findings, reviewed behavior and an improved product.",
  },
  {
    id: "ship",
    title: "Ship",
    heading: "Engineer beyond the successful demo.",
    description:
      "I prepare the product for production, addressing scalability, deployment, observability and operational reliability. The goal is a useful, operable product that delivers the intended business outcomes.",
    output: "A deployed product with an engineered operational foundation.",
  },
  {
    id: "handover",
    title: "Handover",
    heading: "Leave a product the next team can own.",
    description:
      "I document architecture, product decisions, processes and the context from stakeholder interactions. This gives other AI engineers a stable foundation for understanding, maintaining and extending the product.",
    output:
      "A product package with clear ownership, a decision history and maintainable documentation.",
  },
] as const;
