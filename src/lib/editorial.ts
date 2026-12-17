// Public presentation copy; original profile and project records stay in src/data.
export const biography = [
  "Operating at the intersection of advanced research and enterprise strategy, I turn complex business challenges into scalable AI systems.",
  "Inside Manulife’s Applied AI Research team, I translate sophisticated AI capabilities into high-impact production realities. I co-author peer-reviewed research with PhD teams, design robust technical architectures, and personally lead zero-to-one deployments for enterprise partners.",
  "By applying rigorous product thinking at every stage, I engineer for trust, effectively navigate non-deterministic environments, and drive measurable value far beyond the initial launch.",
] as const;

export const productCopy: Partial<Record<string, { summary: string; contribution: string }>> = {
  "advisor-underwriting": {
    summary: "Helped build the assistant in a cross-functional team, including core architecture and engineering handover.",
    contribution: "I built the assistant as part of a cross-functional team. My contribution included work on the core architecture.",
  },
  "group-benefits": {
    summary: "Helped build Knowedgebot for the Canada Group Benefits team.",
    contribution: "I contributed to building Group Benefits Knowedgebot.",
  },
  "voice-bot": {
    summary: "Helped build VOICE Bot for Manulife’s Voice of customer initiative.",
    contribution: "I contributed to building VOICE Bot for the Voice of customer initiative.",
  },
};

export const roleSummaries: Partial<Record<string, string>> = {
  "manulife-senior-ai-research-engineer": "Architect reasoning-centric agents with tools, memory, planning and guardrails. Work spans fine-tuning, distillation into small language models (SLMs), quantization, and evaluation and observability with MLflow 3+, OpenTelemetry and DeepEval.",
  "manulife-ai-engineer": "Built production agentic AI systems with LangGraph, multi-step reasoning, long-term memory and retrieval-augmented generation (RAG). Evaluated grounding, reasoning and tool use, and integrated agents with enterprise systems.",
  "avo-data-scientist": "Built executive-facing RAG applications with Qdrant and LangChain, predictive-maintenance models with XGBoost and Prophet, and real-time analytics pipelines using Python, PySpark and SQL.",
  "cbs-inc-software-engineer-data": "Designed software architecture and data pipelines for smart-city security software, integrating computer vision, APIs and IoT sensor data with Python, OpenCV, Kafka and MQTT.js.",
};

export const engineeringDescriptions: Partial<Record<string, string>> = {
  "agentic-systems": "Multi-step reasoning, long-term memory and retrieval-augmented generation for enterprise insurance workflows.",
  "evaluation-observability": "I evaluate grounding, reasoning and tool use, and instrument conversational and agentic AI so teams can diagnose failures.",
  "research-to-production": "Foundation-model engineering, small language models and operational AI in insurance and industrial systems.",
};

export const engineeringWork: Partial<Record<string, { href: string; title: string; description: string }[]>> = {
  "agentic-systems": [
    { href: "/experience/#manulife-ai-engineer", title: "Manulife AI Engineer role", description: "Agent design, enterprise integrations and shared orchestration utilities." },
    { href: "/experience/#manulife-senior-ai-research-engineer", title: "Manulife Senior AI Research Engineer role", description: "Reasoning-centric architecture integrating tools, memory, planning and guardrails." },
    { href: "/work/products/advisor-underwriting/", title: "Manulife Advisor AI Underwriting Assistant", description: "Core-architecture work as part of a cross-functional team." },
  ],
  "evaluation-observability": [
    { href: "/experience/#manulife-ai-engineer", title: "Manulife AI Engineer role", description: "Evaluation and benchmarking pipelines, with error analysis." },
    { href: "/experience/#manulife-senior-ai-research-engineer", title: "Manulife Senior AI Research Engineer role", description: "MLflow 3+, OpenTelemetry and DeepEval for multi-turn conversations and multi-agent systems." },
    { href: "/research/safety-signals/#evidence", title: "Safety-signals research", description: "Policy-calibration results from co-authored research submitted to AAAI 2027." },
  ],
  "research-to-production": [
    { href: "/experience/#manulife-senior-ai-research-engineer", title: "Manulife Senior AI Research Engineer role", description: "Prototype-to-service engineering, fine-tuning, distillation into small language models, quantization and edge/cloud optimization." },
    { href: "/work/products/advisor-underwriting/", title: "Manulife Advisor AI Underwriting Assistant", description: "Built the assistant with a team and handed it over for continued development and maintenance." },
    { href: "/experience/#avo-data-scientist", title: "AVO Data Scientist role", description: "Retrieval-augmented generation applications for executives, plus industrial analytics." },
  ],
};

export const publicationSummaries: Partial<Record<string, string>> = {
  "from-safety-signals-to-enterprise-actions-a-deployed-responsible-ai-policy-decision-layer-and-guardrail-calibration-method": "The submission reports a Product A boundary-case macro-F1 increase from 0.4150 to 0.8920. Evidence from a second assistant is reported separately.",
};

export const journeyCopy: Record<string, string> = {
  physical: "I started in electrical and electronics engineering, working with embedded devices, control systems, renewable energy and IoT.",
  data: "I moved into smart-city software and industrial analytics. At AVO, I built real-time pipelines, time-series models and predictive-maintenance systems for mining operations.",
  intelligent: "At Manulife, I work on agents, efficient language models, evaluation and observability in the Applied AI Research team.",
};

export const lifecycleCopy: Partial<Record<string, { title?: string; heading: string; description: string; output: string }>> = {
  discover: {
    heading: "Define the problem.",
    description: "I work with customers and stakeholders to understand the request and its constraints. We agree on the baseline and what the product needs to achieve.",
    output: "A problem definition, baselines and agreed goals.",
  },
  research: {
    heading: "Compare approaches.",
    description: "I investigate techniques and use exploratory analysis to compare possible approaches to the problem.",
    output: "Research findings and candidate approaches.",
  },
  design: {
    heading: "Design the product and system.",
    description: "I work through the user experience, interface and system architecture together, using the research to shape the design.",
    output: "An interaction design and system architecture.",
  },
  build: {
    heading: "Build a working prototype.",
    description: "I build the solution in a sandbox and integrate the systems it needs. Demos give stakeholders something to test and critique.",
    output: "A working prototype and demo feedback.",
  },
  validate: {
    heading: "Evaluate and revise.",
    description: "I evaluate grounding, reasoning and tool use, analyze errors and review guardrails. I use those findings and stakeholder feedback to revise the product.",
    output: "Evaluation findings and product revisions.",
  },
  ship: {
    heading: "Deploy and support the product.",
    description: "I prepare deployment, scalability, observability and operational support, then help take the product into production.",
    output: "A deployed product with operational support.",
  },
  handover: {
    title: "Document",
    heading: "Document the system.",
    description: "I document the architecture, product decisions and stakeholder context so other engineers can maintain and extend the system.",
    output: "Documentation, decision history and ownership records.",
  },
};
