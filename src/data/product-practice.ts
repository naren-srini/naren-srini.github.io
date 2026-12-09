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
        "This assistant was built for Canada Individual Insurance Underwriting at Manulife.",
      contribution:
        "I built the assistant as part of a cross-functional team. My contribution included work on the core architecture.",
      delivery:
        "I handed over the assistant for other engineers to continue its development and maintenance.",
      broaderRoleContext:
        "In my Manulife AI Engineer role, I worked with product, engineering, actuarial and customer-experience teams on generative AI solutions for insurance operations. My responsibilities included agent architecture and evaluation of grounding, reasoning and tool use.",
      sourceBoundary:
        "The role responsibilities above are not product-specific claims. Internal architecture, tooling, implementation documents and product benchmarks are not included.",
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
        "This Manulife product was built for Canada Group Benefits.",
      contribution:
        "I built the product using a research-to-product approach.",
      delivery: null,
      broaderRoleContext:
        "As an AI Engineer within Global Customer Advanced Analytics and AI, I worked across Group Benefits, Individual Insurance, Life Insurance and other insurance applications. My work included collaboration across product teams, agent evaluation and shared engineering utilities.",
      sourceBoundary:
        "The role responsibilities above are not product-specific claims. Architecture, tooling, release details, operations and results are not disclosed for this product.",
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
        "VOICE Bot was built for the Voice of customer initiative in Manulife’s Global Marketing business group.",
      contribution:
        "I built the product around the initiative’s business problem, connecting customer perspectives with an engineered solution.",
      delivery: null,
      broaderRoleContext:
        "Across my Manulife roles, I work with stakeholders and product, engineering and customer-experience teams. My broader work includes evaluation, observability and operational reliability.",
      sourceBoundary:
        "The role responsibilities above are not product-specific claims. Internal workflows, customer data, functionality, architecture, tools, delivery dates and performance figures are not included.",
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
