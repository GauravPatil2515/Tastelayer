# TasteLayer — Design Intelligence for AI Coding Agents

After researching existing design skills, AI website generators, typography recommendation systems, human preference models, and recent research on AI-generated websites, there is a genuine ML research problem and a potential commercial product here.

However, the original idea should expand beyond font and colour recommendation.

The larger opportunity is building a model that understands **visual identity, contextual aesthetics, design decisions, and human preferences**, and makes that intelligence available to any coding agent.

Think of it as an **AI art director** that works alongside Claude Code, Codex, Cursor, Gemini, and other coding agents.

---

## 1. Research findings — Is the problem actually real?

### 1.1 AI-generated websites are converging on the same designs

One particularly relevant study by HumanSignal evaluated 10 AI models across website generation tasks.

The researchers generated 100 websites and conducted 4,500 human preference votes from 29 annotators.

Their findings are remarkably close to the core problem:

| Design pattern | Observed frequency |
| :--- | :---: |
| Websites using gradients | 91% |
| Websites using cards with box shadows | 88% |
| Typography systems using Inter | 47% |
| Typography systems using IBM Plex Mono | 30% |

Even more interestingly, when asked to design a telemedicine website, **eight out of ten models selected deep teal** as their primary colour. Several models explained that they chose teal to differentiate themselves from conventional medical blue. They were independently attempting to be original and arriving at almost the same decision. [HumanSignal](https://humansignal.com/blog/ai-has-a-house-style-we-measured-it-across-10-labs/?utm_source=chatgpt.com)

> The experiment had controlled conditions, so these percentages should not be interpreted as universal statistics for every coding agent or production website.

Another research paper, *Interrogating Design Homogenization in Web Vibe Coding*, examines how AI-assisted development can encourage visual homogenization and reduce creative diversity. [arxiv.org](https://arxiv.org/abs/2603.13036?utm_source=chatgpt.com)

This gives us a scientifically motivated starting point for the product.

### 1.2 Even professional designers disagree on good design

The paper [DesignPref: Capturing Personal Preferences in Visual Design Generation](https://arxiv.org/abs/2511.20513?utm_source=chatgpt.com) collected:

- 12,000 pairwise UI design comparisons.
- 20 professional designers.
- Multiple levels of preference ratings.
- Natural-language explanations for design decisions.

The researchers reported a Krippendorff's alpha of approximately **0.25** for binary preferences, indicating substantial disagreement between designers. They also found that aggregated preference models often fail to represent individual preferences accurately. [arxiv.org](https://arxiv.org/abs/2511.20513?utm_source=chatgpt.com)

This changes how we should approach training. A single model that assigns every website a universal beauty score will struggle to capture what different customers actually want.

Our model should learn **four separate aspects**:

1. Objective design quality.
2. Contextual suitability.
3. Brand identity.
4. Individual aesthetic preference.

---

## 2. What problems are people actually facing?

Developer discussions and existing products highlight recurring complaints. Claude users have discussed recognizable font choices and repetitive visual characteristics. Lovable users have reported difficulties maintaining consistency across pages, unintended design changes, and repeated prompting to correct UI problems. [reddit.com](https://www.reddit.com/r/ClaudeAI/comments/1u95x9l/you_can_spot_a_claudebuilt_app_instantly_its_the/?utm_source=chatgpt.com)

> These discussions provide qualitative evidence. They do not establish how common each problem is across the entire market.

### Pain point analysis

| Actual problem | Likely underlying cause | Our solution | Priority |
| :--- | :--- | :--- | :---: |
| Every website looks similar | Repetitive model preferences | Contextual diversity ranking | P0 |
| Same fonts repeatedly | Limited candidate exploration | Visual font retrieval | P0 |
| Poor font combinations | Weak understanding of typography relationships | Learned pairing model | P0 |
| Generic colour palettes | Reliance on familiar associations | Contextual palette optimization | P0 |
| Website does not represent the business | Shallow brand understanding | Brand intelligence model | P0 |
| Different pages look unrelated | Missing persistent design decisions | Project design memory | P0 |
| Designs look good in screenshots but fail in use | Limited functional evaluation | Browser-based evaluation | P0 |
| Repeated prompting to fix design | Weak feedback mechanisms | Automated refinement | P1 |
| Excessive cards and gradients | Default layout patterns | Composition analysis | P1 |
| Poor mobile design | Insufficient responsive testing | Multi-viewport evaluation | P1 |
| Difficulty explaining desired aesthetics | Users lack design vocabulary | Visual preference selection | P1 |
| Different users prefer different styles | Subjective design preferences | Personalized ranking | P1 |
| Beautiful but slow websites | Unconstrained asset selection | Performance-aware recommendations | P2 |
| Inconsistent multilingual typography | Missing language-aware evaluation | Script-aware font selection | P2 |

### Target customer segments

| Customer | Main problem | Value proposition |
| :--- | :--- | :--- |
| Indie hackers | Cannot afford a designer for every project | Professional visual direction |
| Freelancers | Multiple client sites look similar | Distinct client identities |
| AI agencies | Maintaining quality across projects | Repeatable design process |
| SaaS founders | Generic-looking landing pages | Brand differentiation |
| Frontend developers | Implementation skills exceed design skills | Contextual design assistance |
| Designers | Time spent exploring alternatives | Faster visual exploration |
| AI coding platforms | Generated output lacks visual diversity | Embeddable intelligence API |

The initial target should be **freelancers, indie developers, and small AI agencies**, because they repeatedly create websites for different businesses.

---

## 3. Detailed competitor research

There are already products solving parts of this problem. Understanding them is essential before spending months building something that existing agent skills provide for free.

### 3.1 Existing systems

| Product | What it already does | Opportunity for TasteLayer |
| :--- | :--- | :--- |
| [Anthropic Frontend Design](https://github.com/anthropics/skills/tree/main/skills/frontend-design) | Design instructions, distinctive aesthetics, typography guidance | Learn from measured human preferences |
| [UI UX Pro Max](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) | Searchable design knowledge, industry reasoning, colours, typography, design systems | Learned visual and contextual ranking |
| [Impeccable](https://github.com/pbakaus/impeccable) | Design critique, refinement, responsive guidance, and live inspection | Personalized ranking and quantitative benchmarks |
| [Google DESIGN.md](https://github.com/google-labs-code/design.md?utm_source=chatgpt.com) | Standardized design-system representation and validation | Decide which design system should be created |
| [Lovable](https://lovable.dev/) | Website generation and reusable design systems | Cross-agent intelligence and independent evaluation |
| [Google Fonts](https://fonts.google.com/) | Font discovery and metadata | Contextual, rendered font selection |
| [UIClip](https://arxiv.org/abs/2404.12500?utm_source=chatgpt.com) | Learned UI quality evaluation | Specialized brand and preference conditioning |
| [DesignPref](https://arxiv.org/abs/2511.20513?utm_source=chatgpt.com) | Research into individual design preferences | Production-ready personalization |

Anthropic's current `frontend-design` skill already explicitly encourages subject-specific creative direction and intentional typography. UI UX Pro Max includes retrieval, reasoning rules, and persistent design-system generation. Impeccable also supports design critique and live inspection. Google's `DESIGN.md` project provides a structured format with linting capabilities. [raw.githubusercontent.com](https://raw.githubusercontent.com/anthropics/skills/main/skills/frontend-design/SKILL.md?utm_source=chatgpt.com)

Lovable also supports reusable component libraries, styling rules, and project-level design systems. [Lovable Documentation](https://docs.lovable.dev/introduction/lovable-for-enterprise?utm_source=chatgpt.com)

This makes the competitive landscape stronger than it initially appears.

### 3.2 Why existing approaches still have room for improvement

> These are engineering hypotheses based on documented approaches. They need comparative testing before claiming superiority.

#### Problem A — Prompt-based design guidance

An agent receives instructions such as:

- Choose distinctive typography.
- Avoid generic AI aesthetics.
- Use intentional colour palettes.
- Create a visually memorable experience.

These instructions can improve results, but the underlying model still makes most design decisions. It may repeatedly replace one familiar design pattern with another.

**Our solution:** Provide a ranked candidate set supported by actual rendered typography, colour relationships, contextual evidence, and learned preferences.

#### Problem B — Industry-based design recommendations

A rule-based engine might produce associations like these:

| Industry | Typical recommendation |
| :--- | :--- |
| Healthcare | Blue, teal, clean typography |
| Finance | Navy, green, professional typography |
| AI | Purple, black, futuristic typography |
| Luxury | Black, gold, serif typography |
| Sustainability | Green, beige, organic typography |

The problem is that an industry contains many different customers, positions, and experiences. Consider four AI companies:

| Company | Intended experience |
| :--- | :--- |
| Enterprise automation consultancy | Trust, expertise, reliability |
| AI research laboratory | Intellectual, academic, exploratory |
| Consumer AI companion | Emotional, friendly, approachable |
| AI developer infrastructure | Technical, precise, efficient |

Industry is only one feature of the context.

#### Problem C — Text-only font understanding

A model may understand that a font is described as *elegant*, but it also needs to understand how that font behaves at different sizes, weights, widths, and content lengths.

The research paper [Visual Font Pairing](https://arxiv.org/abs/1811.08015?utm_source=chatgpt.com) explores learning visual relationships from human-created font combinations, highlighting how subtle font differences matter. [arxiv.org](https://arxiv.org/abs/1811.08015?utm_source=chatgpt.com)

We should represent fonts using both their metadata and actual visual appearance.

#### Problem D — Weak personalization

A user might repeatedly ask:

- "Make it more minimal."
- "Change this font."
- "This still looks AI-generated."
- "Make it more modern."
- "I liked the previous version."
- "Keep the colours but change the personality."

This is valuable preference data. Our engine should convert these corrections into a persistent representation of the user's preferences, with explicit approval for any cross-project learning.

#### Problem E — No reliable evidence that the output improved

This is where the largest research opportunity sits. Building a font recommendation system is relatively straightforward. Demonstrating that the resulting websites are consistently preferred over websites generated using the strongest existing alternatives is considerably harder.

That evaluation system should become a core part of the product.

---

## 4. Proposed product: TasteLayer

A multimodal, context-aware design intelligence system for AI coding agents.

The user should be able to write something as simple as:

> Build a website for my AI consultancy that develops automation systems for established businesses. We want to look technically competent, premium and approachable.

TasteLayer should automatically determine:

- Business positioning.
- Target audience.
- Appropriate visual personality.
- Typography hierarchy.
- Colour relationships.
- Layout composition.
- Information density.
- Component geometry.
- Imagery direction.
- Interaction and motion style.
- Accessibility requirements.
- Responsive behaviour.
- Existing brand constraints.

It should generate several coherent directions, evaluate them, preserve the selected direction, and verify the final implementation.

---

## 5. Complete technical architecture

```mermaid
flowchart TD
    A["User brief and existing project"] --> B["Project context analyzer"]
    B --> C["Brand and audience representation"]
    C --> D["Design candidate generation"]
    D --> E["Typography retrieval"]
    D --> F["Colour optimization"]
    D --> G["Layout and visual retrieval"]
    E --> H["Joint design ranking"]
    F --> H
    G --> H
    I["User preference model"] --> H
    H --> J["Constraint validation"]
    J --> K["Rendered design alternatives"]
    K --> L["Selected design direction"]
    L --> M["DESIGN.md and design tokens"]
    M --> N["Coding agent implementation"]
    N --> O["Browser rendering"]
    O --> P["Visual and functional evaluation"]
    P --> Q{"Quality checks passed?"}
    Q -- "No" --> R["Targeted corrections"]
    R --> N
    Q -- "Yes" --> S["Approved website"]
    S --> T["Project design memory"]
```

The intelligence system should remain **independent of the coding model**. That allows us to improve visual decision-making without training a new foundation model every time a better coding agent appears.

---

## 6. Model architecture — What we should actually train

Divide the intelligence layer into seven specialized modules.

### Model 1 — Brand Intelligence Encoder

**Objective:** Convert a natural-language business description, existing website, and optional brand assets into a structured representation.

**Input:**

```json
{
  "business": "Pipemint",
  "industry": "AI consultancy",
  "services": [
    "Workflow automation",
    "Custom AI systems",
    "AI integration"
  ],
  "audience": [
    "Business owners",
    "Enterprise decision makers"
  ],
  "positioning": "Premium technical partner",
  "primary_goal": "Book consultation",
  "avoid": [
    "Generic AI gradients",
    "Overly futuristic styling"
  ]
}
```

**Output** (illustrative feature values):

```json
{
  "personality": {
    "professional": 0.91,
    "technical": 0.84,
    "approachable": 0.72,
    "experimental": 0.42,
    "luxurious": 0.55,
    "playful": 0.15,
    "editorial": 0.68,
    "minimal": 0.79
  },
  "experience": {
    "information_density": "medium",
    "trust_requirement": "high",
    "conversion_priority": "high",
    "motion_intensity": "low"
  },
  "constraints": {
    "mobile_first": true,
    "languages": ["en"],
    "preserve_existing_logo": true
  }
}
```

**Implementation:**

- Start with an existing LLM producing validated structured output.
- Use a semantic embedding model for retrieval and similarity.
- Later, train a smaller supervised model on annotated business briefs to reduce inference cost and improve consistency.
- Do not treat generated personality scores as objective measurements. Calibrate them against human annotations.

---

### Model 2 — Font Intelligence Model

This should be our **first specialized ML model**.

#### Step 1 — Build the font dataset

Start with 300–500 carefully selected open-licensed font families. Expand after verifying the pipeline.

Google Fonts already provides metadata fields such as category, stroke, and classifications that can help initialize the dataset. [GitHub](https://github.com/googlefonts/googlefonts.github.io/blob/main/gf-guide/metadata.md?utm_source=chatgpt.com)

| Physical attributes | Semantic attributes |
| :--- | :--- |
| X-height | Professional |
| Cap height | Friendly |
| Glyph width | Technical |
| Stroke contrast | Editorial |
| Weight range | Playful |
| Font axes | Luxurious |
| Character spacing | Historical |
| Numeral styles | Contemporary |
| Language coverage | Expressive |
| File size | Restrained |

Physical features can be measured. Semantic features require human labels or clearly marked provisional annotations.

#### Step 2 — Generate visual representations

Render each font in a browser using consistent content. For example:

```text
Build systems that work.
Your business deserves better software.
Revenue increased by 24.8%
₹14,56,890.00
ABCDEFGHIJKLMNOPQRSTUVWXYZ
abcdefghijklmnopqrstuvwxyz
0123456789
```

Render at multiple sizes: `12px`, `14px`, `16px`, `20px`, `32px`, `48px`, `72px` — and at available weights. Then render the same candidate fonts using the actual customer's website content.

#### Step 3 — Extract embeddings

```mermaid
flowchart LR
    A["Rendered font specimens"] --> B["Visual encoder"]
    C["Font measurements"] --> D["Numeric encoder"]
    E["Font descriptions"] --> F["Text encoder"]
    B --> G["Feature fusion"]
    D --> G
    F --> G
    G --> H["Font embedding"]
```

**Candidate models:**

| Component | Starting option |
| :--- | :--- |
| Visual encoder | DINOv2 Small or SigLIP |
| Semantic encoder | BGE-small or MiniLM |
| Numeric encoder | Small MLP |
| Feature fusion | Projection network |
| Retrieval | FAISS |
| Ranking | LightGBM or neural ranker |

> Do not assume that general-purpose vision embeddings understand subtle glyph differences. Evaluate them against simpler handcrafted typography features.

#### Step 4 — Learn font compatibility

The model should estimate:

$$S_{\text{font}} = f_\theta(c, h, b, r)$$

Where:

- $c$ is the project context.
- $h$ is the heading font.
- $b$ is the body font.
- $r$ is the actual rendered content.

The model should also consider using one family across multiple roles when that works best.

#### Step 5 — Evaluate real content

Reject or penalize candidates that cause:

- Unacceptable heading wrapping.
- Unsupported characters.
- Missing font weights.
- Poor numeral readability.
- Excessive font loading.
- Unintended fallback fonts.
- Broken multilingual text.
- Poor small-screen readability.

A visually interesting font is useful only when it works on the actual website.

---

### Model 3 — Colour Intelligence Engine

Implement this initially using colour science and constrained optimization, with a learned preference component added later.

**Inputs:** Business context, existing logo, existing brand colours, product imagery, audience, desired visual personality, user preferences, accessibility requirements.

**Pipeline:**

```mermaid
flowchart LR
    A["Brand assets and context"] --> B["Extract candidate colours"]
    B --> C["Convert to perceptual colour space"]
    C --> D["Generate palette alternatives"]
    D --> E["Create semantic colour roles"]
    E --> F["Check gamut and contrast"]
    F --> G["Render real interface examples"]
    G --> H["Rank contextual suitability"]
    H --> I["Light and dark colour systems"]
```

**Semantic colour system** (example candidate — every applicable foreground/background combination still needs validation):

```json
{
  "background": "#F6F4EE",
  "surface": "#FFFFFF",
  "surface_muted": "#EBE9E2",
  "text_primary": "#182C26",
  "text_secondary": "#465A52",
  "primary": "#175A48",
  "primary_hover": "#104839",
  "accent": "#BEEFD8",
  "border": "#D0D8D3",
  "success": "#176B42",
  "warning": "#845100",
  "error": "#AF2525"
}
```

**Technical requirements:**

- OKLCH palette construction.
- sRGB gamut mapping.
- Perceptual colour distance.
- Foreground/background contrast.
- Light and dark mode generation.
- Interactive states.
- Focus visibility.
- Colour-vision deficiency checks.
- Non-colour indicators for important states.

Apply WCAG 2.2 requirements, including applicable minimum contrast ratios of **4.5:1** for normal text and **3:1** for large text, along with relevant non-text contrast and reflow requirements. [w3.org](https://www.w3.org/TR/wcag/?utm_source=chatgpt.com)

The engine should distinguish between **accessibility constraints** and **subjective palette preferences**.

---

### Model 4 — Visual Design Retrieval Model

This module retrieves relevant visual inspiration and design characteristics.

**Dataset structure:**

```json
{
  "reference_id": "ref_001",
  "industry": "Architecture",
  "page_type": "Homepage",
  "style": ["Editorial", "Modernist", "Asymmetric"],
  "layout": {
    "grid_columns": 12,
    "hero_type": "Image-led",
    "alignment": "Left",
    "density": "Low"
  },
  "typography": {
    "heading_category": "Serif",
    "body_category": "Sans-serif"
  },
  "visual_properties": {
    "contrast": "High",
    "imagery_ratio": 0.62,
    "border_radius": "Minimal"
  },
  "rights_status": "verified",
  "source": "recorded_source"
}
```

**What the model should retrieve:**

Instead of retrieving one complete website to imitate, retrieve complementary design characteristics:

- Typography references.
- Layout principles.
- Navigation patterns.
- Colour relationships.
- Photography treatment.
- Motion language.
- Information hierarchy.

Retrieve inspiration across **adjacent industries** to avoid making every consultancy look like another consultancy. For Pipemint, useful references could come from architecture studios, industrial engineering companies, editorial publications, and software infrastructure businesses.

---

### Model 5 — Layout and Composition Intelligence

This is where the engine can evolve beyond typography. A good design depends heavily on composition.

| Feature | Measurement |
| :--- | :--- |
| Visual hierarchy | Relative font and element prominence |
| Content density | Occupied area compared with available area |
| Alignment | Consistency of element boundaries |
| Whitespace | Distribution of negative space |
| Repetition | Repeated component structures |
| Balance | Distribution of visual weight |
| Rhythm | Vertical and horizontal spacing patterns |
| Hero composition | Relationship between text and imagery |
| Component geometry | Radius, borders, shape, and scale |
| Responsive behaviour | Layout changes across viewports |

Use both **screenshots** and **DOM geometry**. A screenshot reveals visual relationships; the DOM reveals exact element positions, computed styles, overflow, and hidden content.

> Do not automatically assume that symmetry, whitespace, or lower density makes a design better. A trading dashboard and a luxury clothing homepage should be evaluated differently.

---

### Model 6 — Personalized Aesthetic Ranking Model

This should eventually become the core intellectual property.

#### Preference onboarding

Show the customer a series of visual comparisons:

| Comparison | Preference being estimated |
| :--- | :--- |
| Serif vs. grotesque typography | Typographic personality |
| Spacious vs. dense | Information density |
| Neutral vs. saturated | Colour intensity |
| Editorial vs. geometric | Composition |
| Restrained vs. expressive | Visual experimentation |
| Photography vs. illustration | Imagery direction |
| Structured vs. asymmetric | Layout preference |

Start with five optional comparisons and adaptively request more only when useful.

#### Preference model

Represent a candidate design using:

$$d = [e_f, e_c, e_l, e_v, e_m]$$

Where:

- $e_f$ represents typography.
- $e_c$ represents colour.
- $e_l$ represents layout.
- $e_v$ represents visual appearance.
- $e_m$ represents motion and interaction.

Then calculate:

$$s_\theta(c, u, d)$$

Where $c$ is the business context and $u$ is the user's preference representation.

For pairwise comparisons:

$$P(A \succ B) = \sigma(s_\theta(c, u, A) - s_\theta(c, u, B))$$

Train using a pairwise ranking objective, adding explicit support for ties and uncertain preferences.

**What makes this interesting?** Two users can provide identical business briefs and receive different design directions based on their individual preferences. The system should preserve a **separate preference profile for each client or brand**. Your personal preference for an experimental design should not automatically affect a conservative client's financial application.

---

### Model 7 — Design Quality Evaluator

Research such as [UIClip](https://arxiv.org/abs/2404.12500?utm_source=chatgpt.com) demonstrates the potential of trained models for assessing interface design quality against human judgments. [arxiv.org](https://arxiv.org/abs/2404.12500?utm_source=chatgpt.com)

Our evaluator should operate across **four layers**:

- **Layer A — Deterministic checks:** Text contrast, broken layouts, missing fonts, overflow, overlapping content, invalid design tokens, inconsistent spacing, broken responsive states, keyboard accessibility, missing focus styles.
- **Layer B — Visual evaluation:** Hierarchy, balance, composition, visual consistency, typography relationships, imagery suitability.
- **Layer C — Contextual evaluation:** Does the website represent its intended business? Does it communicate the primary message? Is the intended action obvious? Does it match the selected brand direction? Does it fit the intended audience?
- **Layer D — Human preference evaluation:** Measure whether real users and designers prefer the output over competing alternatives.

**Example production evaluation report:**

```json
{
  "status": "requires_revision",
  "hard_failures": [
    {
      "type": "horizontal_overflow",
      "viewport": 375,
      "selector": ".pricing-table"
    }
  ],
  "design_findings": [
    {
      "type": "weak_hierarchy",
      "location": "hero",
      "confidence": 0.86,
      "recommendation": "Increase separation between heading and supporting copy"
    }
  ],
  "brand_consistency": {
    "unapproved_fonts": 1,
    "unapproved_colors": 3
  }
}
```

---

## 7. Solving the repetitive AI design problem

Avoid building a simplistic "AI-generated website detector." A more useful approach is to measure **similarity against recent generated outputs**.

### 7.1 Create a reference distribution

Generate a controlled collection of websites using different coding agents and briefs. Extract:

- Font family frequencies.
- Colour distributions.
- Hero layout types.
- Component structures.
- Spacing distributions.
- Border radius distributions.
- Gradient usage.
- Screenshot embeddings.
- DOM structure representations.

### 7.2 Measure design similarity

For candidate design $d$, calculate a similarity penalty based on its nearest relevant neighbours:

$$R(d) = \frac{1}{k} \sum_{i \in N_k(d)} \cos(e_d, e_i)$$

Then combine it with contextual quality:

$$S(d) = Q(d, c, u) - \lambda R(d)$$

Where:

- $Q$ represents predicted design suitability.
- $R$ represents similarity to relevant previous designs.
- $\lambda$ controls the diversity preference.

Use this penalty during **candidate exploration**. Preserve the approved design identity across pages within an existing project.

### 7.3 Generate genuinely different alternatives

For a single business brief, produce three directions:

| Attribute | Direction A | Direction B | Direction C |
| :--- | :--- | :--- | :--- |
| Identity | Editorial | Industrial | Organic |
| Typography | Expressive serif | Neo-grotesque | Humanist |
| Composition | Asymmetric | Modular grid | Fluid |
| Primary visual | Photography | Technical diagrams | Illustrations |
| Colour | Ivory and charcoal | Steel and cobalt | Sage and clay |
| Motion | Slow reveals | Precise transitions | Gentle movement |

Changing only the primary colour should not qualify as a new design direction. Use diversity-aware selection across typography, composition, and imagery while maintaining a minimum contextual quality threshold.

---

## 8. Dataset strategy

Your dataset could become the strongest long-term advantage of the product.

### 8.1 Research and data resources

| Resource | Purpose |
| :--- | :--- |
| [Google Fonts repository](https://github.com/google/fonts) | Font files and metadata |
| [DesignPref](https://arxiv.org/abs/2511.20513?utm_source=chatgpt.com) | Preference learning research |
| [UIClip](https://arxiv.org/abs/2404.12500?utm_source=chatgpt.com) | UI quality evaluation research |
| [Visual Font Pairing](https://arxiv.org/abs/1811.08015?utm_source=chatgpt.com) | Typography compatibility research |
| [WebGen-R1](https://arxiv.org/abs/2604.20398?utm_source=chatgpt.com) | Functional and aesthetic website generation research |
| [W3C WCAG](https://www.w3.org/TR/WCAG22/) | Accessibility constraints |
| [Google DESIGN.md](https://github.com/google-labs-code/design.md?utm_source=chatgpt.com) | Design-system interoperability |
| [Awwwards](https://www.awwwards.com/) | Manual visual research |
| [Land-book](https://land-book.com/) | Manual composition research |
| [Fonts In Use](https://fontsinuse.com/) | Real-world typography research |
| [Mobbin](https://mobbin.com/) | Product interface research |

> Verify dataset availability, commercial licensing, redistribution, and model-training rights independently. Research references and public galleries are not automatically approved training datasets.

### 8.2 Dataset targets

> These are proposed milestones, not verified existing dataset sizes.

| Dataset | MVP | Research version | Mature version |
| :--- | ---: | ---: | ---: |
| Font families | 300 | 1,000 | 2,000+ |
| Font specimens | 10,000 | 100,000 | 500,000 |
| Website briefs | 100 | 1,000 | 10,000 |
| Design references | 300 | 3,000 | 20,000 |
| Colour systems | 500 | 5,000 | 25,000 |
| Font pairing labels | 500 | 5,000 | 25,000 |
| Human preference votes | 1,000 | 10,000 | 100,000 |
| Controlled design variations | 1,000 | 10,000 | 100,000 |

### 8.3 Generate controlled training examples

Start with a high-quality website for which you have appropriate rights. Create variations that independently change:

- Heading font
- Body font
- Text size
- Line height
- Letter spacing
- Colour contrast
- Saturation
- Whitespace
- Alignment
- Border radius
- Content density
- Section hierarchy

This allows the model to learn how individual changes affect design quality. Include difficult comparisons between **two professionally acceptable designs** — training exclusively on obviously broken examples would produce a model that recognizes defects without developing sophisticated aesthetic judgment.

### 8.4 Human annotation platform

Build a simple web application where people compare two designs. Collect answers to:

1. Which website better matches the business?
2. Which typography is more appropriate?
3. Which design has clearer hierarchy?
4. Which website feels more trustworthy?
5. Which design would you personally prefer?
6. What influenced your decision?
7. Are the designs equally good?

Randomize left and right placement. Hide the model or tool that generated each website. Store individual judgments so we can model disagreements.

---

## 9. Benchmarking — How to prove we built a top-tier model

This is the most important part of the entire project. Establish the benchmark **before** training a complicated architecture.

### 9.1 Baselines

| Experiment | System |
| :---: | :--- |
| B0 | Coding model with original brief |
| B1 | Coding model with professionally written design prompt |
| B2 | Coding model with Anthropic Frontend Design |
| B3 | Coding model with UI UX Pro Max |
| B4 | Coding model with Impeccable |
| B5 | Coding model with curated human design instructions |
| T1 | TasteLayer deterministic rules |
| T2 | TasteLayer with retrieval |
| T3 | TasteLayer with learned ranking |
| T4 | TasteLayer with personalized preferences |
| T5 | TasteLayer with complete browser evaluation |

Test across at least two coding model families once the initial pipeline works.

### 9.2 Benchmark construction

Create **100 evaluation briefs across 20 industries**:

- SaaS
- AI consultancy
- Architecture
- Healthcare
- Finance
- Fashion
- Restaurants
- Luxury ecommerce
- Developer tools
- Education
- Travel
- Legal services
- Real estate
- Scientific research
- Personal portfolios
- Entertainment
- Fitness
- Productivity
- Digital agencies
- Non-profit organizations

Within each industry, vary audience and positioning. Include both new websites and existing website redesigns. Maintain separate training, validation, and test partitions grouped by brand and template family.

### 9.3 Evaluation metrics

> These are ambitious engineering targets, not achieved results.

| Metric | What it measures | Proposed target |
| :--- | :--- | :--- |
| Blind human preference | Overall design preference | ≥ 60% against strongest automated baseline |
| Brand relevance | Contextual suitability | ≥ 4/5 |
| Typography preference | Font selection quality | ≥ 60% |
| Critical layout failures | Broken rendered interfaces | Under 2% |
| Tested contrast compliance | Applicable tested text combinations | 100% |
| Design token adherence | Cross-page consistency | ≥ 95% |
| Repetition reduction | Similarity across unrelated briefs | ≥ 25% relative reduction |
| Revision requests | Additional user corrections | ≥ 30% reduction |
| Performance regression | Rendering and loading overhead | Within predefined budget |

For preference evaluation, report confidence intervals, ties, designer versus non-designer results, and performance by industry. A 60% win rate is convincing only when the evaluation is sufficiently powered and the uncertainty is reported.

### 9.4 Fair experimental conditions

- Same underlying coding model.
- Same website content.
- Same available assets.
- Same framework.
- Same generation constraints.
- Equivalent total inference budgets.
- Same viewport sizes.
- Multiple random seeds.
- Blind human evaluation.
- Independent evaluation models where applicable.
- Separate reporting of quality, latency, and cost.

Run a second practical evaluation allowing every system to use its normal workflow. This reveals both controlled performance and real-world value.

---

## 10. Recommended technology stack

| Layer | Technology |
| :--- | :--- |
| Backend | FastAPI |
| ML framework | PyTorch |
| Traditional ranking | LightGBM |
| Semantic embeddings | Sentence Transformers |
| Visual embeddings | DINOv2 / SigLIP |
| Font processing | FontTools, HarfBuzz |
| Font rendering | Playwright, Chromium |
| Colour processing | ColorAide or equivalent |
| Vector search | FAISS initially |
| Production database | PostgreSQL + pgvector |
| Experiment tracking | MLflow |
| Dataset versioning | DVC |
| Accessibility | axe-core + custom checks |
| Frontend | Next.js + TypeScript |
| Agent integration | MCP |
| CLI | Typer |
| Testing | Pytest + Playwright |
| Packaging | Docker |

### Hardware strategy

An **RTX 3050 6 GB** should be enough for initial experiments involving:

- Frozen visual feature extraction with small batches.
- Font embedding generation.
- Small ranking models.
- Lightweight projection networks.
- Traditional ML experiments.
- Cached embedding-based retrieval.

Keep larger vision-language model inference and expensive fine-tuning optional until the evaluation demonstrates a need for them.

---

## 11. Repository architecture

```text
tastelayer/
├── apps/
│   ├── dashboard/
│   ├── annotation-studio/
│   └── playground/
├── packages/
│   ├── api/
│   ├── cli/
│   ├── mcp-server/
│   ├── sdk/
│   └── design-schema/
├── intelligence/
│   ├── context/
│   ├── typography/
│   ├── colors/
│   ├── composition/
│   ├── retrieval/
│   ├── preferences/
│   ├── ranking/
│   ├── diversity/
│   └── evaluation/
├── rendering/
│   ├── browser/
│   ├── specimens/
│   ├── screenshots/
│   └── dom-analysis/
├── datasets/
│   ├── manifests/
│   ├── schemas/
│   ├── annotations/
│   └── splits/
├── training/
│   ├── baselines/
│   ├── font-ranker/
│   ├── preference-model/
│   └── visual-evaluator/
├── benchmarks/
│   ├── briefs/
│   ├── baselines/
│   ├── evaluation/
│   └── reports/
├── tests/
├── configs/
├── experiments/
├── docs/
├── AGENTS.md
├── CLAUDE.md
├── pyproject.toml
└── README.md
```

---

## 12. Integration with Claude Code and Codex

The main distribution method should be an **MCP server** supported by a CLI and API.

### MCP tools

| Tool | Function |
| :--- | :--- |
| `analyze_project` | Inspect business and project context |
| `extract_brand_identity` | Extract existing design decisions |
| `recommend_fonts` | Rank typography candidates |
| `generate_palette` | Create semantic colour systems |
| `retrieve_references` | Retrieve relevant inspiration |
| `generate_directions` | Produce distinct design alternatives |
| `compare_directions` | Compare contextual and visual trade-offs |
| `select_direction` | Persist an approved visual identity |
| `export_design_system` | Generate design tokens and `DESIGN.md` |
| `audit_website` | Evaluate rendered website |
| `check_consistency` | Detect design-system violations |
| `suggest_fixes` | Provide targeted corrections |
| `record_feedback` | Store approved user preferences |

### Expected user experience

```bash
tastelayer init
tastelayer analyze .
tastelayer directions --count 3
tastelayer select direction-02
tastelayer export --format css,design-md,json
tastelayer audit http://localhost:3000
```

After the user selects a direction, the engine generates:

```text
DESIGN.md
design-tokens.json
theme.css
typography.css
.tastelayer/
  brand.json
  preferences.json
  approved-direction.json
  audit-history.json
```

The process should work seamlessly with the user's existing development workflow.

---

## 13. Development roadmap — 90 days

> Estimated solo development roadmap for a serious research prototype. Human recruitment and data permissions could extend this timeline — start those activities early.

| Phase | Timeline | Deliverable |
| :--- | :--- | :--- |
| 1. Research and benchmark | Days 1–7 | Baselines, initial briefs, evaluation protocol |
| 2. Font intelligence | Days 8–18 | Font ingestion, rendering, search, and ranking |
| 3. Colour intelligence | Days 19–25 | Accessible semantic palettes |
| 4. Context and retrieval | Days 26–35 | Brand profiles and visual retrieval |
| 5. Design generation | Days 36–43 | Three rendered design alternatives |
| 6. MCP and CLI | Days 44–50 | Working coding agent integration |
| 7. Browser evaluator | Days 51–60 | Screenshot and DOM-based auditing |
| 8. Human annotation | Days 61–70 | Pairwise preference dataset |
| 9. Model training | Days 71–80 | Learned ranking and preference models |
| 10. Benchmark and release | Days 81–90 | Comparative results and public MVP |

---

## 14. Master execution prompt for Claude Code or Codex

The following prompt initializes the project. It deliberately establishes research, experimentation, and testing before committing to expensive model training.

```text
You are acting as a principal machine learning engineer, computer vision researcher,
computational design researcher, typography specialist, design systems engineer and
senior software architect.

PROJECT NAME
TasteLayer

MISSION
Build a production-oriented, model-independent design intelligence engine that improves
the visual decisions of AI coding agents including Claude Code, Codex, Cursor, Gemini
and other compatible systems.

The system must understand a website's business context, audience, brand personality,
project constraints and user preferences, then recommend, generate, evaluate and
preserve a coherent visual identity.

The primary research question is:
Can a context-aware multimodal design recommendation and evaluation system produce
websites that humans consistently prefer over websites generated by strong coding agents
using existing frontend design skills?

The system must be measurable, reproducible, extensible and suitable for both an ML
research project and a commercial developer product.

--------------------------------------------------
1. ENGINEERING PRINCIPLES
--------------------------------------------------
Follow these principles throughout development.

1. Build an independent intelligence layer compatible with multiple coding agents.
2. Preserve the user's existing development workflow and design system unless redesign
   is explicitly requested.
3. Separate objective constraints from subjective aesthetic preferences.
4. Use deterministic algorithms whenever appropriate.
5. Introduce learned models when controlled experiments demonstrate measurable benefit.
6. Avoid hardcoded industry stereotypes.
7. Avoid permanent bans on particular fonts, colours, gradients, cards or layout patterns.
8. Optimize contextual suitability and meaningful diversity.
9. Evaluate rendered results using real browser measurements.
10. Maintain persistent project-level design decisions.
11. Preserve licensing and provenance for every dataset, font, visual reference and model.
12. Do not fabricate benchmarks, training results, model predictions, dataset sizes or
    performance claims.
13. Clearly distinguish real ML predictions, heuristics, synthetic data and demonstration
    fixtures.
14. Make all critical modules independently testable.
15. Keep the core functional without mandatory paid APIs.
16. Support local development on Ubuntu with an NVIDIA RTX 3050 GPU containing 6 GB VRAM.
17. Provide CPU-compatible inference for the initial MVP.
18. Cache expensive embeddings and browser renders.
19. Version all model artifacts, data schemas, evaluation configurations and
    reproducibility manifests.
20. Minimize unnecessary dependencies and infrastructure.

--------------------------------------------------
2. RESEARCH AND COMPETITOR INVESTIGATION
--------------------------------------------------
Before implementing the intelligence modules, conduct a technical review of the
following projects and research.

- Anthropic Frontend Design skill.
- UI UX Pro Max skill.
- Impeccable.
- Google Labs DESIGN.md.
- Google Fonts metadata.
- Visual Font Pairing.
- UIClip.
- DesignPref.
- Interrogating Design Homogenization in Web Vibe Coding.
- WebGen-R1.
- Relevant recent work on UI generation evaluation, visual preference learning,
  computational typography, aesthetic ranking and design personalization.

Use original repositories, official documentation and research papers wherever available.
Record the exact versions or revisions inspected.

Produce:
docs/research/competitor-analysis.md
docs/research/literature-review.md
docs/research/research-gaps.md
docs/research/dataset-register.md
docs/research/hypotheses.md

For every competing system document:
- Architecture.
- Input and output.
- Design decision process.
- Retrieval strategy.
- Use of visual information.
- Personalization capabilities.
- Evaluation methodology.
- Integration options.
- Licensing.
- Documented strengths.
- Observed limitations.
- Limitations that remain hypotheses.

Do not make unsupported claims about proprietary systems.
Identify opportunities for integration with existing open standards and tools.

--------------------------------------------------
3. BENCHMARK FIRST
--------------------------------------------------
Create a benchmark before developing complex neural models.

Start with 20 development briefs.
Expand to 100 held-out evaluation briefs across 20 industries.

Every brief should contain:
- Business description.
- Target audience.
- Brand positioning.
- Primary conversion goal.
- Website type.
- Content.
- Required pages.
- Language.
- Accessibility needs.
- Existing brand constraints.
- Optional user preferences.
- Available assets.

Include multiple businesses within the same industry with different positioning and
audiences. Include marketing websites, ecommerce, dashboards, portfolios, editorial
websites and existing website redesigns.

Create baseline adapters for:
B0: Original coding model prompt.
B1: Professionally written design prompt.
B2: Anthropic Frontend Design.
B3: UI UX Pro Max.
B4: Impeccable.
B5: Curated human design specification.

Create TasteLayer experimental configurations:
T1: Deterministic recommendation rules.
T2: Rules plus contextual retrieval.
T3: Retrieval plus learned ranking.
T4: Personalized ranking.
T5: Complete evaluation and refinement loop.

Control generation budgets, assets, model versions, frameworks and content.
Implement benchmark manifests containing model identifier, seed, prompt, system
configuration, token consumption, estimated cost, latency, screenshots and output
artifacts.

Do not execute paid large-scale benchmarks automatically.
Provide dry-run and cost estimation modes.

Create a human evaluation workflow with randomized pair placement, hidden system
identity, ties and written feedback. Report confidence intervals and per-industry
performance.

Prevent data leakage by grouping brands, templates and near-duplicate designs before
splitting datasets.

--------------------------------------------------
4. PROJECT ARCHITECTURE
--------------------------------------------------
Use a modular Python architecture.

Preferred stack:
Python 3.11+
FastAPI
Pydantic
PyTorch
Sentence Transformers
FontTools
HarfBuzz
Playwright
LightGBM
FAISS
SQLite for initial local development
PostgreSQL and pgvector as optional production adapters
Typer
Pytest
Next.js and TypeScript for the annotation interface

Start with a modular monolith. Avoid unnecessary services, distributed task queues,
Kubernetes and complex cloud infrastructure.

Implement clear interfaces for:
ContextAnalyzer
FontRepository
FontFeatureExtractor
FontRenderer
FontRetriever
FontRanker
PaletteGenerator
AccessibilityValidator
VisualReferenceRetriever
DesignCandidateGenerator
DesignRanker
PreferenceModel
DiversitySelector
BrowserRenderer
DesignEvaluator
DesignMemory
DesignExporter
BenchmarkRunner

Use dependency injection where it adds genuine value.
Create a documented versioned schema shared across modules.

--------------------------------------------------
5. CONTEXT INTELLIGENCE
--------------------------------------------------
Implement a structured brand context analyzer.

Accept:
- Natural-language project brief.
- Existing repository.
- Existing design tokens.
- Selected CSS files.
- Existing DESIGN.md.
- Optional screenshots.
- Brand logo.
- Product imagery.
- Explicit user preferences.

Extract:
- Business model.
- Audience.
- Product category.
- Business positioning.
- Conversion goals.
- Brand maturity.
- Information density.
- Desired emotional response.
- Trust requirements.
- Visual personality.
- Typography requirements.
- Language requirements.
- Performance requirements.
- Existing visual constraints.

Separate explicitly supplied requirements from inferred preferences.
Associate inferred attributes with confidence and evidence.
Support a deterministic fallback when no LLM is available.
Never send private project files to an external provider without an explicitly
configured integration.

--------------------------------------------------
6. TYPOGRAPHY INTELLIGENCE
--------------------------------------------------
Build the first complete specialized ML pipeline around typography.

Start with 50 permitted font families for the initial end-to-end demonstration.
Expand to 300-500 families after validating ingestion.

Collect for every family:
- Font name.
- Source.
- License.
- Available weights.
- Variable axes.
- Supported scripts.
- Glyph coverage.
- X-height.
- Cap height.
- Ascender.
- Descender.
- Average character width.
- Numeral features.
- File size.
- Category.
- Stroke classification where available.
- Semantic attributes with provenance.

Render standardized text specimens and real website copy.
Render multiple font sizes, weights and viewport widths.
Create browser screenshots and structured geometry measurements.
Detect missing glyphs, fallback fonts and unsupported weights.

Implement feature extraction using:
A. Numeric typography measurements.
B. Metadata embeddings.
C. Visual specimen embeddings.
D. Optional human personality annotations.

Compare handcrafted features against frozen visual encoders such as DINOv2 Small and
SigLIP. Do not assume that any pretrained visual encoder is automatically suitable for
font classification.

Build retrieval using FAISS or an equivalent local index.

Implement ranking for:
- Heading fonts.
- Body fonts.
- UI fonts.
- Numeric data fonts.
- Monospace fonts.
- Heading and body combinations.
- Single-family typography systems.

Include actual content measurements in ranking.
Generate responsive type scales, line heights, tracking, weights and appropriate
fallback stacks. Reject incompatible fonts based on hard requirements.
Explain recommendations using measurable features and recorded annotations.

--------------------------------------------------
7. COLOUR INTELLIGENCE
--------------------------------------------------
Implement colour generation using a perceptual colour space.

Support:
- OKLCH.
- sRGB conversion.
- Gamut mapping.
- Perceptual colour distances.
- Existing brand colour extraction.
- Logo-aware candidate generation.
- Semantic colour roles.
- Light and dark modes.
- Hover, active and focus states.
- Success, warning and error states.
- Accessible foreground/background combinations.

Validate the actual rendered colour combinations.
Follow applicable WCAG 2.2 requirements.
Handle transparent colours and layered backgrounds.
Flag gradients and image backgrounds requiring additional rendered or manual inspection.
Generate multiple palettes for each context.
Keep accessibility constraints separate from aesthetic ranking.
Avoid assuming universal psychological meanings for specific colours.
Preserve existing brand colours where possible and provide accessible alternatives
where required.

--------------------------------------------------
8. VISUAL RETRIEVAL
--------------------------------------------------
Implement a licensed visual reference dataset.

Store provenance, rights status, source, capture date and permitted usage.
Support screenshot embeddings, layout measurements, DOM structure and semantic
descriptions.

Retrieve relevant examples using a combination of:
- Business context similarity.
- Visual similarity.
- Typography characteristics.
- Layout characteristics.
- Intended audience.
- Page purpose.
- Brand personality.

Allow retrieval from adjacent industries.
Retrieve transferable visual principles without copying complete websites, proprietary
assets or protected layouts.
Implement diversity-aware retrieval using maximal marginal relevance or another
documented selection strategy.

--------------------------------------------------
9. DESIGN CANDIDATE GENERATION
--------------------------------------------------
Generate at least three meaningfully different design directions per new project.

Each direction must include:
- Direction name.
- Short rationale.
- Brand interpretation.
- Typography.
- Colour system.
- Layout composition.
- Grid.
- Content hierarchy.
- Spacing scale.
- Component geometry.
- Border treatment.
- Image treatment.
- Illustration guidance.
- Motion language.
- Responsive behaviour.
- Accessibility constraints.
- Trade-offs.

Use the actual business name, content and permitted assets.
Render a comparable preview for every direction.
Ensure candidates differ across multiple visual dimensions.
Avoid producing three variations that differ only in colour.
Implement candidate deduplication using structured features and visual embeddings.
Reject candidates that fail critical constraints.
Preserve at least one strong conservative alternative when appropriate.

--------------------------------------------------
10. PREFERENCE LEARNING
--------------------------------------------------
Build a human annotation studio.

Present two rendered designs with the same business brief.
Collect:
- Overall preference.
- Brand suitability.
- Typography preference.
- Colour preference.
- Layout preference.
- Perceived trust.
- Readability.
- Tie or uncertainty.
- Natural-language explanation.

Store individual annotations.
Randomize the position of candidates.
Hide model identity.

Create a simple Bradley-Terry style pairwise ranking baseline.
Compare it against:
- Logistic regression.
- Gradient-boosted ranking.
- Small neural ranking networks.
- Context-conditioned ranking.
- Personalized ranking.

Handle ties explicitly.
Maintain global preferences, user preferences and project-specific preferences
separately. Use regularization for users with limited feedback. Support cold-start
recommendations. Use active learning to prioritize comparisons that are informative
and uncertain.

Evaluate personalization on held-out user interactions.
Never train on private user designs or feedback without appropriate permission.

--------------------------------------------------
11. DESIGN DIVERSITY
--------------------------------------------------
Build a reference distribution of generated website styles.

Extract:
- Font usage frequency.
- Font combination frequency.
- Colour distribution.
- Gradient usage.
- Component structure.
- Hero layout.
- Border radius distribution.
- Spacing distribution.
- Visual embeddings.
- DOM structure.

Calculate similarity against relevant unrelated projects.
Implement a configurable diversity penalty.
Apply diversity constraints during new design exploration.
Preserve approved identity across pages of the same brand.
Avoid rewarding novelty that reduces usability, readability or contextual suitability.
Run ablation studies to measure the effect of the diversity penalty.

--------------------------------------------------
12. BROWSER-BASED EVALUATION
--------------------------------------------------
Implement browser rendering with Playwright.

Test at minimum:
320px, 375px, 390px, 768px, 1024px, 1440px

Wait for fonts and relevant content to load.
Capture screenshots, computed styles, DOM geometry, accessibility findings and
font-loading information.

Evaluate:
- Horizontal overflow.
- Clipped content.
- Unintended overlap.
- Text contrast.
- Focus visibility.
- Keyboard navigation.
- Missing fonts.
- Unexpected fallback fonts.
- Unsupported glyphs.
- Inconsistent design tokens.
- Inconsistent component styling.
- Broken responsive layouts.
- Excessive visual repetition.
- Weak content hierarchy.

Keep deterministic checks separate from model-generated opinions.

Provide evidence for each issue:
- Page.
- Viewport.
- Selector.
- Screenshot region.
- Measured value.
- Expected requirement.
- Severity.
- Recommended correction.
- Confidence.

Allow a bounded refinement loop.
Do not endlessly regenerate a page.
Retain the best valid previous version and detect regressions after each correction.
Automated accessibility testing must not be represented as complete WCAG certification.

--------------------------------------------------
13. DESIGN SYSTEM EXPORT
--------------------------------------------------
Export:
DESIGN.md
design-tokens.json
theme.css
typography.css
brand.json
approved-direction.json

Support established design token formats where practical.
Check compatibility with the current Google Labs DESIGN.md specification.
Generate optional integrations for Tailwind, React, Next.js and existing CSS variable
systems. Preserve existing project conventions. Provide stable token names. Separate
primitive tokens from semantic aliases. Implement design-system versioning and diff
reporting. Avoid silently overwriting existing approved brand assets or project
instructions.

--------------------------------------------------
14. MCP, CLI AND API
--------------------------------------------------
Build a CLI with:
tastelayer init
tastelayer analyze
tastelayer fonts
tastelayer palette
tastelayer directions
tastelayer select
tastelayer export
tastelayer audit
tastelayer compare
tastelayer feedback
tastelayer benchmark

Expose core capabilities through MCP:
analyze_project
extract_brand_identity
recommend_fonts
generate_palette
retrieve_references
generate_directions
compare_directions
select_direction
export_design_system
audit_website
check_consistency
suggest_fixes
record_feedback

Provide typed inputs and outputs.
Include structured error handling and capability discovery.
Make the MCP interface independent of any particular coding model.
Provide installation instructions and example workflows.

--------------------------------------------------
15. TESTING AND REPRODUCIBILITY
--------------------------------------------------
Create unit tests for:
- Font metadata parsing.
- Font license validation.
- Glyph coverage.
- Font metrics.
- Colour conversion.
- Contrast calculation.
- Gamut mapping.
- Ranking.
- Candidate deduplication.
- Token generation.
- Preference persistence.

Create integration tests for:
- Project analysis.
- Font rendering.
- Palette generation.
- Direction generation.
- Browser screenshot capture.
- Design export.
- MCP tool invocation.
- End-to-end local workflow.

Include reproducible test fixtures.
Record environment information, seeds and model revisions.
Implement a small CPU-only CI test suite.
Do not download large models during ordinary unit testing.

--------------------------------------------------
16. FIRST IMPLEMENTATION MILESTONE
--------------------------------------------------
Begin by inspecting the existing repository.
Preserve existing useful work.
Create a current-state report and implementation checklist.

Then implement the first end-to-end vertical slice.
The first milestone must support:
1. Reading a website brief from JSON or text.
2. Generating validated project context.
3. Indexing at least 50 verified font families when suitable licensed files are available.
4. Extracting real font metadata.
5. Rendering real font specimens.
6. Recommending ranked typography systems.
7. Generating accessible colour candidates.
8. Producing three different design directions.
9. Rendering browser previews using actual content.
10. Exporting DESIGN.md, CSS and JSON.
11. Running deterministic browser checks.
12. Reproducing the workflow through a CLI command.

Use simple transparent algorithms for this milestone. Do not spend the first milestone
training a foundation model or developing a complex SaaS dashboard.

Create demonstration briefs for:
- Pipemint, an AI consultancy.
- Paperly, an academic writing and document platform.
- LatentSpace, a machine learning education brand.
- A premium architecture studio.
- A data-intensive financial dashboard.

Do not fabricate real customer testimonials, business results or brand assets.

--------------------------------------------------
17. DELIVERABLES AND REPORTING
--------------------------------------------------
At the end of each implementation phase provide:
- What was built.
- Files created or modified.
- Architecture decisions.
- Commands to reproduce results.
- Tests executed.
- Test outcomes.
- Remaining limitations.
- Dataset provenance.
- Model dependencies.
- Measured latency where available.
- Next implementation milestone.

Update:
README.md
ROADMAP.md
EXPERIMENTS.md
CHANGELOG.md
docs/architecture.md
docs/research-status.md

Keep implementation moving through independently achievable tasks.
Do not stop after generating a plan.
Begin with repository inspection, research documentation, benchmark scaffolding and the
first functional vertical slice.

The final quality standard is a working, measurable design intelligence engine whose
recommendations can be compared against meaningful existing alternatives.
```

---

## 16. Research paper opportunity

Given experience with computer vision, representation learning, and evaluation-focused research, this could also become a serious research project.

**Proposed title:** *TasteLayer: Context-Conditioned Multimodal Preference Learning for Visual Design Intelligence in LLM-Based Web Development*

### Research questions

- **RQ1.** Does contextual typography retrieval improve human preference over prompt-based font selection?
- **RQ2.** Does visual font representation outperform metadata-only retrieval?
- **RQ3.** Can preference learning improve brand alignment?
- **RQ4.** Can diversity-aware ranking reduce homogenization without reducing design quality?
- **RQ5.** Does personalized ranking outperform aggregated aesthetic preferences?
- **RQ6.** Does browser-based refinement improve actual implementation quality?
- **RQ7.** Does the improvement generalize across different coding model families?

### Ablation experiments

| Experiment | Components |
| :---: | :--- |
| A | Original coding agent |
| B | A + expert design prompt |
| C | B + contextual metadata retrieval |
| D | C + visual font embeddings |
| E | D + learned ranking |
| F | E + diversity optimization |
| G | F + personalized preferences |
| H | G + browser-based evaluation |

This gives a structured way to establish which components actually contribute to improvements.

---

## 17. Priority recommendation

Prioritize development in this order:

| Component | Research value | Product value | Difficulty |
| :--- | :---: | :---: | :---: |
| Typography intelligence | High | High | Medium |
| Colour intelligence | Medium | High | Low |
| Design memory | Medium | Very high | Low |
| MCP integration | Low | Very high | Low |
| Visual retrieval | High | High | Medium |
| Browser evaluation | High | Very high | Medium |
| Preference learning | Very high | Very high | High |
| Personalized aesthetic model | Very high | Very high | High |
| Custom multimodal foundation model | Uncertain | Uncertain | Very high |

Start with **typography, colour, design memory, and browser-based evaluation**. Establish a benchmark, release a working MCP tool, and collect human preferences through real usage.

Your strongest long-term advantage will be a dataset connecting **business context, actual rendered designs, user preferences, corrections, and final approvals**. That data can eventually support a specialized model that genuinely learns how people make design decisions.

The first commercial milestone should be simple enough to demonstrate in a 30-second video:

> Same coding agent. Same website brief. Same content. One version uses TasteLayer. Blind users choose which website they would trust with their business.

If you can repeatedly win that comparison against strong existing design skills, you will have meaningful evidence for both the product and the research.
