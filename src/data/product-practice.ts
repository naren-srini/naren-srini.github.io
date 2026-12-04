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
        "This assistant was built for Canada Individual Insurance Underwriting at Manulife. It is the underwriting example in my work on AI products for insurance business teams.",
      contribution:
        "I built the Manulife Advisor AI Underwriting Assistant and handed it over for continued engineering and maintenance. My contribution sits within a team effort; the existing public account also describes a team contribution to the assistant’s core architecture, not sole authorship.",
      delivery:
        "Built and handed over is the delivery status I have shared for this product. My account identifies the receiving business area and the transition to ongoing engineering. The public material here does not include internal implementation documents or a product-specific performance benchmark.",
      broaderRoleContext:
        "In my Manulife AI Engineer role, I worked with product, engineering, actuarial and customer experience teams on generative-AI solutions for insurance operations. That role also covered agent architecture and grounding, reasoning and tool-use evaluation. These are role-wide responsibilities, not a confirmed feature list for this assistant.",
      sourceBoundary:
        "The product name, business area and built-and-handed-over account were supplied by me directly. LinkedIn provides the broader employment context; it does not establish a product-specific architecture, tool stack or metric. Team outcomes are not presented as individual-only results.",
      sources: [
        {
          label: "LinkedIn Experience source",
          url: "https://www.linkedin.com/in/snarayanan-dev/details/experience/",
        },
        {
          label: "LinkedIn profile",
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
        "Group Benefits Knowedgebot was built for Canada Group Benefits at Manulife. It represents a different business setting from individual-insurance underwriting: an AI product for the Group Benefits team.",
      contribution:
        "I built this product for Canada Group Benefits, bringing my research-to-product approach to that team’s business context. I describe my wider practice as connecting domain understanding and research with product design and engineering, rather than treating an AI model as the whole product.",
      delivery:
        "Built for Canada Group Benefits. This record focuses on my product-engineering contribution and the business context, without disclosing internal release or operating details.",
      broaderRoleContext:
        "My LinkedIn AI Engineer experience describes work within Global Customer Advanced Analytics and AI across Group Benefits, Individual Insurance, Life Insurance and other insurance applications. It includes cross-functional product partnership, agent evaluation and shared engineering utilities. This is the surrounding role context, not a technical specification for Knowedgebot.",
      sourceBoundary:
        "The name and Canada Group Benefits attribution come from my first-person product account. The LinkedIn role supports the broader insurance-engineering context, but no role-wide metric, architecture or tooling is assigned to this named product.",
      sources: [
        {
          label: "LinkedIn Experience source",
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
        "VOICE Bot was built for the Voice of customer initiative in Manulife’s Global Marketing business group. This places the work in a customer-perspective and marketing context, rather than in underwriting or Group Benefits.",
      contribution:
        "I built an AI product for this initiative, connecting its business problem with an engineered solution. It is one of the named examples I use to explain my product-building work across different business groups, with the business context leading the engineering conversation.",
      delivery:
        "Built for the Voice of customer initiative in Global Marketing. This record focuses on the business setting and my contribution; internal workflows and customer data remain private.",
      broaderRoleContext:
        "Across my Manulife roles, I partner with stakeholders to translate technical possibilities into business value and work with product, engineering and customer experience teams. My broader work also includes evaluation, observability and operational reliability. Those responsibilities describe my practice; they do not establish which tools or features VOICE Bot uses.",
      sourceBoundary:
        "The product name, initiative and business group were supplied in my own product account. The linked LinkedIn Experience is evidence for my broader roles, not a standalone public case study of VOICE Bot. Product functionality, architecture, dates and performance figures have not been inferred from its name.",
      sources: [
        {
          label: "LinkedIn Experience source",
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
      "I investigate techniques, compare possible approaches and use exploratory analysis to reach a defensible direction. Research is how I introduce new methods, tooling and patterns—not a phase detached from the business problem.",
    output:
      "Exploratory findings, candidate approaches and a direction for ideation.",
  },
  {
    id: "design",
    title: "Design",
    heading: "Think through the whole product.",
    description:
      "Customer needs, user experience, interface design and engineering architecture belong in the same conversation. I translate research into product ideas, clarify the interaction and shape the system around the outcome it needs to deliver.",
    output: "An experience, a product direction and an engineering design.",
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
      "I bring stakeholder feedback together with engineering evidence. In AI systems, that includes grounding, reasoning and tool-use evaluation, error analysis, Responsible AI and guardrails. The findings feed the next design and engineering iteration.",
    output: "Evaluation findings, reviewed behavior and an improved product.",
  },
  {
    id: "ship",
    title: "Ship",
    heading: "Engineer beyond the successful demo.",
    description:
      "I continue the work through scalability, deployment, observability and operational reliability. The goal is a useful product package that serves its business outcomes—not a prototype that needs someone else to make it operable.",
    output: "A deployed product with an engineered operational foundation.",
  },
  {
    id: "handover",
    title: "Handover",
    heading: "Leave a product the next team can own.",
    description:
      "I document architecture, product decisions, processes and the context from stakeholder interactions. That professional-grade handover gives other AI engineers a stable base to maintain, understand and continue building on.",
    output:
      "An owned product package, decision history and maintainable documentation.",
  },
] as const;
